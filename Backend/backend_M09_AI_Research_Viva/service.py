"""What the routes need from editions: serving them as a student sees them."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from .briefing.check import check_card
from .briefing.models import CardText
from .domain import DATED_AFTER_DAYS, IST_OFFSET_HOURS, SECONDS_PER_CARD
from .store import Store

#: The pipeline runs at 07:30 IST; after 08:00 with no edition, today's is "late" (ui §1).
LATE_AFTER_IST_HOUR = 8
_PRIVATE = ("_source_text", "_features", "_org")


def ist_now(now: datetime | None = None) -> datetime:
    return (now or datetime.now(UTC)).astimezone(UTC) + timedelta(hours=IST_OFFSET_HOURS)


def public_card(card: dict, edition_date: str, today: date, withdrawals: dict[str, dict]) -> dict:
    """A card as a student sees it: no internals, withdrawn text removed, dated flagged."""
    out = {k: v for k, v in card.items() if k not in _PRIVATE}
    withdrawn = withdrawals.get(card["item_id"])
    if withdrawn:
        # FR-9.15: gone from every edition. The row keeps its place in a student's
        # saved points and in the archive as a withdrawn stub; its text does not.
        out.update(withdrawn=withdrawn, why=None, ask=None, say=None, headline=out["title"])
    out["dated"] = (today - date.fromisoformat(edition_date)).days > DATED_AFTER_DAYS
    return out


def serve_edition(store: Store, edition_date: str, now: datetime | None = None) -> dict | None:
    """The edition as the screens read it (`Edition` in types.ts)."""
    raw = store.edition(edition_date)
    if raw is None:
        return None
    today = ist_now(now).date()
    withdrawals = store.withdrawals()
    cards = [public_card(c, raw["date"], today, withdrawals) for c in raw["cards"] if c["item_id"] not in withdrawals]
    for rank, card in enumerate(cards, start=1):
        card["rank"] = rank
    dates = store.edition_dates()
    older = [d for d in dates if d < raw["date"]]
    newest = dates[0] if dates else raw["date"]
    return {
        "date": raw["date"],
        "is_latest": raw["date"] == newest,
        "late": raw["date"] == newest and raw["date"] < today.isoformat() and ist_now(now).hour >= LATE_AFTER_IST_HOUR,
        "cards": cards,
        "reading_minutes": max(1, round(len(cards) * SECONDS_PER_CARD / 60)) if cards else 0,
        "funnel": raw.get("funnel", []),
        "previous": older[0] if older else None,
    }


def today_edition(store: Store, now: datetime | None = None) -> dict | None:
    """The newest edition not after today (IST)."""
    today = ist_now(now).date().isoformat()
    usable = [d for d in store.edition_dates() if d <= today]
    return serve_edition(store, usable[0], now) if usable else None


def find_card(store: Store, item_id: str, now: datetime | None = None) -> tuple[dict, str] | None:
    """A card wherever it was published, newest edition first, with its date."""
    today = ist_now(now).date()
    withdrawals = store.withdrawals()
    for edition_date in store.edition_dates():
        raw = store.edition(edition_date)
        for card in raw["cards"] if raw else []:
            if card["item_id"] == item_id:
                return public_card(card, edition_date, today, withdrawals), edition_date
    return None


def source_text_of(store: Store, item_id: str) -> str | None:
    """The title and abstract a card was written from: what a talk is checked against."""
    for edition_date in store.edition_dates():
        raw = store.edition(edition_date)
        for card in raw["cards"] if raw else []:
            if card["item_id"] == item_id:
                return card.get("_source_text") or card["title"]
    return None


def load_edition(store: Store, edition: dict) -> list[str]:
    """Validate a published edition and store it. Returns the problems; empty means loaded.

    The check is re-run on load: a hand-edited file, or one from an older writer,
    cannot put an unchecked card in front of a student (spec §6.3, "inspect before load").
    """
    problems: list[str] = []
    try:
        date.fromisoformat(edition["date"])
        cards = edition["cards"]
        if not isinstance(cards, list) or any(not isinstance(card, dict) for card in cards):
            raise ValueError("cards must be a list of objects")
    except (KeyError, ValueError, TypeError):
        return ["not an edition: it needs a date and a list of cards"]
    if len(cards) > 10:
        problems.append(f"{len(cards)} cards: an edition has at most ten")
    for card in cards:
        missing = [k for k in ("item_id", "title", "url", "kind", "published_at") if k not in card]
        if missing:
            problems.append(f"card {card.get('item_id', '?')}: missing {', '.join(missing)}")
            continue
        source = card.get("_source_text")
        if not isinstance(source, str) or not source.strip():
            problems.append(f"card {card['item_id']}: no source text to check it against")
            continue
        try:
            text = CardText(headline=card.get("headline") or card["title"], why=card.get("why"), ask=card.get("ask"), say=card.get("say"))
            if any(not value.strip() for value in text.model_dump().values()):
                raise ValueError("blank card text")
        except ValueError:
            problems.append(f"card {card['item_id']}: incomplete card text")
            continue
        problems += [f"card {card['item_id']}: {r}" for r in check_card(text, source)]
    if not problems:
        store.save_edition(edition)
    return problems
