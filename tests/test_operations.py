"""File intake, release records and simple supply-chain checks."""

import json
import re
import struct
from pathlib import Path

import pytest

from nilothea import handover, release
from nilothea.answers.ask import AskWorkflow
from nilothea.ingestion.collection import load_collection
from nilothea.ingestion.intake import inspect
from nilothea.retrieval.embedding import NAME, embedder

ROOT = Path(__file__).parents[1]


def glb(scene, cut=0):
    body = json.dumps(scene).encode()
    body += b" " * (-len(body) % 4)
    whole = struct.pack("<4sII", b"glTF", 2, 20 + len(body)) + struct.pack("<I4s", len(body), b"JSON") + body
    return whole[: len(whole) - cut]


@pytest.mark.parametrize(
    ("name", "content", "problem"),
    [
        ("ok.glb", glb({"asset": {"version": "2.0"}, "buffers": [{"byteLength": 1}]}), None),
        ("inline.glb", glb({"images": [{"uri": "data:image/png;base64,AA=="}]}), None),
        ("link.glb", glb({"images": [{"uri": "https://example.org/x.png"}]}), "links to"),
        ("path.glb", glb({"buffers": [{"uri": "../../secret.bin"}]}), "links to"),
        ("cut.glb", glb({"asset": {}}, cut=4), "damaged"),
        ("list.glb", glb(["not", "a", "scene"]), "damaged"),
        ("fake.glb", b"MZ\x90\x00 a program", "content is not"),
        ("fake.pdf", b"<html>", "content is not"),
        ("active.pdf", b"%PDF-1.7 /OpenAction /JavaScript", "active content"),
        ("run.exe", b"MZ", "not an accepted type"),
        ("noname", b"", "no suffix"),
    ],
)
def test_files_are_checked_before_use(tmp_path, name, content, problem):
    file = tmp_path / name
    file.write_bytes(content)
    report = inspect(file)
    assert (not report["problems"]) if problem is None else problem in report["problems"][0]
    assert file.read_bytes() == content  # reading only


def test_a_candidate_names_every_part_and_is_never_approved_by_itself(tmp_path):
    made, problems = release.candidate(tmp_path)
    assert not problems and made["state"] == "CANDIDATE" and made["approved_by"] is None
    assert set(made["checksums"]) == {"code", "dependencies", "data", "rules", "ready_questions"}
    assert [m["name"] for m in made["models"]] == ([NAME] if embedder() else [])
    assert made["evaluation"]["independent"] is False
    assert list(tmp_path.iterdir()) == []  # making a record writes nothing by itself


def test_approval_needs_a_person_and_happens_once(tmp_path):
    made, _ = release.candidate(tmp_path)
    (tmp_path / f"{made['id']}.json").write_text(json.dumps(made), encoding="utf-8")
    with pytest.raises(ValueError):
        release.approve(made["id"], "  ", tmp_path)
    assert release.approve(made["id"], "Test Person", tmp_path)["approved_by"] == "Test Person"
    with pytest.raises(ValueError):
        release.approve(made["id"], "Test Person", tmp_path)
    assert release.last_approved(tmp_path)["id"] == made["id"]


def test_the_gate_blocks_wrong_answers_and_lost_coverage():
    before = {"evaluation": {"questions_version": "v", "all": {"right": 10}}}
    assert release.gate({"right": 10}, before, "v") == []
    assert release.gate({"right": 9}, before, "v") == ["right answers fell from 10 to 9"]
    assert release.gate({"right": 9}, before, "other questions") == []
    assert release.gate({"right": 99, "wrong": 1}, None, "v") == ["1 wrong answers"]


def test_the_engine_refuses_to_run_with_outside_tracing(monkeypatch):
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "true")
    with pytest.raises(RuntimeError, match="would leave this system"):
        AskWorkflow(None)


SECRETS = re.compile(
    r"sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|gh[pousr]_[A-Za-z0-9]{36}|hf_[A-Za-z0-9]{30,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----|postgres(?:ql)?://[^\s:/]+:[^\s@]+@"
)


def test_no_secret_in_project_files():
    """A simple pattern check. It does not replace a real secret scanner."""
    folders = ("src", "tests", "data", "ARCHITECTURE", "RESEARCH", "AUDIT")
    kinds = {".py", ".yaml", ".md", ".sql", ".csv", ".json"}
    files = [p for f in folders for p in (ROOT / f).rglob("*") if p.suffix in kinds]
    files += list(ROOT.glob("*.md")) + [ROOT / "pyproject.toml"]
    found = [p.relative_to(ROOT).as_posix() for p in files if SECRETS.search(p.read_text(encoding="utf-8-sig"))]
    assert files and found == []


def test_env_files_are_kept_out_of_version_control():
    ignored = (ROOT / ".gitignore").read_text(encoding="utf-8").split()
    assert ".env" in ignored and ".env.*" in ignored


@pytest.fixture(scope="module")
def data():
    return load_collection(ROOT / "data" / "sources.yaml", ROOT / "data" / "pilot" / "records.yaml")


def test_reviewers_get_every_claim_with_its_place_in_the_source(data):
    rows = handover.review_rows(data)
    assert len(rows) == len(data.claims)
    assert all(r["sources"] and r["arabic"] and r["german"] and not r["reviewer"] for r in rows)
    assert not any(str(v).startswith(("=", "+", "-", "@")) for r in rows for v in r.values())


def test_the_hidden_run_reveals_nothing_and_happens_outside_the_project(tmp_path, data, monkeypatch, capsys):
    asked, out = tmp_path / "q.csv", tmp_path / "a.csv"
    asked.write_text("id,language,question,gold_answer\nX1,en,Who was Djedhor?,secret gold\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["handover", "blind", str(asked), str(out)])
    assert handover.main() == 0
    printed = capsys.readouterr().out
    assert "questions: 1" in printed and "Djedhor" not in printed and "secret" not in printed
    assert "healer-priest" in out.read_text(encoding="utf-8-sig")
    with pytest.raises(FileExistsError):  # run once; a second run cannot replace the first
        handover.run_blind(asked, out, data)
    for inside in ((ROOT / "q.csv", out), (asked, ROOT / "a.csv")):
        with pytest.raises(ValueError, match="outside the project"):
            handover.run_blind(*inside, data)


def test_an_unfinished_hidden_set_is_refused(tmp_path, data):
    asked = tmp_path / "q.csv"
    asked.write_text("id,language,question\nX1,en,\n", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        handover.run_blind(asked, tmp_path / "a.csv", data)
