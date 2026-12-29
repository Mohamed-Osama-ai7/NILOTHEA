"""One small reader per museum: its open record in, a neutral record out. It quotes; it never interprets.

What the museum left out stays out, and what it marks as uncertain stays uncertain.
"""

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from urllib.request import Request, urlopen

from nilothea.evidence.claims import Certainty

RECEIVED = Path(__file__).resolve().parents[3] / "data" / "onboarding" / "received"
LIMIT = 1_000_000  # bytes; a single object's record is a few thousand


class NotOpen(ValueError):
    """The museum does not mark this record as open, so we do not use it."""


@dataclass(frozen=True)
class Quote:
    value: str  # the museum's words, untouched
    where: str  # the field in the museum's record
    norm: str | None = None  # only for comparing
    certainty: Certainty | None = None  # set only when the museum itself says "probably" or "possibly"


@dataclass(frozen=True)
class Received:
    number: str  # the museum's own number
    title: str
    url: str
    quotes: dict[str, Quote]  # property -> what the museum says
    identifiers: dict[str, str] = field(default_factory=dict)


def _joined(*parts) -> str:
    return "; ".join(str(p).strip() for p in parts if p)


def _said(quotes: dict[str, Quote | None]) -> dict[str, Quote]:
    return {prop: q for prop, q in quotes.items() if q and q.value}


def _years(begin, end) -> str | None:
    """Zero can mean "not filled in" in these records, so it is not read as a year."""
    return f"{begin}/{end}" if begin and end else None


def met(raw: dict) -> Received:
    """The Metropolitan Museum of Art, collection API version 1."""
    if raw.get("isPublicDomain") is not True:
        raise NotOpen(f"The Met does not mark {raw.get('objectID')} as public domain")
    kind = raw.get("geographyType") or ""
    unsure = {"probably": Certainty.PROBABLE, "possibly": Certainty.POSSIBLE}.get(kind.split(" ")[0].lower())
    place = _joined(raw.get("region"), raw.get("subregion"), raw.get("locale"), raw.get("excavation"))
    origin = Quote(f"{kind} {place}".strip(), "Geography fields", certainty=unsure) if place else None
    shown = [t["term"] for t in raw.get("tags") or [] if t.get("term")]
    date, dimensions, medium = raw.get("objectDate"), raw.get("dimensions"), raw.get("medium")
    return Received(
        number=raw["accessionNumber"], title=raw["title"], url=raw["objectURL"],
        identifiers={"wikidata": raw["objectWikidata_URL"].rsplit("/", 1)[-1]} if raw.get("objectWikidata_URL") else {},
        quotes=_said({
            "description": Quote(_joined(raw["title"], raw.get("objectName")), "Title and object name"),
            "date_made": Quote(date, "Date", _years(raw.get("objectBeginDate"), raw.get("objectEndDate")) or date) if date else None,
            "ruler": Quote(raw["reign"], "Reign") if raw.get("reign") else None,
            "material": Quote(medium, "Medium", medium.lower()) if medium else None,
            "dimensions": Quote(dimensions, "Dimensions", dimensions) if dimensions else None,
            "shows": Quote(_joined(*shown), "Tags") if shown else None,
            "origin": origin,
            "history": Quote(raw["provenance"], "Provenance") if raw.get("provenance") else None,
            "acquired": Quote(raw["creditLine"], "Credit line") if raw.get("creditLine") else None,
        }),
    )


def cleveland(raw: dict) -> Received:
    """The Cleveland Museum of Art, open access API."""
    raw = raw["data"]
    if raw.get("share_license_status") != "CC0":
        raise NotOpen(f"Cleveland does not mark {raw.get('id')} as CC0")
    date, size, made_of = raw.get("creation_date"), raw.get("measurements"), raw.get("technique")
    owners = [p["description"] for p in raw.get("provenance") or [] if p.get("description")]
    return Received(
        number=raw["accession_number"], title=raw["title"], url=raw["url"],
        quotes=_said({
            "description": Quote(_joined(raw["title"], raw.get("description")), "Title and description"),
            "date_made": Quote(date, "Creation date", _years(raw.get("creation_date_earliest"), raw.get("creation_date_latest")) or date) if date else None,
            "material": Quote(made_of, "Technique", made_of.lower()) if made_of else None,
            "dimensions": Quote(size, "Measurements", size) if size else None,
            "origin": Quote(_joined(*raw.get("culture") or []), "Culture"),
            "found_at": Quote(raw["find_spot"], "Find spot", raw["find_spot"]) if raw.get("find_spot") else None,
            "history": Quote(_joined(*owners), "Provenance"),
            "acquired": Quote(raw["creditline"], "Credit line") if raw.get("creditline") else None,
        }),
    )


READERS: dict[str, Callable[[dict], Received]] = {"met": met, "cleveland": cleveland}
ADDRESSES = {
    "met": "https://collectionapi.metmuseum.org/public/collection/v1/objects/{}",
    "cleveland": "https://openaccess-api.clevelandart.org/api/artworks/{}",
}


def fetch(museum: str, number: str) -> Path:
    """Save one open record exactly as the museum sent it. An earlier copy is never replaced."""
    if museum not in ADDRESSES or not number.isdigit():
        raise ValueError("name a museum we can read, and the number in its web address")
    target = RECEIVED / f"{museum}_{number}.json"
    if target.exists():
        raise FileExistsError(f"{target.name} is already here; move it away first to receive it again")
    request = Request(ADDRESSES[museum].format(number), headers={"User-Agent": "heritage-research-tool/1.0"})
    with urlopen(request, timeout=30) as answer:
        body = answer.read(LIMIT + 1)
    if len(body) > LIMIT:
        raise ValueError("this answer is too large to be one object's record")
    READERS[museum](json.loads(body))  # refuses a record that is not open before anything is saved
    target.write_bytes(body)
    return target


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("python -m nilothea.onboarding.museums met 546037")
    print(fetch(*sys.argv[1:]))
