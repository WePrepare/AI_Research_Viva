"""The monthly re-fit of the ranking weights, with a review (spec §6.4, FR-9.16).

Students' saves and "Talk about it" clicks are logged per item. Once a month the
weights are re-fitted against them: a term that the engaged items score higher on
than the average published item gains weight, one they score lower on loses it.

Two rules keep this honest:

- A re-fit is a PROPOSAL. Nothing changes until a named reviewer approves it, and
  the proposal shows old and new side by side (the "no hardcoding, but a human
  looks" rule).
- It moves slowly: no term changes by more than 30% of its current weight in one
  month, none drops below 2%, and below `MIN_EVENTS` it proposes nothing, because
  a handful of clicks is noise.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from .process import DEFAULT_WEIGHTS

MIN_EVENTS = 30
MAX_STEP = 0.30
FLOOR = 0.02
TERMS = tuple(DEFAULT_WEIGHTS)


def propose(
    current: Mapping[str, float],
    published: Sequence[Mapping[str, float]],
    engaged: Sequence[Mapping[str, float]],
) -> dict | None:
    """New weights from the features of every published card and of the engaged ones.

    Returns None when there is too little data. Otherwise a dict with `before`,
    `after` and `lift` per term, for the reviewer to read.
    """
    if len(engaged) < MIN_EVENTS or not published:
        return None
    lift: dict[str, float] = {}
    for term in TERMS:
        base = sum(f.get(term, 0.0) for f in published) / len(published)
        got = sum(f.get(term, 0.0) for f in engaged) / len(engaged)
        lift[term] = (got - base) / base if base > 1e-9 else 0.0
    moved: dict[str, float] = {}
    for term in TERMS:
        step = max(-MAX_STEP, min(MAX_STEP, lift[term]))
        moved[term] = max(FLOOR, current[term] * (1.0 + step))
    total = sum(moved.values())
    after = {term: round(value / total, 4) for term, value in moved.items()}
    return {
        "before": dict(current),
        "after": after,
        "lift": {term: round(value, 4) for term, value in lift.items()},
        "events": len(engaged),
    }
