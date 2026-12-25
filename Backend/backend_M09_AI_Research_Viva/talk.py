"""Talk about it: a two-minute spoken practice on a card, scored (spec §6.7, FR-9.12).

The skill trained is talking, not reading: 30 to 60 seconds, informed, with an opinion.
Three checks, each good / warn / unverified:

    accuracy  every claim is checked against the card's source. An invented
              number is the one thing marked down hard. A NAME the source does
              not hold is "unverified", never "wrong" (FR-9.17, Trap 7): we do
              not hold the whole world, so we say what we cannot check.
    clarity   could a listener repeat the point?
    view      did they say what they think, with a reason?

M13 is the scorer in the platform; it is not built here, so these checks are the
deterministic ones (the accuracy check is the same code as the card check) and the
clarity and view checks are plain heuristics. They never produce an overall score:
counts only (ui §3).
"""

from __future__ import annotations

import re

from .briefing.check import Findings, numbers_in, unsupported

MIN_SECONDS = 15
MIN_WORDS = 30

_OPINION = re.compile(r"\b(i think|i believe|i'd|i would|in my view|in my opinion|i'm (?:not )?(?:convinced|sceptical|skeptical)|i suspect|to me)\b", re.I)
_REASON = re.compile(r"\b(because|since|so that|which means|the reason|that is why|that's why|given that|as it)\b", re.I)

GENERIC_FOLLOW_UP = "What would make you doubt it?"


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def sentence_count(text: str) -> int:
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s])


def _whole(mark: str) -> str:
    """`mark` where it stands on its own: the "3" of "3 labs", not the one inside "30B"."""
    return r"(?<![A-Za-z0-9.,])" + re.escape(mark) + r"(?![A-Za-z0-9]|[.,]\d)"


def _is_percent(raw: str) -> bool:
    return raw.rstrip().lower().endswith(("%", "percent"))


def _segments_with_marks(text: str, marks: list[str], mark: str) -> list[dict]:
    """Split `text` around each of `marks`, tagging the marked stretches."""
    if not marks:
        return [{"text": text}]
    pattern = re.compile("(" + "|".join(_whole(m) for m in sorted(marks, key=len, reverse=True)) + ")")
    out = []
    for piece in pattern.split(text):
        if not piece:
            continue
        out.append({"text": piece, "mark": mark} if piece in marks else {"text": piece})
    return out


def _closest_source_sentence(source: str, claim: str) -> str:
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", source) if s]
    return max(sentences, key=lambda s: len(set(s.lower().split()) & set(claim.lower().split())), default=source)


def evaluate(answer: str, source: str, *, duration_s: float, answered_follow_up: bool, spoken: bool = True) -> dict:
    """The checks for one finished practice. Returns the TalkFeedback body (without ids).

    Under 15 seconds or 30 words is too short to check (ui §3). The clock only counts for
    speech: typed text arrives at once when it is pasted or when it is quick, and its
    length in words already says whether there is anything to check.
    """
    words = word_count(answer)
    if (spoken and duration_s < MIN_SECONDS) or words < MIN_WORDS:
        return {
            "too_short": True,
            "verdict": "Say a little more",
            "checks": [],
            "fixed": None,
            "score": None,
            "answered_follow_up": answered_follow_up,
        }

    found: Findings = unsupported(answer, source)
    checks = [_accuracy(answer, source, found), _clarity(answer, words), _view(answer)]
    points = {"good": 3, "unverified": 2, "warn": 1}
    score = {c["key"]: points[c["status"]] for c in checks}
    if found.numbers:
        score["accuracy"] = 0  # an invented number is the one thing marked down hard
    fixed = _fix(answer, found, source) if found.numbers else None
    bad = [c for c in checks if c["status"] == "warn"]
    verdict = "Specific, accurate and opinionated" if not bad and not found.names else ("Mostly there: one thing to fix" if len(bad) <= 1 else "A few things to tighten")
    return {
        "too_short": False,
        "verdict": verdict,
        "checks": checks,
        "fixed": fixed,
        "score": score,
        "answered_follow_up": answered_follow_up,
    }


def _accuracy(answer: str, source: str, found: Findings) -> dict:
    if found.numbers:
        sentence = _closest_source_sentence(source, answer)
        return {
            "key": "accuracy",
            "status": "warn",
            "heading": "A number that isn't in the source",
            "reason": f"You said {', '.join(found.numbers)}, but the source gives no such figure. Say what it does give, or say you are unsure of the number.",
            "compare": {
                "said": _segments_with_marks(answer, found.numbers, "flag"),
                "source": [{"text": sentence, "mark": "match"}],
            },
        }
    if found.comparatives:
        return {
            "key": "accuracy",
            "status": "warn",
            "heading": "A claim the source doesn't make",
            "reason": f"You claimed it is better ({', '.join(found.comparatives)}); the source doesn't say that.",
            "compare": None,
        }
    if found.names:
        return {
            "key": "accuracy",
            "status": "unverified",
            "heading": "Something we can't check",
            "reason": f"You mentioned {', '.join(found.names)}, which the source we hold doesn't cover. We can't check it, so it is not marked wrong.",
            "compare": None,
        }
    return {"key": "accuracy", "status": "good", "heading": "Accurate", "reason": "Every claim matches the source.", "compare": None}


def _clarity(answer: str, words: int) -> dict:
    sentences = sentence_count(answer)
    if words > 170 or sentences < 2:
        reason = (
            "Try two or three sentences: what happened, why it matters, what you think."
            if sentences < 2
            else "That is long for one breath. Cut it to the point a listener could repeat."
        )
        return {"key": "clarity", "status": "warn", "heading": "Could be tighter", "reason": reason, "compare": None}
    return {"key": "clarity", "status": "good", "heading": "Clear", "reason": "A listener could repeat the point.", "compare": None}


def _view(answer: str) -> dict:
    opinion, reason = bool(_OPINION.search(answer)), bool(_REASON.search(answer))
    if opinion and reason:
        return {"key": "view", "status": "good", "heading": "A view, with a reason", "reason": "You said what you think and why.", "compare": None}
    missing = "what you think" if not opinion else "why you think it"
    return {
        "key": "view",
        "status": "warn",
        "heading": "Say " + missing,
        "reason": f"The answer needs {missing}: interviewers want a view they can push on.",
        "compare": None,
    }


def _fix(answer: str, found: Findings, source: str) -> list[dict] | None:
    """The student's own answer with only the unsupported number replaced.

    The replacement is a number the source does give, nearest in size and of the same
    kind: a percentage is only ever replaced by a percentage. If the source has none, the
    number is simply flagged in the compare and there is no fix for it.
    """
    source_numbers = numbers_in(source)
    pieces: list[dict] = []
    remaining = answer
    for raw in found.numbers:
        value = next((v for _, v in numbers_in(raw)), None)
        same_kind = [pair for pair in source_numbers if _is_percent(pair[0]) == _is_percent(raw)]
        at = re.search(_whole(raw), remaining)
        if value is None or not same_kind or at is None:
            continue
        nearest = min(same_kind, key=lambda pair: abs(pair[1] - value))[0]
        if at.start():
            pieces.append({"text": remaining[: at.start()]})
        pieces.append({"text": nearest, "mark": "said"})
        remaining = remaining[at.end() :]
    if not pieces:
        return None
    if remaining:
        pieces.append({"text": remaining})
    return pieces
