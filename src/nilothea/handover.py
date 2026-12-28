"""Files that go to, or come from, people outside the code.

    python -m nilothea.handover review OUT.csv              every claim, with empty columns for reviewers
    python -m nilothea.handover blind QUESTIONS.csv OUT.csv run the hidden questions once

The hidden questions belong to their keeper. Both of their files must stay outside the project folder, and
nothing about their content is printed, because the developer must not see it. People judge the answers.
"""

import csv
import hashlib
import sys
from pathlib import Path

from nilothea.answers.ask import AskWorkflow
from nilothea.answers.understanding import rules_version
from nilothea.evaluation import DATA
from nilothea.ingestion.collection import Collection, load_collection

ROOT = DATA.parent


def _write(path: Path, rows: list[dict]) -> None:
    with path.open("x", encoding="utf-8-sig", newline="") as file:  # "x": an existing file is never replaced
        writer = csv.DictWriter(file, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def _safe(text: str) -> str:
    """A spreadsheet would run a cell that starts like a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def review_rows(data: Collection) -> list[dict]:
    rows = []
    for c in data.claims.values():
        rows.append({
            "claim": c.id, "about": data.records[c.subject].labels["en"], "property": c.property,
            "status": " ".join(filter(None, [c.status, c.certainty])),
            "value_in_source": _safe(c.value or ""),
            "sources": "\n".join(
                f"{data.sources[e.source].title} ({e.stance}): {e.locator} {data.sources[e.source].url}"
                for e in c.evidence
            ),
            "english": _safe(c.text["en"]), "arabic": _safe(c.text["ar"]), "german": _safe(c.text["de"]),
            "source_says_this (yes/no/unsure)": "", "status_is_right (yes/no/unsure)": "",
            "english_ok": "", "arabic_ok": "", "german_ok": "", "correction": "", "reviewer": "", "date": "",
        })
    return rows


def run_blind(questions: Path, out: Path, data: Collection) -> dict:
    for path in (questions, out):
        if path.resolve().is_relative_to(ROOT):
            raise ValueError("the hidden test must stay outside the project folder")
    with questions.open(encoding="utf-8-sig", newline="") as file:
        asked = list(csv.DictReader(file))
    if not asked or not {"id", "language", "question"} <= set(asked[0]):
        raise ValueError("the file needs the columns id, language and question")
    if any(not (q["question"] or "").strip() for q in asked):
        raise ValueError("some questions are empty")
    flow = AskWorkflow(data)
    rows = []
    for q in asked:
        a = flow.ask(q["question"], q["language"])
        shown = a.statements or a.related
        rows.append(q | {
            "engine_outcome": a.outcome, "engine_message": a.message,
            "engine_answer": "\n".join(s.text for s in a.statements),
            "engine_related": "\n".join(s.text for s in a.related),
            "engine_choices": "\n".join(data.records[r].labels[a.language] for r in a.choices),
            "engine_claims": " ".join(s.claim_id for s in shown),
            "judged (right/wrong/missed/rightly refused)": "", "severity_if_wrong (low/medium/high)": "",
            "judge": "",
        })
    _write(out, rows)
    return {
        "questions": len(rows), "questions_checksum": hashlib.sha256(questions.read_bytes()).hexdigest(),
        "answers_checksum": hashlib.sha256(out.read_bytes()).hexdigest(),
        "data_checksum": data.checksum, "rules_version": rules_version(),
    }


def main() -> int:
    data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
    match sys.argv[1:]:
        case ["review", out]:
            _write(Path(out), review_rows(data))
            print(f"{len(data.claims)} claims written")
        case ["blind", questions, out]:
            for name, value in run_blind(Path(questions), Path(out), data).items():
                print(f"{name}: {value}")
        case _:
            print(__doc__)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
