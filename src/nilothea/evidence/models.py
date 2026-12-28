"""Canonical entities, relations and evidence assertions.

Class and property names map to CIDOC CRM so the graph stays interoperable.
"""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from nilothea.registry.models import Use

LANGUAGES = ("ar", "en", "de")  # every record and claim is written in these
TRANSLATED = ("fr", "it", "es")  # added from data/translations; a language needs one file there
Language = Literal["ar", "en", "de", "fr", "it", "es"]


class EntityType(StrEnum):
    OBJECT = "object"
    PERSON = "person"
    PLACE = "place"
    INSTITUTION = "institution"
    PERIOD = "period"
    DIGITAL_ASSET = "digital_asset"


CIDOC_CLASS = {
    EntityType.OBJECT: "E22_Human-Made_Object",
    EntityType.PERSON: "E21_Person",
    EntityType.PLACE: "E53_Place",
    EntityType.INSTITUTION: "E74_Group",
    EntityType.PERIOD: "E4_Period",
    EntityType.DIGITAL_ASSET: "E73_Information_Object",
}


class RelationType(StrEnum):
    REPRESENTS = "P138_represents"
    CURRENT_KEEPER = "P50_has_current_keeper"
    FOUND_AT = "found_at"  # shortcut for S19/O19 encounter event in CRMsci
    LOCATED_IN = "P89_falls_within"
    DATED_TO = "dated_to"  # shortcut for P108i/P4 production time-span
    CAST_OF = "cast_of"
    DIGITIZES = "digitizes"
    DIFFERENT_FROM = "different_from"


class Status(StrEnum):
    DOCUMENTED = "documented"
    INTERPRETED = "interpreted"
    DEBATED = "debated"  # sources disagree; every view is cited
    UNKNOWN = "unknown"  # we looked and the sources we read do not settle it


class Review(StrEnum):
    DRAFT = "draft"  # machine-written, not yet checked by a competent person
    REVIEWED = "reviewed"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Entity(Strict):
    id: str = Field(pattern=r"^ent_[a-z0-9_]+$")
    type: EntityType
    labels: dict[Language, str]
    identifiers: dict[str, str] = {}
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def complete(self) -> "Entity":
        if missing := set(LANGUAGES) - set(self.labels):
            raise ValueError(f"{self.id}: missing labels for {sorted(missing)}")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError(f"{self.id}: give both coordinates or neither")
        return self


class Relation(Strict):
    subject: str
    predicate: RelationType
    object: str
    assertion: str  # every edge is backed by an assertion


class Citation(Strict):
    source: str
    locator: str = Field(min_length=3)  # passage, section or record field
    use: Use = Use.CITE
    says: str = ""  # required for debated assertions: what this source claims


class Assertion(Strict):
    id: str = Field(pattern=r"^ev_[a-z0-9_]+$")
    about: list[str] = Field(min_length=1)
    status: Status
    text: dict[Language, str]
    asks: dict[Language, list[str]]  # questions this evidence answers; indexed for search, never shown
    review: dict[Language, Review]
    citations: list[Citation] = Field(min_length=1)

    @model_validator(mode="after")
    def complete(self) -> "Assertion":
        for field in ("text", "asks", "review"):
            if missing := set(LANGUAGES) - set(getattr(self, field)):
                raise ValueError(f"{self.id}: missing {field} for {sorted(missing)}")
        if self.status is Status.DEBATED:
            views = {c.says for c in self.citations if c.says}
            if len(views) < 2:
                raise ValueError(f"{self.id}: a debated assertion needs at least two cited views")
        return self
