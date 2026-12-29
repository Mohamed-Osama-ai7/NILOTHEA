"""One object as Linked Art 1.0, so another museum's program can read it. The standard is our way out, not our store.

Linked Art has no field for "the sources differ". So every claim goes out as a sentence with its source, and a
date becomes a real time span only when the sources that give one agree. Words that would need a specialist to
match with a thesaurus, such as the kind of stone, stay words.
"""

from nilothea.evidence.claims import Claim, Nature, Status, years
from nilothea.evidence.models import EntityType, Language
from nilothea.ingestion.collection import Collection

CONTEXT = "https://linked.art/ns/v1/linked-art.json"
AAT = "http://vocab.getty.edu/aat/"
WIKIDATA = "http://www.wikidata.org/entity/"
# Each number was looked up at Getty on 29 December 2026.
LANGUAGE = {
    "ar": ("300387843", "Arabic"), "en": ("300388277", "English"), "de": ("300388344", "German"),
    "fr": ("300388306", "French"), "it": ("300388474", "Italian"), "es": ("300389311", "Spanish"),
}
KIND = {
    "description": ("300435416", "descriptive note"), "material": ("300435429", "materials/technique description"),
    "dimensions": ("300435430", "dimensions description"), "date_made": ("300435447", "creation date description"),
    "origin": ("300435448", "creation place description"), "history": ("300435438", "provenance description"),
    "acquired": ("300435438", "provenance description"),
}


def _concept(number: str, label: str, kind: str = "Type") -> dict:
    return {"id": AAT + number, "type": kind, "_label": label}


def _text(content: str, lang: Language = "en", *kinds: dict) -> dict:
    about = {"classified_as": list(kinds)} if kinds else {}
    return {"type": "LinguisticObject", "content": content, "language": [_concept(*LANGUAGE[lang], "Language")], **about}


def _day(y: int, end: bool) -> str:
    """Museums write 360 BC as -360. ISO 8601 counts a year zero, so it becomes -0359."""
    y += y < 0
    return f"{'-' if y < 0 else ''}{abs(y):04d}-{'12-31T23:59:59Z' if end else '01-01T00:00:00Z'}"


def _made(claims: list[Claim]) -> dict:
    dates = [c for c in claims if c.property == "date_made" and c.status is Status.SUPPORTED]
    norms = {c.norm for c in dates}
    span = years(norms.pop()) if len(norms) == 1 else None
    if not span:
        return {}
    return {"produced_by": {"type": "Production", "timespan": {
        "type": "TimeSpan", "identified_by": [{"type": "Name", "content": dates[0].value}],
        "begin_of_the_begin": _day(span[0], False), "end_of_the_end": _day(span[1], True),
    }}}


def _sentence(c: Claim, lang: Language, data: Collection) -> dict:
    sure = c.status.lower() + (f", {c.certainty.lower()}" if c.certainty else "")
    said = _text(c.text[lang], lang, _concept("300418049", "brief texts"), *([_concept(*KIND[c.property])] if c.property in KIND else []))
    said["_label"] = f"{c.property} ({sure}; review: {c.review.lower()})"
    said["referred_to_by"] = [
        _text(f"{e.stance}: {data.sources[e.source].attribution}. {data.sources[e.source].title}. {e.locator}. {data.sources[e.source].url}",
              "en", _concept("300311954", "references"))
        for e in c.evidence
    ]
    return said


def linked_art(record_id: str, address: str, data: Collection, lang: Language = "en") -> dict:
    record = data.records[record_id]
    if record.type is not EntityType.OBJECT:
        raise ValueError(f"{record_id} is not an object")
    claims = [c for c in data.claims.values() if c.subject == record_id]
    notes = [_text("This is a cast: a copy, not the original.")] if record.nature is Nature.CAST else []
    wikidata = record.identifiers.get("wikidata")
    return {
        "@context": CONTEXT, "id": address, "type": "HumanMadeObject", "_label": record.labels["en"],
        "identified_by": [
            *({"type": "Name", "content": name, "language": [_concept(*LANGUAGE[code], "Language")]} for code, name in record.labels.items()),
            *({"type": "Identifier", "content": number, "_label": scheme} for scheme, number in record.identifiers.items() if scheme != "wikidata"),
        ],
        "referred_to_by": [*notes, *(_sentence(c, lang, data) for c in claims)],
        **({"equivalent": [{"id": WIKIDATA + wikidata, "type": "HumanMadeObject"}]} if wikidata else {}),
        **_made(claims),
    }
