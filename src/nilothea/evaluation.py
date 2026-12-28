"""Compare the answer engine with the first one on the same questions.

    python -m nilothea.evaluation                  totals, then the suggestions in French, Italian and Spanish
    python -m nilothea.evaluation ledger FILE.csv  one row for every question

"baseline" is the keyword engine and records of the first audit, kept only for this comparison.
Coverage and correctness are reported apart: refusing everything would make no mistakes and be useless.
"""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from collections.abc import Callable
from pathlib import Path

import yaml

from nilothea.answers.ask import AskWorkflow, Outcome
from nilothea.answers.meaning import intents
from nilothea.answers.workflow import AnswerWorkflow
from nilothea.answers.workflow import Outcome as OldOutcome
from nilothea.ingestion.collection import Collection, load_collection
from nilothea.ingestion.loader import load
from nilothea.retrieval.embedding import embedder
from nilothea.retrieval.hybrid import HybridRetriever
from nilothea.retrieval.lexical import LexicalIndex

DATA = Path(__file__).resolve().parents[2] / "data"
QUESTIONS_FILE = DATA / "evaluation" / "questions_v2.yaml"
TRANSLATED_FILE = DATA / "evaluation" / "questions_translated.yaml"

# What each record of the first engine is about, so both engines are judged by the same labels.
OLD_ABOUT = {
    "ev_identity": "description", "ev_purpose": "purpose", "ev_water": "healing_use", "ev_horus_stela": "shows",
    "ev_cat_spell": "cat_spell", "ev_date": "date_made ruler", "ev_findspot": "found_at", "ev_material": "material",
    "ev_keeper_cairo": "keeper nature", "ev_chicago_base": "holdings acquired link keeper",
    "ev_second_statue": "other_statue statues_known", "ev_same_statue_question": "link holdings",
    "ev_embalming_house": "embalming_house", "ev_falcons": "falcons",
    "ev_cast": "commissioned_by date_made history nature", "ev_model_is_cast": "nature represents",
    "ev_two_athribis": "different_from",
}
Reply = tuple[str, set[str]]  # outcome, properties the answer is about


def questions() -> list[dict]:
    return yaml.safe_load(QUESTIONS_FILE.read_text(encoding="utf-8"))["questions"]


def questions_version() -> str:
    return hashlib.sha256(QUESTIONS_FILE.read_bytes()).hexdigest()[:12]


def judge(q: dict, outcome: str, about: set[str]) -> str:
    expect = q["expect"]
    if outcome == Outcome.ANSWERED:
        return "right" if expect == "answered" and about & set(q["property"]) else "wrong"
    if expect == "answered":
        return "missed"
    if expect == outcome or (expect == "refuse" and outcome in {Outcome.NOT_ESTABLISHED, Outcome.DECLINED}):
        return "refused_rightly"
    return "refused_wrong_way"  # still no false statement, but not the reply we want


def score(reply: Callable[[str], Reply], asked: list[dict]) -> tuple[dict[str, Counter], list[str]]:
    by_group: dict[str, Counter] = defaultdict(Counter)
    problems = []
    for q in asked:
        outcome, about = reply(q["q"])
        verdict = judge(q, outcome, about)
        for group in ("all", f"set {q['set']}", f"language {q['lang']}"):
            by_group[group][verdict] += 1
        if verdict not in {"right", "refused_rightly"}:
            problems.append(f"{verdict}: {q['q']} -> {outcome} {sorted(about)}")
    return dict(by_group), problems


def current(data: Collection) -> Callable[[str], Reply]:
    flow = AskWorkflow(data)

    def reply(question: str) -> Reply:
        a = flow.ask(question)
        return a.outcome, set(a.properties)

    return reply


def baseline() -> Callable[[str], Reply]:
    data = load(DATA / "sources.yaml", DATA / "pilot" / "djedhor.yaml")
    flow = AnswerWorkflow(data, HybridRetriever(LexicalIndex(list(data.assertions.values()))))

    def reply(question: str) -> Reply:
        a = flow.ask(question)
        if a.outcome is OldOutcome.DECLINED:
            return Outcome.DECLINED, set()
        return Outcome.ANSWERED, set(OLD_ABOUT[a.sentences[0].assertion_id].split())

    return reply


# Where each expected answer came from. None was written by someone outside the project.
LABEL_ORIGIN = {
    "known_49": "agrees with the label written for the first engine",
    "audit_26": "judged in the audit; property copied from the current engine's reply",
}
COPIED = "filled in from the current engine's reply, then read by the same author"
BY_HAND = "set by hand against the engine's reply"


def _origin(q: dict) -> str:
    return BY_HAND if q.get("label") == "by_hand" else LABEL_ORIGIN.get(q["set"], COPIED)


def ledger(data: Collection) -> list[dict]:
    """Every question with its label, where the label came from, and both engines' replies."""
    now, first = AskWorkflow(data), baseline()
    old_labels = {
        q["q"]: q["expect"]
        for q in yaml.safe_load((DATA / "evaluation" / "questions.yaml").read_text(encoding="utf-8"))["questions"]
    }
    rows = []
    for number, q in enumerate(questions(), 1):
        a = now.ask(q["q"])
        old_outcome, old_about = first(q["q"])
        rows.append({
            "id": f"Q{number:03}", "set": q["set"], "language": q["lang"], "question": q["q"],
            "expected": q["expect"], "expected_property": " ".join(q.get("property", [])),
            "label_origin": _origin(q),
            "first_label_evidence": " ".join(old_labels.get(q["q"], [])),
            "first_engine_outcome": old_outcome, "first_engine_about": " ".join(sorted(old_about)),
            "first_engine_result": judge(q, old_outcome, old_about),
            "current_outcome": a.outcome, "current_property": " ".join(a.properties),
            "current_records": " ".join(a.records), "current_claims": " ".join(s.claim_id for s in a.statements),
            "current_result": judge(q, a.outcome, set(a.properties)),
            "independently_adjudicated": "no",
        })
    return rows


def rates(tally: Counter) -> dict[str, str]:
    """Kept apart on purpose: one combined 'accuracy' would hide refusals and gaps."""
    answered = tally["right"] + tally["wrong"]
    refused = tally["refused_rightly"] + tally["refused_wrong_way"] + tally["missed"]
    return {
        "right when it answers": f"{tally['right']}/{answered}",
        "right to refuse when it refuses": f"{tally['refused_rightly']}/{refused}",
        "every question accounted for": str(sum(tally.values())),
    }


def suggestions(data: Collection) -> tuple[Counter, list[str]]:
    """French, Italian and Spanish questions: did we answer, or offer, a question about the right thing?"""
    flow = AskWorkflow(data, embedder())
    asks = {words: set(i.asks) for i in intents() for words in i.words.values()}
    tally, problems = Counter(), []
    for q in yaml.safe_load(TRANSLATED_FILE.read_text(encoding="utf-8"))["questions"]:
        a = flow.ask(q["q"], q["lang"])
        offered = set(a.properties if a.outcome is Outcome.ANSWERED else ()).union(*(asks[s] for s in a.suggestions))
        good = not offered if q["expect"] == "none" else bool(offered & set(q["expect"]))
        tally["as expected" if good else "not as expected"] += 1
        if not good:
            problems.append(f"{q['q']} -> {list(a.suggestions)}")
    return tally, problems


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 3 and sys.argv[1] == "ledger":
        rows = ledger(load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml"))
        with open(sys.argv[2], "x", encoding="utf-8-sig", newline="") as file:  # "x": never overwrite a record
            writer = csv.DictWriter(file, rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(f"{len(rows)} rows written")
        return
    asked = questions()
    data = load_collection(DATA / "sources.yaml", DATA / "pilot" / "records.yaml")
    print(f"{len(asked)} questions, version {questions_version()}. Seen during building; not an independent test.")
    for name, reply in (("baseline", baseline()), ("current", current(data))):
        groups, problems = score(reply, asked)
        print(f"\n{name}")
        for group, tally in sorted(groups.items()):
            print(f"  {group}: {dict(tally)}")
        print(f"  {rates(groups['all'])}")
        if name == "current":
            print("\n".join(problems))
    tally, problems = suggestions(data)
    print(f"\nFrench, Italian, Spanish: {dict(tally)}. First run was 28 of 36; ways of asking were added after it.")
    print("\n".join(problems))


if __name__ == "__main__":
    main()
