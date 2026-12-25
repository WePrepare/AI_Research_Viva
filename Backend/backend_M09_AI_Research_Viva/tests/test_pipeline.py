"""FR-9.8 (the pipeline) and FR-9.10 (the diversity rules for the ten)."""

from __future__ import annotations

import json
from datetime import timedelta

from ..briefing import process
from ..briefing.models import CardText
from ..briefing.pipeline import build_edition, history_titles, ist_date, publish
from ..briefing.sources import SOURCES, Politeness, Source, collect, parse_feed, parse_hf_daily, parse_hn
from ..briefing.writer import ExtractiveWriter
from .helpers import NOW, cand, varied_pool

# ── Normalise and dedupe ─────────────────────────────────────────────────────


def test_canonical_url_strips_tracking_versions_and_case():
    assert process.canonical_url("https://WWW.Example.org/a/b/?utm_source=x&id=3#frag") == "https://example.org/a/b?id=3"
    assert process.canonical_url("https://arxiv.org/pdf/2612.01234v3") == "https://arxiv.org/abs/2612.01234"
    assert process.canonical_url("http://arxiv.org/abs/2612.01234v1/") == "https://arxiv.org/abs/2612.01234"


def test_dedupe_merges_by_id_url_and_title_and_adds_signals():
    a = cand(1, title="Scaling reasoning with checkable rewards", hf=10)
    b = cand(1, title="Scaling reasoning with checkable rewards", hn=300)  # same arXiv id
    c = cand(2, title="A different paper entirely")
    c2 = cand(3, title="Scaling reasoning with checkable rewards!")  # similarity above 0.9
    c2.url = "https://elsewhere.org/z"
    d = cand(4, title="Another thing")
    d.url = c.url  # same canonical URL as c
    merged = process.dedupe([a, b, c, c2, d])
    assert len(merged) == 2
    first = next(m for m in merged if m.title.startswith("Scaling"))
    assert first.hf_upvotes == 10 and first.hn_points == 300


def test_only_the_last_72_hours():
    fresh, stale = cand(1, hours_old=71), cand(2, hours_old=73)
    assert [c.id for c in process.recent([fresh, stale], NOW)] == [fresh.id]


def test_classify_reads_the_title_and_abstract():
    c = process.classify(cand(1, title="Efficient quantization for on-device inference", domain_words="quantization latency"))
    assert c.domain == "J"
    assert process.classify(cand(2, title="Nothing relevant", abstract="Plain words only.")).domain == "other"


# ── Pick ten under the diversity rules (FR-9.10) ─────────────────────────────


def _scored(pool):
    pool = [process.classify(c) for c in process.dedupe(pool)]
    return [(c, process.score_of(process.features_of(c, []))) for c in pool]


def test_the_ten_obey_every_diversity_rule():
    picks = [c for c, _ in process.pick(_scored(varied_pool()))]
    assert len(picks) == 10
    assert sum(c.kind == "paper" for c in picks) <= 4, "at most 4 papers"
    assert sum(c.kind in ("release", "industry") for c in picks) >= 2, "at least 2 releases"
    orgs = [c.org for c in picks if c.org]
    assert len(orgs) == len(set(orgs)), "at most 1 item per organisation"
    assert any(c.india for c in picks), "an India item when one scores above the median"
    assert len({c.domain for c in picks if c.domain != "other"}) >= 4, "at least 4 domains"


def test_a_quiet_day_has_fewer_than_ten_and_unmeetable_rules_are_skipped():
    picks = process.pick(_scored([cand(i, domain_words="transformer attention") for i in range(1, 7)]))
    assert 0 < len(picks) <= 4, "only papers today: at most 4 of them, and no release is forced"
    assert process.pick([]) == []


# ── The whole run ────────────────────────────────────────────────────────────


def test_build_edition_makes_a_checked_edition_with_a_funnel():
    ed = build_edition(varied_pool(), NOW)
    assert ed["date"] == "2026-12-11" == ist_date(NOW)
    assert 0 < len(ed["cards"]) <= 10
    assert [c["rank"] for c in ed["cards"]] == list(range(1, len(ed["cards"]) + 1))
    assert all(c["why"] and c["ask"] and c["say"] for c in ed["cards"])
    assert ed["funnel"][-1] == {"label": "Picked for today", "count": len(ed["cards"])}
    assert ed["reading_minutes"] >= 1


def test_edition_drops_headline_only_hn_stories_and_social_posts():
    hn = cand(1).model_copy(update={"source": "hn", "abstract": ""})
    social = cand(2).model_copy(update={"url": "https://x.com/lab/status/123"})
    edition = build_edition([hn, social], NOW)
    assert edition["cards"] == []
    assert {item["id"] for item in edition["dropped"]} == {hn.id, social.id}


def test_hacker_news_points_count_for_the_paper_it_links_to():
    paper = cand(1, domain_words="attention")
    story = paper.model_copy(update={"id": "u:story", "source": "hn", "kind": "industry", "abstract": "", "hn_points": 800})
    alone = build_edition([paper], NOW)["cards"][0]["_features"]["community"]
    edition = build_edition([paper, story], NOW)
    assert alone == 0 and edition["cards"][0]["_features"]["community"] > 0.9
    assert len(edition["cards"]) == 1 and edition["dropped"] == []


def test_a_card_that_fails_the_check_is_dropped_and_the_next_takes_its_place():
    pool = varied_pool()
    liar_id = max(pool, key=lambda c: process.score_of(process.features_of(process.classify(c), []))).id
    honest = ExtractiveWriter()

    def writer(c):
        text = honest(c)
        if c.id == liar_id:
            return CardText(**{**text.model_dump(), "why": text.why + " It reaches 99.9% on an invented benchmark."})
        return text

    ed = build_edition(pool, NOW, writer=writer)
    assert liar_id not in [c["item_id"] for c in ed["cards"]]
    assert liar_id in [d["id"] for d in ed["dropped"]]
    assert len(ed["cards"]) == 10, "a replacement was promoted into the ten"


def test_a_writer_that_is_down_gives_an_empty_edition_not_an_unchecked_one():
    ed = build_edition(varied_pool(), NOW, writer=lambda c: None)
    assert ed["cards"] == [] and len(ed["dropped"]) > 0


def test_publish_is_atomic_json_and_history_feeds_novelty(tmp_path):
    ed = build_edition(varied_pool(), NOW)
    path = publish(ed, tmp_path)
    assert path.name == "2026-12-11.json" and json.loads(path.read_text("utf-8"))["date"] == "2026-12-11"
    assert not list(tmp_path.glob("*.tmp"))
    assert history_titles(tmp_path, NOW + timedelta(days=1))  # yesterday's titles become tomorrow's history
    # A title seen yesterday scores lower on novelty today.
    seen = [c["title"] for c in ed["cards"]]
    again = process.features_of(process.classify(cand(1, title=seen[0])), seen)
    assert again.novelty < 0.05


# ── Sources: recorded responses, no network ──────────────────────────────────

ARXIV = """<?xml version="1.0"?><rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel>
<item><title>Checkable rewards make reasoning cheaper</title><link>https://arxiv.org/abs/2612.04567</link>
<description>arXiv:2612.04567v1 Announce Type: new Abstract: We train on checkable answers. It reaches 61.4% on MathBench.</description>
<pubDate>Thu, 10 Dec 2026 21:00:00 GMT</pubDate></item>
<item><title></title><link>https://arxiv.org/abs/0000.00000</link></item></channel></rss>"""

ATOM = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Halden Labs releases Halden-30</title>
<link href="https://example.org/halden-30"/><summary>&lt;p&gt;An open-weights model.&lt;/p&gt;</summary>
<updated>2026-12-10T20:00:00Z</updated></entry></feed>"""

HN = json.dumps(
    {
        "hits": [
            {"title": "Show HN: a tool", "url": "https://www.example.com/t?utm_source=hn", "points": 321, "created_at_i": 1796947200},
            {"title": "no link", "url": None},
        ]
    }
)
HF = json.dumps([{"paper": {"id": "2612.04567", "title": "Checkable rewards", "summary": "We train.", "upvotes": 88, "publishedAt": "2026-12-10T00:00:00.000Z"}}])


def _src(parser, kind="paper", **kw):
    return Source("t", "Test", "Group", "https://t.example/feed", parser, kind, 0.5, "E1", "2026-12-11", **kw)


def test_parsers_read_recorded_arxiv_atom_hn_and_hf():
    a = parse_feed(ARXIV, _src("feed", category="cs.LG"), NOW)
    assert len(a) == 1 and a[0].id == "arxiv:2612.04567" and a[0].abstract.startswith("We train")
    assert a[0].publisher == "arXiv" and a[0].category == "cs.LG"
    b = parse_feed(ATOM, _src("feed", "release", org="Halden Labs"), NOW)
    assert b[0].abstract == "An open-weights model." and b[0].org == "Halden Labs"
    h = parse_hn(HN, _src("hn", "industry"), NOW)
    assert len(h) == 1 and h[0].hn_points == 321 and h[0].publisher == "example.com"
    f = parse_hf_daily(HF, _src("hf_daily"), NOW)
    assert f[0].hf_upvotes == 88 and f[0].url == "https://arxiv.org/abs/2612.04567"


def test_one_source_down_is_reported_not_fatal():
    sources = [_src("feed"), Source("bad", "Bad", "Group", "https://bad.example/x", "feed", "paper", 0.5, "E1", "2026-12-11")]

    def fetch(url):
        if "bad" in url:
            raise TimeoutError("slow")
        return ARXIV

    found, reports = collect(sources, fetch, NOW)
    assert len(found) == 1
    assert reports[1].error and "TimeoutError" in reports[1].error and reports[0].error is None


def test_arxiv_is_asked_no_faster_than_one_request_in_three_seconds():
    slept: list[float] = []
    clock = {"t": 100.0}
    p = Politeness(sleep=slept.append, clock=lambda: clock["t"])
    p.wait("https://rss.arxiv.org/rss/cs.AI", 3.0)
    clock["t"] += 1.0
    p.wait("https://rss.arxiv.org/rss/cs.LG", 3.0)
    assert slept == [2.0]


def test_every_source_has_an_owner_and_a_review_date():
    assert all(s.owner and s.reviewed_on for s in SOURCES)


def test_a_release_named_only_by_its_version_says_whose_it_is():
    """A release feed titles an entry "v2.23.0" and nothing else (21 Dec live run, #43)."""
    feed = ATOM.replace("Halden Labs releases Halden-30", "v2.23.0")
    got = parse_feed(feed, Source("sdk", "Halden SDK", "GitHub releases", "https://t.example/r", "feed", "open_source", 0.5, "E1", "2026-12-11"), NOW)
    assert got[0].title == "Halden SDK v2.23.0"
    named = parse_feed(ATOM, _src("feed", "open_source"), NOW)
    assert named[0].title == "Halden Labs releases Halden-30", "a real title is left alone"


def test_the_writer_asks_by_kind_and_says_it_in_thirty_seconds():
    """Every card asked "what is the main idea", and "say it in 30 seconds" was ~95 words of
    abstract (21 Dec live run, #44)."""
    long_abstract = " ".join(["The method trains a small model on checkable rewards and"] * 8) + ". It works."
    paper = ExtractiveWriter()(cand(1, abstract=long_abstract))
    release = ExtractiveWriter()(cand(2, kind="release"))
    assert paper.ask != release.ask
    assert len(paper.say.split()) <= 70
