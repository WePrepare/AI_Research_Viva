"""Labs (FR-9.1), the planner (FR-9.5), shelf life (FR-9.4), verify-then-score (FR-9.6),
the evidence rule (FR-9.7) and the talk checks (FR-9.12, FR-9.17)."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from .. import bank, evidence, labs, planner, talk, verify

# ── Labs ─────────────────────────────────────────────────────────────────────


def test_ten_profiles_with_normalised_weights_and_cited_evidence():
    assert len(labs.LABS) == 10 and len({lab.id for lab in labs.LABS}) == 10
    for lab in labs.LABS:
        assert abs(sum(lab.weights().values()) - 1) < 0.01, lab.id
        assert all(e.source_url and e.grade in "ABC" and e.seen_on for e in lab.evidence), lab.id


def test_weights_follow_the_spec_order():
    ibm = labs.get_lab("ibm-research-india")
    w = ibm.weights()
    assert list(w) == ["E", "C", "I", "G", "L"] and w["E"] > w["C"] > w["L"]
    assert set(labs.get_lab("general").weights()) == set("ABCDEFGK")


def test_a_grade_c_only_profile_says_few_sources_and_a_grade_a_one_does_not():
    assert labs.get_lab("samsung-rd").few_sources and labs.get_lab("campus-lab").few_sources
    assert not labs.get_lab("ibm-research-india").few_sources


def test_the_public_part_never_shows_weights_rounds_or_what_a_lab_asks():
    shown = labs.public(labs.get_lab("bosch-cai"))
    assert set(shown) == {"id", "name", "kind_label", "areas", "link", "few_sources", "featured"}
    assert "asks" not in str(shown).lower()


# ── The planner ──────────────────────────────────────────────────────────────


@pytest.mark.parametrize("lab", [lab.id for lab in labs.LABS])
@pytest.mark.parametrize("minutes", [15, 30, 45])
def test_every_plan_sums_to_the_session_length(lab, minutes):
    p = planner.plan(lab, minutes)
    assert sum(r["minutes"] for r in p["rounds"]) == minutes and all(r["minutes"] >= 1 for r in p["rounds"])


def test_the_30_minute_plans_are_the_spec_table():
    keys = lambda lab: [(r["key"], r["minutes"]) for r in planner.plan(lab, 30)["rounds"]]  # noqa: E731
    assert keys("ibm-research-india") == [("P", 10), ("F", 8), ("R", 8), ("L", 4)]
    assert keys("cognizant-ai-lab") == [("F", 8), ("D", 12), ("C", 6), ("L", 4)]
    assert keys("samsung-rd") == [("P", 10), ("F", 8), ("D", 12)]
    assert keys("indic-ai") == [("P", 8), ("F", 10), ("R", 8), ("C", 4)]
    assert keys("general") == [("F", 12), ("C", 6), ("P", 12)]


def test_no_project_asks_for_a_description_and_unknowns_are_refused():
    p = planner.plan("general", 30, has_project=False)
    assert next(r for r in p["rounds"] if r["key"] == "P")["needs_project"] is True
    assert planner.plan("nowhere", 30) is None and planner.plan("general", 20) is None


# ── Shelf life ───────────────────────────────────────────────────────────────


def _item(**kw):
    base = dict(
        id="i1",
        domain="C",
        concept_id="llm.kv-cache",
        kind="explain",
        stem="Why cache keys and values?",
        key_points=[bank.KeyPoint(text="Avoids recomputation")],
        band="core",
        teach_on_fail="It saves work.",
        sources=[bank.SourceRef(title="A textbook chapter")],
        approved_by="reviewer-1",
    )
    base.update(kw)
    return bank.AIItem(**base)


def test_a_dated_item_must_say_when_it_expires_and_evergreen_must_not():
    with pytest.raises(ValidationError):
        _item(shelf_life="dated")
    with pytest.raises(ValidationError):
        _item(expires_on=date(2027, 1, 1))
    assert _item(shelf_life="dated", expires_on=date(2027, 1, 1)).expires_on


def test_dated_items_expire_automatically_and_are_not_drawn():
    keep, old = _item(id="a"), _item(id="b", shelf_life="dated", expires_on=date(2026, 12, 11))
    assert bank.is_expired(old, date(2026, 12, 11)) and not bank.is_expired(old, date(2026, 12, 10))
    assert [i.id for i in bank.active([keep, old], date(2026, 12, 12))] == ["a"]
    assert [i.id for i in bank.active([keep, old], date(2026, 12, 1))] == ["a", "b"]


def test_an_unapproved_item_is_never_scored():
    draft = _item(approved_by=None)
    assert not bank.scorable(draft) and bank.active([draft], date(2026, 12, 11)) == []


def test_every_item_cites_a_source_and_typed_targets_are_required():
    with pytest.raises(ValidationError):
        _item(sources=[])
    with pytest.raises(ValidationError):
        _item(kind="estimate")
    with pytest.raises(ValidationError):
        _item(kind="derive")


# ── Verify-then-score ────────────────────────────────────────────────────────

KV = dict(value=128, unit="KiB", formula="2 x layers x heads x dim x bytes")


@pytest.mark.parametrize(
    "answer,tolerance,ok",
    [
        ("128 KiB", "exact", True),
        ("131072 bytes", "exact", True),  # unit conversion
        ("0.125 MiB", "exact", True),
        ("128 KB", "exact", False),  # KB is not KiB
        ("140 KiB", "10pct", True),
        ("150 KiB", "10pct", False),
        ("200 KiB", "2x", True),
        ("300 KiB", "2x", False),
        ("350 KiB", "order", True),
        ("500 KiB", "order", False),
    ],
)
def test_estimates_are_converted_and_held_to_their_tolerance_band(answer, tolerance, ok):
    v = verify.verify_estimate(answer, **KV, tolerance=tolerance)
    assert v.ok is ok, v
    assert v.formula == KV["formula"], "the formula is shown in feedback"


def test_estimates_read_scale_words_and_catch_the_wrong_kind_of_quantity():
    assert verify.verify_estimate("7B params", value=7e9, unit="params", tolerance="exact", formula="f").ok
    assert verify.verify_estimate("2 trillion tokens", value=2e12, unit="tokens", tolerance="10pct", formula="f").ok
    assert verify.verify_estimate("3 TFLOPs", value=3e12, unit="FLOPs", tolerance="10pct", formula="f").ok
    wrong = verify.verify_estimate("5 seconds", **KV, tolerance="2x")
    assert wrong.ok is False and "seconds" in wrong.reason
    unreadable = verify.verify_estimate("a lot", **KV, tolerance="2x")
    assert unreadable.ok is None, "unreadable is not the same as wrong"


@pytest.mark.parametrize(
    "claim,ok",
    [
        ("x**2 + 2*x + 1", True),
        ("(x + 1)^2", True),
        ("y = x^2 + 2x + 1", True),  # the right side of an equation
        ("x^2 + 2*x + 2", False),
    ],
)
def test_derivations_are_checked_symbolically(claim, ok):
    assert verify.verify_derivation(claim, target="(x+1)**2", symbols=["x"]).ok is ok


def test_a_softmax_gradient_style_identity_is_recognised():
    v = verify.verify_derivation("exp(x)/(1+exp(x))", target="1/(1+exp(-x))", symbols=["x"])
    assert v.ok is True


@pytest.mark.parametrize(
    "claim",
    ["__import__('os').system('echo hi')", "x.__class__", "open('f')", "x; y", "[x for x in range(9)]", "a" * 500, "lambda: 1"],
)
def test_student_input_that_is_not_plain_algebra_is_never_evaluated(claim):
    v = verify.verify_derivation(claim, target="x", symbols=["x"])
    assert v.ok is None, "refused, not run"


# ── The evidence rule ────────────────────────────────────────────────────────

PROJECT = """def evaluate(model, data):
    scaler.fit(test_x)   # fit on everything
    return model.score(test_x, test_y)
"""


def test_a_critique_without_a_real_span_is_dropped_and_with_one_is_located():
    good = evidence.Finding("The scaler is fitted on the test set.", "scaler.fit(test_x)")
    spaced = evidence.Finding("Same, reformatted.", "scaler.fit(test_x)   # FIT on everything")
    invented = evidence.Finding("You never used cross-validation.", "cross_val_score(model, X, y)")
    tiny = evidence.Finding("Vague.", "fit")
    kept, dropped = evidence.require_spans([good, spaced, invented, tiny], PROJECT)
    assert [c.finding for c in kept] == [good, spaced]
    assert dropped == [invented, tiny]
    start, end = kept[0].start, kept[0].end
    assert PROJECT[start:end] == "scaler.fit(test_x)" and kept[0].line == 2


def test_a_finding_citing_a_file_we_do_not_hold_is_dropped():
    f = evidence.Finding("Bad split.", "train_test_split(x)", source="split.py")
    assert evidence.require_spans([f], {"project": PROJECT})[0] == []


# ── Talk about it ────────────────────────────────────────────────────────────

SOURCE = (
    "Halden Labs releases a 30B open-weights reasoning model. Its report says gains come from reinforcement learning on checkable answers, reaching 61.4% on MathBench."
)
GOOD = (
    "Halden released a 30 billion parameter reasoning model. I think the interesting part is that the gains come from "
    "reinforcement learning on checkable answers, because that is cheap to verify. It reaches 61.4% on MathBench, "
    "which is decent for its size. I would want to see whether that holds on problems it was not trained near."
)


def _eval(text, seconds=45):
    return talk.evaluate(text, SOURCE, duration_s=seconds, answered_follow_up=True)


def test_a_short_answer_gets_no_checks():
    r = _eval("It is a big model.", seconds=5)
    assert r["too_short"] and r["checks"] == [] and r["score"] is None


def test_typed_answers_are_judged_on_length_not_on_how_fast_they_arrived():
    typed = talk.evaluate(GOOD, SOURCE, duration_s=0.2, answered_follow_up=True, spoken=False)
    assert not typed["too_short"] and typed["score"] is not None
    spoken = talk.evaluate(GOOD, SOURCE, duration_s=0.2, answered_follow_up=True, spoken=True)
    assert spoken["too_short"]
    assert talk.evaluate("Too few words.", SOURCE, duration_s=60, answered_follow_up=False, spoken=False)["too_short"]


def test_a_good_answer_is_good_on_all_three_and_has_counts_not_a_total():
    r = _eval(GOOD)
    assert [c["status"] for c in r["checks"]] == ["good", "good", "good"], r["checks"]
    assert r["score"] == {"accuracy": 3, "clarity": 3, "view": 3} and r["fixed"] is None


def test_an_invented_number_is_marked_down_hard_and_the_fix_changes_only_the_number():
    r = _eval(GOOD.replace("61.4%", "81.4%"))
    acc = r["checks"][0]
    assert acc["status"] == "warn" and r["score"]["accuracy"] == 0
    assert any(s.get("mark") == "flag" and s["text"] == "81.4%" for s in acc["compare"]["said"])
    assert "".join(s["text"] for s in r["fixed"]).replace("61.4%", "81.4%") == GOOD.replace("61.4%", "81.4%").replace("61.4%", "81.4%") or any(
        s.get("mark") == "said" and "61.4" in s["text"] for s in r["fixed"]
    )


def test_the_fix_never_swaps_a_percentage_for_a_count_or_a_digit_inside_another_number():
    source = "Halden 30B is a model. It was trained on 2,048 GPUs with 30B parameters."
    r = talk.evaluate(GOOD.replace("61.4%", "81.4%"), source, duration_s=45, answered_follow_up=True)
    assert "81.4%" in r["checks"][0]["reason"]
    assert not any("2,048" in s["text"] for s in r["fixed"] or [])
    fixed = talk._fix("The 30B model came from 3 labs.", talk.Findings(numbers=["3"]), "It has 30B parameters and 2 labs.")
    assert "".join(s["text"] for s in fixed) == "The 30B model came from 2 labs."
    marked = talk._segments_with_marks("The 30B model came from 3 labs.", ["3"], "flag")
    assert [s["text"] for s in marked if s.get("mark")] == ["3"] and marked[0]["text"] == "The 30B model came from "


def test_a_plan_promises_only_what_a_viva_does():
    text = " ".join(r["detail"] for lab in labs.LABS for r in planner.plan(lab.id, 30)["rounds"]).lower()
    for promise in ("resume", "weakest", "one of three", "saved talking points"):
        assert promise not in text


def test_a_claim_about_a_source_we_do_not_hold_is_unverified_never_wrong():
    r = _eval(GOOD + " I also read that Zorvak Systems did the same thing last year.")
    acc = r["checks"][0]
    assert acc["status"] == "unverified" and "not marked wrong" in acc["reason"]
    assert r["score"]["accuracy"] == 2


def test_an_answer_with_no_view_is_told_what_is_missing():
    r = _eval(
        "Halden released a model. It reaches 61.4% on MathBench. The gains come from reinforcement learning on checkable "
        "answers. It has thirty billion parameters. The report was published recently. It is open weights."
    )
    view = r["checks"][2]
    assert view["status"] == "warn" and "what you think" in view["heading"].lower()
