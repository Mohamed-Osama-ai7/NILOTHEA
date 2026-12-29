"""The gap list and the Linked Art export say what we hold, with its source, and no more."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from nilothea.api.main import app
from nilothea.evidence.gaps import BASIC, Gap, gaps
from nilothea.evidence.models import EntityType
from nilothea.ingestion.collection import disagreements, load_collection
from nilothea.linked_art import CONTEXT, linked_art

DATA = Path(__file__).resolve().parents[1] / "data"
STATUE, STELA, FONT = "ent_je46341", "ent_met_546037", "ent_cleveland_106337"
data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
OBJECTS = [r.id for r in data.records.values() if r.type is EntityType.OBJECT]
web = TestClient(app)


def export(record: str) -> dict:
    return linked_art(record, f"https://example.org/{record}", data)


def test_every_record_lists_its_gaps_and_a_reason_for_each():
    for record in data.records:
        listed = web.get(f"/v1/objects/{record}/gaps").json()
        about = [c for c in data.claims.values() if c.subject == record]
        assert sum(g["gap"] == "not_reviewed" for g in listed) == len(about)  # nobody has reviewed a claim yet
        assert all(g["claim_ids"] or g["gap"] == "no_claim" for g in listed)


def test_a_missing_answer_is_named():
    nothing = lambda r: {g.property for g in gaps(r, data) if g.gap is Gap.NO_CLAIM}
    assert nothing(STELA) == nothing(FONT) == {"found_at"}
    assert nothing(STATUE) <= set(BASIC)
    disputed = {g.property for g in gaps(STATUE, data) if g.gap is Gap.DISPUTED}
    assert disputed == {d["property"] for d in disagreements([c for c in data.claims.values() if c.subject == STATUE])} != set()


@pytest.mark.parametrize("record", OBJECTS)
def test_the_export_carries_every_claim_with_its_source(record):
    out = export(record)
    said = {t["content"]: t for t in out["referred_to_by"]}
    for c in (c for c in data.claims.values() if c.subject == record):
        sources = [s["content"] for s in said[c.text["en"]]["referred_to_by"]]
        assert len(sources) == len(c.evidence)
        assert all(str(data.sources[e.source].url) in s for e, s in zip(c.evidence, sources, strict=True))
        assert c.status.lower() in said[c.text["en"]]["_label"]


def test_the_export_keeps_numbers_names_and_the_time_span():
    out = export(STELA)
    assert {"50.85", "546037"} <= {i["content"] for i in out["identified_by"]}
    assert out["equivalent"][0]["id"].endswith("/Q29385881")
    span = out["produced_by"]["timespan"]
    assert (span["begin_of_the_begin"][:5], span["end_of_the_end"][:5]) == ("-0359", "-0342")  # 360 to 343 BC
    assert span["identified_by"][0]["content"] == "360–343 BCE"
    assert export(FONT)["produced_by"]["timespan"]["begin_of_the_begin"].startswith("1475-")


def test_a_cast_is_never_exported_as_the_original():
    assert "copy, not the original" in export("ent_cast_1933")["referred_to_by"][0]["content"]


def test_the_service_offers_it_and_refuses_what_is_not_an_object():
    answer = web.get(f"/v1/objects/{FONT}/linked-art")
    assert answer.status_code == 200 and CONTEXT in answer.headers["content-type"]
    assert answer.json()["id"].endswith(f"/v1/objects/{FONT}/linked-art")
    assert web.get("/v1/objects/ent_museum_met/linked-art").status_code == 404
    assert web.get("/v1/objects/ent_nothing/gaps").status_code == 404
