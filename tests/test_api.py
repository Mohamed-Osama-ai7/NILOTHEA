"""The public interface: shapes, limits, hidden records, and what is written to the log."""

import copy
import json
import logging
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from nilothea.answers.ask import AskWorkflow
from nilothea.api import main
from nilothea.api.protection import RateLimit
from nilothea.ingestion.collection import build_collection

DATA = Path(__file__).parents[1] / "data"


@pytest.fixture
def client():
    main.app.state.rate_limit = RateLimit()
    yield TestClient(main.app)
    main.app.dependency_overrides.clear()


def ask(client, question, **more):
    return client.post("/v1/ask", json={"question": question, **more})


def test_an_answer_carries_its_sources_and_versions(client):
    body = ask(client, "التمثال معمول من إيه؟").json()
    assert body["outcome"] == "answered" and body["language"] == "ar"
    assert all(s["citations"] and s["review"] == "DRAFT" for s in body["statements"])
    assert body["disagreements"] and body["data_version"] and body["rules_version"] and body["trace_id"]
    assert body["records"][0]["nature"] == "original"


def test_refusing_is_a_normal_reply(client):
    r = ask(client, "Who built the Great Pyramid?")
    assert r.status_code == 200 and r.json()["outcome"] == "declined" and not r.json()["statements"]


def test_a_number_finds_exactly_one_record(client):
    for number in ("JE 46341", "je46341", "OIM E10589", "4/6/19/1"):
        assert len(client.get("/v1/objects/search", params={"q": number}).json()) == 1, number
    both = client.get("/v1/objects/search", params={"q": "Athribis"}).json()
    assert {r["id"] for r in both} == {"ent_athribis_benha", "ent_athribis_sohag"}


def test_the_model_says_it_shows_a_copy(client):
    model = client.get("/v1/objects/ent_je46341/models").json()[0]
    assert model["depicts"]["nature"] == "cast" and "not a scan of the original" in model["note"]
    assert model["may_display"] and model["licence"] == "CC BY 4.0" and "Egypt Centre" in model["attribution"]


def test_relationships_show_certainty_and_rejection(client):
    links = client.get("/v1/objects/ent_oim_e10589/relationships").json()["links"]
    seen = {(k["property"], k["status"], k["certainty"]) for k in links}
    assert ("same_monument_as", "INTERPRETATION", "PROBABLE") in seen
    assert ("component_of", "REJECTED", None) in seen
    graph = client.get("/v1/graph").json()
    ids = {r["id"] for r in graph["records"]}
    assert all({k["subject"], k["object"]} <= ids for k in graph["links"])


def test_a_hidden_record_looks_like_a_missing_one(client):
    registry, records = (
        copy.deepcopy(yaml.safe_load((DATA / f).read_text(encoding="utf-8")))
        for f in ("sources.yaml", "pilot/records.yaml")
    )
    next(r for r in records["entities"] if r["id"] == "ent_cairo_4_6_19_1")["classification"] = "restricted"
    hidden = build_collection(registry, records)
    main.app.dependency_overrides[main.collection] = lambda: hidden
    main.app.dependency_overrides[main.workflow] = lambda: AskWorkflow(hidden)
    replies = [client.get(f"/v1/objects/{i}") for i in ("ent_cairo_4_6_19_1", "ent_never_existed")]
    assert [r.status_code for r in replies] == [404, 404]
    first, second = (r.json()["error"] | {"trace_id": ""} for r in replies)
    assert first == second
    for path in ("/v1/graph", "/v1/objects/ent_oim_e10589", "/v1/objects/search?q=4/6/19/1"):
        body = client.get(path).text
        assert "ent_cairo_4_6_19_1" not in body
    context = ask(client, "What is it made of?", object_id="ent_cairo_4_6_19_1").text
    assert "ent_cairo_4_6_19_1" not in context


def test_only_sources_in_use_are_listed(client):
    listed = {s["id"] for s in client.get("/v1/sources").json()}
    assert "src_tla" not in listed and client.get("/v1/sources/src_tla").status_code == 404
    assert client.get("/v1/sources/src_daressy_1919").json()["allowed_uses"] == ["cite"]


def test_bad_requests_get_one_shape_and_no_internals(client):
    for r, code in (
        (ask(client, ""), "invalid_request"),
        (ask(client, "x" * 501), "invalid_request"),
        (client.post("/v1/ask", json={"question": "hi", "admin": True}), "invalid_request"),
        (client.get("/v1/objects/ent_none"), "not_found"),
        (client.post("/v1/ask", content="x" * 5000), "too_large"),
        (client.get("/v1/ask"), "not_allowed"),
    ):
        assert set(r.json()) == {"error"} and r.json()["error"]["code"] == code
        assert "Traceback" not in r.text and "nilothea/" not in r.text


def test_an_internal_failure_reveals_nothing(client):
    def broken():
        raise RuntimeError("secret path D:/private")

    main.app.dependency_overrides[main.collection] = broken
    r = client.get("/health")
    assert r.status_code == 500 and "secret" not in r.text and r.json()["error"]["trace_id"]


def test_too_many_questions_are_stopped(client):
    main.app.state.rate_limit = RateLimit(limit=2)
    codes = [ask(client, "Who was Djedhor?").status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert client.get("/health").status_code == 200


def test_the_limit_resets_and_remembers_a_bounded_number():
    limit = RateLimit(limit=1, window=60, remember=2)
    assert limit.allow("a", 0) and not limit.allow("a", 59) and limit.allow("a", 61)
    for address in "bcd":
        limit.allow(address, 61)
    assert len(limit._seen) == 2


def test_the_log_never_holds_the_question_or_the_address(client, caplog):
    with caplog.at_level(logging.INFO, logger="nilothea.trace"):
        ask(client, "Where is the statue, I am Samira from Benha at +20100000000?")
    line = caplog.records[-1].getMessage()
    assert not any(private in line.lower() for private in ("samira", "2010000", "testclient", "where is"))
    assert {"trace_id", "ms", "outcome", "claim_ids", "data_version", "rules_version", "model"} <= set(json.loads(line))


def test_security_headers_are_always_there(client):
    for r in (client.get("/health"), client.get("/v1/objects/none"), ask(client, "")):
        assert r.headers["x-content-type-options"] == "nosniff" and r.headers["x-trace-id"]
        assert r.headers["content-security-policy"].startswith("default-src 'none'")
        assert "access-control-allow-origin" not in r.headers
