"""The two shapes the pipeline moves: a raw candidate, and a written card."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from ..domain import DailyKind


class Candidate(BaseModel):
    """One thing a source reported, before it is judged."""

    id: str
    title: str
    abstract: str = ""
    url: str
    publisher: str
    kind: DailyKind
    category: str | None = None
    #: The lab or organisation, when the source is one. Papers have none.
    org: str | None = None
    published_at: datetime
    source: str
    #: How much the source itself counts (spec §6.4 "authority"), 0 to 1.
    authority: float = 0.5
    hf_upvotes: int = 0
    hn_points: int = 0
    code_available: bool = False
    india: bool = False
    domain: str = "other"

    @property
    def source_text(self) -> str:
        """The only text a card may draw facts from (spec §6.5): title and abstract."""
        return f"{self.title}. {self.abstract}".strip()


class CardText(BaseModel):
    """The four parts a writer produces; the headline is ours, the rest are checked."""

    headline: str
    why: str
    ask: str
    say: str


class Features(BaseModel):
    """The six terms of the score (spec §6.4), kept so weights can be re-fitted."""

    authority: float = 0.0
    community: float = 0.0
    novelty: float = 0.0
    student_value: float = 0.0
    india: float = 0.0
    code_available: float = 0.0


class Dropped(BaseModel):
    """A candidate that failed the check, and why (spec §6.5: dropped and logged)."""

    id: str
    title: str
    reasons: list[str] = Field(default_factory=list)
