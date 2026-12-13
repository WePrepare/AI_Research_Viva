"""AC-9.2: no viva round without a human-approved, unexpired question; no score without a recheck.

Every approval here is a disposable fixture ("test-reviewer" on synthetic items built in this file).
Nothing reads review/question-bank-draft.json, and nothing here approves a real draft item.
"""

from __future__ import annotations

from datetime import UTC, date, datetime

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from .. import bank, evidence, planner, viva
from ..app import create_app
from ..bank import AIItem
from ..review_bank import publish

STUDENT = {"X-Role": "student", "X-Candidate-Id": "cand-1"}
SID = "5403d04b-c83d-41fd-ab30-ec437eeb7a91"
PATH = "/v1/ai-research/sessions"


def make(item_id: str, round_key: str = "F", **kw) -> AIItem:
    base = {
        "id": item_id,
        "domain": "J",
        "concept_id": f"concept.{item_id}",
        "kind": "estimate" if round_key == "F" else "current" if round_key == "C" else "explain",
        "stem": f"Disposable question {item_id}?",
        "round": round_key,
        "key_points": [{"text": "Compute the bytes"}],
        "band": "core",
        "teach_on_fail": "Multiply count by size.",
        "sources": [{"title": "Disposable fixture"}],
        "approved_by": "test-reviewer",
    }
    if round_key == "F":
        base["estimate"] = {"value": 20, "unit": "KiB", "tolerance": "exact", "formula": "count times size"}
    base.update(kw)
    return AIItem.model_validate(base)


def plan_for(lab: str = "general", minutes: int = 30) -> dict:
    return planner.plan(lab, minutes)


# ── Today is the IST day ─────────────────────────────────────────────────────


def test_expiry_is_judged_on_the_ist_calendar_day():
    # 19:00 UTC on 12 Dec is 00:30 IST on 13 Dec.
    assert bank.today_ist(datetime(2026, 12, 12, 19, 0, tzinfo=UTC)) == date(2026, 12, 13)
    assert bank.today_ist(datetime(2026, 12, 12, 18, 29, tzinfo=UTC)) == date(2026, 12, 12)
    item = make("dated", shelf_life="dated", expires_on=date(2026, 12, 13))
    assert bank.active([item], bank.today_ist(datetime(2026, 12, 12, 19, 0, tzinfo=UTC))) == []
    assert bank.active([item], bank.today_ist(datetime(2026, 12, 12, 18, 29, tzinfo=UTC))) == [item]


# ── prepare() enforces the gate itself ───────────────────────────────────────


def test_prepare_never_selects_a_draft_an_expired_item_or_a_blank_approval():
    today = date(2026, 12, 12)
    good = make("good")
    # Samsung's plan is P, F, D. The F round also holds a draft, a blank approval and an expired item.
    pool = [
        make("draft", approved_by=None),
        make("blank", approved_by="   "),
        make("old", shelf_life="dated", expires_on=date(2026, 12, 12)),
        good,
        make("p1", "P"),
        make("d1", "D"),
    ]
    _rounds, selected = viva.prepare(pool, plan_for("samsung-rd"), today=today)
    assert {raw["id"] for raw in selected.values()} == {"good", "p1", "d1"}


@pytest.mark.parametrize(
    "pool",
    [
        [make("draft", approved_by=None)],
        [make("blank", approved_by="")],
        [make("old", shelf_life="dated", expires_on=date(2026, 12, 11))],
        [],
    ],
)
def test_a_round_with_no_approved_unexpired_question_blocks_the_whole_viva(pool):
    with pytest.raises(HTTPException) as refused:
        viva.prepare(pool, plan_for(), today=date(2026, 12, 12))
    assert refused.value.status_code == 409


def test_every_planned_round_needs_its_own_question():
    # The general plan is F, C, P. An approved F question alone is not enough.
    with pytest.raises(HTTPException) as refused:
        viva.prepare([make("f-only")], plan_for("general"), today=date(2026, 12, 12))
    assert refused.value.status_code == 409
    assert "approved question" in refused.value.detail
    rounds, selected = viva.prepare([make("f1"), make("c1", "C"), make("p1", "P")], plan_for("general"), today=date(2026, 12, 12))
    assert [r["title"] for r in rounds] == [seg["title"] for seg in plan_for("general")["rounds"]]
    assert all(r["questions"] for r in rounds) and len(selected) == 3


# ── Through the API, with a fake M06 that records whether it was ever called ─


@pytest.fixture()
def app_client(tmp_path, monkeypatch):
    calls: list[tuple[str, str]] = []
    state = {"id": SID, "status": "live", "current_segment": 0, "time_remaining_s": 900, "open_turn_id": "turn"}

    def call(_request, method, endpoint, payload=None):
        calls.append((method, endpoint))
        if endpoint == "/ai-vivas":
            q = payload["rounds"][0]["questions"][0]
            state["transcript"] = [{"role": "interviewer", "turn_id": "turn", "question_id": q["id"], "text": q["stem"], "segment_index": 0}]
        elif endpoint.endswith("/answer"):
            state["transcript"].append({"role": "candidate", "text": payload["text"], "segment_index": 0})
            state["status"] = "ended"
        return state

    monkeypatch.setattr(viva, "call", call)
    with TestClient(create_app(data_dir=tmp_path)) as client:
        client.calls, client.state = calls, state
        yield client


def start(client, minutes=15):
    return client.post(PATH, headers=STUDENT, json={"candidate_id": "cand-1", "minutes": minutes})


def test_a_missing_round_means_m06_is_never_contacted(app_client):
    app_client.app.state.bank = [make("f1")]  # general 15 min plans F and C; nothing approved for C
    assert start(app_client).status_code == 409
    assert app_client.calls == [], "no interview session may be created for a viva that cannot be fully planned"


def test_an_item_that_expired_by_ist_morning_does_not_start_a_viva(app_client, monkeypatch):
    # 19:00 UTC on 12 Dec is already 13 Dec in India: an item expiring on the 13th is gone.
    monkeypatch.setattr(bank, "utc_now", lambda: datetime(2026, 12, 12, 19, 0, tzinfo=UTC))
    app_client.app.state.bank = [
        make("f1", shelf_life="dated", expires_on=date(2026, 12, 13)),
        make("c1", "C"),
    ]
    assert start(app_client).status_code == 409
    assert app_client.calls == []


def run_to_report(client, answer="20 KiB", **f1_extra):
    client.app.state.bank = [make("f1", **f1_extra), make("c1", "C")]
    assert start(client).status_code == 200
    room = f"{PATH}/{SID}"
    client.post(room + "/answer", headers=STUDENT, json={"text": answer, "question_turn_id": "turn"})
    return room


def verified(client, room) -> list:
    return client.get(room + "/report", headers=STUDENT).json()["sections"][0]["items"]


def test_the_report_shows_a_verified_result_only_while_the_item_is_approved_and_unexpired(app_client, monkeypatch):
    room = run_to_report(app_client)
    assert verified(app_client, room)[0]["mark"] == "good"
    f1, c1 = app_client.app.state.bank

    # Approval withdrawn after the session: no verifier result, and the observation goes too.
    app_client.app.state.bank = [f1.model_copy(update={"approved_by": None}), c1]
    assert verified(app_client, room) == []
    assert app_client.get("/v1/ai-research/observations", headers={"X-Role": "staff", "X-Candidate-Id": "s"}).json() == []

    # Approved again: it comes back.
    app_client.app.state.bank = [f1, c1]
    assert verified(app_client, room)[0]["mark"] == "good"


def test_the_report_hides_a_verified_result_once_the_item_has_expired(app_client, monkeypatch):
    # Started and answered the day before it expires...
    monkeypatch.setattr(bank, "utc_now", lambda: datetime(2026, 12, 12, 1, 0, tzinfo=UTC))
    room = run_to_report(app_client, shelf_life="dated", expires_on=date(2026, 12, 13))
    assert verified(app_client, room)[0]["mark"] == "good"
    # ...and read after it has expired in India (00:30 IST on the 13th is still the 12th in UTC).
    monkeypatch.setattr(bank, "utc_now", lambda: datetime(2026, 12, 12, 19, 0, tzinfo=UTC))
    assert verified(app_client, room) == []
    assert app_client.get("/v1/ai-research/observations", headers={"X-Role": "staff", "X-Candidate-Id": "s"}).json() == []


def test_an_item_edited_after_the_session_is_not_scored_against_its_old_target(app_client):
    room = run_to_report(app_client)
    f1, c1 = app_client.app.state.bank
    edited = f1.model_copy(update={"estimate": f1.estimate.model_copy(update={"value": 99})})
    app_client.app.state.bank = [edited, c1]
    assert verified(app_client, room) == []


def test_a_whitespace_approval_never_scores(app_client):
    room = run_to_report(app_client)
    f1, c1 = app_client.app.state.bank
    app_client.app.state.bank = [f1.model_copy(update={"approved_by": " \t"}), c1]
    assert verified(app_client, room) == []


def test_in_room_working_is_checked_only_for_an_approved_item(app_client):
    app_client.app.state.bank = [make("f1"), make("c1", "C")]
    assert start(app_client).status_code == 200
    room = f"{PATH}/{SID}"
    shown = app_client.post(room + "/working", headers=STUDENT, json={"lines": ["20 KiB"]}).json()
    assert "checked" in shown["working"][-1]
    f1, c1 = app_client.app.state.bank
    app_client.app.state.bank = [f1.model_copy(update={"approved_by": None}), c1]
    shown = app_client.post(room + "/working", headers=STUDENT, json={"lines": ["20 KiB"]}).json()
    assert "checked" not in shown["working"][-1]


def test_unapproved_answers_are_recorded_without_a_score(app_client):
    room = run_to_report(app_client)
    f1, c1 = app_client.app.state.bank
    app_client.app.state.bank = [f1.model_copy(update={"approved_by": None}), c1]
    other = app_client.get(room + "/report", headers=STUDENT).json()["sections"][1]["items"]
    assert other and other[0]["mark"] == "recorded"
    assert "No verified assessment" in other[0]["body"]


def test_only_the_reviewed_revision_can_be_published(tmp_path):
    draft = make("draft", approved_by=None)
    reviewed = bank.revision(draft)
    changed = draft.model_copy(update={"stem": "A changed question"})
    with pytest.raises(ValueError, match="exact draft revision"):
        publish(changed, tmp_path, "fixture-reviewer", reviewed)
    assert not bank.load_bank(tmp_path)
    publish(draft, tmp_path, "fixture-reviewer", reviewed)
    (approved,) = bank.load_bank(tmp_path)
    assert approved.approved_by == "fixture-reviewer"
    assert bank.revision(approved) == reviewed
    with pytest.raises(ValueError, match="already contains"):
        publish(draft, tmp_path, "fixture-reviewer", reviewed)


def test_report_requests_the_reviewed_m13_package_and_shows_evidenced_feedback(app_client, monkeypatch):
    monkeypatch.setenv("M09_M13_SERVICE_KEY", "fixture-key")
    monkeypatch.setenv("M13_BASE_URL", "http://evaluation.test")
    monkeypatch.setitem(STUDENT, "X-Candidate-Id", "aa079828-d50c-4046-b598-9a366b650d3e")
    item = make("f1", kind="explain", estimate=None)
    app_client.app.state.bank = [item, make("c1", "C")]
    started = app_client.post(PATH, headers=STUDENT, json={"candidate_id": STUDENT["X-Candidate-Id"], "minutes": 15})
    assert started.status_code == 200
    room = f"{PATH}/{SID}"
    app_client.post(room + "/answer", headers=STUDENT, json={"text": "Compute the bytes from the element sizes.", "question_turn_id": "turn"})
    calls = []

    def evaluate(url, *, headers, json, timeout):
        calls.append(json)
        package_url = f"/v1/ai-research/scoring-packages/{json['question_id']}"
        assert app_client.get(package_url, headers=STUDENT).status_code == 403
        package = app_client.get(package_url, headers=headers)
        assert package.status_code == 200
        assert package.json()["key_points"][0]["statement"] == "Compute the bytes"
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"status": "complete", "aggregated": [{"reasoning": "Explained the sizing calculation.", "evidence": [{"start": 0, "end": 17}]}]},
        )

    monkeypatch.setattr(viva.httpx, "post", evaluate)
    report = app_client.get(room + "/report", headers=STUDENT).json()
    assert report["sections"][1]["items"][0]["body"] == "Explained the sizing calculation."
    app_client.get(room + "/report", headers=STUDENT)
    assert calls[0]["turn_id"] == calls[1]["turn_id"]
    app_client.app.state.bank = [item.model_copy(update={"stem": "Edited"}), make("c1", "C")]
    report = app_client.get(room + "/report", headers=STUDENT).json()
    assert "No verified assessment" in report["sections"][1]["items"][0]["body"]
    assert len(calls) == 2


def test_project_feedback_quotes_the_selected_description():
    notes = evidence.project_notes("We tried several models.\nWe fine-tuned the model with one seed.")
    assert notes[0]["explain"] == {
        "label": "Project description, line 2",
        "text": "fine-tuned the model with one seed",
    }
    assert evidence.project_notes("We did not evaluate on the training set.") == []
