"""What a record still lacks. Counted, named, and never turned into one score that would hide the reason."""

from enum import StrEnum

from nilothea.evidence.claims import Claim, Nature, Status
from nilothea.evidence.models import EntityType, Strict
from nilothea.ingestion.collection import Collection, disagreements

BASIC = ("description", "date_made", "material", "dimensions", "found_at", "acquired")


class Gap(StrEnum):
    NO_CLAIM = "no_claim"  # a basic question that no source we read answers
    ONE_SOURCE = "one_source"
    NOT_REVIEWED = "not_reviewed"  # no named person has checked it
    DISPUTED = "disputed"


class Missing(Strict):
    gap: Gap
    property: str
    claim_ids: tuple[str, ...] = ()


def _supports(c: Claim) -> int:
    return len({e.source for e in c.evidence if e.stance == "supports"})


def gaps(record_id: str, data: Collection) -> list[Missing]:
    record = data.records[record_id]
    claims = [c for c in data.claims.values() if c.subject == record_id]
    stated = [c for c in claims if c.status is not Status.UNKNOWN]
    found = []
    if record.type is EntityType.OBJECT and record.nature is not Nature.DIGITAL:
        answered = {c.property for c in stated}
        found += [Missing(gap=Gap.NO_CLAIM, property=p) for p in BASIC if p not in answered]
    found += [Missing(gap=Gap.DISPUTED, property=d["property"], claim_ids=tuple(d["claim_ids"])) for d in disagreements(claims)]
    found += [Missing(gap=Gap.ONE_SOURCE, property=c.property, claim_ids=(c.id,)) for c in stated if _supports(c) == 1]
    found += [Missing(gap=Gap.NOT_REVIEWED, property=c.property, claim_ids=(c.id,)) for c in claims if c.review != "REVIEWED"]
    return found
