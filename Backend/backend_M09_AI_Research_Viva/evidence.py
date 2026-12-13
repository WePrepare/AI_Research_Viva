"""Round P keeps Revision 1's evidence rule: every critique cites a span (FR-9.7).

A critique of a student's project ("your evaluation leaks the test set") is only
fair if the student can be shown the words it rests on. So a finding is a claim
plus the exact span of the student's own material that supports it, and a finding
whose span is not in that material is dropped, never shown.

Every detector emits a `Finding` and passes through `require_spans`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    claim: str
    #: The words, copied from the student's material, the claim rests on.
    span: str
    source: str = "project"  # which file or section the span is from


@dataclass(frozen=True)
class Cited:
    finding: Finding
    start: int
    end: int
    line: int


def _squash(text: str) -> tuple[str, list[int]]:
    """Lower-cased text with runs of space collapsed, and each character's original index."""
    out: list[str] = []
    index: list[int] = []
    last_space = True
    for i, ch in enumerate(text):
        if ch.isspace():
            if not last_space:
                out.append(" ")
                index.append(i)
            last_space = True
        else:
            out.append(ch.lower())
            index.append(i)
            last_space = False
    return "".join(out), index


def locate(span: str, material: str) -> tuple[int, int] | None:
    """Where `span` sits in `material`, ignoring case and whitespace differences."""
    needle, _ = _squash(span.strip())
    if len(needle) < 8:  # a few words, not a letter or a stop-word, can carry a critique
        return None
    haystack, index = _squash(material)
    at = haystack.find(needle)
    if at < 0:
        return None
    return index[at], index[at + len(needle) - 1] + 1


def require_spans(findings: list[Finding], material: dict[str, str] | str) -> tuple[list[Cited], list[Finding]]:
    """Split findings into those with a real span (kept, with where) and those without (dropped)."""
    sources = {"project": material} if isinstance(material, str) else material
    kept: list[Cited] = []
    dropped: list[Finding] = []
    for finding in findings:
        text = sources.get(finding.source)
        found = locate(finding.span, text) if text is not None else None
        if found is None or not finding.claim.strip():
            dropped.append(finding)
            continue
        start, end = found
        kept.append(Cited(finding, start, end, line=text.count("\n", 0, start) + 1))  # type: ignore[union-attr]
    return kept, dropped


def clean_span(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# Match explicit descriptions of a method. Missing details alone cannot
# establish how an experiment was conducted.
_METHODS = (
    (
        r"\b(?:evaluated|tested) (?:the model )?on (?:the )?(?:same |our )?training (?:set|data)\b",
        "Use a held-out evaluation set",
        "The description says the model was evaluated on its training data.",
    ),
    (
        r"\b(?:fit|fitted) (?:the |our )?(?:scaler|tokenizer|vocabulary) on (?:the )?(?:full|entire) dataset before splitting\b",
        "Fit preprocessing after the split",
        "Fitting preprocessing on the full dataset can leak held-out information.",
    ),
    (
        r"\b(?:evaluated|tested) (?:on )?(?:the )?(?:same |our )?(?:fine-tuning|training) prompts\b",
        "Evaluate on held-out prompts",
        "Reusing training prompts cannot measure generalization to unseen prompts.",
    ),
    (
        r"\b(?:fine-tuned|fine-tuning ran) (?:the model )?(?:with|using) (?:a single|one) seed\b",
        "Check variation across seeds",
        "A single fine-tuning seed gives no estimate of run-to-run variation.",
    ),
    (
        r"\b(?:evaluated|compared) (?:the |our )?(?:RAG system|fine-tuned model) without (?:a |the )?(?:baseline|base model)\b",
        "Add a baseline comparison",
        "The stated comparison does not isolate the improvement from the proposed change.",
    ),
    (
        r"\b(?:used|relied on) (?:an? )?LLM(?:-as-a-judge| judge) without (?:any )?human (?:agreement|validation|labels)\b",
        "Check the judge against human ratings",
        "The described judge was not checked against human judgments.",
    ),
)


def project_notes(description: str) -> list[dict]:
    proposals = []
    titles = {}
    for expression, title, claim in _METHODS:
        match = re.search(expression, description, re.IGNORECASE)
        if match and not re.search(r"\b(?:never|not|didn't)\s*$", description[max(0, match.start() - 20) : match.start()], re.IGNORECASE):
            finding = Finding(claim=claim, span=match[0])
            proposals.append(finding)
            titles[finding] = title
    cited, _ = require_spans(proposals, description)
    return [
        {
            "mark": "warn",
            "title": titles[note.finding],
            "body": note.finding.claim,
            "explain": {"label": f"Project description, line {note.line}", "text": description[note.start : note.end]},
        }
        for note in cited
    ]
