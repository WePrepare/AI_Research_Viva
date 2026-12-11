"""Round P keeps Revision 1's evidence rule: every critique cites a span (FR-9.7).

A critique of a student's project ("your evaluation leaks the test set") is only
fair if the student can be shown the words it rests on. So a finding is a claim
plus the exact span of the student's own material that supports it, and a finding
whose span is not in that material is dropped, never shown.

This is the rule, applied to anything a detector or a model proposes. The
detectors of Appendix A (methodology, table anomalies) are not ported yet; when
they are, they emit `Finding`s and pass through `require_spans`.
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
