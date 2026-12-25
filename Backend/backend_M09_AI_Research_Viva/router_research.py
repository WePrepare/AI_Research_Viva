"""M09 plans, viva sessions, verifier, observations and account erasure."""

from __future__ import annotations

import json
import os
from hmac import compare_digest
from pathlib import Path
from typing import Literal
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field

from . import bank, labs, planner, verify, viva
from .domain import DOMAINS
from .identity import may_act_for, staff, student, who
from .router_daily import points_for_session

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
def get_plan(lab_id: str = "general", minutes: int = 30, has_project: bool = False):
    # Off unless asked: M09 does not read the student's resume, so it holds no project until
    # they describe one. On by default, the page promised "your resume's project" and never asked.
    result = planner.plan(lab_id, minutes, has_project=has_project)
    if result is None:
        raise HTTPException(422, "Pick a known lab and 15, 30 or 45 minutes.")
    return result


@router.get("/questions")
def questions_ready(request: Request):
    """How many reviewed questions the viva may ask today (AC-9.2: only approved ones).

    The home page reads it before the student picks a lab, so a server whose
    bank is not reviewed yet says so up front, not after planning a session
    (e2e 2026-12-20, finding 33). A count, never the questions.
    """
    return {"approved": len(bank.active(request.app.state.bank, _today()))}


@router.get("/standing")
def standing(_candidate: str = Depends(student)):
    """Where the student stands per domain. That is M04's answer, and M04 is not wired,
    so every domain is untested, which the screen already draws as a first visit (ui §4)."""
    rows = [{"domain": d, "label": DOMAINS[d][1], "band": "untested", "fill": 0} for d in DOMAINS if d != "other"]
    return {"rows": rows, "first": True}


@router.get("/sessions")
def live_sessions(request: Request, status: Literal["live"] = "live", candidate: str = Depends(student)):
    rooms = []
    for session_id, saved in _store(request).vivas(candidate).items():
        state = viva.call(request, "GET", viva.path_for(session_id))
        if state["status"] in ("live", "paused", "planned"):
            view = viva.room(state, saved)
            rooms.append({key: view[key] for key in ("id", "lab_name", "seconds_left")})
    return rooms


class SessionStart(BaseModel):
    candidate_id: str
    lab_id: str = "general"
    minutes: int = 30
    project_description: str | None = Field(default=None, max_length=4000)


@router.post("/sessions")
def start_session(body: SessionStart, request: Request, candidate: str = Depends(student)):
    if body.candidate_id != candidate:
        raise HTTPException(403, "You can only start your own session.")
    items = bank.active(request.app.state.bank, _today())
    if not items:
        raise HTTPException(
            409,
            "The viva needs reviewed questions, and none are approved yet. Check back after review.",
        )
    plan = planner.plan(body.lab_id, body.minutes, has_project=bool(body.project_description))
    if plan is None:
        raise HTTPException(422, "Pick a known lab and 15, 30 or 45 minutes.")
    points = points_for_session(candidate, request)["points"] if any(r["key"] == "C" for r in plan["rounds"]) else []
    rounds, selected = viva.prepare(items, plan, {point["url"] for point in points}, today=_today())
    consent_id = viva.practice_consent(request, candidate)
    state = viva.call(request, "POST", "/ai-vivas", {"candidate_id": candidate, "rounds": rounds})
    _store(request).save_viva(
        candidate,
        state["id"],
        {
            "plan": plan,
            "items": selected,
            "project": body.project_description,
            "consent_id": consent_id,
            "question_counts": [len(segment["questions"]) for segment in rounds],
        },
    )
    return {"id": state["id"], "plan": plan}


def _saved(request: Request, candidate: str, session_id: str) -> dict:
    saved = _store(request).vivas(candidate, session_id).get(session_id)
    if saved is None:
        raise HTTPException(404, "No such session.")
    return saved


@router.get("/sessions/{session_id}")
def get_session(session_id: str, request: Request, candidate: str = Depends(student)):
    saved = _saved(request, candidate, session_id)
    path = viva.path_for(session_id)
    state = viva.call(request, "GET", path)
    if state["status"] == "planned":
        state = viva.call(request, "POST", path + "/start")
    return viva.room(state, saved)


class VivaAnswer(BaseModel):
    text: str = Field(min_length=1, max_length=12000)
    question_turn_id: str


class Working(BaseModel):
    lines: list[str] = Field(max_length=20)


@router.post("/sessions/{session_id}/{action}")
def room_action(
    session_id: str,
    action: Literal["answer", "working", "hint", "pause", "resume", "end"],
    request: Request,
    body: VivaAnswer | Working | None = None,
    candidate: str = Depends(student),
):
    saved = _saved(request, candidate, session_id)
    path = viva.path_for(session_id)
    payload = None
    if action == "answer":
        if not isinstance(body, VivaAnswer):
            raise HTTPException(422, "An answer and its question are required.")
        payload = body.model_dump()
    if action == "working":
        if not isinstance(body, Working):
            raise HTTPException(422, "Working lines are required.")
        state = viva.call(request, "GET", path)
        room = viva.room(state, saved)
        turn = next((t for t in state["transcript"] if t["turn_id"] == state["open_turn_id"]), {})
        raw = saved["items"].get(turn.get("question_id"))
        room["working"] = [{"text": line} for line in body.lines]
        if raw and body.lines:
            item = bank.AIItem.model_validate(raw)
            if item in bank.active(request.app.state.bank, _today()):
                try:
                    result = viva.checked_answer(item, body.lines[-1])
                except ValueError:
                    result = None
                if result and result.ok:
                    room["working"][-1]["checked"] = result.reason
        return room
    state = viva.call(request, "POST", f"{path}/{action}", payload)
    if state["status"] in {"ended", "aborted"}:
        _completed_report(request, candidate, session_id, state, saved)
    return viva.room(state, saved)


@router.get("/sessions/{session_id}/report")
def get_report(session_id: str, request: Request, candidate: str = Depends(student)):
    saved = _saved(request, candidate, session_id)
    state = viva.call(request, "GET", viva.path_for(session_id))
    if state["status"] not in {"ended", "aborted"}:
        raise HTTPException(409, "The report opens after the session ends.")
    return _completed_report(request, candidate, session_id, state, saved, score=True)


def _completed_report(request: Request, candidate: str, session_id: str, state: dict, saved: dict, *, score: bool = False) -> dict:
    approved = bank.active(request.app.state.bank, _today())
    scores = viva.score_answers(request, candidate, state, saved, approved) if score else None
    report, observations = viva.report(state, saved, bank.active(request.app.state.bank, _today()), scores=scores)
    _store(request).save_viva_observations(candidate, session_id, observations)
    return report


def _today():
    return bank.today_ist()


# ── Staff: a bank item, with its key points ─────────────────────────────────


@router.get("/scoring-packages/{question_id}")
def scoring_package(question_id: UUID, request: Request, x_m09_m13_service_key: str = Header(default="")):
    key = os.environ.get("M09_M13_SERVICE_KEY")
    if not key or not compare_digest(x_m09_m13_service_key.encode(), key.encode()):
        raise HTTPException(403, "Scoring service access required.")
    for item in bank.active(request.app.state.bank, _today()):
        if bank.scoring_id(item) == question_id:
            return {
                "question_id": question_id,
                "stem": item.stem,
                "reference_answer": "\n".join(point.text for point in item.key_points),
                "key_points": [{"id": str(index), "statement": point.text, "weight": point.weight} for index, point in enumerate(item.key_points, start=1)],
                "round_type": "ai_research_viva",
                "concepts": {item.concept_id: 1.0},
            }
    raise HTTPException(404, "No approved scoring package for this revision.")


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
def erase_candidate(candidate_id: str, request: Request):
    """Remove everything this student created here: saved points, reading, practices, observations."""
    if not may_act_for(who(request), candidate_id):
        raise HTTPException(403, "You can only erase your own data.")
    for session_id in _store(request).vivas(candidate_id):
        viva.call(request, "DELETE", f"/ai-vivas/{session_id}")
    removed = _store(request).erase_candidate(candidate_id)
    return {"erased": candidate_id, "removed": removed}


# ── Dependencies (spec §10) ──────────────────────────────────────────────────


def deps_of(app) -> dict:
    module = json.loads(Path(app.state.module_json).read_text("utf-8")) if Path(app.state.module_json).exists() else {}
    out = []
    for dep in module.get("depends_on", []):
        up = False
        try:
            url = os.environ.get(f"{dep['module']}_BASE_URL") or dep["base_url"]
            up = httpx.get(url.rstrip("/") + dep.get("health_path", "/health"), timeout=0.6).is_success
        except httpx.HTTPError:
            up = False
        out.append({"module": dep["module"], "name": dep["name"], "required": dep.get("required", False), "up": up, "on_missing": dep.get("on_missing", "")})
    return {"module": module.get("module", "M09"), "dependencies": out}
