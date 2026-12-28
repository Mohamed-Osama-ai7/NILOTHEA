"""Source registry: no evidence enters the platform without a recorded rights decision."""

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class Decision(StrEnum):
    APPROVED = "approved"
    RESTRICTED = "restricted"
    PERMISSION_REQUIRED = "permission_required"
    REJECTED = "rejected"
    UNKNOWN = "unknown"


class Use(StrEnum):
    CITE = "cite"  # name it, link to it, state facts from it in our own words
    DISPLAY = "display"  # show its text, image or model
    REDISTRIBUTE = "redistribute"
    TRAIN = "train"


class Access(StrEnum):
    READ = "read"  # we opened the source itself
    EXCERPT = "excerpt"  # we only saw a search excerpt; must be re-checked


class Classification(StrEnum):
    """Who may see it. The owner of the data decides, not this project."""

    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


class SourceState(StrEnum):
    ACTIVE = "active"
    QUARANTINED = "quarantined"  # under review; nothing resting on it is shown
    REVOKED = "revoked"  # withdrawn; nothing resting on it is shown


class Source(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(pattern=r"^src_[a-z0-9_]+$")
    title: str
    institution: str
    url: HttpUrl
    languages: list[str] = Field(min_length=1)
    license: str
    decision: Decision
    allowed_uses: frozenset[Use]
    attribution: str
    access: Access
    checked_on: date
    note: str = ""
    classification: Classification = Classification.PUBLIC
    state: SourceState = SourceState.ACTIVE

    @model_validator(mode="after")
    def uses_match_decision(self) -> "Source":
        beyond_citing = self.allowed_uses - {Use.CITE}
        if self.decision in {Decision.REJECTED, Decision.UNKNOWN} and self.allowed_uses:
            raise ValueError(f"{self.id}: a {self.decision} source cannot allow any use")
        if self.decision is Decision.PERMISSION_REQUIRED and beyond_citing:
            raise ValueError(f"{self.id}: only citing is allowed until permission is recorded")
        return self

    def allows(self, use: Use) -> bool:
        return use in self.allowed_uses
