"""The viva: the routes under /v1/ai-research (spec §10).

What exists: lab profiles, the session plan, the standing, erase, the verifier, and
the M04 observations. What does not: the room itself. A viva needs the reviewed
question bank (no reviewer is named yet, so the bank is empty and the spec forbids
scoring unreviewed items, AC-9.2) and M06's conversation. `POST /sessions` says so
plainly rather than starting a room that could not ask anything real.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel

from . import bank, labs, planner, verify
from .domain import DOMAINS
from .identity import STAFF_ROLES, may_act_for, staff, student

router = APIRouter(prefix="/v1/ai-research", tags=["AI Research Viva"])


def _store(request: Request):
    return request.app.state.store


# ── Labs and the plan ────────────────────────────────────────────────────────


@router.get("/labs")
def list_labs():
    return [labs.public(lab) for lab in labs.LABS]


@router.get("/labs/{lab_id}")
def get_lab(lab_id: str):
    lab = labs.get_lab(lab_id)
    if lab is None:
        raise HTTPException(404, "No such lab.")
    return labs.public(lab)


@router.get("/plan")
def get_plan(lab_id: str = "general", minutes: int = 30, has_project: bool = True):
    result = planner.plan(lab_id, minutes, has_project=has_project)
    if result is None:
        raise HTTPException(422, "Pick a known lab and 15, 30 or 45 minutes.")
    return result


@router.get("/standing")
def standing(_candidate: str = Depends(student)):
    """Where the student stands per domain. That is M04's answer, and M04 is not wired,
    so every domain is untested, which the screen already draws as a first visit (ui §4)."""
    rows = [{"domain": d, "label": DOMAINS[d][1], "band": "untested", "fill": 0} for d in DOMAINS if d != "other"]
    return {"rows": rows, "first": True}


@router.get("/sessions")
def live_sessions(status: str = "live", _candidate: str = Depends(student)):
    return []


class SessionStart(BaseModel):
    candidate_id: str
    lab_id: str = "general"
    minutes: int = 30
    project_description: str | None = None


@router.post("/sessions")
def start_session(body: SessionStart, request: Request):
    """Refused until the bank has approved items (AC-9.2): an honest 409, not an empty room."""
    items = bank.active(request.app.state.bank, _today())
    if not items:
        raise HTTPException(
            409,
            "The viva needs reviewed questions, and none are approved yet. Today in AI and Talk about it work now.",
        )
    raise HTTPException(501, "The viva room is not built yet.")


@router.get("/sessions/{session_id}")
def get_session(session_id: str):
    raise HTTPException(404, "No such session.")


@router.get("/sessions/{session_id}/report")
def get_report(session_id: str):
    raise HTTPException(404, "No such session.")


def _today():
    from datetime import UTC, datetime

    return datetime.now(UTC).date()


# ── Staff: a bank item, with its key points ─────────────────────────────────


@router.get("/items/{item_id}", dependencies=[Depends(staff)])
def get_item(item_id: str, request: Request):
    for item in request.app.state.bank:
        if item.id == item_id:
            return item.model_dump(mode="json")
    raise HTTPException(404, "No such item.")


# ── Verify-then-score (FR-9.6) ───────────────────────────────────────────────


class VerifyEstimate(BaseModel):
    kind: Literal["estimate"]
    answer: str
    value: float
    unit: str
    tolerance: Literal["exact", "10pct", "2x", "order"]
    formula: str = ""


class VerifyDerive(BaseModel):
    kind: Literal["derive"]
    answer: str
    target: str
    symbols: list[str] = []


@router.post("/verify")
def verify_answer(body: VerifyEstimate | VerifyDerive, _candidate: str = Depends(student)):
    """Check a number or an expression with code before any rubric sees it."""
    try:
        if body.kind == "estimate":
            v = verify.verify_estimate(body.answer, value=body.value, unit=body.unit, tolerance=body.tolerance, formula=body.formula)
        else:
            v = verify.verify_derivation(body.answer, target=body.target, symbols=body.symbols)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {"ok": v.ok, "reason": v.reason, "expected": v.expected, "got": v.got, "formula": v.formula}


# ── M04 observations, for M04 to pull ────────────────────────────────────────


@router.get("/observations", dependencies=[Depends(staff)])
def observations(request: Request, candidate_id: str | None = None):
    return _store(request).observations(candidate_id)


# ── Erase a student (FR-9.19, the platform's erase convention) ───────────────


@router.delete("/candidate/{candidate_id}", tags=["rights"])
def erase_candidate(
    candidate_id: str,
    request: Request,
    x_candidate_id: str | None = Header(default=None),
    x_role: str | None = Header(default=None),
):
    """Remove everything this student created here: saved points, reading, practices, observations."""
    if x_candidate_id is None and x_role not in STAFF_ROLES:
        raise HTTPException(401, "Sign in to use this.")
    if not may_act_for(x_role, x_candidate_id, candidate_id):
        raise HTTPException(403, "You can only erase your own data.")
    removed = _store(request).erase_candidate(candidate_id)
    return {"erased": candidate_id, "removed": removed}


# ── Dependencies (spec §10) ──────────────────────────────────────────────────


def deps_of(app) -> dict:
    module = json.loads(Path(app.state.module_json).read_text("utf-8")) if Path(app.state.module_json).exists() else {}
    out = []
    for dep in module.get("depends_on", []):
        up = False
        try:
            up = httpx.get(dep["base_url"].rstrip("/") + dep.get("health_path", "/health"), timeout=0.6).status_code < 500
        except httpx.HTTPError:
            up = False
        out.append({"module": dep["module"], "name": dep["name"], "required": dep.get("required", False), "up": up, "on_missing": dep.get("on_missing", "")})
    return {"module": module.get("module", "M09"), "dependencies": out}
