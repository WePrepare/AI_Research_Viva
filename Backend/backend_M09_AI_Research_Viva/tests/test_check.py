"""FR-9.9: no number, name or comparative a card's source does not contain.

TODO Day 5: "50 hand-made cards, 20 with one invented fact, all 20 dropped."
"""

from __future__ import annotations

import pytest

from ..briefing.check import check_card, names_in, numbers_in, unsupported
from ..briefing.models import CardText

SOURCE = (
    "Halden Labs releases a 30B open-weights reasoning model. Its report says it reaches 61.4% on MathBench "
    "and 48 percent on CodeBench, close to models several times its size, using 2 trillion tokens of training data. "
    "The model outperforms its predecessor Halden-20 on both."
)


def card(**kw) -> CardText:
    base = dict(
        headline="Halden Labs releases a 30B open-weights reasoning model",
        why="The report says it reaches 61.4% on MathBench and 48 percent on CodeBench.",
        ask="What would make you doubt the MathBench result?",
        say="Halden Labs released a 30B model. I think the interesting part is the 2 trillion tokens, because data is the lever.",
    )
    base.update(kw)
    return CardText(**base)


def test_a_faithful_card_passes():
    assert check_card(card(), SOURCE) == []


def test_numbers_match_across_spellings():
    assert {v for _, v in numbers_in("30B")} == {v for _, v in numbers_in("30 billion")} == {v for _, v in numbers_in("30-billion-parameter")}
    assert numbers_in("95%")[0][1] != numbers_in("95")[0][1], "a percentage is not a plain number"


@pytest.mark.parametrize(
    "field,text,expect",
    [
        ("why", "The report says it reaches 71.4% on MathBench.", "71.4"),  # a changed number
        ("why", "It reaches 61.4 on MathBench.", "61.4"),  # 61.4 percent said as a plain 61.4
        ("headline", "Halden Labs releases a 70B reasoning model", "70B"),
        ("say", "Halden Labs released a 30B model trained on 5 trillion tokens.", "5 trillion"),
    ],
)
def test_an_invented_or_altered_number_is_dropped(field, text, expect):
    reasons = check_card(card(**{field: text}), SOURCE)
    assert any(expect in r for r in reasons), reasons


@pytest.mark.parametrize("name", ["Zorvak Labs", "DeepFlux", "Dr Okafor"])
def test_an_invented_name_is_dropped(name):
    reasons = check_card(card(why=f"{name} built the same thing first, per the report."), SOURCE)
    assert any(name.split()[0] in r for r in reasons), reasons


def test_a_comparative_the_source_does_not_make_is_dropped():
    src = "Halden Labs releases a reasoning model. It is open-weights."
    reasons = check_card(
        card(headline="Halden Labs releases a reasoning model", why="It beats every other open model.", ask="Why?", say="Halden Labs released it. I think it is open."),
        src,
    )
    assert any("superiority" in r for r in reasons)
    # ...but the same claim is allowed when the source makes it.
    assert not any("superiority" in r for r in check_card(card(why="It outperforms Halden-20."), SOURCE))


def test_state_of_the_art_needs_the_source_to_say_it():
    reasons = unsupported("This is state of the art.", "A plain result.")
    assert reasons.comparatives == ["state of the art"]


def test_framing_in_the_say_part_is_not_a_fact():
    assert names_in("I think the interesting part is what comes next, because it is cheap.") == []


def test_hyphenated_names_match_their_spaced_source():
    assert unsupported("Mixture-of-Experts models", "A mixture of experts model for Mixture Of Experts").names == []


def _fifty_cards():
    """30 faithful cards and 20 with exactly one invented fact each."""
    sources, faithful = [], []
    for i in range(30):
        org = f"Org{i}x"
        src = f"{org} presents Method{i}, a {20 + i}B model. It reaches {50 + i}% on BenchSet{i} and was trained on {i + 2} billion tokens."
        sources.append(src)
        faithful.append(
            (
                src,
                CardText(
                    headline=f"{org} presents Method{i}",
                    why=f"{org} presents Method{i}, a {20 + i}B model. It reaches {50 + i}% on BenchSet{i}.",
                    ask=f"What would make you doubt the BenchSet{i} result?",
                    say=f"{org} presented Method{i}. I think the interesting part is the {i + 2} billion tokens, because data matters.",
                ),
            )
        )
    broken = []
    for i in range(20):
        src, good = faithful[i]
        kind = i % 3
        if kind == 0:  # a changed number
            bad = good.model_copy(update={"why": good.why.replace(f"{50 + i}%", f"{80 + i}%")})
        elif kind == 1:  # an invented name
            bad = good.model_copy(update={"why": good.why + f" Rivalcorp{i} had tried it before."})
        else:  # an unsupported comparative
            bad = good.model_copy(update={"why": good.why + " It beats everything else."})
        broken.append((src, bad))
    return faithful, broken


def test_fifty_cards_twenty_with_one_invented_fact_all_twenty_dropped():
    faithful, broken = _fifty_cards()
    assert len(faithful) + 0 == 30 and len(broken) == 20
    passed = [c for src, c in faithful if not check_card(c, src)]
    dropped = [c for src, c in broken if check_card(c, src)]
    assert len(dropped) == 20, "every card with one invented fact is dropped"
    assert len(passed) == 30, "no faithful card is lost to a false alarm"
