"""The languages added from files, and the suggestions made by meaning."""

import re
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from nilothea.answers.ask import AskWorkflow, Outcome
from nilothea.answers.meaning import MeaningReader, intents
from nilothea.api.main import app
from nilothea.evidence.models import LANGUAGES, TRANSLATED
from nilothea.ingestion.collection import load_collection, translated
from nilothea.ingestion.loader import IngestionError
from nilothea.retrieval.embedding import embedder

DATA = Path(__file__).resolve().parents[1] / "data"
RECORDS = yaml.safe_load((DATA / "pilot" / "records.yaml").read_bytes())
data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
flow = AskWorkflow(data)
ALL = (*LANGUAGES, *TRANSLATED)
needs_model = pytest.mark.skipif(embedder() is None, reason="the language model is not on this computer")


def translation(lang="fr"):
    return yaml.safe_load((DATA / "translations" / f"{lang}.yaml").read_bytes())


@pytest.mark.parametrize("lang", TRANSLATED)
def test_a_translation_keeps_every_number(lang):
    """Dates, sizes and museum numbers are where a translation does the most harm."""
    digits = lambda text: sorted(re.findall(r"\d+", text))
    for c in data.claims.values():
        assert digits(c.text[lang]) == digits(c.text["en"]), c.id
        assert c.text[lang] != c.text["en"], c.id


@pytest.mark.parametrize("damage", [
    lambda t: t["claims"].pop("clm_je_date"),
    lambda t: t["claims"].update(clm_invented="texte"),
    lambda t: t.update(made_from="000000000000"),
    lambda t: t["messages"].pop("declined"),
])
def test_a_translation_with_a_gap_or_an_old_original_is_refused(damage):
    t = translation()
    damage(t)
    with pytest.raises(IngestionError):
        translated(data, RECORDS, {"fr": t})


@pytest.mark.parametrize("lang", ALL)
def test_every_ready_made_question_means_the_same_in_every_language(lang):
    for i in intents():
        a = flow.ask(i.words[lang])
        assert (a.language, a.properties, a.records) == (lang, i.asks, (i.about,)), i.words[lang]
        for s in a.statements:
            assert s.text == data.claims[s.claim_id].text[lang]


@pytest.mark.parametrize("lang", ALL)
def test_offered_questions_are_answered(lang):
    offered = [(q, record) for record in data.records for q in flow.questions(record, lang)]
    assert len(offered) > 35
    assert {flow.ask(q, None, record).outcome for q, record in offered} == {Outcome.ANSWERED}  # asked on its own page


def test_a_ready_made_question_follows_the_page_when_that_record_has_the_fact():
    assert flow.ask("De quoi parle-t-on ?", "fr", "ent_cast_1933").statements == ()
    assert flow.ask("Quand la statue a-t-elle été faite ?", page_record="ent_cast_1933").records == ("ent_cast_1933",)
    assert flow.ask("Quelle est l'histoire de la chatte ?", page_record="ent_cast_1933").records == ("ent_je46341",)


def test_a_sentence_we_cannot_read_is_not_called_outside_and_gets_no_answer():
    a = flow.ask("Elle date de quelle époque ?", "fr")
    assert (a.outcome, a.statements) == (Outcome.NOT_ESTABLISHED, ())
    assert a.message == data.messages["fr"]["not_understood"]


@needs_model
def test_suggestions_are_our_own_questions_and_never_an_answer():
    smart = AskWorkflow(data, embedder())
    a = smart.ask("Est-ce que Djedhor avait des enfants ?", "fr")
    assert "Combien d'enfants avait Djedhor ?" in a.suggestions
    assert a.outcome is Outcome.NOT_ESTABLISHED and not a.statements
    ours = {w for i in intents() for w in i.words.values()}
    assert set(a.suggestions) <= ours
    assert smart.ask("What god did Djedhor serve?").suggestions == ("Who was Djedhor?",)
    assert smart.ask("Who was Djedhor?").suggestions == ()


@needs_model
@pytest.mark.parametrize("question", [
    "Qui était Toutânkhamon ?", "Où sont les toilettes ?", "Quanto costa parcheggiare?", "¿Quién fue Ramsés II?",
    "How do I buy a ticket?", "بكم التذكرة؟",
])
def test_no_suggestion_for_questions_that_are_not_ours(question):
    assert AskWorkflow(data, embedder()).ask(question).suggestions == ()


@needs_model
def test_a_question_about_chicago_never_suggests_the_statue_in_cairo():
    reader = MeaningReader(embedder(), [])
    found = reader.matches("Le socle de Chicago, il est en quelle pierre ?")
    assert found and {m.intent.about for m in found} == {"ent_oim_e10589"}


def test_the_service_speaks_every_language():
    client = TestClient(app)
    assert set(client.get("/health").json()["languages"]) == set(ALL)
    for lang in ALL:
        page = client.get(f"/v1/objects/ent_je46341?lang={lang}").json()
        assert page["claims"][0]["text"] == data.claims[page["claims"][0]["claim_id"]].text[lang]
        assert client.get(f"/v1/objects/ent_je46341/questions?lang={lang}").json()
    assert client.get("/v1/objects/ent_je46341?lang=xx").status_code == 422
