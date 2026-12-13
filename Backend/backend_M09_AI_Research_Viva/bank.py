"""The AI question bank's item contract and shelf life (spec §5.3, FR-9.4).

The bank extends M05's item format, so M05's review flow, approval log and M13's
scoring work unchanged. This module owns the contract and two rules:

- a `dated` item must say when it expires, and an expired item is never drawn
  (FR-9.4: dated items expire automatically);
- an item nobody has approved is never scored (AC-9.2).

The review draft lives outside the runtime bank. The deployed bank stays empty
until a reviewer approves items and adds them to `data/bank/*.json`.
"""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from typing import Literal
from uuid import NAMESPACE_URL, UUID, uuid5

from pydantic import BaseModel, Field, model_validator

from .domain import IST_OFFSET_HOURS, RoundKey


def utc_now() -> datetime:
    """The clock the bank judges expiry by. A seam, so tests can set the time."""
    return datetime.now(UTC)


def today_ist(now: datetime | None = None) -> date:
    """Today as students and editions see it: the IST calendar day (spec §6.3).

    Expiry is judged on this day, not the UTC one. UTC runs 5.5 hours behind, so an
    item that expires on the 13th would otherwise stay in use until 05:30 IST on it.
    """
    return ((now or utc_now()).astimezone(UTC) + timedelta(hours=IST_OFFSET_HOURS)).date()


class KeyPoint(BaseModel):
    text: str
    weight: float = 1.0


class SourceRef(BaseModel):
    title: str
    url: str | None = None


class EstimateTarget(BaseModel):
    value: float
    unit: str
    tolerance: Literal["exact", "10pct", "2x", "order"]
    formula: str


class DerivationTarget(BaseModel):
    #: A sympy-parsable expression, the final answer.
    expression: str
    #: Symbols the student may use, nothing else.
    symbols: list[str] = Field(default_factory=list)
    steps: list[str] = Field(default_factory=list)


class AIItem(BaseModel):
    id: str
    domain: Literal["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"]
    concept_id: str
    kind: Literal["explain", "compare", "derive", "estimate", "critique", "design", "paper", "current"]
    stem: str
    key_points: list[KeyPoint]
    band: Literal["foundation", "core", "research"]
    ladder: list[str] = Field(default_factory=list)
    derivation: DerivationTarget | None = None
    estimate: EstimateTarget | None = None
    teach_on_fail: str
    shelf_life: Literal["evergreen", "dated"] = "evergreen"
    expires_on: date | None = None
    sources: list[SourceRef]
    lab_tags: list[str] = Field(default_factory=list)
    round: RoundKey | None = None
    #: Who approved it (M05's approval log). None means a draft.
    approved_by: str | None = None

    @model_validator(mode="after")
    def _contract(self) -> AIItem:
        if self.shelf_life == "dated" and self.expires_on is None:
            raise ValueError("a dated item needs expires_on")
        if self.shelf_life == "evergreen" and self.expires_on is not None:
            raise ValueError("an evergreen item has no expiry")
        if self.kind == "estimate" and self.estimate is None:
            raise ValueError("an estimate item needs an estimate target")
        if self.kind == "derive" and self.derivation is None:
            raise ValueError("a derive item needs a derivation target")
        if not self.sources:
            raise ValueError("every item cites a source (spec §5.6)")
        return self


def is_expired(item: AIItem, today: date) -> bool:
    """A dated item expires on its date: that day it is no longer drawn."""
    return item.shelf_life == "dated" and item.expires_on is not None and today >= item.expires_on


def scorable(item: AIItem) -> bool:
    """Only an approved item may be scored (AC-9.2)."""
    return bool(item.approved_by and item.approved_by.strip())


def revision(item: AIItem) -> str:
    body = json.dumps(item.model_dump(mode="json", exclude={"approved_by"}), sort_keys=True)
    return sha256(body.encode()).hexdigest()


def scoring_id(item: AIItem) -> UUID:
    return uuid5(NAMESPACE_URL, f"weprepare:m09:scoring:{item.id}:{revision(item)}")


def active(items: list[AIItem], today: date) -> list[AIItem]:
    """What the planner may draw today: approved and unexpired."""
    return [i for i in items if scorable(i) and not is_expired(i, today)]


def load_bank(directory: Path) -> list[AIItem]:
    items: list[AIItem] = []
    if not directory.exists():
        return items
    for file in sorted(directory.glob("*.json")):
        for raw in json.loads(file.read_text("utf-8")):
            items.append(AIItem.model_validate(raw))
    if len({item.id for item in items}) != len(items):
        raise ValueError("Duplicate question IDs in the bank")
    return items
