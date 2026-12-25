"""M09 — AI Research Viva · standalone application.

    uvicorn backend_M09_AI_Research_Viva.app:app --reload --port 8109

Published editions (`data/editions/YYYY-MM-DD.json`) are checked again and loaded
at start-up, so a restart never serves a card that fails the check. Ports: PORTS.txt.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from ai_core import capacity
from ai_core.signed_identity import install_from_env
from fastapi import FastAPI

from . import edition_sync, rovix, service
from .bank import load_bank
from .router_daily import router as daily_router
from .router_research import deps_of
from .router_research import router as research_router
from .store import Store

log = logging.getLogger("uvicorn.error")

ROOT = Path(__file__).resolve().parent.parent  # Backend/


def create_app(data_dir: Path | None = None, module_json: Path | None = None) -> FastAPI:
    data = Path(data_dir or os.environ.get("M09_DATA_DIR") or ROOT / "data")
    editions = Path(os.environ.get("M09_EDITIONS_DIR") or data / "editions")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # With IDENTITY_SECRET set (the shell's), only the shell's signed X-Identity names a person;
        # X-Role and X-Candidate-Id no longer do (FINDINGS B2). A deployment sets
        # AI_REQUIRE_SIGNED_IDENTITY=1 so a missing secret stops the boot, here, loudly.
        install_from_env()
        # Requests here wait for a model. They wait in threads, so there must be enough of them.
        capacity.install()
        app.state.store = Store(data / "m09.db")
        app.state.bank = load_bank(data / "bank")
        for file in sorted(editions.glob("*.json")):
            try:
                edition = json.loads(file.read_text("utf-8"))
            except (OSError, ValueError) as exc:
                log.warning("edition %s could not be read: %s", file.name, exc)
                continue
            problems = service.load_edition(app.state.store, edition)
            if problems:
                log.warning("edition %s not loaded: %s", file.name, "; ".join(problems[:3]))
        token = os.environ.get("M09_EDITION_READ_TOKEN", "").strip()
        workers = []
        # On by default: with no token set, Today in AI stayed empty on the live site (24 Dec trial check).
        if os.environ.get("M09_EDITION_SYNC", "on").strip().lower() not in ("off", "0", "false"):
            workers.append(asyncio.create_task(edition_sync.watch(app.state.store, token)))
        rovix_url = os.environ.get("M21_BASE_URL")
        secret = os.environ.get("SERVICE_SECRET")
        if rovix_url and secret:
            workers.append(asyncio.create_task(rovix.watch(app.state.store, rovix_url, secret)))
        try:
            yield
        finally:
            try:
                for worker in workers:
                    worker.cancel()
                for worker in workers:
                    with suppress(asyncio.CancelledError):
                        await worker
            finally:
                app.state.store.close()

    app = FastAPI(title="M09 — AI Research Viva", version="0.1.0", lifespan=lifespan)
    app.state.module_json = module_json or ROOT.parent / "module.json"
    app.include_router(daily_router)
    app.include_router(research_router)

    @app.get("/health")
    def health():
        return {"status": "ok", "module": "M09"}

    @app.get("/v1/deps")
    def deps():
        return deps_of(app)

    return app


app = create_app()
