"""The daily run: candidates in, one checked edition out (spec §6.3, FR-9.8).

    collect -> normalise -> dedupe -> classify -> score -> pick ten
            -> write cards -> CHECK -> publish

A card that fails the check is dropped and logged, and the next candidate takes
its place: `build_edition` picks again from what is left until the ten pass or
the candidates run out. Fewer than ten is a normal day (EC-9.1).

An edition is a plain JSON file, so a failed day can be re-run by hand and a
day's edition inspected before it is loaded (spec §6.3).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from ..domain import IST_OFFSET_HOURS, SECONDS_PER_CARD, topic_of
from .check import check_card
from .models import Candidate, Dropped
from .process import (
    DEFAULT_WEIGHTS,
    MAX_PICKS,
    classify,
    dedupe,
    features_of,
    pick,
    recent,
    score_of,
)
from .sources import SourceReport
from .writer import ExtractiveWriter, Writer


def ist_date(moment: datetime) -> str:
    """The edition date: the IST calendar day of `moment`."""
    return (moment.astimezone(UTC) + timedelta(hours=IST_OFFSET_HOURS)).date().isoformat()


def build_edition(
    candidates: Sequence[Candidate],
    now: datetime,
    *,
    history_titles: Sequence[str] = (),
    writer: Writer | None = None,
    weights: dict[str, float] | None = None,
    reports: Sequence[SourceReport] = (),
) -> dict:
    """The edition for `now`, as the JSON that is published."""
    writer = writer or ExtractiveWriter()
    weights = weights or DEFAULT_WEIGHTS
    collected = len(candidates)

    # Recency first: a lab feed carries years of posts, and de-duplicating those is wasted work.
    in_window = recent(candidates, now)
    eligible = []
    dropped: list[Dropped] = []
    for candidate in in_window:
        host = (urlsplit(candidate.url).hostname or "").lower().removeprefix("www.")
        if host in {"x.com", "twitter.com", "t.co"} or host.endswith((".x.com", ".twitter.com")):
            dropped.append(Dropped(id=candidate.id, title=candidate.title, reasons=["social media is not a primary source"]))
        else:
            eligible.append(candidate)
    unique = []
    for candidate in dedupe(eligible):
        # Hacker News gives a headline and points, no text to write a card from. Its points still
        # count for a paper or a release it links to, so this comes after the two are merged.
        if candidate.source == "hn" and not candidate.abstract.strip():
            dropped.append(Dropped(id=candidate.id, title=candidate.title, reasons=["no source text beyond the headline"]))
        else:
            unique.append(candidate)
    fresh = [classify(c) for c in unique]
    features = {c.id: features_of(c, history_titles) for c in fresh}
    scores = {c.id: score_of(features[c.id], weights) for c in fresh}

    rejected: set[str] = set()
    passed: dict[str, dict] = {}
    pool = list(fresh)
    # Each round picks the best ten of what is left, writes and checks them.
    # A failure leaves the pool, so the next round promotes the next candidate.
    for _ in range(len(fresh) + 1):
        picks = pick([(c, scores[c.id]) for c in pool if c.id not in rejected])
        new_failures = False
        for cand, _score in picks:
            if cand.id in passed:
                continue
            text = writer(cand)
            reasons = ["the writer produced no card"] if text is None else check_card(text, cand.source_text)
            if reasons:
                rejected.add(cand.id)
                dropped.append(Dropped(id=cand.id, title=cand.title, reasons=reasons))
                new_failures = True
            else:
                passed[cand.id] = {"cand": cand, "text": text}
        if not new_failures or len(passed) >= MAX_PICKS:
            break

    final = pick([(c, scores[c.id]) for c in pool if c.id in passed])
    cards = []
    for rank, (cand, _s) in enumerate(final, start=1):
        text = passed[cand.id]["text"]
        cards.append(
            {
                "item_id": cand.id,
                "rank": rank,
                "kind": cand.kind,
                "category": cand.category,
                "domain": cand.domain,
                "topic": topic_of(cand.domain),
                "title": cand.title,
                "headline": text.headline,
                "url": cand.url,
                "publisher": cand.publisher,
                "code_available": cand.code_available,
                "published_at": cand.published_at.astimezone(UTC).isoformat(),
                "why": text.why,
                "ask": text.ask,
                "say": text.say,
                "withdrawn": None,
                "dated": False,
                # Not shown to students: the check re-runs on load, and the
                # monthly re-fit needs the terms of each card's score.
                "_source_text": cand.source_text,
                "_features": features[cand.id].model_dump(),
                "_org": cand.org,
            }
        )

    return {
        "date": ist_date(now),
        "published_at": now.astimezone(UTC).isoformat(),
        "cards": cards,
        "reading_minutes": max(1, round(len(cards) * SECONDS_PER_CARD / 60)) if cards else 0,
        "funnel": _funnel(reports, collected, len(in_window), len(unique), len(cards)),
        "dropped": [d.model_dump() for d in dropped],
    }


def _funnel(reports: Sequence[SourceReport], collected: int, in_window: int, unique: int, picked: int) -> list[dict]:
    groups: dict[str, int] = {}
    for report in reports:
        groups[report.group] = groups.get(report.group, 0) + report.count
    steps = [{"label": label, "count": count} for label, count in groups.items()]
    if not steps:
        steps.append({"label": "Collected", "count": collected})
    steps += [
        {"label": "From the last three days", "count": in_window},
        {"label": "After removing duplicates", "count": unique},
        {"label": "Picked for today", "count": picked},
    ]
    return steps


def publish(edition: dict, out_dir: Path) -> Path:
    """Write `ai-daily/YYYY-MM-DD.json`, atomically, so a half-written file is never loaded."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{edition['date']}.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(edition, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


def history_titles(editions_dir: Path, now: datetime, days: int = 14) -> list[str]:
    """Titles from the last `days` editions, for the novelty term of the score."""
    titles: list[str] = []
    if not editions_dir.exists():
        return titles
    cutoff = (now - timedelta(days=days)).date().isoformat()
    for file in sorted(editions_dir.glob("*.json")):
        if file.stem >= cutoff and file.stem < ist_date(now):
            try:
                titles += [c["title"] for c in json.loads(file.read_text("utf-8")).get("cards", [])]
            except (OSError, ValueError):
                continue
    return titles
