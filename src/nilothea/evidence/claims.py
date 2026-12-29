"""Records and claims: one claim holds one source value about one record.

Different values are different claims. Disagreement is worked out, never typed in, and nothing is averaged.
"""

import re
from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import Field, model_validator

from nilothea.evidence.models import LANGUAGES, EntityType, Language, Strict
from nilothea.registry.models import Classification


class Nature(StrEnum):
    ORIGINAL = "original"
    CAST = "cast"
    DIGITAL = "digital"


class Status(StrEnum):
    SUPPORTED = "SUPPORTED"
    INTERPRETATION = "INTERPRETATION"
    UNKNOWN = "UNKNOWN"  # the listed sources were checked and are silent
    REJECTED = "REJECTED"  # a listed source rules it out
    SUPERSEDED = "SUPERSEDED"  # replaced by a later claim; kept, never shown


class Certainty(StrEnum):
    PROBABLE = "PROBABLE"
    POSSIBLE = "POSSIBLE"


class LinkKind(StrEnum):
    IDENTITY = "identity"
    COMPONENT = "component"
    REPLICA = "replica"
    REPRESENTATION = "representation"
    ASSOCIATION = "association"


class Property(Strict):
    about: frozenset[EntityType]  # kinds of record that can have it
    link: LinkKind | None = None  # set when the value is another record
    compare: bool = False  # differing values count as a disagreement
    nearby: tuple[str, ...] = ()  # offered, clearly apart, when this one is not established
    cidoc: str = ""  # nearest CIDOC CRM term; not yet checked against the current release


OBJ, PERSON, PLACE, INST, MODEL = (
    EntityType.OBJECT, EntityType.PERSON, EntityType.PLACE, EntityType.INSTITUTION, EntityType.DIGITAL_ASSET,
)


def _p(*about: EntityType, **more) -> Property:
    return Property(about=frozenset(about), **more)


PROPERTIES: dict[str, Property] = {
    "description": _p(OBJ, MODEL, PERSON, PLACE, INST, cidoc="P3_has_note"),
    "nature": _p(OBJ, MODEL),
    "purpose": _p(OBJ, MODEL, nearby=("healing_use",), cidoc="P103_was_intended_for"),
    "healing_use": _p(OBJ, nearby=("purpose",), cidoc="P101_had_as_general_use"),
    "shows": _p(OBJ, MODEL, cidoc="P62_depicts"),
    "cat_spell": _p(OBJ, cidoc="P128_carries"),
    "date_made": _p(OBJ, MODEL, compare=True, nearby=("ruler",), cidoc="P108i_was_produced_by/P4_has_time-span"),
    "made_before": _p(OBJ, link=LinkKind.ASSOCIATION, nearby=("date_made",)),
    "ruler": _p(OBJ, link=LinkKind.ASSOCIATION, nearby=("date_made",)),
    "made_by": _p(OBJ, MODEL, link=LinkKind.ASSOCIATION, nearby=("commissioned_by", "date_made"),
                      cidoc="P14_carried_out_by"),
    "commissioned_by": _p(OBJ, MODEL, link=LinkKind.ASSOCIATION, nearby=("made_by",), cidoc="P17_was_motivated_by"),
    "found_at": _p(OBJ, compare=True, link=LinkKind.ASSOCIATION, nearby=("origin", "acquired"), cidoc="O19_encountered_object"),
    "origin": _p(OBJ, nearby=("found_at",)),  # where it was made or stood first; not where it was dug up
    "found_on": _p(OBJ, compare=True, nearby=("found_at", "acquired")),
    "found_by": _p(OBJ, nearby=("found_on", "found_at", "found_how")),
    "found_how": _p(OBJ, nearby=("found_at", "acquired")),
    "material": _p(OBJ, compare=True, cidoc="P45_consists_of"),
    "dimensions": _p(OBJ, compare=True, cidoc="P43_has_dimension"),
    "keeper": _p(OBJ, link=LinkKind.ASSOCIATION, cidoc="P50_has_current_keeper"),
    "acquired": _p(OBJ, nearby=("keeper",), cidoc="P24i_changed_ownership_through"),
    "history": _p(OBJ, nearby=("keeper",)),
    "other_statue": _p(OBJ),
    "portrays": _p(OBJ, link=LinkKind.ASSOCIATION, cidoc="P138_represents"),
    "component_of": _p(OBJ, link=LinkKind.COMPONENT, cidoc="P46i_forms_part_of"),
    "replica_of": _p(OBJ, link=LinkKind.REPLICA, cidoc="P130_shows_features_of"),
    "represents": _p(MODEL, link=LinkKind.REPRESENTATION, cidoc="P138_represents"),
    "same_monument_as": _p(OBJ, link=LinkKind.IDENTITY),
    "same_as_necropolis_statue": _p(OBJ),
    "published_by": _p(MODEL, link=LinkKind.ASSOCIATION, nearby=("scanned_by",)),
    "scanned_by": _p(MODEL, nearby=("published_by",)),
    "licence": _p(MODEL, cidoc="P104_is_subject_to"),
    "parents": _p(PERSON, nearby=("family",), cidoc="P152_has_parent"),
    "family": _p(PERSON, nearby=("parents",)),
    "lived": _p(PERSON),
    "falcons": _p(PERSON),
    "embalming_house": _p(PERSON, compare=True),
    "statues_known": _p(PERSON),
    "different_from": _p(PLACE, link=LinkKind.IDENTITY),
    # Recognised so that they are refused clearly. No claim exists for them.
    "weight": _p(OBJ, nearby=("dimensions",)),
    "price": _p(OBJ),
    "text_author": _p(OBJ, nearby=("commissioned_by", "purpose")),
    "burial_place": _p(PERSON, nearby=("lived",)),
    "falcon_burial": _p(PERSON, nearby=("falcons",)),
    "born": _p(PERSON, nearby=("lived",)),
    "died": _p(PERSON, nearby=("lived",)),
}


class Coordinates(Strict):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    released: bool = False  # hidden from the public until someone releases them


class Record(Strict):
    id: str = Field(pattern=r"^ent_[a-z0-9_]+$")
    type: EntityType
    nature: Nature | None = None
    labels: dict[Language, str]
    identifiers: dict[str, str] = {}
    coordinates: Coordinates | None = None
    classification: Classification = Classification.PUBLIC

    @model_validator(mode="after")
    def complete(self) -> "Record":
        if missing := set(LANGUAGES) - set(self.labels):
            raise ValueError(f"{self.id}: missing labels for {sorted(missing)}")
        if (self.nature is not None) != (self.type in {OBJ, MODEL}):
            raise ValueError(f"{self.id}: objects and models state whether they are original, cast or digital")
        return self


class Evidence(Strict):
    source: str
    locator: str = Field(min_length=3)
    stance: Literal["supports", "contradicts", "silent"] = "supports"


class Claim(Strict):
    id: str = Field(pattern=r"^clm_[a-z0-9_]+$")
    subject: str
    property: str
    object: str | None = None  # another record
    value: str | None = None  # what the source says, in short
    norm: str | None = None  # only for comparing
    scope: str | None = None  # the part or level the value is about
    order: str | None = None  # order of measurements, only if the source gives it
    status: Status = Status.SUPPORTED
    certainty: Certainty | None = None
    text: dict[Language, str]
    evidence: tuple[Evidence, ...] = Field(min_length=1)
    review: Literal["DRAFT", "REVIEWED"] = "DRAFT"
    reviewed_by: str | None = None
    recorded_on: date = date(2026, 12, 25)
    classification: Classification = Classification.PUBLIC

    @model_validator(mode="after")
    def complete(self) -> "Claim":
        def refuse(why: str):
            raise ValueError(f"{self.id}: {why}")

        prop = PROPERTIES.get(self.property)
        stances = {e.stance for e in self.evidence}
        if prop is None:
            refuse(f"unknown property {self.property}")
        if missing := set(LANGUAGES) - set(self.text):
            refuse(f"missing text for {sorted(missing)}")
        if self.status is Status.UNKNOWN:
            if self.object or self.value or stances != {"silent"}:
                refuse("UNKNOWN has no value and lists only the sources that are silent")
        elif self.object is None and self.value is None:
            refuse("needs a value or a record")
        elif self.status is Status.REJECTED and "contradicts" not in stances:
            refuse("REJECTED needs a source that rules it out")
        elif self.status in {Status.SUPPORTED, Status.INTERPRETATION} and "supports" not in stances:
            refuse("needs a source that supports it")
        if self.object and (prop.link is None or self.object == self.subject):
            refuse("this property does not link to that record")
        if self.certainty and self.status is not Status.INTERPRETATION:
            refuse("only an interpretation has a certainty")
        if prop.compare and self.value and not self.norm and self.status is Status.SUPPORTED:
            refuse("a comparable value needs norm")
        if (self.review == "REVIEWED") != bool(self.reviewed_by):
            refuse("a reviewed claim names its reviewer, a draft does not")
        return self


def years(norm: str | None) -> tuple[int, int] | None:
    """First and last year of a date, 360 BC as -360. None when the date is not written in years."""
    found = re.fullmatch(r"(-?\d{1,4})(?:/(-?\d{1,4}))?", norm or "")
    return (int(found[1]), int(found[2] or found[1])) if found else None
