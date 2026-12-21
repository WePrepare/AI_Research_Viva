"""Readers for the sources of spec §6.2.

Each source has an owner, a review date, a reader and a politeness limit. The
readers are pure functions from text to candidates, so a test feeds them a
recorded response and never touches the network (TODO Day 2). `collect` takes
the fetching as an argument for the same reason.

The list below is configuration, not code to be edited casually: a source that
fails three days running is reported, not silently dropped (spec §6.2).
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import time
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

import defusedxml.ElementTree as ET  # feeds are untrusted: no entity tricks

from .models import Candidate

Fetch = Callable[[str], str]


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    #: The funnel row this source counts toward (ui §1: "How these ten were picked").
    group: str
    url: str
    parser: str  # feed | hn | hf_daily
    kind: str  # paper | release | open_source | policy | industry | india
    authority: float
    owner: str
    reviewed_on: str
    org: str | None = None
    india: bool = False
    category: str | None = None
    #: Seconds to wait between two requests to the same host (arXiv asks for 3).
    min_interval_s: float = 0.0


OWNER = "E1"
REVIEWED = "2026-12-11"

SOURCES: tuple[Source, ...] = (
    *(
        Source(
            f"arxiv-{cat}", f"arXiv {cat}", "arXiv papers", f"https://rss.arxiv.org/rss/{cat}", "feed", "paper", 0.55, OWNER, REVIEWED, category=cat, min_interval_s=3.0
        )
        for cat in ("cs.AI", "cs.LG", "cs.CL", "cs.CV", "cs.RO", "stat.ML")
    ),
    Source("hf-daily", "Hugging Face Daily Papers", "Hugging Face", "https://huggingface.co/api/daily_papers", "hf_daily", "paper", 0.65, OWNER, REVIEWED),
    Source("openai", "OpenAI", "Lab blogs", "https://openai.com/news/rss.xml", "feed", "release", 0.9, OWNER, REVIEWED, org="OpenAI"),
    Source("deepmind", "Google DeepMind", "Lab blogs", "https://deepmind.google/blog/rss.xml", "feed", "release", 0.9, OWNER, REVIEWED, org="Google DeepMind"),
    Source(
        "msr", "Microsoft Research", "Lab blogs", "https://www.microsoft.com/en-us/research/feed/", "feed", "release", 0.85, OWNER, REVIEWED, org="Microsoft Research"
    ),
    Source("nvidia", "NVIDIA", "Lab blogs", "https://blogs.nvidia.com/feed/", "feed", "industry", 0.7, OWNER, REVIEWED, org="NVIDIA"),
    *(
        Source(
            source_id,
            name,
            "GitHub releases",
            f"https://github.com/{repo}/releases.atom",
            "feed",
            "open_source",
            0.75,
            OWNER,
            REVIEWED,
            org=org,
            india=india,
        )
        for source_id, name, repo, org, india in (
            ("indicxlit", "AI4Bharat IndicXlit", "AI4Bharat/IndicXlit", "AI4Bharat", True),
            ("anthropic-sdk", "Anthropic Python SDK", "anthropics/anthropic-sdk-python", "Anthropic", False),
            ("faiss", "Meta Faiss", "facebookresearch/faiss", "Meta", False),
            ("transformers", "Hugging Face Transformers", "huggingface/transformers", "Hugging Face", False),
        )
    ),
    Source("hn", "Hacker News", "Developer news stories", "https://hn.algolia.com/api/v1/search?tags=front_page", "hn", "industry", 0.4, OWNER, REVIEWED),
)


# ── Parsers ──────────────────────────────────────────────────────────────────


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _clean(text: str | None) -> str:
    if not text:
        return ""
    no_tags = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def _when(value: str | None, fallback: datetime) -> datetime:
    if not value:
        return fallback
    value = value.strip()
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return fallback
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


def _candidate_id(url: str, arxiv_id: str | None) -> str:
    if arxiv_id:
        return f"arxiv:{arxiv_id}"
    return "u:" + hashlib.sha1(url.encode(), usedforsecurity=False).hexdigest()[:12]


_ARXIV_ID = re.compile(r"(?:arxiv\.org/(?:abs|pdf)/|arXiv:)(\d{4}\.\d{4,5})(?:v\d+)?", re.I)


def arxiv_id_of(text: str) -> str | None:
    match = _ARXIV_ID.search(text or "")
    return match.group(1) if match else None


#: "v2.23.0", "1.9.0rc1": a release named by its version and nothing else.
_BARE_VERSION = re.compile(r"^v?\d+(?:\.\d+)+[\w.+-]*$", re.IGNORECASE)


def parse_feed(body: str, source: Source, now: datetime) -> list[Candidate]:
    """RSS 2.0 and Atom, which is what arXiv and the lab blogs publish."""
    root = ET.fromstring(body)
    out: list[Candidate] = []
    for item in root.iter():
        if _local(item.tag) not in ("item", "entry"):
            continue
        fields: dict[str, str] = {}
        link = ""
        for child in item:
            name = _local(child.tag)
            if name == "link" and child.attrib.get("rel", "alternate") == "alternate":
                link = child.attrib.get("href") or (child.text or "").strip() or link
            elif name in ("title", "description", "summary", "content", "pubDate", "published", "updated", "date", "id"):
                fields.setdefault(name, child.text or "")
        title = _clean(fields.get("title"))
        if not title or not link:
            continue
        if source.kind == "open_source" and _BARE_VERSION.match(title):
            # A release feed titles an entry by its tag alone: the card read "v2.23.0" and said
            # nothing of what was released (21 Dec live run, #43).
            title = f"{source.name} {title}"
        abstract = _clean(fields.get("description") or fields.get("summary") or fields.get("content"))
        # arXiv's RSS prefixes the abstract: "arXiv:2412.01234 Announce Type: new Abstract: ..."
        abstract = re.sub(r"^arXiv:\S+\s+Announce Type:\s*\S+\s+Abstract:\s*", "", abstract)
        stamp = fields.get("pubDate") or fields.get("published") or fields.get("updated") or fields.get("date")
        arxiv_id = arxiv_id_of(link) or arxiv_id_of(fields.get("id", "")) or arxiv_id_of(fields.get("description", ""))
        out.append(
            Candidate(
                id=_candidate_id(link, arxiv_id),
                title=title,
                abstract=abstract,
                url=link,
                publisher=source.name if source.kind != "paper" else "arXiv",
                kind=source.kind,  # type: ignore[arg-type]
                category=source.category,
                org=source.org,
                published_at=_when(stamp, now),
                source=source.id,
                authority=source.authority,
                india=source.india,
                code_available=source.kind == "open_source",
            )
        )
    return out


def parse_hn(body: str, source: Source, now: datetime) -> list[Candidate]:
    """Algolia's search response; only stories with a link, with their points."""
    out: list[Candidate] = []
    for hit in json.loads(body).get("hits", []):
        url, title = hit.get("url"), hit.get("title")
        if not url or not title:
            continue
        stamp = hit.get("created_at_i")
        when = datetime.fromtimestamp(stamp, UTC) if stamp else now
        out.append(
            Candidate(
                id=_candidate_id(url, arxiv_id_of(url)),
                title=_clean(title),
                url=url,
                publisher=urlparse(url).netloc.removeprefix("www.") or source.name,
                kind=source.kind,  # type: ignore[arg-type]
                published_at=when,
                source=source.id,
                authority=source.authority,
                hn_points=int(hit.get("points") or 0),
            )
        )
    return out


def parse_hf_daily(body: str, source: Source, now: datetime) -> list[Candidate]:
    """Hugging Face's daily papers: a paper, its abstract and its upvotes."""
    out: list[Candidate] = []
    for entry in json.loads(body):
        paper = entry.get("paper") or {}
        paper_id, title = paper.get("id"), paper.get("title")
        if not paper_id or not title:
            continue
        url = f"https://arxiv.org/abs/{paper_id}"
        out.append(
            Candidate(
                id=f"arxiv:{paper_id}",
                title=_clean(title),
                abstract=_clean(paper.get("summary")),
                url=url,
                publisher="arXiv",
                kind="paper",
                published_at=_when(paper.get("publishedAt") or entry.get("publishedAt"), now),
                source=source.id,
                authority=source.authority,
                hf_upvotes=int(paper.get("upvotes") or entry.get("upvotes") or 0),
                code_available=bool(paper.get("githubRepo") or entry.get("githubRepo")),
            )
        )
    return out


PARSERS = {"feed": parse_feed, "hn": parse_hn, "hf_daily": parse_hf_daily}


# ── Collecting ───────────────────────────────────────────────────────────────


@dataclass
class SourceReport:
    source_id: str
    group: str
    count: int = 0
    error: str | None = None


def http_fetch(url: str, *, timeout: float = 20.0) -> str:
    """One polite GET. The User-Agent names the product, not a person."""
    if urlparse(url).scheme != "https":
        raise ValueError(f"only https sources are read: {url}")
    request = urllib.request.Request(  # noqa: S310 - https only, checked above
        url, headers={"User-Agent": "WePrepare-TodayInAI/0.1 (briefing reader)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310
        return response.read().decode("utf-8", errors="replace")


class Politeness:
    """No faster than a source's own limit, per host (arXiv: one request in three seconds)."""

    def __init__(self, sleep: Callable[[float], None] = time.sleep, clock: Callable[[], float] = time.monotonic) -> None:
        self._last: dict[str, float] = {}
        self._sleep, self._clock = sleep, clock

    def wait(self, url: str, min_interval_s: float) -> None:
        host = urlparse(url).netloc
        last = self._last.get(host)
        if last is not None and min_interval_s:
            remaining = min_interval_s - (self._clock() - last)
            if remaining > 0:
                self._sleep(remaining)
        self._last[host] = self._clock()


def collect(
    sources: tuple[Source, ...] | list[Source],
    fetch: Fetch,
    now: datetime,
    politeness: Politeness | None = None,
) -> tuple[list[Candidate], list[SourceReport]]:
    """Read every source. One that is down is reported and skipped, never fatal."""
    politeness = politeness or Politeness()
    candidates: list[Candidate] = []
    reports: list[SourceReport] = []
    for source in sources:
        report = SourceReport(source.id, source.group)
        try:
            politeness.wait(source.url, source.min_interval_s)
            found = PARSERS[source.parser](fetch(source.url), source, now)
        except Exception as exc:  # noqa: BLE001 - any failure of one source must not stop the day
            report.error = f"{type(exc).__name__}: {exc}"[:200]
        else:
            report.count = len(found)
            candidates.extend(found)
        reports.append(report)
    return candidates, reports
