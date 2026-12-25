"""The routes, end to end, on a real loaded edition (FR-9.11, 9.12, 9.13, 9.14, 9.15, 9.16, 9.18, 9.19)."""

from __future__ import annotations

import asyncio
import copy
import json
from datetime import UTC, datetime

import httpx
import pytest
from fastapi.testclient import TestClient

from .. import rovix, service
from ..app import create_app
from ..briefing.pipeline import build_edition
from .helpers import NOW, varied_pool

STUDENT = {"X-Role": "student", "X-Candidate-Id": "cand-1"}
OTHER = {"X-Role": "student", "X-Candidate-Id": "cand-2"}
STAFF = {"X-Role": "admin", "X-Candidate-Id": "staff-1"}


@pytest.fixture()
def client(tmp_path):
    app = create_app(data_dir=tmp_path)
    with TestClient(app) as c:
        edition = build_edition(varied_pool(), NOW)
        edition["date"] = datetime.now(UTC).date().isoformat()  # served as "today"
        r = c.post("/v1/ai-daily/editions/load", json=edition, headers=STAFF)
        assert r.status_code == 200, r.text
        c.edition = edition
        yield c


def first_card(c):
    return c.get("/v1/ai-daily/today").json()["cards"][0]


# ── The edition, archive and search (FR-9.11) ────────────────────────────────


def test_today_can_report_no_edition_without_an_http_error(tmp_path):
    with TestClient(create_app(data_dir=tmp_path)) as c:
        assert c.get("/v1/ai-daily/today").status_code == 404
        result = c.get("/v1/ai-daily/today?allow_empty=true")
        assert result.status_code == 200 and result.json() is None


def test_today_serves_ranked_cards_without_internals(client):
    body = client.get("/v1/ai-daily/today").json()
    assert 0 < len(body["cards"]) <= 10 and body["is_latest"] is True and body["previous"] is None
    card = body["cards"][0]
    assert not any(k.startswith("_") for k in card), "no source text or features leak to students"
    assert {"item_id", "rank", "headline", "why", "ask", "say", "withdrawn", "dated"} <= set(card)
    assert body["funnel"][-1]["label"] == "Picked for today"


def test_an_edition_by_date_and_a_missing_one(client):
    date = client.edition["date"]
    assert client.get(f"/v1/ai-daily/editions/{date}").status_code == 200
    assert client.get("/v1/ai-daily/editions/2020-01-01").status_code == 404


def test_search_filters_by_text_kind_and_domain(client):
    everything = client.get("/v1/ai-daily/search").json()
    assert everything["hits"] and everything["editions"] == [client.edition["date"]]
    papers = client.get("/v1/ai-daily/search?kind=paper").json()["hits"]
    assert papers and all(h["card"]["kind"] == "paper" for h in papers)
    word = everything["hits"][0]["card"]["title"].split()[0]
    assert client.get(f"/v1/ai-daily/search?q={word}").json()["hits"]
    assert client.get("/v1/ai-daily/search?q=zzzznotthere").json()["hits"] == []


def test_a_card_is_dated_when_its_edition_is_old(client):
    old = copy.deepcopy(client.edition)
    old["date"] = "2026-01-05"
    for c in old["cards"]:
        c["item_id"] += "-jan"  # a different item, published long ago
    assert client.post("/v1/ai-daily/editions/load", json=old, headers=STAFF).status_code == 200
    card = client.get("/v1/ai-daily/editions/2026-01-05").json()["cards"][0]
    assert card["dated"] is True
    # ...shown in the archive, never offered as a talking point (FR-9.4).
    assert client.post("/v1/ai-daily/points", json={"item_id": card["item_id"]}, headers=STUDENT).status_code == 409
    assert client.post("/v1/ai-daily/talk", json={"item_id": card["item_id"]}, headers=STUDENT).status_code == 409


def test_loading_refuses_a_card_that_fails_the_check_and_a_non_staff_caller(client):
    bad = copy.deepcopy(client.edition)
    bad["date"] = "2026-12-01"
    bad["cards"][0]["why"] += " It reaches 99.9% on a benchmark nobody named."
    r = client.post("/v1/ai-daily/editions/load", json=bad, headers=STAFF)
    assert r.status_code == 422 and any("99.9" in p for p in r.json()["detail"]["problems"])
    assert client.get("/v1/ai-daily/editions/2026-12-01").status_code == 404
    assert client.post("/v1/ai-daily/editions/load", json=bad, headers=STUDENT).status_code == 403
    assert client.post("/v1/ai-daily/editions/load", json=bad).status_code == 403


def test_the_edition_is_still_served_after_a_restart(tmp_path):
    from ..briefing.pipeline import publish

    edition = build_edition(varied_pool(), NOW)
    publish(edition, tmp_path / "editions")
    with TestClient(create_app(data_dir=tmp_path)) as c:
        assert c.get(f"/v1/ai-daily/editions/{edition['date']}").status_code == 200


# ── Reads and saved points (FR-9.13) ─────────────────────────────────────────


def test_reads_points_and_their_privacy(client):
    date = client.edition["date"]
    assert client.get("/v1/ai-daily/reads").status_code == 401
    assert client.post("/v1/ai-daily/reads", json={"date": date}, headers=STUDENT).json() == {"days": [date]}
    assert client.get("/v1/ai-daily/reads", headers=OTHER).json() == {"days": []}

    card = first_card(client)
    pts = client.post("/v1/ai-daily/points", json={"item_id": card["item_id"]}, headers=STUDENT).json()
    assert [p["item_id"] for p in pts] == [card["item_id"]] and pts[0]["headline"] == card["headline"]
    assert client.get("/v1/ai-daily/points", headers=OTHER).json() == []
    assert client.delete(f"/v1/ai-daily/points/{card['item_id']}", headers=STUDENT).json() == []


def test_m06_can_read_a_students_points_to_seed_the_current_ai_segment(client):
    card = first_card(client)
    client.post("/v1/ai-daily/points", json={"item_id": card["item_id"]}, headers=STUDENT)
    r = client.get("/v1/ai-daily/points/for-session/cand-1", headers=STAFF).json()
    assert r["points"][0]["ask"] and r["points"][0]["item_id"] == card["item_id"]
    assert client.get("/v1/ai-daily/points/for-session/cand-1", headers=STUDENT).status_code == 403


# ── Talk about it (FR-9.12, FR-9.17, FR-9.18) ────────────────────────────────

LONG = (
    "I think the interesting part is the main result, because it shows the method works. "
    "The study reports strong accuracy on a held-out benchmark and releases analysis of where it fails. "
    "I would want to see how it behaves on harder data before trusting it fully."
)


def run_talk(client, card, headers=STUDENT, text=LONG, ms=45000):
    start = client.post("/v1/ai-daily/talk", json={"item_id": card["item_id"]}, headers=headers)
    assert start.status_code == 200, start.text
    tid = start.json()["id"]
    first = client.post(f"/v1/ai-daily/talk/{tid}/answer", json={"text": text, "spoken": True, "duration_ms": ms}, headers=headers)
    assert first.json()["status"] == "follow_up" and first.json()["turns"][-1]["kind"] == "follow_up"
    done = client.post(f"/v1/ai-daily/talk/{tid}/answer", json={"text": "Because small samples mislead.", "duration_ms": 8000}, headers=headers)
    assert done.json()["status"] == "done"
    return tid


def test_a_talk_runs_from_opening_to_feedback_and_records_an_observation(client):
    card = first_card(client)
    tid = run_talk(client, card)
    fb = client.get(f"/v1/ai-daily/talk/{tid}/feedback", headers=STUDENT).json()
    assert fb["status"] == "done" and fb["answered_follow_up"] and not fb["too_short"]
    assert {c["key"] for c in fb["checks"]} == {"accuracy", "clarity", "view"}
    # The student reads words; the id stays in the observation (21 Dec live run, #138).
    assert "." not in fb["counts_toward"][0]["detail"]
    obs = client.get("/v1/ai-research/observations?candidate_id=cand-1", headers=STAFF).json()
    assert obs[0]["concept"] == "ai.current.discussion" and obs[0]["body"]["item_id"] == card["item_id"]


def test_a_second_attempt_is_numbered_and_a_practised_point_counts_it(client):
    card = first_card(client)
    client.post("/v1/ai-daily/points", json={"item_id": card["item_id"]}, headers=STUDENT)
    run_talk(client, card)
    start = client.post("/v1/ai-daily/talk", json={"item_id": card["item_id"]}, headers=STUDENT).json()
    assert start["attempt_no"] == 2
    assert client.get("/v1/ai-daily/points", headers=STUDENT).json()[0]["practised"] == 1


def test_a_practice_is_private_to_its_student(client):
    tid = run_talk(client, first_card(client))
    assert client.get(f"/v1/ai-daily/talk/{tid}", headers=OTHER).status_code == 404
    assert client.get(f"/v1/ai-daily/talk/{tid}/feedback", headers=OTHER).status_code == 404


def test_a_too_short_answer_is_told_to_say_more(client):
    tid = run_talk(client, first_card(client), text="It is good.", ms=3000)
    fb = client.get(f"/v1/ai-daily/talk/{tid}/feedback", headers=STUDENT).json()
    assert fb["too_short"] and fb["checks"] == []
    assert client.get("/v1/ai-research/observations", headers=STAFF).json() == [], "nothing scored, nothing observed"


# ── Takedown (FR-9.15) ───────────────────────────────────────────────────────


def test_a_takedown_removes_the_item_from_every_edition_and_every_surface(client):
    card = first_card(client)
    iid = card["item_id"]
    client.post("/v1/ai-daily/points", json={"item_id": iid}, headers=STUDENT)
    older = copy.deepcopy(client.edition)
    older["date"] = "2026-12-05"
    client.post("/v1/ai-daily/editions/load", json=older, headers=STAFF)  # the same item, published earlier too

    assert client.post(f"/v1/ai-daily/items/{iid}/withdraw", json={"reason": "Publisher asked"}, headers=STUDENT).status_code == 403
    assert client.post(f"/v1/ai-daily/items/{iid}/withdraw", json={"reason": " "}, headers=STAFF).status_code == 422
    assert client.post(f"/v1/ai-daily/items/{iid}/withdraw", json={"reason": "Publisher asked"}, headers=STAFF).status_code == 200

    for path in ("/v1/ai-daily/today", "/v1/ai-daily/editions/2026-12-05"):
        assert iid not in [c["item_id"] for c in client.get(path).json()["cards"]]
    assert all(h["card"]["item_id"] != iid for h in client.get("/v1/ai-daily/search").json()["hits"])
    stub = client.get(f"/v1/ai-daily/cards/{iid}").json()
    assert stub["withdrawn"]["reason"] == "Publisher asked" and stub["why"] is None and stub["say"] is None
    assert client.post("/v1/ai-daily/talk", json={"item_id": iid}, headers=STUDENT).status_code == 410
    assert client.post("/v1/ai-daily/points", json={"item_id": iid}, headers=OTHER).status_code == 410
    pts = client.get("/v1/ai-daily/points", headers=STUDENT).json()
    assert pts[0]["withdrawn"] is True
    assert client.get("/v1/ai-daily/points/for-session/cand-1", headers=STAFF).json()["points"] == []


# ── Rovix (FR-9.14), opt-in ──────────────────────────────────────────────────


def test_the_morning_notification_is_off_until_a_student_turns_it_on(client):
    assert client.get("/v1/ai-daily/notifications", headers=STUDENT).json() == {"enabled": False}
    assert client.get("/v1/ai-daily/notifications/due", headers=STAFF).json()["notifications"] == []
    client.put("/v1/ai-daily/notifications", json={"enabled": True}, headers=STUDENT)
    due = client.get("/v1/ai-daily/notifications/due", headers=STAFF).json()
    n = due["notifications"][0]
    assert n["candidate_id"] == "cand-1" and n["key"] == f"m09:daily:{due['date']}" and "minutes" in n["body"]
    client.put("/v1/ai-daily/notifications", json={"enabled": False}, headers=STUDENT)
    assert client.get("/v1/ai-daily/notifications/due", headers=STAFF).json()["notifications"] == []


def test_rovix_delivers_only_the_current_edition_after_eight_ist_and_retries(client):
    store = client.app.state.store
    store.set_rovix("cand-1", True)
    day = datetime.fromisoformat(client.edition["date"]).replace(tzinfo=UTC)
    calls = []

    def send(request):
        assert request.url.path == "/v1/rovix/notify"
        calls.append(json.loads(request.content))
        return httpx.Response(503 if len(calls) == 1 else 202, json={"id": "notice"})

    async def run():
        async with httpx.AsyncClient(base_url="http://rovix.test", transport=httpx.MockTransport(send)) as upstream:
            await rovix.deliver(store, upstream, day.replace(hour=2, minute=29))
            assert calls == []
            for _ in range(3):
                await rovix.deliver(store, upstream, day.replace(hour=2, minute=30))

    asyncio.run(run())
    assert len(calls) == 2 and calls[0] == calls[1]
    assert calls[0]["subject"] == "cand-1"
    assert calls[0]["key"] == f"m09:daily:{client.edition['date']}"


# ── Re-fit with review (FR-9.16) ─────────────────────────────────────────────


def test_weights_refit_is_a_proposal_a_reviewer_must_approve(client):
    assert client.post("/v1/ai-daily/weights/propose", headers=STAFF).json()["proposed"] is False  # too little data
    cards = client.get("/v1/ai-daily/today").json()["cards"]
    for i in range(35):  # engagement concentrated on one card, from many students
        client.post("/v1/ai-daily/talk", json={"item_id": cards[0]["item_id"]}, headers={"X-Role": "student", "X-Candidate-Id": f"s{i}"})
    proposal = client.post("/v1/ai-daily/weights/propose", headers=STAFF).json()
    assert proposal["proposed"] and abs(sum(proposal["after"].values()) - 1) < 0.01
    for term, before in proposal["before"].items():
        assert abs(proposal["after"][term] - before) <= before * 0.5, "no big jumps in one month"
    assert client.post(f"/v1/ai-daily/weights/proposals/{proposal['id']}/review", json={"approve": True}, headers=STUDENT).status_code == 403
    done = client.post(f"/v1/ai-daily/weights/proposals/{proposal['id']}/review", json={"approve": True}, headers=STAFF)
    assert done.json()["weights"] == proposal["after"]
    assert client.post(f"/v1/ai-daily/weights/proposals/{proposal['id']}/review", json={"approve": True}, headers=STAFF).status_code == 404


# ── The viva side ────────────────────────────────────────────────────────────


def test_labs_plan_standing_and_the_honest_refusal_to_start_a_room(client):
    labs = client.get("/v1/ai-research/labs").json()
    assert len(labs) == 10 and labs[0]["link"]["url"].startswith("https://")
    assert client.get("/v1/ai-research/labs/nowhere").status_code == 404
    plan = client.get("/v1/ai-research/plan?lab_id=ibm-research-india&minutes=45").json()
    assert sum(r["minutes"] for r in plan["rounds"]) == 45
    # M09 does not read the resume, so the project round asks for a project unless told there is one.
    assert next(r for r in plan["rounds"] if r["key"] == "P")["needs_project"] is True
    assert client.get("/v1/ai-research/plan?minutes=20").status_code == 422
    st = client.get("/v1/ai-research/standing", headers=STUDENT).json()
    assert st["first"] is True and all(r["band"] == "untested" for r in st["rows"])
    r = client.post("/v1/ai-research/sessions", json={"candidate_id": "cand-1"}, headers=STUDENT)
    assert r.status_code == 409 and "reviewed questions" in r.json()["detail"]
    assert "none are approved yet" in r.json()["detail"]
    assert "work now" not in r.json()["detail"]
    assert client.get("/v1/ai-research/items/x", headers=STUDENT).status_code == 403


def test_the_home_page_can_tell_before_planning_that_no_question_is_approved(client):
    from ..bank import AIItem

    assert client.get("/v1/ai-research/questions", headers=STUDENT).json() == {"approved": 0}
    item = AIItem.model_validate(
        {
            "id": "q1",
            "domain": "A",
            "concept_id": "c",
            "kind": "explain",
            "stem": "Why?",
            "round": "F",
            "key_points": [{"text": "Because"}],
            "band": "core",
            "teach_on_fail": "Because.",
            "sources": [{"title": "Notes"}],
        }
    )
    client.app.state.bank = [item, item.model_copy(update={"id": "q2", "approved_by": "reviewer-1"})]
    assert client.get("/v1/ai-research/questions", headers=STUDENT).json() == {"approved": 1}


def test_verify_route_checks_numbers_and_expressions(client):
    est = {"kind": "estimate", "answer": "131072 bytes", "value": 128, "unit": "KiB", "tolerance": "exact", "formula": "f"}
    assert client.post("/v1/ai-research/verify", json=est, headers=STUDENT).json()["ok"] is True
    der = {"kind": "derive", "answer": "(x+1)^2", "target": "x**2+2*x+1", "symbols": ["x"]}
    assert client.post("/v1/ai-research/verify", json=der, headers=STUDENT).json()["ok"] is True
    evil = {**der, "answer": "__import__('os').getcwd()"}
    assert client.post("/v1/ai-research/verify", json=evil, headers=STUDENT).json()["ok"] is None


# ── Erase (FR-9.19) ──────────────────────────────────────────────────────────


def test_erase_removes_everything_a_student_made_and_only_theirs(client):
    card = first_card(client)
    date = client.edition["date"]
    for who in (STUDENT, OTHER):
        client.post("/v1/ai-daily/points", json={"item_id": card["item_id"]}, headers=who)
        client.post("/v1/ai-daily/reads", json={"date": date}, headers=who)
        client.put("/v1/ai-daily/notifications", json={"enabled": True}, headers=who)
    tid = run_talk(client, card)

    assert client.delete("/v1/ai-research/candidate/cand-1", headers=OTHER).status_code == 403, "not someone else's"
    assert client.delete("/v1/ai-research/candidate/cand-1").status_code == 401
    r = client.delete("/v1/ai-research/candidate/cand-1", headers=STUDENT)
    assert r.status_code == 200
    assert r.json()["removed"]["points"] == 1 and r.json()["removed"]["talks"] == 1 and r.json()["removed"]["observations"] == 1

    assert client.get("/v1/ai-daily/points", headers=STUDENT).json() == []
    assert client.get("/v1/ai-daily/reads", headers=STUDENT).json() == {"days": []}
    assert client.get(f"/v1/ai-daily/talk/{tid}", headers=STUDENT).status_code == 404
    assert client.get("/v1/ai-daily/notifications", headers=STUDENT).json() == {"enabled": False}
    assert client.get("/v1/ai-research/observations?candidate_id=cand-1", headers=STAFF).json() == []
    # The other student is untouched.
    assert len(client.get("/v1/ai-daily/points", headers=OTHER).json()) == 1
    assert client.delete("/v1/ai-research/candidate/cand-2", headers=STAFF).status_code == 200, "staff may erase on request"


def test_health_and_deps(client):
    assert client.get("/health").json()["status"] == "ok"
    deps = client.get("/v1/deps").json()
    assert deps["module"] == "M09"
    assert {dep["module"] for dep in deps["dependencies"]} == {"M04", "M06", "M11", "M13", "M21"}
    assert not any(dep["required"] for dep in deps["dependencies"])


def test_service_module_exposes_ist_math():
    assert service.ist_now(datetime(2026, 12, 11, 20, 0, tzinfo=UTC)).date().isoformat() == "2026-12-12"


def test_reviewed_viva_report_and_revocation(client, monkeypatch):
    from .. import viva
    from ..bank import AIItem

    item = AIItem.model_validate(
        {
            "id": "size",
            "domain": "J",
            "concept_id": "cache",
            "kind": "estimate",
            "stem": "How large is the cache?",
            "round": "F",
            "key_points": [{"text": "Compute the bytes"}],
            "band": "core",
            "estimate": {"value": 20, "unit": "KiB", "tolerance": "exact", "formula": "count times size"},
            "teach_on_fail": "Multiply count by size.",
            "sources": [{"title": "Course notes"}],
            "approved_by": "reviewer-1",
        }
    )
    current = item.model_copy(update={"id": "current", "round": "C", "kind": "current", "estimate": None})
    client.app.state.bank = [item, current]
    sid = "5403d04b-c83d-41fd-ab30-ec437eeb7a91"
    state = {"id": sid, "status": "live", "current_segment": 0, "time_remaining_s": 900, "open_turn_id": "turn"}

    def call(_request, method, endpoint, payload=None):
        if endpoint == "/ai-vivas":
            question = payload["rounds"][0]["questions"][0]
            assert set(question) == {"id", "stem"}
            state["transcript"] = [{"role": "interviewer", "turn_id": "turn", "question_id": question["id"], "text": question["stem"], "segment_index": 0}]
        elif endpoint.endswith("/answer"):
            assert payload["question_turn_id"] == "turn"
            state["transcript"].append({"role": "candidate", "text": payload["text"], "segment_index": 0})
            state["status"] = "ended"
        elif method == "DELETE":
            assert endpoint == f"/ai-vivas/{sid}"
        return state

    monkeypatch.setattr(viva, "call", call)
    path = "/v1/ai-research/sessions"
    response = client.post(path, headers=STUDENT, json={"candidate_id": "cand-1", "minutes": 15})
    assert response.status_code == 200, response.text
    room = f"{path}/{sid}"
    assert client.get(room, headers=OTHER).status_code == 404
    assert client.get(room, headers=STUDENT).json()["question"]["id"] == "turn"
    assert client.get(room + "/report", headers=STUDENT).status_code == 409
    response = client.post(room + "/answer", headers=STUDENT, json={"text": "20 KiB", "question_turn_id": "turn"})
    assert response.json()["status"] == "ended"
    report = client.get(room + "/report", headers=STUDENT).json()
    assert report["sections"][0]["items"][0]["mark"] == "good"
    client.app.state.bank = [item.model_copy(update={"approved_by": None}), current]
    assert client.get(room + "/report", headers=STUDENT).json()["sections"][0]["items"] == []
    assert client.delete("/v1/ai-research/candidate/cand-1", headers=STUDENT).status_code == 200
    assert client.get(room, headers=STUDENT).status_code == 404


def test_the_room_offers_a_hint_only_when_there_is_one_and_keeps_the_question_on_the_page():
    from .. import viva

    turn = {"role": "interviewer", "turn_id": "t1", "question_id": "q", "text": "Why cache keys?", "question_text": "Why cache keys?", "segment_index": 0}
    state = {"id": "s", "status": "live", "current_segment": 0, "time_remaining_s": 60, "open_turn_id": "t1", "transcript": [turn]}
    saved = {"plan": {"lab_name": "Any", "rounds": [{"key": "F", "title": "Fundamentals"}]}, "items": {"q": {"kind": "explain"}}, "project": None}
    assert viva.room({**state, "hint": {"available": False}}, saved)["question"]["hint_available"] is False
    assert viva.room({**state, "hint": {"available": True}}, saved)["question"]["hint_available"] is True
    hint = {**turn, "turn_id": "t2", "text": "Think of the decoding loop.", "probe_move": "hint"}
    question = viva.room({**state, "open_turn_id": "t2", "transcript": [turn, hint]}, saved)["question"]
    assert question["text"] == "Why cache keys?" and question["hint"] == "Think of the decoding loop."


def test_a_typed_talk_is_not_said_to_have_been_spoken(client):
    """ "you spoke for 3 seconds" of a typed answer (21 Dec live run, #138)."""
    card = first_card(client)
    start = client.post("/v1/ai-daily/talk", json={"item_id": card["item_id"]}, headers=STUDENT)
    tid = start.json()["id"]
    client.post(f"/v1/ai-daily/talk/{tid}/answer", json={"text": LONG, "duration_ms": 3000}, headers=STUDENT)
    client.post(f"/v1/ai-daily/talk/{tid}/answer", json={"text": "Because small samples mislead.", "duration_ms": 2000}, headers=STUDENT)
    fb = client.get(f"/v1/ai-daily/talk/{tid}/feedback", headers=STUDENT).json()
    assert fb["duration_s"] == 0, "typed: no length in seconds"
    assert not fb["too_short"], "a typed answer is judged by its words"
