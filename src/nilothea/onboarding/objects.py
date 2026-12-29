"""From a received museum record to records and draft claims, the same way for every object.

A person decides what the program must not guess: the kind of object, its names, and the date the rights were checked.
Our sentences come from data/onboarding/wording.yaml, once per property and language. The museum's words are
placed inside them unchanged and untranslated. No model takes part.
"""

import json
import re
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import Field, model_validator

from nilothea.evidence.claims import Nature
from nilothea.evidence.models import LANGUAGES, TRANSLATED, Language, Strict
from nilothea.onboarding.museums import READERS, Received
from nilothea.retrieval.text import normalize

ONBOARDING = Path(__file__).resolve().parents[3] / "data" / "onboarding"
ALL_LANGUAGES = {*LANGUAGES, *TRANSLATED}


class Decision(Strict):
    """What a person decided about one object. The program checks it and adds nothing."""

    museum: str
    record: str = Field(pattern=r"^\d+$")  # the number in the museum's web address
    nature: Nature
    nature_reason: str = Field(min_length=10)
    rights_checked_on: date
    labels: dict[Language, str]
    names: dict[Language, tuple[str, ...]] = {}  # other names visitors may use
    called: dict[Language, tuple[str, ...]] = {}  # "the stela": means this object only on its own page

    @model_validator(mode="after")
    def complete(self) -> "Decision":
        if self.museum not in READERS:
            raise ValueError(f"no reader for {self.museum}")
        if missing := ALL_LANGUAGES - set(self.labels):
            raise ValueError(f"{self.record}: missing labels for {sorted(missing)}")
        return self


@dataclass(frozen=True)
class Onboarded:
    registry: dict  # in the shape of data/sources.yaml
    records: dict  # in the shape of data/pilot/records.yaml
    names: dict[str, str]  # normalised name or number -> record
    called: dict[str, dict[str, str]]  # record -> words that mean it on its own page


def record_id(d: Decision) -> str:
    return f"ent_{d.museum}_{d.record}"


@lru_cache
def wording() -> dict:
    data = yaml.safe_load((ONBOARDING / "wording.yaml").read_text(encoding="utf-8"))
    for part in ("claims", "questions"):
        for prop, texts in data[part].items():
            if set(texts) != ALL_LANGUAGES:
                raise ValueError(f"{part}/{prop}: needs {sorted(ALL_LANGUAGES)}")
    return data


@lru_cache
def _asked() -> dict[str, tuple[str, Language]]:
    return {plain(text): (prop, lang) for prop, texts in wording()["questions"].items() for lang, text in texts.items()}


def plain(text: str) -> str:
    return " ".join(re.findall(r"\w+", normalize(text)))


def ready_question(question: str) -> tuple[str, Language] | None:
    """The property and language of one of our ready questions, word for word."""
    return _asked().get(plain(question))


def _claims(d: Decision, r: Received, museum: dict, source: str) -> list[dict]:
    subject, texts = record_id(d), wording()["claims"]
    quote = wording()["quote"]
    claims = []
    for prop, q in r.quotes.items():
        # U+2068 and U+2069 keep a Latin quotation in order inside an Arabic sentence.
        text = {
            lang: t.format(museum=museum["labels"][lang], value=quote[lang].format(f"\u2068{q.value}\u2069"))
            for lang, t in texts[prop].items()
        }
        claims.append({
            "id": f"clm_{d.museum}_{d.record}_{prop}", "subject": subject, "property": prop, "value": q.value,
            "norm": q.norm, "text": text, "evidence": [{"source": source, "locator": q.where}],
            "recorded_on": d.rights_checked_on,
            **({"status": "INTERPRETATION", "certainty": q.certainty} if q.certainty else {}),
        })
    claims.append({
        "id": f"clm_{d.museum}_{d.record}_keeper", "subject": subject, "property": "keeper", "object": museum["record"],
        "text": {lang: t.format(museum=museum["labels"][lang], number=r.number) for lang, t in texts["keeper"].items()},
        "evidence": [{"source": source, "locator": "Accession number"}], "recorded_on": d.rights_checked_on,
    })
    return claims


def onboard(decisions: list[Decision], received: dict[tuple[str, str], dict]) -> Onboarded:
    sources, entities, claims, names, called = [], {}, [], {}, {}
    for d in decisions:
        r = READERS[d.museum](received[d.museum, d.record])
        museum = wording()["museums"][d.museum]
        me, source = record_id(d), f"src_{d.museum}_{d.record}"
        entities[museum["record"]] = {"id": museum["record"], "type": "institution", "labels": museum["labels"]}
        entities[me] = {
            "id": me, "type": "object", "nature": d.nature, "labels": d.labels,
            "identifiers": {d.museum: r.number, f"{d.museum}_web": d.record, **r.identifiers},
        }
        sources.append({
            "id": source, "title": r.title, "institution": museum["labels"]["en"], "url": r.url, "languages": ["en"],
            "license": "CC0 1.0, data only", "decision": "approved", "allowed_uses": ["cite", "display", "redistribute"],
            "attribution": museum["credit"], "access": "read", "checked_on": d.rights_checked_on,
            "note": f"Open data, no picture. Naming the museum does not mean that it supports us. Kind of object: {d.nature_reason}",
        })
        claims += _claims(d, r, museum, source)
        called[me] = {plain(word): me for words in d.called.values() for word in words}
        for name in {r.number, *d.labels.values(), *(n for more in d.names.values() for n in more)}:
            if names.setdefault(plain(name), me) != me:
                raise ValueError(f"{name!r} names two records")
    return Onboarded({"sources": sources}, {"entities": [*entities.values()], "claims": claims}, names, called)


def load(folder: Path) -> tuple[Onboarded, list[bytes]]:
    """Everything in the folder, and the bytes it was made from, so that any change shows in the checksum."""
    files = sorted((folder / "objects").glob("*.yaml"))
    raw = [f.read_bytes() for f in files]
    decisions = [Decision(**yaml.safe_load(b)) for b in raw]
    received = {}
    for d in decisions:
        body = (folder / "received" / f"{d.museum}_{d.record}.json").read_bytes()
        received[d.museum, d.record] = json.loads(body)
        raw.append(body)
    return onboard(decisions, received), [*raw, (folder / "wording.yaml").read_bytes()]
