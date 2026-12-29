"""Build the public collection. Everything without citation rights, an opened source or a release stays out.

Two outcomes for bad input: broken files are refused as a whole; valid claims that may not be shown are
withheld, and the reason is reported to the importer. The answer engine only ever receives the public part,
so a restricted claim cannot reach an answer, a search or a later language model.
"""

import hashlib
from collections import defaultdict
from dataclasses import dataclass, field, replace
from itertools import combinations
from pathlib import Path

import yaml

from nilothea.evidence.claims import PROPERTIES, Claim, LinkKind, Record, Status
from nilothea.evidence.models import TRANSLATED
from nilothea.ingestion.loader import IngestionError, _index
from nilothea.onboarding.objects import Onboarded, load
from nilothea.registry.models import Access, Classification, Source, SourceState, Use


@dataclass(frozen=True)
class Withheld:
    id: str
    reason: str


@dataclass(frozen=True)
class Collection:
    version: str
    checksum: str
    sources: dict[str, Source]
    records: dict[str, Record]
    claims: dict[str, Claim]
    withheld: tuple[Withheld, ...]
    messages: dict[str, dict[str, str]] = field(default_factory=dict)  # language -> our own short sentences
    names: dict[str, str] = field(default_factory=dict)  # name or number of an onboarded object -> its record
    onboarded: dict[str, dict[str, str]] = field(default_factory=dict)  # objects from museum records -> words for them

    def find(self, subject: str, prop: str) -> list[Claim]:
        """Claims about one record. For material, size and so on, its parts are included."""
        subjects = {subject, *self.parts(subject)} if PROPERTIES[prop].link is not LinkKind.COMPONENT else {subject}
        return [c for c in self.claims.values() if c.subject in subjects and c.property == prop]

    def parts(self, whole: str) -> list[str]:
        return [
            c.subject for c in self.claims.values()
            if c.property == "component_of" and c.object == whole and c.status is Status.SUPPORTED
        ]

    def links(self, record: str) -> list[Claim]:
        return [c for c in self.claims.values() if c.object and record in (c.subject, c.object)]


def _agree(a: str, b: str) -> bool:
    return a == b or a.startswith(b) or b.startswith(a)  # "1918-09" agrees with "1918-09-10"


def disagreements(claims: list[Claim]) -> list[dict]:
    """Source values that differ for the same property and scope. Shown side by side, never resolved here."""
    groups = defaultdict(list)
    for c in claims:
        if PROPERTIES[c.property].compare and c.norm and c.status is Status.SUPPORTED:
            groups[c.property, c.scope].append(c)
    return [
        {"property": prop, "scope": scope, "values": [c.value for c in group], "claim_ids": [c.id for c in group]}
        for (prop, scope), group in groups.items()
        if any(not _agree(a.norm, b.norm) for a, b in combinations(group, 2))
    ]


def _usable(source: Source) -> str | None:
    """None when the public may see claims resting on this source, else the reason why not."""
    if source.state is not SourceState.ACTIVE:
        return f"{source.id} is {source.state}"
    if not source.allows(Use.CITE):
        return f"{source.id} may not be cited"
    if source.access is not Access.READ:
        return f"{source.id} has not been opened"
    if source.classification is not Classification.PUBLIC:
        return f"{source.id} is {source.classification}"
    return None


def load_collection(registry_file: Path, records_file: Path) -> Collection:
    raw = [registry_file.read_bytes(), records_file.read_bytes()]
    registry, records = (yaml.safe_load(r) for r in raw)
    files = sorted((records_file.parents[1] / "translations").glob("*.yaml"))
    raw += [f.read_bytes() for f in files]
    data = build_collection(registry, records, hashlib.sha256(b"\0".join(raw)).hexdigest())
    data = translated(data, records, {f.stem: yaml.safe_load(f.read_bytes()) for f in files})
    more, read = load(records_file.parents[1] / "onboarding")
    return joined(data, more, hashlib.sha256(b"\0".join([*raw, *read])).hexdigest())


def joined(data: Collection, more: Onboarded, checksum: str) -> Collection:
    """Add onboarded objects. They pass the same checks as the pilot and may not replace anything in it."""
    new = build_collection(more.registry, more.records)
    numbers = lambda records: {(s, n) for r in records.values() for s, n in r.identifiers.items()}
    twice = [*(data.sources.keys() & new.sources.keys()), *(data.records.keys() & new.records.keys()),
             *(data.claims.keys() & new.claims.keys()), *(numbers(data.records) & numbers(new.records))]
    if twice:
        raise IngestionError([f"already in the collection: {t}" for t in twice])
    return replace(
        data, checksum=checksum, sources=data.sources | new.sources, records=data.records | new.records,
        claims=data.claims | new.claims, withheld=data.withheld + new.withheld,
        names={n: r for n, r in more.names.items() if r in new.records},
        onboarded={r: words for r, words in more.called.items() if r in new.records},
    )


def wording(records: dict) -> str:
    """Changes when any English text changes, so a translation made from older texts is noticed."""
    texts = [e["labels"]["en"] for e in records["entities"]] + [c["text"]["en"] for c in records["claims"]]
    return hashlib.sha256("\n".join(texts).encode()).hexdigest()[:12]


def translated(data: Collection, records: dict, translations: dict[str, dict]) -> Collection:
    """Add whole languages. A translation with a gap, an extra text or an old original is refused."""
    problems = []
    ids = {"records": {e["id"] for e in records["entities"]}, "claims": {c["id"] for c in records["claims"]}}
    for lang, t in translations.items():
        if lang not in TRANSLATED:
            problems.append(f"{lang}: not a language this service knows")
        if t.get("made_from") != wording(records):
            problems.append(f"{lang}: made from other English texts ({t.get('made_from')}, now {wording(records)})")
        for part, wanted in ids.items():
            if different := wanted ^ set(t[part]):
                problems.append(f"{lang}: {part} missing or unknown: {sorted(different)}")
        if set(t["messages"]) != {"needs_choice", "not_established", "declined", "not_understood"}:
            problems.append(f"{lang}: messages are incomplete")
    if problems:
        raise IngestionError(problems)
    add = lambda own, part, i: {**own, **{lang: t[part][i] for lang, t in translations.items()}}
    return replace(
        data,
        records={i: r.model_copy(update={"labels": add(r.labels, "records", i)}) for i, r in data.records.items()},
        claims={i: c.model_copy(update={"text": add(c.text, "claims", i)}) for i, c in data.claims.items()},
        messages={lang: t["messages"] for lang, t in translations.items()},
    )


def build_collection(registry: dict, data: dict, checksum: str = "") -> Collection:
    problems: list[str] = []
    sources = _index("source", [Source(**s) for s in registry["sources"]], problems)
    records = _index("record", [Record(**r) for r in data["entities"]], problems)
    claims = _index("claim", [Claim(**c) for c in data["claims"]], problems)

    numbers = defaultdict(set)
    for r in records.values():
        for scheme, number in r.identifiers.items():
            numbers[scheme, number].add(r.id)
    problems += [f"{s} {n} is used by {sorted(ids)}" for (s, n), ids in numbers.items() if len(ids) > 1]

    for c in claims.values():
        for ref in filter(None, (c.subject, c.object)):
            if ref not in records:
                problems.append(f"{c.id} uses unknown record {ref}")
        if c.subject in records and records[c.subject].type not in PROPERTIES[c.property].about:
            problems.append(f"{c.id}: {c.property} does not fit a {records[c.subject].type}")
        problems += [f"{c.id} cites unregistered source {e.source}" for e in c.evidence if e.source not in sources]
    if problems:
        raise IngestionError(problems)

    withheld: list[Withheld] = []
    shown_records = {}
    for r in records.values():
        if r.classification is not Classification.PUBLIC:
            withheld.append(Withheld(r.id, f"record is {r.classification}"))
            continue
        hidden = r.coordinates and not r.coordinates.released
        shown_records[r.id] = r.model_copy(update={"coordinates": None}) if hidden else r

    shown_claims = {}
    for c in claims.values():
        reasons = [reason for e in c.evidence if (reason := _usable(sources[e.source]))]
        if c.status is Status.SUPERSEDED:
            withheld.append(Withheld(c.id, "superseded"))
        elif c.classification is not Classification.PUBLIC:
            withheld.append(Withheld(c.id, f"claim is {c.classification}"))
        elif {c.subject, c.object} - {None} - set(shown_records):
            withheld.append(Withheld(c.id, "about a withheld record"))
        elif reasons:  # one unusable source is enough: the wording may rest on it
            withheld.append(Withheld(c.id, "; ".join(reasons)))
        else:
            shown_claims[c.id] = c
    return Collection(data.get("version", ""), checksum, sources, shown_records, shown_claims, tuple(withheld))
