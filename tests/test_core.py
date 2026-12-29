"""Records, claims and rights: what may enter the collection and what the public may see."""

import copy
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from nilothea.answers.ask import AskWorkflow, Outcome
from nilothea.evidence.claims import PROPERTIES, Status
from nilothea.graph.projection import to_cypher
from nilothea.ingestion.collection import (
    build_collection,
    disagreements,
    load_collection,
)
from nilothea.ingestion.loader import IngestionError, load

DATA = Path(__file__).parents[1] / "data"
REGISTRY, RECORDS = DATA / "sources.yaml", DATA / "pilot" / "records.yaml"


@pytest.fixture
def raw():
    return tuple(copy.deepcopy(yaml.safe_load(p.read_text(encoding="utf-8"))) for p in (REGISTRY, RECORDS))


@pytest.fixture(scope="module")
def data():
    return load_collection(REGISTRY, RECORDS)


def claim(records, claim_id):
    return next(c for c in records["claims"] if c["id"] == claim_id)


def test_pilot_loads_whole_and_repeatably(data):
    assert data.checksum == load_collection(REGISTRY, RECORDS).checksum
    assert data.withheld == ()
    brought_in = {*data.onboarded, "ent_museum_met", "ent_museum_cleveland"}
    assert len(data.records.keys() - brought_in) == 16 and len(data.onboarded) == 2


def test_the_five_things_stay_separate_records(data):
    family = ["ent_je46341", "ent_cast_1933", "ent_oim_e10589", "ent_cairo_4_6_19_1", "ent_model_w302"]
    assert [data.records[i].nature.value for i in family] == ["original", "cast", "original", "original", "digital"]


def test_links_say_exactly_what_the_sources_allow(data):
    def link(a, prop, b):
        return next(c for c in data.claims.values() if (c.subject, c.property, c.object) == (a, prop, b))

    probable = link("ent_oim_e10589", "same_monument_as", "ent_cairo_4_6_19_1")
    assert (probable.status, probable.certainty) == (Status.INTERPRETATION, "PROBABLE")
    assert link("ent_oim_e10589", "component_of", "ent_je46341").status is Status.REJECTED
    assert link("ent_cast_1933", "replica_of", "ent_je46341").status is Status.SUPPORTED
    assert link("ent_model_w302", "represents", "ent_cast_1933").status is Status.SUPPORTED
    assert data.parts("ent_je46341") == ["ent_je46341_statue", "ent_je46341_socle"]  # the rejected one is no part


def test_every_published_stone_and_size_is_kept(data):
    je = [c for c in data.claims.values() if c.subject in {"ent_je46341", *data.parts("ent_je46341")}]
    found = {(d["property"], d["scope"]): d["values"] for d in disagreements(je)}
    assert found["material", None] == ["granit noir (black granite)", "Granodiorite", "black-basalt"]
    assert found["dimensions", "figure"] == ["0 m. 65", "Statue 78x43x25 cm"]
    assert found["dimensions", "base"] == ["0 m. 94; 0 m. 56; 0 m. 31", "Base 93x53x38 cm"]


def test_facts_do_not_travel_from_the_original_to_its_copies(data):
    assert [c.norm for c in data.find("ent_cast_1933", "material")] == ["plaster"]
    assert data.find("ent_cast_1933", "found_at") == []
    assert data.find("ent_model_w302", "dimensions") == []


def test_unread_sources_support_nothing(data):
    assert not any(e.source == "src_tla" for c in data.claims.values() for e in c.evidence)


# ---------- what is refused or withheld ----------


@pytest.mark.parametrize(
    ("change", "reason"),
    [
        ({"decision": "unknown", "allowed_uses": []}, "may not be cited"),
        ({"access": "excerpt"}, "has not been opened"),
        ({"state": "quarantined"}, "is quarantined"),
        ({"state": "revoked"}, "is revoked"),
        ({"classification": "restricted"}, "is restricted"),
    ],
)
def test_an_unusable_source_hides_every_claim_resting_on_it(raw, change, reason):
    registry, records = raw
    next(s for s in registry["sources"] if s["id"] == "src_daressy_1919").update(change)
    data = build_collection(registry, records)
    resting = {c["id"] for c in records["claims"] if any(e["source"] == "src_daressy_1919" for e in c["evidence"])}
    assert resting and resting == {w.id for w in data.withheld if reason in w.reason}
    assert not resting & set(data.claims)
    answer = AskWorkflow(data).ask("When was the statue found?")
    assert answer.outcome is Outcome.NOT_ESTABLISHED and not answer.statements


def test_a_restricted_record_leaves_no_trace_in_answers(raw):
    registry, records = raw
    next(r for r in records["entities"] if r["id"] == "ent_cairo_4_6_19_1")["classification"] = "restricted"
    data = build_collection(registry, records)
    assert "ent_cairo_4_6_19_1" not in data.records
    assert not any("ent_cairo_4_6_19_1" in (c.subject, c.object) for c in data.claims.values())
    answer = AskWorkflow(data).ask("What is 4/6/19/1?")
    assert answer.outcome is not Outcome.ANSWERED


def test_coordinates_stay_hidden_until_released(raw):
    registry, records = raw
    next(r for r in records["entities"] if r["id"] == "ent_athribis_benha")["coordinates"]["released"] = False
    data = build_collection(registry, records)
    assert data.records["ent_athribis_benha"].coordinates is None


def test_one_bad_reference_refuses_the_whole_file(raw):
    registry, records = raw
    claim(records, "clm_je_material_granodiorite")["evidence"][0]["source"] = "src_blog"
    claim(records, "clm_je_keeper")["object"] = "ent_nowhere"
    with pytest.raises(IngestionError) as error:
        build_collection(registry, records)
    assert len(error.value.problems) == 2


def test_two_records_cannot_share_a_museum_number(raw):
    registry, records = raw
    next(r for r in records["entities"] if r["id"] == "ent_oim_e10589")["identifiers"] = {"cairo_je": "JE 46341"}
    with pytest.raises(IngestionError, match="JE 46341 is used by"):
        build_collection(registry, records)


@pytest.mark.parametrize(
    ("claim_id", "change", "why"),
    [
        ("clm_je_keeper", {"certainty": "PROBABLE"}, "only an interpretation has a certainty"),
        ("clm_je_found_by", {"value": "a farmer"}, "UNKNOWN has no value"),
        ("clm_oim_not_je_base", {"evidence": [{"source": "src_attalus", "locator": "Text D"}]}, "rules it out"),
        ("clm_je_material_basalt", {"norm": None}, "needs norm"),
        ("clm_je_keeper", {"review": "REVIEWED"}, "names its reviewer"),
        ("clm_je_keeper", {"property": "colour"}, "unknown property"),
        ("clm_je_keeper", {"text": {"en": "x", "de": "x"}}, "missing text"),
        ("clm_je_keeper", {"evidence": []}, "at least 1 item"),
    ],
)
def test_a_claim_that_breaks_a_rule_is_refused(raw, claim_id, change, why):
    registry, records = raw
    claim(records, claim_id).update(change)
    with pytest.raises(ValidationError, match=why):
        build_collection(registry, records)


def test_no_wording_claims_a_review_that_did_not_happen(data):
    assert {c.review for c in data.claims.values()} == {"DRAFT"}


def test_every_property_points_to_known_ones():
    assert {n for p in PROPERTIES.values() for n in p.nearby} <= set(PROPERTIES)


def test_first_dataset_still_projects_to_a_graph():
    """The first dataset is kept as the comparison baseline."""
    old = load(REGISTRY, DATA / "pilot" / "djedhor.yaml")
    assert all(p["assertion"] in old.assertions for _, p in to_cypher(old) if "assertion" in p)
