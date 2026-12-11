"""Today in AI: the routes under /v1/ai-daily (spec §10, Frontend/README.md)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel

from . import service, talk
from .briefing.process import DEFAULT_WEIGHTS
from .briefing.weights import propose
from .identity import staff, student

router = APIRouter(prefix="/v1/ai-daily", tags=["Today in AI"])

INTERVIEWER = {"id": "m09-arjun-rao", "name": "Arjun Rao", "role": "Research scientist", "voice_id": None}


def _store(request: Request):
    return request.app.state.store


# ── The edition, the archive, search ─────────────────────────────────────────


@router.get("/today")
def today(request: Request):
    edition = service.today_edition(_store(request))
    if edition is None:
        raise HTTPException(404, "There is no edition yet.")
    return edition


@router.get("/editions/{date}")
def edition(date: str, request: Request):
    found = service.serve_edition(_store(request), date)
    if found is None:
        raise HTTPException(404, "There is no edition for that date.")
    return found


@router.get("/search")
def search(request: Request, q: str = "", kind: str = "", domain: str = "", limit: int = Query(60, ge=1, le=200)):
    """The archive: every card in every edition, newest first, withdrawn ones left out."""
    store, needle = _store(request), q.strip().lower()
    hits: list[dict] = []
    dates = store.edition_dates()
    for date in dates:
        served = service.serve_edition(store, date)
        for card in served["cards"] if served else []:
            if kind and card["kind"] != kind:
                continue
            if domain and card["domain"] != domain:
                continue
            haystack = " ".join(str(card.get(k) or "") for k in ("title", "headline", "why", "publisher", "topic")).lower()
            if needle and needle not in haystack:
                continue
            hits.append({"date": date, "card": card})
    return {"hits": hits[:limit], "editions": dates}


@router.get("/cards/{item_id}")
def card(item_id: str, request: Request):
    found = service.find_card(_store(request), item_id)
    if found is None:
        raise HTTPException(404, "No such card.")
    return found[0]


# ── Reading ─────────────────────────────────────────────────────────────────


class ReadBody(BaseModel):
    date: str


@router.get("/reads")
def reads(request: Request, candidate: str = Depends(student)):
    return {"days": _store(request).days_read(candidate)}


@router.post("/reads")
def mark_read(body: ReadBody, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    if store.edition(body.date) is None:
        raise HTTPException(404, "There is no edition for that date.")
    store.mark_read(candidate, body.date)
    return {"days": store.days_read(candidate)}


# ── Saved talking points (FR-9.13) ───────────────────────────────────────────


class PointBody(BaseModel):
    item_id: str


def _points(store, candidate: str) -> list[dict]:
    withdrawals = store.withdrawals()
    out = []
    for row in store.points(candidate):
        found = service.find_card(store, row["item_id"])
        out.append(
            {
                "item_id": row["item_id"],
                "headline": found[0]["title"] if found and row["item_id"] in withdrawals else (found[0]["headline"] if found else ""),
                "saved_at": row["saved_at"],
                "practised": row["practised"],
                "withdrawn": row["item_id"] in withdrawals,
            }
        )
    return out


@router.get("/points")
def list_points(request: Request, candidate: str = Depends(student)):
    return _points(_store(request), candidate)


@router.post("/points")
def save_point(body: PointBody, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    found = service.find_card(store, body.item_id)
    if found is None:
        raise HTTPException(404, "No such card.")
    if found[0]["withdrawn"]:
        raise HTTPException(410, "That item was withdrawn.")
    if found[0]["dated"]:
        raise HTTPException(409, "That item is too old to practise with; it stays in the archive.")
    store.save_point(candidate, body.item_id)
    store.log_engagement(candidate, body.item_id, "save")
    return _points(store, candidate)


@router.delete("/points/{item_id}")
def remove_point(item_id: str, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    store.delete_point(candidate, item_id)
    return _points(store, candidate)


@router.get("/points/for-session/{candidate_id}", dependencies=[Depends(staff)])
def points_for_session(candidate_id: str, request: Request):
    """What M06 reads to seed the "current AI" segment of an AI-role session (spec §6.9).

    Saved, not withdrawn, not dated; each with the question the interviewer opens with.
    """
    store, withdrawals = _store(request), _store(request).withdrawals()
    out = []
    for row in store.points(candidate_id):
        found = service.find_card(store, row["item_id"])
        if found is None or row["item_id"] in withdrawals or found[0]["dated"]:
            continue
        c = found[0]
        out.append({"item_id": c["item_id"], "headline": c["headline"], "why": c["why"], "ask": c["ask"], "url": c["url"]})
    return {"candidate_id": candidate_id, "points": out}


# ── Talk about it (§6.7, FR-9.12) ────────────────────────────────────────────


class TalkStart(BaseModel):
    item_id: str


class AnswerBody(BaseModel):
    text: str
    spoken: bool = False
    duration_ms: int = 0


def _attempt_view(talk_id: str, body: dict) -> dict:
    return {
        "id": talk_id,
        "item_id": body["item_id"],
        "interviewer": INTERVIEWER,
        "turns": body["turns"],
        "status": body["status"],
        "attempt_no": body["attempt_no"],
    }


def _owned_talk(request: Request, talk_id: str, candidate: str) -> dict:
    found = _store(request).talk(talk_id)
    if found is None or found[0] != candidate:
        # The same answer for "not yours" and "not there": it does not say which ids exist.
        raise HTTPException(404, "No such practice.")
    return found[1]


@router.post("/talk")
def start_talk(body: TalkStart, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    found = service.find_card(store, body.item_id)
    if found is None:
        raise HTTPException(404, "No such card.")
    if found[0]["withdrawn"]:
        raise HTTPException(410, "That item was withdrawn.")
    if found[0]["dated"]:
        raise HTTPException(409, "That item is too old to practise with.")
    talk_id = uuid.uuid4().hex
    state = {
        "item_id": body.item_id,
        "turns": [{"kind": "opening", "text": f"I saw this: {found[0]['headline']}. What do you make of it?"}],
        "status": "open",
        "attempt_no": store.talk_count(candidate, body.item_id) + 1,
        "answers": [],
        "feedback": None,
    }
    store.save_talk(talk_id, candidate, body.item_id, state)
    store.log_engagement(candidate, body.item_id, "talk")
    return _attempt_view(talk_id, state)


@router.get("/talk/{talk_id}")
def get_talk(talk_id: str, request: Request, candidate: str = Depends(student)):
    return _attempt_view(talk_id, _owned_talk(request, talk_id, candidate))


@router.post("/talk/{talk_id}/answer")
def answer_talk(talk_id: str, body: AnswerBody, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    state = _owned_talk(request, talk_id, candidate)
    if state["status"] == "done":
        raise HTTPException(409, "This practice is finished.")
    state["answers"].append({"text": body.text.strip(), "duration_ms": max(0, body.duration_ms), "spoken": body.spoken})
    if len(state["answers"]) == 1:
        found = service.find_card(store, state["item_id"])
        ask = (found[0].get("ask") if found else None) or talk.GENERIC_FOLLOW_UP
        state["turns"].append({"kind": "follow_up", "text": ask})
        state["status"] = "follow_up"
    else:
        _finish(store, candidate, talk_id, state)
    store.save_talk(talk_id, candidate, state["item_id"], state)
    return _attempt_view(talk_id, state)


def _finish(store, candidate: str, talk_id: str, state: dict) -> None:
    source = service.source_text_of(store, state["item_id"]) or ""
    first, follow = state["answers"][0], state["answers"][-1]
    # The first answer is the practice; the follow-up is read with it, because a
    # claim made in the follow-up is still a claim (FR-9.12: claims are checked).
    full = f"{first['text']} {follow['text']}" if len(state["answers"]) > 1 else first["text"]
    seconds = sum(a["duration_ms"] for a in state["answers"]) / 1000
    result = talk.evaluate(
        full,
        source,
        duration_s=seconds,
        answered_follow_up=len(state["answers"]) > 1,
        spoken=any(a["spoken"] for a in state["answers"]),
    )
    found = service.find_card(store, state["item_id"])
    domain_topic = found[0]["topic"] if found else "Current AI"
    state["feedback"] = {
        "attempt_id": talk_id,
        "item_id": state["item_id"],
        "headline": found[0]["headline"] if found else "",
        "status": "done",
        "duration_s": round(seconds),
        "attempt_no": state["attempt_no"],
        "counts_toward": [
            {"topic": "Talking about current AI", "detail": "ai.current.discussion"},
            {"topic": domain_topic, "detail": "this card's topic"},
        ],
        **result,
    }
    state["status"] = "done"
    if not result["too_short"]:
        store.bump_practised(candidate, state["item_id"])
        store.add_observation(candidate, "ai.current.discussion", {"item_id": state["item_id"], "score": result["score"], "attempt_id": talk_id})


@router.get("/talk/{talk_id}/feedback")
def talk_feedback(talk_id: str, request: Request, candidate: str = Depends(student)):
    store = _store(request)
    state = _owned_talk(request, talk_id, candidate)
    if state["status"] != "done":
        return {
            "attempt_id": talk_id,
            "item_id": state["item_id"],
            "status": "scoring",
            "headline": "",
            "too_short": False,
            "verdict": "",
            "duration_s": 0,
            "answered_follow_up": False,
            "checks": [],
            "fixed": None,
            "score": None,
            "attempt_no": state["attempt_no"],
            "counts_toward": [],
            "saved": False,
        }
    saved = any(p["item_id"] == state["item_id"] for p in store.points(candidate))
    return {**state["feedback"], "saved": saved}


# ── Rovix's morning notification (§6.6, FR-9.14): opt-in ─────────────────────


class NotifyBody(BaseModel):
    enabled: bool


@router.get("/notifications")
def get_notifications(request: Request, candidate: str = Depends(student)):
    return {"enabled": _store(request).rovix_on(candidate)}


@router.put("/notifications")
def set_notifications(body: NotifyBody, request: Request, candidate: str = Depends(student)):
    _store(request).set_rovix(candidate, body.enabled)
    return {"enabled": body.enabled}


@router.get("/notifications/due", dependencies=[Depends(staff)])
def notifications_due(request: Request):
    """What M21 sends at 08:00 IST, one per student who opted in, keyed so a repeat is a no-op."""
    edition = service.today_edition(_store(request))
    if edition is None or not edition["cards"]:
        return {"date": None, "notifications": []}
    n, minutes = len(edition["cards"]), edition["reading_minutes"]
    key_date = edition["date"]
    return {
        "date": key_date,
        "notifications": [
            {"candidate_id": cid, "key": f"m09:daily:{key_date}", "title": "Today in AI is ready", "body": f"{n} things, {minutes} minutes", "url": "/ai-research/today"}
            for cid in _store(request).rovix_optins()
        ],
    }


# ── Staff: load an edition, take an item down, review the ranking weights ────


@router.post("/editions/load", dependencies=[Depends(staff)])
def load_edition(edition: dict, request: Request):
    problems = service.load_edition(_store(request), edition)
    if problems:
        raise HTTPException(422, {"message": "The edition was not loaded.", "problems": problems})
    return {"loaded": edition["date"], "cards": len(edition["cards"])}


class WithdrawBody(BaseModel):
    reason: str


@router.post("/items/{item_id}/withdraw")
def withdraw(item_id: str, body: WithdrawBody, request: Request, by: str = Depends(staff)):
    """A takedown: the item leaves every edition at once (spec §6.8, FR-9.15)."""
    if not body.reason.strip():
        raise HTTPException(422, "Say why, for the record.")
    store = _store(request)
    if service.find_card(store, item_id) is None:
        raise HTTPException(404, "No such card.")
    store.withdraw(item_id, body.reason.strip(), by)
    return {"withdrawn": item_id}


@router.delete("/items/{item_id}/withdraw", dependencies=[Depends(staff)])
def restore(item_id: str, request: Request):
    _store(request).restore(item_id)
    return {"restored": item_id}


@router.post("/weights/propose", dependencies=[Depends(staff)])
def propose_weights(request: Request):
    """Re-fit the ranking weights from saves and talks. A proposal only: a reviewer applies it."""
    store = _store(request)
    published, features_by_item = [], {}
    for date in store.edition_dates():
        for c in (store.edition(date) or {"cards": []})["cards"]:
            if "_features" in c:
                published.append(c["_features"])
                features_by_item[c["item_id"]] = c["_features"]
    engaged = [features_by_item[e["item_id"]] for e in store.engagement() if e["item_id"] in features_by_item]
    result = propose(store.current_weights() or DEFAULT_WEIGHTS, published, engaged)
    if result is None:
        return {"proposed": False, "reason": "Not enough saves and talks yet to say anything."}
    return {"proposed": True, "id": store.add_proposal(result), **result}


class ReviewBody(BaseModel):
    approve: bool


@router.post("/weights/proposals/{proposal_id}/review")
def review_weights(proposal_id: int, body: ReviewBody, request: Request, reviewer: str = Depends(staff)):
    done = _store(request).review_proposal(proposal_id, body.approve, reviewer)
    if done is None:
        raise HTTPException(404, "No such pending proposal.")
    return {"approved": body.approve, "weights": done["after"] if body.approve else None}
