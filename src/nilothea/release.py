"""Record exactly what a version consists of, test it, and refuse a worse one.

    python -m nilothea.release                     test and write a CANDIDATE
    python -m nilothea.release approve ID "NAME"   a named person approves a candidate

A machine can create a candidate, never approve one. To go back, use the code and data of an earlier
approved version; its checksums say which files those are.
"""

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from nilothea.answers.understanding import rules_version
from nilothea.evaluation import DATA, current, questions, questions_version, score
from nilothea.ingestion.collection import load_collection
from nilothea.retrieval.embedding import CHECKSUMS, NAME, embedder

ROOT = DATA.parent
RELEASES = DATA / "releases"


def tree_checksum(folder: Path) -> str:
    digest = hashlib.sha256()
    for file in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        digest.update(file.relative_to(folder).as_posix().encode() + b"\0" + file.read_bytes() + b"\0")
    return digest.hexdigest()


def last_approved(folder: Path) -> dict | None:
    found = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(folder.glob("*.json"))]
    approved = [r for r in found if r["state"] == "APPROVED_FOR_PILOT"]
    return max(approved, key=lambda r: r["created"], default=None)


def gate(tally: dict, previous: dict | None, version_of_questions: str) -> list[str]:
    """Any wrong answer blocks. Fewer right answers than the approved version on the same questions blocks."""
    problems = []
    if tally.get("wrong"):
        problems.append(f"{tally['wrong']} wrong answers")
    if tally.get("refused_wrong_way"):
        problems.append(f"{tally['refused_wrong_way']} refusals of the wrong kind")
    if previous and previous["evaluation"]["questions_version"] == version_of_questions:
        before = previous["evaluation"]["all"].get("right", 0)
        if tally.get("right", 0) < before:
            problems.append(f"right answers fell from {before} to {tally.get('right', 0)}")
    return problems


def candidate(folder: Path = RELEASES) -> tuple[dict, list[str]]:
    data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
    groups, _ = score(current(data), questions())
    problems = gate(groups["all"], last_approved(folder), questions_version())
    now = datetime.now(UTC)
    parts = {
        "code": tree_checksum(ROOT / "src" / "nilothea"),
        "dependencies": hashlib.sha256((ROOT / "uv.lock").read_bytes()).hexdigest(),
        "data": data.checksum,
        "rules": rules_version(),
        "ready_questions": hashlib.sha256((DATA / "intents.yaml").read_bytes()).hexdigest(),
    }
    release = {
        "id": f"{now:%Y%m%d-%H%M%S}-{hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:8]}",
        "created": now.isoformat(timespec="seconds"),
        "state": "CANDIDATE",
        "approved_by": None,
        "data_version": data.version,
        "checksums": parts,
        # It only suggests our own questions. A language model is off, and is not part of a release.
        "models": [{"name": NAME, "files": CHECKSUMS}] if embedder() else [],
        "prompts": [],
        "withheld_claims": [vars(w) for w in data.withheld],
        "evaluation": {
            "questions_version": questions_version(),
            "independent": False,  # one author wrote the questions and the rules
            **{group: dict(tally) for group, tally in groups.items()},
        },
    }
    return release, problems


def approve(release_id: str, name: str, folder: Path = RELEASES) -> dict:
    file = folder / f"{release_id}.json"
    release = json.loads(file.read_text(encoding="utf-8"))
    if release["state"] != "CANDIDATE" or not name.strip():
        raise ValueError("only a candidate can be approved, and by a named person")
    release |= {"state": "APPROVED_FOR_PILOT", "approved_by": name.strip(),
                "approved_on": datetime.now(UTC).isoformat(timespec="seconds")}
    file.write_text(json.dumps(release, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return release


def main() -> int:
    if len(sys.argv) == 4 and sys.argv[1] == "approve":
        print("approved", approve(sys.argv[2], sys.argv[3])["id"])
        return 0
    release, problems = candidate()
    if problems:
        print("Refused: " + "; ".join(problems))
        return 1
    RELEASES.mkdir(exist_ok=True)
    file = RELEASES / f"{release['id']}.json"
    file.write_text(json.dumps(release, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{release['id']} is a CANDIDATE: {release['evaluation']['all']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
