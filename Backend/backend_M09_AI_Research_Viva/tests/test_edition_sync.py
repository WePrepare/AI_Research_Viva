from __future__ import annotations

import asyncio
import base64
import copy
import json
from datetime import timedelta

import httpx
import pytest

from ..briefing.pipeline import build_edition
from ..edition_sync import request_headers, sync_once
from ..service import today_edition
from ..store import Store
from .helpers import NOW, varied_pool


def test_a_public_read_sends_no_authorization():
    assert "Authorization" not in request_headers("")
    assert request_headers("abc")["Authorization"] == "Bearer abc"


def test_imports_new_editions_and_keeps_last_good_edition():
    async def check():
        store = Store()
        first = build_edition(varied_pool(), NOW - timedelta(days=1))
        newest = build_edition(varied_pool(), NOW)
        invalid = copy.deepcopy(newest)
        invalid["cards"][0]["why"] = "Accuracy increased by 99.123% on an invented benchmark."
        first_sha, newest_sha, invalid_sha, missing_sha = (c * 40 for c in "abcd")
        blobs = {first_sha: first, newest_sha: newest, invalid_sha: invalid}
        tree = {first["date"]: first_sha}
        version = '"first"'
        downloads = []

        def github(request):
            if "/trees/" in request.url.path:
                if request.headers.get("If-None-Match") == version:
                    return httpx.Response(304)
                return httpx.Response(
                    200,
                    headers={"ETag": version},
                    json={"tree": [{"path": f"ai-daily/{day}.json", "type": "blob", "sha": sha} for day, sha in tree.items()]},
                )
            sha = request.url.path.split("/")[-1]
            downloads.append(sha)
            if sha not in blobs:
                return httpx.Response(503)
            content = base64.b64encode(json.dumps(blobs[sha]).encode()).decode()
            return httpx.Response(200, json={"encoding": "base64", "content": content})

        async with httpx.AsyncClient(transport=httpx.MockTransport(github)) as client:
            etag = await sync_once(store, client)
            assert today_edition(store, NOW)["date"] == first["date"]
            assert await sync_once(store, client, etag) == etag
            assert downloads == [first_sha]

            tree[newest["date"]] = newest_sha
            version = '"newest"'
            etag = await sync_once(store, client, etag)
            public = today_edition(store, NOW)
            assert public["date"] == newest["date"]
            assert public["previous"] == first["date"]
            assert "_published_blob" not in public

            tree[newest["date"]] = invalid_sha
            version = '"invalid"'
            etag = await sync_once(store, client, etag)
            assert today_edition(store, NOW) == public

            tree[newest["date"]] = missing_sha
            version = '"unavailable"'
            with pytest.raises(httpx.HTTPStatusError):
                await sync_once(store, client, etag)
            assert today_edition(store, NOW) == public
            assert downloads == [first_sha, newest_sha, invalid_sha, missing_sha]

    asyncio.run(check())
