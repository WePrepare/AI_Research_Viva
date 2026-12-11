"""Normalise, dedupe, classify, score and pick (spec §6.3 and §6.4; FR-9.10)."""

from __future__ import annotations

import math
import re
import statistics
from collections.abc import Iterable, Sequence
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from .models import Candidate, Features

#: Spec §6.4. A starting point: the monthly re-fit (weights.py) proposes changes.
DEFAULT_WEIGHTS: dict[str, float] = {
    "authority": 0.25,
    "community": 0.25,
    "novelty": 0.20,
    "student_value": 0.15,
    "india": 0.10,
    "code_available": 0.05,
}

MAX_PICKS = 10
MAX_PAPERS = 4
MIN_RELEASES = 2
MIN_DOMAINS = 4
MAX_AGE = timedelta(hours=72)
TITLE_SIMILARITY = 0.9

_TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "source", "fbclid", "gclid"}


# ── Normalise and dedupe ─────────────────────────────────────────────────────


def canonical_url(url: str) -> str:
    """Lower-case host, no tracking parameters, no fragment, no trailing slash."""
    parts = urlparse(url.strip())
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query) if k.lower() not in _TRACKING])
    host = parts.netloc.lower().removeprefix("www.")
    path = re.sub(r"/+$", "", parts.path) or "/"
    # arXiv: the abstract, the PDF and every version are one paper.
    match = re.search(r"/(?:abs|pdf)/(\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?$", path)
    if host.endswith("arxiv.org") and match:
        return f"https://arxiv.org/abs/{match.group(1)}"
    return urlunparse(("https", host, path, "", query, ""))


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9 ]+", "", title.lower().replace("-", " ")).strip()


def _merge(keep: Candidate, other: Candidate) -> Candidate:
    """Two reports of one thing: the signals add up, the fuller abstract wins."""
    keep.hf_upvotes = max(keep.hf_upvotes, other.hf_upvotes)
    keep.hn_points = max(keep.hn_points, other.hn_points)
    keep.code_available = keep.code_available or other.code_available
    keep.india = keep.india or other.india
    if len(other.abstract) > len(keep.abstract):
        keep.abstract = other.abstract
    if other.authority > keep.authority:
        keep.authority, keep.org = other.authority, other.org or keep.org
    keep.org = keep.org or other.org
    return keep


def dedupe(candidates: Iterable[Candidate]) -> list[Candidate]:
    """Same arXiv id, same canonical URL, or title similarity above 0.9: one item."""
    kept: list[Candidate] = []
    kept_titles: list[str] = []
    by_id: dict[str, Candidate] = {}
    by_url: dict[str, Candidate] = {}
    for raw in candidates:
        cand = raw.model_copy(deep=True)
        cand.url = canonical_url(cand.url)
        twin = by_id.get(cand.id) or by_url.get(cand.url)
        if twin is None:
            title = _norm_title(cand.title)
            for other, other_title in zip(kept, kept_titles, strict=True):
                # Cheap upper bounds first: ratio() is slow and most pairs are nowhere near.
                matcher = SequenceMatcher(None, title, other_title)
                if matcher.real_quick_ratio() > TITLE_SIMILARITY and matcher.quick_ratio() > TITLE_SIMILARITY and matcher.ratio() > TITLE_SIMILARITY:
                    twin = other
                    break
        if twin is not None:
            _merge(twin, cand)
            continue
        kept.append(cand)
        kept_titles.append(_norm_title(cand.title))
        by_id[cand.id] = cand
        by_url[cand.url] = cand
    return kept


# ── Classify ─────────────────────────────────────────────────────────────────

#: A keyword prior for the twelve domains (spec §6.3). A small model may refine
#: the ambiguous ones later; a candidate nothing matches is "other", kept but low.
_DOMAIN_WORDS: dict[str, tuple[str, ...]] = {
    "L": ("indic", "indian language", "hindi", "tamil", "telugu", "bengali", "multilingual", "sovereign", "bharat", "sarvam"),
    "G": ("agent", "agentic", "tool use", "tool-use", "multi-agent", "mcp", "rag ", "retrieval-augmented", "orchestrat"),
    "I": (
        "safety",
        "robust",
        "adversarial",
        "jailbreak",
        "bias",
        "fairness",
        "privacy",
        "interpretab",
        "explainab",
        "alignment audit",
        "trustworthy",
        "responsible",
        "hallucinat",
    ),
    "D": ("rlhf", "post-training", "post training", "preference", "instruction tuning", "fine-tun", "dpo", "reward model", "alignment"),
    "F": ("reinforcement learning", "policy gradient", "reward", "rl "),
    "J": ("quantiz", "distill", "on-device", "edge", "pruning", "latency", "inference cost", "serving", "efficient"),
    "H": ("vision", "image", "video", "multimodal", "visual", "segmentation", "diffusion model for images"),
    "E": ("diffusion", "generative", "gan ", "image generation", "text-to-image", "autoencoder"),
    "C": ("llm", "language model", "pretrain", "pre-train", "tokeniz", "context window", "reasoning model", "open-weights", "open weights", "scaling law"),
    "B": ("transformer", "attention", "mixture of experts", "mixture-of-experts", "state space", "architecture", "convolution"),
    "K": ("benchmark", "evaluation", "ablation", "reproducib", "dataset", "statistical", "methodology"),
    "A": ("optimiz", "optimis", "gradient", "initializ", "normalization", "generalization", "loss function", "backprop"),
}


def classify(cand: Candidate) -> Candidate:
    """Pick the domain whose words score highest in the title and abstract."""
    text = f" {cand.title} {cand.abstract} ".lower()
    best, best_score = "other", 0
    for domain, words in _DOMAIN_WORDS.items():
        # Title hits count double: a title says what the thing is about.
        title = cand.title.lower()
        score = sum(2 * (w in title) + (w in text) for w in words)
        if score > best_score:
            best, best_score = domain, score
    cand.domain = best
    if cand.india is False and re.search(r"\b(india|indian|iisc|iit|indiaai|bharat|sarvam|ai4bharat)\b", text):
        cand.india = True
    if cand.kind == "paper" and re.search(r"github\.com|code (?:is|will be) (?:available|released)|open[- ]source", text):
        cand.code_available = True
    if cand.kind in ("release", "industry") and re.search(r"open[- ]weights?|open[- ]source|github", text):
        cand.code_available = True
    return cand


# ── Score ────────────────────────────────────────────────────────────────────


def _log_scale(value: int, ceiling: int) -> float:
    return min(1.0, math.log1p(max(0, value)) / math.log1p(ceiling))


def features_of(cand: Candidate, history_titles: Sequence[str]) -> Features:
    title = _norm_title(cand.title)
    nearest = max((SequenceMatcher(None, title, _norm_title(old)).ratio() for old in history_titles), default=0.0)
    return Features(
        authority=cand.authority,
        community=max(_log_scale(cand.hf_upvotes, 500), _log_scale(cand.hn_points, 1000)),
        novelty=1.0 - nearest,
        student_value=0.2 if cand.domain == "other" else 1.0,
        india=1.0 if cand.india else 0.0,
        code_available=1.0 if cand.code_available else 0.0,
    )


def score_of(features: Features, weights: dict[str, float] | None = None) -> float:
    weights = weights or DEFAULT_WEIGHTS
    return sum(weights[name] * getattr(features, name) for name in DEFAULT_WEIGHTS)


def recent(candidates: Iterable[Candidate], now: datetime) -> list[Candidate]:
    """Nothing older than 72 hours (Monday's edition looks back over the weekend)."""
    return [c for c in candidates if timedelta(0) - timedelta(hours=1) <= now - c.published_at <= MAX_AGE]


# ── Pick ten ─────────────────────────────────────────────────────────────────


def _is_release(c: Candidate) -> bool:
    return c.kind in ("release", "industry")


def pick(scored: Sequence[tuple[Candidate, float]], limit: int = MAX_PICKS) -> list[tuple[Candidate, float]]:
    """Choose up to `limit` by score under the diversity rules of spec §6.4 (FR-9.10).

    - at most 4 papers; at least 2 lab or industry releases when there are any;
    - at most 1 item per lab or organisation;
    - at least 1 India item when one scores above the median;
    - at least 4 different domains.
    A rule that cannot be met (no releases today) is skipped, not forced.
    """
    ordered = sorted(scored, key=lambda pair: pair[1], reverse=True)
    median = statistics.median(s for _, s in ordered) if ordered else 0.0
    chosen: list[tuple[Candidate, float]] = []
    orgs: set[str] = set()

    def can_add(c: Candidate) -> bool:
        if len(chosen) >= limit:
            return False
        if c.org and c.org in orgs:
            return False
        if c.kind == "paper" and sum(1 for p, _ in chosen if p.kind == "paper") >= MAX_PAPERS:
            return False
        return all(c.id != p.id for p, _ in chosen)

    def add(pair: tuple[Candidate, float]) -> bool:
        if not can_add(pair[0]):
            return False
        chosen.append(pair)
        if pair[0].org:
            orgs.add(pair[0].org)
        return True

    # The rules that reserve places come first, best score first.
    releases = [p for p in ordered if _is_release(p[0])]
    for pair in releases[: MIN_RELEASES * 3]:
        if sum(1 for p, _ in chosen if _is_release(p)) >= MIN_RELEASES:
            break
        add(pair)
    for pair in ordered:
        if pair[0].india and pair[1] > median:
            add(pair)
            break
    for pair in ordered:
        add(pair)

    # Domains: swap the weakest duplicate for the best unpicked item of a new domain.
    def domains() -> set[str]:
        return {p.domain for p, _ in chosen if p.domain != "other"}

    guard = 0
    while len(domains()) < MIN_DOMAINS and guard < limit:
        guard += 1
        have = domains()
        outsider = next(
            (pair for pair in ordered if pair[0].domain not in have and pair[0].domain != "other" and pair[0].id not in {p.id for p, _ in chosen}),
            None,
        )
        if outsider is None:
            break
        counts: dict[str, int] = {}
        for p, _ in chosen:
            counts[p.domain] = counts.get(p.domain, 0) + 1
        victims = [pair for pair in chosen if counts[pair[0].domain] > 1 and not _protected(pair[0], chosen)]
        if not victims:
            break
        victim = min(victims, key=lambda pair: pair[1])
        trial = [pair for pair in chosen if pair is not victim]
        chosen[:] = trial
        orgs.clear()
        orgs.update(p.org for p, _ in chosen if p.org)
        if not add(outsider):
            chosen.append(victim)
            if victim[0].org:
                orgs.add(victim[0].org)
            break
    return sorted(chosen, key=lambda pair: pair[1], reverse=True)


def _protected(cand: Candidate, chosen: Sequence[tuple[Candidate, float]]) -> bool:
    """A pick the swap must not remove: the last release, the only India item."""
    if _is_release(cand) and sum(1 for p, _ in chosen if _is_release(p)) <= MIN_RELEASES:
        return True
    return cand.india and sum(1 for p, _ in chosen if p.india) <= 1
