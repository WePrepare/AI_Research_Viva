"""Builders the tests share. Organisations here are invented, as in the frontend's sample data."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from ..briefing.models import Candidate

NOW = datetime(2026, 12, 11, 2, 0, tzinfo=UTC)  # 07:30 IST, the day's run


def cand(
    n: int,
    *,
    title: str | None = None,
    abstract: str | None = None,
    kind: str = "paper",
    org: str | None = None,
    hours_old: float = 6,
    authority: float = 0.5,
    hf: int = 0,
    hn: int = 0,
    india: bool = False,
    domain_words: str = "",
    source: str = "arxiv-cs.LG",
) -> Candidate:
    """A candidate whose text is about `domain_words`, so classify has something to read."""
    title = title or f"Study {n} of {domain_words or 'a method'}"
    abstract = abstract or (
        f"We study {domain_words or 'a method'} in paper number {n}. "
        f"The method reaches {70 + n} percent accuracy on a held-out benchmark. "
        "We release analysis of where it fails."
    )
    return Candidate(
        id=f"arxiv:2612.{n:05d}" if kind == "paper" else f"u:{n:012d}",
        title=title,
        abstract=abstract,
        url=f"https://example.org/item/{n}",
        publisher="arXiv" if kind == "paper" else (org or "Example Lab"),
        kind=kind,  # type: ignore[arg-type]
        category="cs.LG" if kind == "paper" else None,
        org=org,
        published_at=NOW - timedelta(hours=hours_old),
        source=source,
        authority=authority,
        hf_upvotes=hf,
        hn_points=hn,
        india=india,
    )


def varied_pool() -> list[Candidate]:
    """Thirty candidates, enough kinds, orgs and domains to exercise every rule of §6.4."""
    topics = [
        "transformer attention architecture",
        "quantization for on-device latency",
        "agentic tool use with retrieval-augmented generation",
        "reinforcement learning with a reward model",
        "image generation with diffusion",
        "adversarial robustness and safety",
        "indic multilingual language model",
        "benchmark evaluation and ablation",
        "language model pretraining and tokenization",
        "vision multimodal video understanding",
        "preference optimisation post-training dpo",
        "gradient optimization and initialization",
    ]
    pool: list[Candidate] = []
    for i, t in enumerate(topics * 2):  # 24 papers across 12 domains, some duplicated domains
        pool.append(cand(i + 1, domain_words=t, hf=(i * 40) % 300, authority=0.55))
    for j, org in enumerate(["Halden Labs", "Northwind Research", "Lumen Robotics", "Halden Labs", "Fathom AI", "Cobalt Labs", "Meridian AI"]):  # two from one org
        pool.append(cand(100 + j, kind="release", org=org, authority=0.9, domain_words="open weights language model release", title=f"{org} releases model {j}"))
    pool.append(
        cand(
            200,
            kind="india",
            org="Kaveri AI",
            india=True,
            authority=0.8,
            domain_words="indic multilingual language model",
            title="Kaveri AI publishes an Indic speech model",
        )
    )
    pool.append(cand(201, kind="industry", org="Orchid Systems", authority=0.6, hn=400, domain_words="agent tools", title="Orchid Systems ships an agent toolkit"))
    return pool
