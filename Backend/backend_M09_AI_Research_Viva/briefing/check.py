"""The check: nothing a source doesn't say (spec §6.5, FR-9.9).

A card is a model's writing, so it is checked before anyone reads it:

1. every number (with its scale) must appear in the source's title or abstract;
2. every proper name must appear there too;
3. "beats", "outperforms", "state of the art" and the like only if the source says so;
4. the 30-second answer gets the same three rules, so it can add framing ("I think
   the interesting part is...") but no new facts.

The check is deliberately one-sided. When it is unsure it drops the card, because
nine true items beat ten with one invented. A false drop costs a slot; a false
pass costs a student's trust.

The same functions score a student's spoken answer in "Talk about it", where a
number the source doesn't hold is the one thing marked down hard (spec §6.7).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .models import CardText

_SCALES = {
    "k": 1e3,
    "thousand": 1e3,
    "m": 1e6,
    "million": 1e6,
    "b": 1e9,
    "billion": 1e9,
    "t": 1e12,
    "trillion": 1e12,
}

#: 30B, 30 billion, 30-billion-parameter, 95.2%, 128K, 3, 2,048.
_NUMBER = re.compile(
    r"(?<![A-Za-z0-9.])(\d[\d,]*(?:\.\d+)?)"
    r"(?:\s?-?\s?(%|percent|thousand|million|billion|trillion|[kKmMbBtT](?![A-Za-z])))?"
)

#: A capitalised word. Hyphens are replaced by spaces first, so "GPT-4" is "GPT" and 4.
_NAME = re.compile(r"\b[A-Z][A-Za-z0-9]*")

#: Words a card may capitalise without naming anything: sentence starters and
#: the writer's framing. A model writer that uses others loses a slot, not trust.
_ORDINARY = frozenset(
    """
    a about after all also an and any are as at be because but by can could do does
    for from has have he her his how i i'd i'll i'm i've if in is it its just like
    may might more most my no not now of on one only or other our out over she so
    some such than that the their them then there these they this those to up was
    we were what when where which while who why will with would you your
    today yesterday here this these still even much many each both either neither
    interesting what's it's that's there's
    the report says reports said says claims claim shows show showed new first
    two three four five six seven eight nine ten
    """.split()
)

_SUPERIORITY = re.compile(r"\b(outperform\w*|beat(?:s|ing)?|surpass\w*|exceed\w*|(?:better|faster|cheaper|smaller) than)\b", re.I)
_SOTA = re.compile(r"\b(state[- ]of[- ]the[- ]art|sota)\b", re.I)
_BEST = re.compile(r"\b(best|record[- ]breaking|unprecedented)\b", re.I)
_FAMILIES = {"superiority": _SUPERIORITY, "state of the art": _SOTA, "best": _BEST}


def numbers_in(text: str) -> list[tuple[str, float]]:
    """Every number in `text` as (as written, value with its scale applied).

    A percentage is kept apart from a plain number: 95% is not 95.
    """
    found: list[tuple[str, float]] = []
    for match in _NUMBER.finditer(text):
        raw = match.group(1).replace(",", "")
        try:
            value = float(raw)
        except ValueError:
            continue
        unit = (match.group(2) or "").lower()
        if unit in ("%", "percent"):
            value = -value - 0.5  # a distinct, reversible key: percent never equals plain
        elif unit in _SCALES:
            value *= _SCALES[unit]
        found.append((match.group(0).strip(), value))
    return found


def names_in(text: str) -> list[str]:
    """Capitalised words that are not ordinary English or framing."""
    flat = text.replace("-", " ").replace("‑", " ")
    out: list[str] = []
    for word in _NAME.findall(flat):
        if word.lower() in _ORDINARY:
            continue
        out.append(word)
    return out


def _claims(text: str) -> set[str]:
    return {name for name, rx in _FAMILIES.items() if rx.search(text)}


@dataclass
class Findings:
    """What a text says that its source does not."""

    numbers: list[str] = field(default_factory=list)
    names: list[str] = field(default_factory=list)
    comparatives: list[str] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not (self.numbers or self.names or self.comparatives)

    def reasons(self) -> list[str]:
        out = [f"number not in the source: {n}" for n in self.numbers]
        out += [f"name not in the source: {n}" for n in self.names]
        out += [f"comparative the source does not make: {c}" for c in self.comparatives]
        return out


def unsupported(text: str, source: str) -> Findings:
    """What `text` claims beyond `source` (rules 1 to 3)."""
    source_flat = source.replace("-", " ").replace("‑", " ").lower()
    source_values = {value for _, value in numbers_in(source)}
    result = Findings()
    for raw, value in numbers_in(text):
        if value not in source_values and raw not in result.numbers:
            result.numbers.append(raw)
    for name in names_in(text):
        if name.lower() not in source_flat and name not in result.names:
            result.names.append(name)
    allowed = _claims(source)
    for family in sorted(_claims(text) - allowed):
        result.comparatives.append(family)
    return result


def check_card(text: CardText, source: str) -> list[str]:
    """The reasons a card must be dropped; empty means it passes (FR-9.9).

    The headline is held to the same rules as the body: it is shown to students
    too, and it is the line most likely to be skimmed instead of read.
    """
    reasons: list[str] = []
    for part_name, part in (("headline", text.headline), ("why", text.why), ("ask", text.ask), ("say", text.say)):
        if not part.strip():
            reasons.append(f"{part_name} is empty")
            continue
        for reason in unsupported(part, source).reasons():
            reasons.append(f"{part_name}: {reason}")
    return reasons
