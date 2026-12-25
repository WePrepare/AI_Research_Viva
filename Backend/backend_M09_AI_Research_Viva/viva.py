"""Adapt M06's conversation to M09's planned rounds and report."""

from __future__ import annotations

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from uuid import NAMESPACE_URL, UUID, uuid5

import httpx
from fastapi import HTTPException, Request

from . import bank, evidence, labs, verify


def _identity_headers(request: Request) -> dict[str, str]:
    return {name: request.headers[name] for name in ("authorization", "x-identity", "x-candidate-id", "x-role") if name in request.headers}


def call(request: Request, method: str, path: str, payload: dict | None = None) -> dict:
    base = os.environ.get("M06_BASE_URL", "http://127.0.0.1:8106").rstrip("/")
    headers = _identity_headers(request)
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


def practice_consent(request: Request, candidate: str) -> str | None:
    base = os.environ.get("M04_BASE_URL")
    if not base:
        return None
    try:
        candidate = str(UUID(candidate))
        response = httpx.get(
            f"{base.rstrip('/')}/v1/candidates/{candidate}/consent",
            params={"purpose": "practice"},
            headers=_identity_headers(request),
            timeout=3,
        )
        response.raise_for_status()
        for record in response.json():
            if record.get("active") is True and record.get("purpose") == "practice" and record.get("candidate_id") == candidate:
                return str(UUID(record["consent_id"]))
    except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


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
    # A hint is a turn of its own on the same question: the question stays on the page, the hint goes under it.
    hinted = turn.get("probe_move") == "hint"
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
            "text": (turn.get("question_text") if hinted else turn.get("text")) or "",
            "ask": turn.get("question_text"),
            "hint": turn.get("text") if hinted else None,
            "hint_available": bool((state.get("hint") or {}).get("available")),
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


def _answers(state: dict, saved: dict) -> dict[str, tuple[dict, dict]]:
    answers: dict[str, tuple[dict, dict]] = {}
    question_turn = {}
    for turn in state["transcript"]:
        if turn["role"] == "interviewer":
            question_turn = turn
        elif turn["role"] == "candidate" and turn["text"].strip():
            question = question_turn.get("question_id")
            if question in saved["items"]:
                answers.setdefault(question, (question_turn, turn))
    return answers


def score_answers(request: Request, candidate: str, state: dict, saved: dict, approved: list[bank.AIItem]) -> dict[str, dict]:
    base = os.environ.get("M13_BASE_URL")
    key = os.environ.get("M09_M13_SERVICE_KEY")
    if not base or not key:
        return {}
    try:
        candidate = str(UUID(candidate))
    except ValueError:
        return {}
    approved_by_id = {item.id: item for item in approved}
    headers = _identity_headers(request)
    headers["x-m09-m13-service-key"] = key

    def score(entry: tuple[str, tuple[dict, dict]]) -> tuple[str, dict]:
        question, (question_turn, answer) = entry
        item = bank.AIItem.model_validate(saved["items"][question])
        if item != approved_by_id.get(item.id) or not bank.scorable(item):
            return question, {}
        try:
            checked = checked_answer(item, answer["text"])
            if checked is not None and checked.ok is not True:
                return question, {}
            package = bank.scoring_id(item)
            response = httpx.post(
                f"{base.rstrip('/')}/v1/evaluations",
                headers=headers,
                json={
                    "turn_id": answer.get("turn_id") or str(uuid5(NAMESPACE_URL, f"weprepare:m09:{state['id']}:{package}")),
                    "session_id": state["id"],
                    "candidate_id": candidate,
                    "question_id": str(package),
                    "consent_id": saved.get("consent_id"),
                    "round_type": "ai_research_viva",
                    "answer_text": answer["text"],
                    "hint_level_used": max(question_turn.get("hint_level_used", 0), answer.get("hint_level_used", 0)),
                },
                timeout=15,
            )
            response.raise_for_status()
            return question, response.json()
        except (httpx.HTTPError, ValueError):
            return question, {}

    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(score, _answers(state, saved).items()))


def report(state: dict, saved: dict, approved: list[bank.AIItem], *, scores: dict[str, dict] | None = None) -> tuple[dict, list[dict]]:
    approved_by_id = {item.id: item for item in approved}
    answers = _answers(state, saved)
    recorded = []
    confirmed = []
    observations = []
    for key, (_, answer) in answers.items():
        item = bank.AIItem.model_validate(saved["items"][key])
        result = None
        if item == approved_by_id.get(item.id) and bank.scorable(item):
            try:
                result = checked_answer(item, answer["text"])
            except ValueError:
                pass
        if result is not None and result.ok is not None:
            observations.append({"session_id": state["id"], "item_id": item.id, "concept_id": item.concept_id, "verified": result.ok})
        assessment = (scores or {}).get(key, {}) if item == approved_by_id.get(item.id) else {}
        feedback = ""
        if assessment.get("status") == "complete":
            notes = [dimension["reasoning"] for dimension in assessment.get("aggregated", []) if dimension.get("evidence") and dimension.get("reasoning")]
            feedback = " ".join(dict.fromkeys(notes))
        elif assessment.get("status") == "needs_human_review":
            feedback = "The rubric assessment needs human review."
        if result and result.ok:
            confirmed.append({"mark": "good", "title": item.stem, "body": " ".join(filter(None, (result.reason, feedback)))})
        elif result and result.ok is False:
            recorded.append({"mark": "warn", "title": item.stem, "body": result.reason, "explain": {"label": "Review the explanation", "text": item.teach_on_fail}})
        else:
            note = feedback or (result.reason if result else "Answer recorded. No verified assessment is available.")
            recorded.append({"mark": "recorded", "title": item.stem, "body": note})
    seen = {t["segment_index"] for t in state["transcript"] if t.get("question_id") in answers}
    plan = saved["plan"]
    sections = [
        {"key": "defended", "label": "Verified answers", "ready": True, "items": confirmed},
        {"key": "missed", "label": "Other answers", "ready": True, "items": recorded},
    ]
    if saved.get("project") and any(segment["key"] == "P" and index in seen for index, segment in enumerate(plan["rounds"])):
        notes = evidence.project_notes(saved["project"])
        if notes:
            sections.append({"key": "project", "label": "Project methods", "ready": True, "items": notes})
    return {
        "session_id": state["id"],
        "finding": "Your viva notes",
        "lead": f"You answered {len(answers)} of {len(saved['items'])} planned questions.",
        "ended_early": len(answers) < len(saved["items"]),
        "sections": sections,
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
