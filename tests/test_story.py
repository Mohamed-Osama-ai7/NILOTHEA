"""The language model is off by default, and can neither add nor drop a fact when it is on."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from nilothea.answers import story
from nilothea.answers.story import MOST, Narrator, joinable
from nilothea.api.main import app
from nilothea.evidence.claims import Status
from nilothea.ingestion.collection import disagreements, load_collection

DATA = Path(__file__).resolve().parents[1] / "data"
data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
about = lambda record: [c for c in data.claims.values() if c.subject == record]
DJEDHOR = joinable(about("ent_djedhor"))
LANGUAGES = ["en", "ar", "de", "fr", "it", "es"]


def narrator(change=lambda sentences: sentences, seen=None):
    def write(rules, given):
        if seen is not None:
            seen.append(given)
        sentences = [{"text": s["text"], "claim_ids": [s["id"]]} for s in json.loads(given)["sentences"]]
        return json.dumps({"sentences": change(sentences)})

    return Narrator(write)


def test_off_unless_switched_on(monkeypatch):
    monkeypatch.delenv("NILOTHEA_LLM", raising=False)
    story.narrator.cache_clear()
    assert story.narrator() is None
    assert TestClient(app).get("/v1/objects/ent_djedhor/story").json() == []
    story.narrator.cache_clear()
    monkeypatch.setenv("NILOTHEA_LLM", "somebody")
    with pytest.raises(RuntimeError):
        story.narrator()


@pytest.mark.parametrize("lang", LANGUAGES)
def test_a_faithful_text_is_accepted_in_every_language(lang):
    told = narrator().tell(DJEDHOR, lang)
    assert {i for s in told.sentences for i in s.claim_ids} == {c.id for c in DJEDHOR}


def test_joining_words_are_accepted():
    def join(s):
        return [{"text": f"{s[0]['text']} And {s[1]['text']}", "claim_ids": s[0]["claim_ids"] + s[1]["claim_ids"]}, *s[2:]]
    assert narrator(join).tell(DJEDHOR, "en")


def test_the_page_gets_it_when_it_is_on():
    app.dependency_overrides[story.narrator] = lambda: narrator()
    try:
        assert len(TestClient(app).get("/v1/objects/ent_djedhor/story?lang=ar").json()) == len(DJEDHOR)
    finally:
        app.dependency_overrides.clear()


def edit(old, new):
    def change(sentences):
        assert any(old in s["text"] for s in sentences), old
        return [{**s, "text": s["text"].replace(old, new)} for s in sentences]
    return change


@pytest.mark.parametrize("change", [
    edit("Djedhor", "Imhotep"),
    edit("Djedhor was", "Djedhor was not"),
    edit("Djedhor was", "Djedhor was probably"),
    edit("Athribis", "Athribis in 300 BC"),
    lambda s: s[:1],
    lambda s: s + [{"text": "Djedhor.", "claim_ids": ["clm_made_up"]}],
    lambda s: [{**x, "text": x["text"] * 9} for x in s],
    lambda s: [{"words": "in another form"}],
    lambda s: [],
])
def test_a_changed_text_is_not_shown(change):
    assert narrator(change).tell(DJEDHOR, "en") is None


def test_a_failing_provider_gives_no_text_and_no_error():
    def broken(rules, given):
        raise TimeoutError
    assert Narrator(broken).tell(DJEDHOR, "en") is None


def test_each_text_is_written_once():
    seen = []
    n = narrator(seen=seen)
    assert n.tell(DJEDHOR, "en") is n.tell(DJEDHOR, "en")
    assert len(seen) == 1


@pytest.mark.parametrize("record", data.records)
def test_differences_and_gaps_are_never_handed_over(record):
    given = joinable(about(record))
    disputed = {i for d in disagreements(about(record)) for i in d["claim_ids"]}
    assert len(given) <= MOST and all(c.status is Status.SUPPORTED and c.id not in disputed for c in given)
