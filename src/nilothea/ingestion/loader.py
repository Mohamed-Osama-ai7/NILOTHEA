"""Rights-aware ingestion: load curated files, check every reference, refuse the rest."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

import yaml

from nilothea.evidence.models import Assertion, Entity, Relation
from nilothea.registry.models import Source


class IngestionError(ValueError):
    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__("Ingestion refused:\n- " + "\n- ".join(problems))


@dataclass(frozen=True)
class Dataset:
    sources: dict[str, Source]
    entities: dict[str, Entity]
    assertions: dict[str, Assertion]
    relations: tuple[Relation, ...]
    checksum: str  # same input files give the same checksum, so re-ingestion is idempotent


def _index(kind: str, items: list, problems: list[str]) -> dict:
    found = {}
    for item in items:
        if item.id in found:
            problems.append(f"duplicate {kind} id {item.id}")
        found[item.id] = item
    return found


def load(registry_file: Path, pilot_file: Path) -> Dataset:
    raw = [registry_file.read_bytes(), pilot_file.read_bytes()]
    registry, pilot = (yaml.safe_load(r) for r in raw)
    return build(registry, pilot, hashlib.sha256(b"\0".join(raw)).hexdigest())


def build(registry: dict, pilot: dict, checksum: str = "") -> Dataset:
    problems: list[str] = []
    sources = _index("source", [Source(**s) for s in registry["sources"]], problems)
    entities = _index("entity", [Entity(**e) for e in pilot["entities"]], problems)
    assertions = _index("assertion", [Assertion(**a) for a in pilot["assertions"]], problems)
    relations = tuple(Relation(**r) for r in pilot["relations"])

    for a in assertions.values():
        for ref in a.about:
            if ref not in entities:
                problems.append(f"{a.id} is about unknown entity {ref}")
        for c in a.citations:
            source = sources.get(c.source)
            if source is None:
                problems.append(f"{a.id} cites unregistered source {c.source}")
            elif not source.allows(c.use):
                problems.append(f"{a.id}: rights for {c.source} do not allow '{c.use}'")

    for r in relations:
        for ref in (r.subject, r.object):
            if ref not in entities:
                problems.append(f"relation {r.predicate} uses unknown entity {ref}")
        if r.assertion not in assertions:
            problems.append(f"relation {r.subject} {r.predicate} has no evidence ({r.assertion})")

    if problems:
        raise IngestionError(problems)
    return Dataset(sources, entities, assertions, relations, checksum)
