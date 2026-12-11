"""Adapt M06's conversation to M09's planned rounds and report."""

from __future__ import annotations

import os
from datetime import date
from uuid import NAMESPACE_URL, UUID, uuid5

import httpx
from fastapi import HTTPException, Request

from . import bank, labs, verify


def call(request: Request, method: str, path: str, payload: dict | None = None) -> dict:
    base = os.environ.get("M06_BASE_URL", "http://127.0.0.1:8106").rstrip("/")
    headers = {name: request.headers[name] for name in ("authorization", "x-candidate-id", "x-role") if name in request.headers}
    if path.startswith("/ai-vivas"):
        key = os.environ.get("M09_M06_SERVICE_KEY")
        if not key:
            raise HTTPException(503, "The viva service connection is not configured.")
        headers["x-m09-service-key"] = key
    try:
        response = httpx.request(method, f"{base}/v1{path}", headers=headers, json=payload, timeout=35)
    except httpx.HTTPError as exc:
        raise HTTPException(503, "The interview engine is unavailable. Try again shortly.") from exc
    if response.is_error:
        status = response.status_code
        if status == 409:
            raise HTTPException(409, "The interview engine reported a session conflict. Refresh before retrying.")
        if status in (403, 404, 422) and path != "/ai-vivas":
            raise HTTPException(status, "The interview engine refused this session action.")
        raise HTTPException(503, "The interview engine could not complete this request.")
    return {} if response.status_code == 204 else response.json()


def prepare(items: list[bank.AIItem], plan: dict, current_urls: set[str] | None = None, *, today: date) -> tuple[list[dict], dict]:
    """Pick the questions for every planned round, or refuse the whole viva (AC-9.2).

    The gate lives here, not in the caller: whatever list arrives, only items a human
    approved and that have not expired by `today` are ever drawn, and a round with
    none of its own stops the session before any interview is created. A viva is
    never started with a round it cannot ask a reviewed question in.
    """
    approved = bank.active(items, today)
    rounds = []
    selected = {}
    lab = labs.get_lab(plan["lab_id"])
    weights = lab.weights() if lab else {}
    for segment in plan["rounds"]:
        eligible = [
            item
            for item in approved
            if item.round == segment["key"] or (item.round is None and segment["key"] == "F" and item.kind in {"explain", "compare", "derive", "estimate"})
        ]
        eligible.sort(
            key=lambda item: (
                segment["key"] == "C" and not any(source.url in (current_urls or set()) for source in item.sources),
                plan["lab_id"] not in item.lab_tags,
                -weights.get(item.domain, 0),
                item.id,
            )
        )
        questions = []
        for item in eligible[: min(4, max(1, segment["minutes"] // 3))]:
            ref = str(uuid5(NAMESPACE_URL, f"weprepare:m09:{item.id}"))
            if ref in selected:
                continue
            selected[ref] = item.model_dump(mode="json")
            questions.append({"id": ref, "stem": item.stem})
        if not questions:
            raise HTTPException(409, f"{segment['title']} needs an approved question before this viva can start.")
        rounds.append({"title": segment["title"], "minutes": segment["minutes"], "questions": questions})
    return rounds, selected


def path_for(session_id: str) -> str:
    try:
        return f"/interviews/{UUID(session_id)}"
    except ValueError as exc:
        raise HTTPException(404, "No such session.") from exc


def room(state: dict, saved: dict) -> dict:
    plan = saved["plan"]
    index = min(state["current_segment"], len(plan["rounds"]) - 1)
    segment = plan["rounds"][index]
    turns = [t for t in state["transcript"] if t.get("question_id") in saved["items"] and t["role"] == "interviewer"]
    turn = next((t for t in reversed(turns) if t["turn_id"] == state["open_turn_id"]), turns[-1] if turns else {})
    item = saved["items"].get(turn.get("question_id"), {})
    asked_in_round = {t["question_id"] for t in turns if t["segment_index"] == index}
    planned_in_round = saved.get("question_counts", [len(saved["items"])] * len(plan["rounds"]))[index]
    persona = state.get("interviewer") or {}
    status = {"paused": "paused", "ended": "ended", "aborted": "ended"}.get(state["status"], "live")
    return {
        "id": state["id"],
        "lab_name": plan["lab_name"],
        "status": status,
        "seconds_left": max(0, round(state["time_remaining_s"])),
        "interviewer": {
            "id": persona.get("id", "friendly_recruiter"),
            "name": persona.get("name", "Interviewer"),
            "role": persona.get("title", "AI research viva"),
            "voice_id": persona.get("voice_id"),
        },
        "round": {"key": segment["key"], "title": segment["title"], "index": index + 1, "count": len(plan["rounds"])},
        "question": {
            "id": turn.get("turn_id", ""),
            "number": len(asked_in_round),
            "of": planned_in_round,
            "text": turn.get("text", ""),
            "ask": turn.get("question_text"),
            "hint": None,
            "kind": "explain" if item.get("kind") in {None, "critique"} else item["kind"],
        },
        "working": [],
        "paper": None,
        "project": {"title": "Your project", "entry": saved["project"], "files": []} if segment["key"] == "P" and saved.get("project") else None,
    }


def checked_answer(item: bank.AIItem, answer: str):
    if item.estimate:
        return verify.verify_estimate(answer, **item.estimate.model_dump())
    if item.derivation:
        return verify.verify_derivation(answer, target=item.derivation.expression, symbols=item.derivation.symbols)
    return None


def report(state: dict, saved: dict, approved: list[bank.AIItem]) -> tuple[dict, list[dict]]:
    approved_by_id = {item.id: item for item in approved}
    answers: dict[str, str] = {}
    question = None
    for turn in state["transcript"]:
        if turn["role"] == "interviewer":
            question = turn.get("question_id")
        elif turn["role"] == "candidate" and question in saved["items"] and turn["text"].strip():
            answers.setdefault(question, turn["text"])
    recorded = []
    confirmed = []
    observations = []
    for key, answer in answers.items():
        item = bank.AIItem.model_validate(saved["items"][key])
        result = None
        if item == approved_by_id.get(item.id) and bank.scorable(item):
            try:
                result = checked_answer(item, answer)
            except ValueError:
                pass
        if result is not None and result.ok is not None:
            observations.append({"session_id": state["id"], "item_id": item.id, "concept_id": item.concept_id, "verified": result.ok})
        if result and result.ok:
            confirmed.append({"mark": "good", "title": item.stem, "body": result.reason})
        elif result and result.ok is False:
            recorded.append({"mark": "warn", "title": item.stem, "body": result.reason, "explain": {"label": "Review the explanation", "text": item.teach_on_fail}})
        else:
            recorded.append({"mark": "recorded", "title": item.stem, "body": result.reason if result else "Answer recorded. No verified assessment is available."})
    seen = {t["segment_index"] for t in state["transcript"] if t.get("question_id") in answers}
    plan = saved["plan"]
    return {
        "session_id": state["id"],
        "finding": "Your viva notes",
        "lead": f"You answered {len(answers)} of {len(saved['items'])} planned questions.",
        "ended_early": len(answers) < len(saved["items"]),
        "sections": [
            {"key": "defended", "label": "Verified answers", "ready": True, "items": confirmed},
            {"key": "missed", "label": "Other answers", "ready": True, "items": recorded},
        ],
        "one_thing": None,
        "actions": [{"label": "Back to the viva", "to": "/ai-research", "main": True}],
        "rounds": [
            {
                "title": segment["title"],
                "detail": segment["detail"],
                "chip": "Answered" if index in seen else "Unanswered",
                "tone": "brand" if index in seen else "neutral",
            }
            for index, segment in enumerate(plan["rounds"])
        ],
        "since_last": None,
        "pdf_url": None,
    }, observations
