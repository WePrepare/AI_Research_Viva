"""Deliver the opt-in Today in AI edition to Rovix's existing inbox."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime

import httpx

from . import service
from .store import Store

log = logging.getLogger(__name__)


def notifications(edition: dict | None, candidates: list[str]) -> dict:
    if edition is None or not edition["cards"]:
        return {"date": None, "notifications": []}
    n, minutes = len(edition["cards"]), edition["reading_minutes"]
    today = edition["date"]
    return {
        "date": today,
        "notifications": [
            {
                "candidate_id": candidate,
                "key": f"m09:daily:{today}",
                "title": "Today in AI is ready",
                "body": f"{n} things, {minutes} minutes",
                "url": "/ai-research/today",
            }
            for candidate in candidates
        ],
    }


async def deliver(store: Store, client: httpx.AsyncClient, now: datetime | None = None) -> None:
    local = service.ist_now(now)
    if local.hour < service.LATE_AFTER_IST_HOUR:
        return
    today = local.date().isoformat()
    batch = notifications(service.serve_edition(store, today, now), store.rovix_pending(today))
    for notice in batch["notifications"]:
        candidate = notice["candidate_id"]
        if not store.rovix_on(candidate):
            continue
        try:
            response = await client.post(
                "/v1/rovix/notify",
                json={
                    "subject": candidate,
                    "key": notice["key"],
                    "title": notice["title"],
                    "body": notice["body"],
                    "link": notice["url"],
                    "source": "M09",
                },
            )
            response.raise_for_status()
            receipt = response.json()
            if isinstance(receipt, dict) and receipt.get("id"):
                store.mark_rovix_delivered(candidate, today)
        except (httpx.HTTPError, ValueError) as exc:
            log.warning("Rovix Today in AI delivery will retry (%s)", type(exc).__name__)


async def watch(store: Store, base_url: str, secret: str) -> None:
    async with httpx.AsyncClient(base_url=base_url, headers={"X-Service-Secret": secret}, timeout=5) as client:
        while True:
            await deliver(store, client)
            await asyncio.sleep(60)
