"""Objects brought in from museum records: the same steps for each, and nothing the museum did not say."""

import copy
import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient
from pydantic import ValidationError

from nilothea.answers.ask import AskWorkflow, Outcome
from nilothea.api.main import app
from nilothea.evidence.claims import Certainty, Status
from nilothea.ingestion.collection import IngestionError, joined, load_collection
from nilothea.onboarding.museums import NotOpen, cleveland, fetch, met
from nilothea.onboarding.objects import ALL_LANGUAGES, Decision, load, onboard, wording

DATA = Path(__file__).resolve().parents[1] / "data"
STELA, FONT = "ent_met_546037", "ent_cleveland_106337"
data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
flow = AskWorkflow(data)
web = TestClient(app)


def received(name: str) -> dict:
    return json.loads((DATA / "onboarding" / "received" / name).read_bytes())


def decision(name: str) -> dict:
    return yaml.safe_load((DATA / "onboarding" / "objects" / name).read_bytes())


def claims(record: str) -> dict:
    return {c.property: c for c in data.claims.values() if c.subject == record}


@pytest.mark.parametrize("record", [STELA, FONT])
@pytest.mark.parametrize("lang", sorted(ALL_LANGUAGES))
def test_each_object_has_a_page_and_answers_in_every_language(record, lang):
    page = web.get(f"/v1/objects/{record}", params={"lang": lang})
    assert page.status_code == 200 and page.json()["record"]["labels"][lang]
    assert len(page.json()["claims"]) >= 8
    asked = flow.questions(record, lang)
    assert len(asked) >= 6
    for question in asked:
        a = flow.ask(question, None, record)
        assert (a.outcome, a.records, a.language) == (Outcome.ANSWERED, (record,), lang), question


@pytest.mark.parametrize("record,file", [(STELA, "met_546037.json"), (FONT, "cleveland_106337.json")])
def test_the_museum_is_quoted_word_for_word(record, file):
    said = json.dumps(received(file), ensure_ascii=False)
    for prop, c in claims(record).items():
        if prop == "keeper":
            continue
        for part in c.value.split("; "):
            assert part.removeprefix("Probably originally from ") in said, (prop, part)
        assert all(c.value in text for text in c.text.values()), prop
        assert c.evidence[0].locator and c.review == "DRAFT"


def test_what_the_museum_left_out_stays_out():
    assert not {"found_at", "shows", "ruler", "made_by"} & claims(FONT).keys()
    assert not {"found_at", "found_by", "made_by"} & claims(STELA).keys()
    assert flow.ask("Who made it?", None, FONT).outcome is Outcome.NOT_ESTABLISHED
    empty = received("cleveland_106337.json")
    empty["data"] |= {"measurements": None, "technique": "", "provenance": []}
    assert not {"dimensions", "material", "history"} & cleveland(empty).quotes.keys()


def test_the_museum_s_probably_is_kept():
    origin = claims(STELA)["origin"]
    assert (origin.status, origin.certainty) == (Status.INTERPRETATION, Certainty.PROBABLE)
    assert "Probably" in origin.value


def test_a_record_that_is_not_open_is_refused():
    closed = received("met_546037.json") | {"isPublicDomain": False}
    with pytest.raises(NotOpen):
        met(closed)
    other = copy.deepcopy(received("cleveland_106337.json"))
    other["data"]["share_license_status"] = "Copyrighted"
    with pytest.raises(NotOpen):
        cleveland(other)
    del other["data"]["share_license_status"]
    with pytest.raises(NotOpen):
        cleveland(other)


def test_only_known_museums_are_asked_and_no_copy_is_replaced():
    with pytest.raises(ValueError):
        fetch("met", "../546037")
    with pytest.raises(ValueError):
        fetch("elsewhere", "1")
    with pytest.raises(FileExistsError):
        fetch("met", "546037")


def test_the_museum_s_number_is_kept_and_found():
    for number, record in (("50.85", STELA), ("1924.421", FONT)):
        assert number in data.records[record].identifiers.values()
        assert flow.ask(f"What is {number} made of?").records == (record,)


@pytest.mark.parametrize("question,record,prop", [
    ("مم صنعت لوحة مترنيخ؟", STELA, "material"),
    ("متى صنعت لوحة مترنيخ؟", STELA, "date_made"),
    ("Woraus besteht die Metternichstele?", STELA, "material"),
    ("What is the Metternich Stela made of?", STELA, "material"),
])
def test_an_object_is_understood_by_name(question, record, prop):
    a = flow.ask(question)
    assert (a.outcome, a.records, a.properties) == (Outcome.ANSWERED, (record,), (prop,))


def test_the_page_decides_what_it_means_and_a_name_overrides_the_page():
    assert flow.ask("How big is the stela?", None, STELA).records == (STELA,)
    assert flow.ask("How big is the stela?").outcome is not Outcome.ANSWERED
    assert flow.ask("What is the statue of Djedhor made of?", None, FONT).records == ("ent_je46341",)
    assert flow.ask("What is the statue made of?").records == ("ent_je46341",)


def test_a_question_we_cannot_read_is_not_guessed():
    for question in ("What is the base made of?", "Does it have a cat spell?", "How much does it cost?"):
        assert flow.ask(question, None, STELA).statements == ()


def test_a_person_must_decide_what_the_program_must_not_guess():
    whole = decision("holy_water_font.yaml")
    for missing in ("nature", "nature_reason", "rights_checked_on"):
        with pytest.raises(ValidationError):
            Decision(**{k: v for k, v in whole.items() if k != missing})
    with pytest.raises(ValidationError):
        Decision(**whole | {"labels": {"en": "Font"}})


def test_two_objects_cannot_share_a_name_and_the_pilot_cannot_be_replaced():
    font, stela = Decision(**decision("holy_water_font.yaml")), Decision(**decision("metternich_stela.yaml"))
    raw = {("met", "546037"): received("met_546037.json"), ("cleveland", "106337"): received("cleveland_106337.json")}
    with pytest.raises(ValueError, match="two records"):
        onboard([font, stela.model_copy(update={"names": font.names})], raw)
    more, _ = load(DATA / "onboarding")
    with pytest.raises(IngestionError):
        joined(data, more, "again")


def test_our_sentences_exist_in_every_language():
    for part in ("claims", "questions"):
        assert all(set(texts) == ALL_LANGUAGES for texts in wording()[part].values())
    assert all("{museum}" in t for texts in wording()["claims"].values() for t in texts.values())
