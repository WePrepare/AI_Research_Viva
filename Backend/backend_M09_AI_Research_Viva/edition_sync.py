"""Import published editions from GitHub while the API is running."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import re

import httpx

from .service import load_edition
from .store import Store

API_ROOT = "https://api.github.com/repos/WePrepare/AI_Research_Viva/git"
POLL_SECONDS = 300
# Without a token GitHub allows 60 requests an hour per address, shared with whatever else runs on the server.
PUBLIC_POLL_SECONDS = 1800
_EDITION_PATH = re.compile(r"ai-daily/(\d{4}-\d{2}-\d{2})\.json")
_BLOB_SHA = re.compile(r"[0-9a-f]{40}")
log = logging.getLogger(__name__)


async def sync_once(store: Store, client: httpx.AsyncClient, etag: str | None = None) -> str | None:
    """Load changed edition blobs. Reuse the tree ETag after a successful pass."""
    headers = {"If-None-Match": etag} if etag else None
    response = await client.get(f"{API_ROOT}/trees/ai-daily-data", params={"recursive": "1"}, headers=headers)
    if response.status_code == 304:
        return etag
    response.raise_for_status()
    tree = response.json()
    if tree.get("truncated") or not isinstance(tree.get("tree"), list):
        raise ValueError("GitHub did not return the complete editions tree")

    for entry in sorted(tree["tree"], key=lambda row: row["path"], reverse=True):
        match = _EDITION_PATH.fullmatch(entry["path"])
        sha = entry.get("sha", "")
        if entry.get("type") != "blob" or not match or not _BLOB_SHA.fullmatch(sha):
            continue
        day = match[1]
        existing = store.edition(day)
        if existing and existing.get("_published_blob") == sha:
            continue

        blob = await client.get(f"{API_ROOT}/blobs/{sha}")
        blob.raise_for_status()
        try:
            payload = blob.json()
            if payload.get("encoding") != "base64":
                raise ValueError("expected a base64 Git blob")
            edition = json.loads(base64.b64decode("".join(payload["content"].split()), validate=True))
            if not isinstance(edition, dict) or edition.get("date") != day:
                raise ValueError("edition date must match the published filename")
            edition["_published_blob"] = sha
            problems = load_edition(store, edition)
        except (KeyError, TypeError, ValueError) as exc:
            log.warning("Published edition %s was rejected: %s", day, type(exc).__name__)
            continue
        if problems:
            log.warning("Published edition %s was rejected: %s", day, "; ".join(problems[:3]))
        else:
            log.info("Loaded published Today in AI edition %s", day)
    return response.headers.get("etag")


def request_headers(token: str) -> dict[str, str]:
    """The repository is public, so a token is optional; a blank one must not be sent (GitHub answers 401)."""
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


async def watch(store: Store, token: str = "") -> None:
    """Start immediately and preserve the last good editions on upstream errors."""
    etag = None
    async with httpx.AsyncClient(headers=request_headers(token), timeout=15) as client:
        while True:
            try:
                etag = await sync_once(store, client, etag)
            except (httpx.HTTPError, ValueError) as exc:
                log.warning("Today in AI sync will retry: %s", exc)
            await asyncio.sleep(POLL_SECONDS if token else PUBLIC_POLL_SECONDS)
