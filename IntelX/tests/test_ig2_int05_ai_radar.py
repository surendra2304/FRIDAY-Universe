"""Tests for TASK-IG2-INT-05 — IntelX AI-trending Radar feed (cluster #45).

Hermetic: feed fetching is injected. Pins: dedupe across polls, a term
needs >=2 mentions to trend, cross-source terms outrank single-source
ones, a failing source is reported (never silently filled), and term
extraction drops stopwords.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from intelx.ingestion.ai_radar import AiRadar, RADAR_SOURCES, extract_terms
from intelx.ingestion.headline_watch import HeadlineSource

UTC = timezone.utc
NOW = datetime(2026, 11, 16, 12, 0, tzinfo=UTC)

SRC_A = HeadlineSource(source_id="a", name="A", kind="rss", url="https://a.example/feed")
SRC_B = HeadlineSource(source_id="b", name="B", kind="rss", url="https://b.example/feed")

FEED_A = """<?xml version="1.0"?>
<rss version="2.0"><channel><title>A</title>
<item><title>Vector database startup raises funding for retrieval</title>
<link>https://a.example/1</link><pubDate>Mon, 16 Nov 2026 11:00:00 GMT</pubDate></item>
<item><title>New benchmark for vector database retrieval quality</title>
<link>https://a.example/2</link><pubDate>Mon, 16 Nov 2026 10:00:00 GMT</pubDate></item>
</channel></rss>"""

FEED_B = """<?xml version="1.0"?>
<rss version="2.0"><channel><title>B</title>
<item><title>Vector database goes open source</title>
<link>https://b.example/1</link><pubDate>Mon, 16 Nov 2026 11:30:00 GMT</pubDate></item>
<item><title>Local bakery wins regional bread award</title>
<link>https://b.example/2</link><pubDate>Mon, 16 Nov 2026 09:00:00 GMT</pubDate></item>
</channel></rss>"""


def test_default_radar_uses_live_verified_public_feed_routes():
    """Production defaults must avoid publishers whose robot policies block fetches."""
    feeds = {source.source_id: source.url for source in RADAR_SOURCES}
    assert feeds == {
        "arxiv_cs_ai": "https://rss.arxiv.org/rss/cs.AI",
        "arxiv_cs_cl": "https://rss.arxiv.org/rss/cs.CL",
        "hacker_news": "https://hnrss.org/frontpage",
        "hf_blog": "https://huggingface.co/blog/feed.xml",
        "openai_blog": "https://openai.com/blog/rss.xml",
        "google_ai_blog": "https://blog.google/technology/ai/rss/",
    }


def _fetch(mapping: dict[str, str]):
    async def fetch(url: str) -> str:
        if url not in mapping:
            raise RuntimeError("feed down")
        return mapping[url]

    return fetch


async def test_radar_trends_cross_source_topic_first():
    radar = AiRadar(sources=[SRC_A, SRC_B], fetch_text=_fetch({SRC_A.url: FEED_A, SRC_B.url: FEED_B}))
    fresh = await radar.poll_once(now=NOW)
    assert len(fresh) == 4
    topics = radar.trending(now=NOW)
    assert topics, "expected at least one trending topic"
    top = topics[0]
    assert top.term == "vector database"
    assert top.mentions == 3
    assert top.score == 5.0  # mention count plus source diversity; no duplicate recency bonus
    assert set(top.sources) == {"a", "b"}
    assert len(top.examples) == 3
    assert {h.source_id for h in radar.evidence_for_topic(top, now=NOW)} == {"a", "b"}
    # single-mention topics never trend
    assert all(t.mentions >= 2 for t in topics)
    assert "bakery" not in {t.term for t in topics}


async def test_radar_dedupes_across_polls():
    radar = AiRadar(sources=[SRC_A], fetch_text=_fetch({SRC_A.url: FEED_A}))
    first = await radar.poll_once(now=NOW)
    second = await radar.poll_once(now=NOW)
    assert len(first) == 2
    assert second == []
    assert radar.digest(now=NOW)["items_buffered"] == 2


async def test_radar_does_not_promote_stale_or_future_headlines_as_current_trends():
    stale = (NOW - timedelta(days=3)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    future = (NOW + timedelta(days=3)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    stale_feed = (
        "<rss><channel><item><title>Vector database release</title>"
        f"<link>https://a.example/stale</link><pubDate>{stale}</pubDate></item></channel></rss>"
    )
    future_feed = (
        "<rss><channel><item><title>Vector database release</title>"
        f"<link>https://b.example/future</link><pubDate>{future}</pubDate></item></channel></rss>"
    )
    radar = AiRadar(
        sources=[SRC_A, SRC_B],
        fetch_text=_fetch({SRC_A.url: stale_feed, SRC_B.url: future_feed}),
    )

    await radar.poll_once(now=NOW)

    assert radar.trending(now=NOW) == []


async def test_radar_evidence_excludes_old_items_for_a_current_topic():
    stale = (NOW - timedelta(days=3)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    current = (NOW - timedelta(hours=1)).strftime("%a, %d %b %Y %H:%M:%S GMT")
    feed_a = (
        "<rss><channel>"
        "<item><title>Vector database old report</title>"
        f"<link>https://a.example/old</link><pubDate>{stale}</pubDate></item>"
        "<item><title>Vector database current report</title>"
        f"<link>https://a.example/current</link><pubDate>{current}</pubDate></item>"
        "</channel></rss>"
    )
    feed_b = (
        "<rss><channel><item><title>Vector database new release</title>"
        f"<link>https://b.example/current</link><pubDate>{current}</pubDate></item></channel></rss>"
    )
    radar = AiRadar(
        sources=[SRC_A, SRC_B],
        fetch_text=_fetch({SRC_A.url: feed_a, SRC_B.url: feed_b}),
    )

    await radar.poll_once(now=NOW)
    topic = next(topic for topic in radar.trending(now=NOW) if topic.term == "vector database")
    evidence = radar.evidence_for_topic(topic, now=NOW)

    assert {item.source_id for item in evidence} == {"a", "b"}
    assert all(
        item.published_at and item.published_at >= NOW - timedelta(hours=48)
        for item in evidence
    )


async def test_failed_source_is_reported_not_filled():
    radar = AiRadar(sources=[SRC_A, SRC_B], fetch_text=_fetch({SRC_A.url: FEED_A}))
    await radar.poll_once(now=NOW)
    digest = radar.digest(now=NOW)
    status = {s["source_id"]: s for s in digest["source_status"]}
    assert status["b"]["last_error"]  # failure is on the record
    assert status["b"]["items_seen"] == 0
    assert status["a"]["items_seen"] == 2


async def test_buffer_interleaves_sources_instead_of_favoring_registry_order():
    many_items = "".join(
        f"<item><title>Vector database report {i}</title>"
        f"<link>https://a.example/{i}</link>"
        "<pubDate>Mon, 16 Nov 2026 11:00:00 GMT</pubDate></item>"
        for i in range(12)
    )
    feed_a = f"<rss><channel>{many_items}</channel></rss>"
    radar = AiRadar(
        sources=[SRC_A, SRC_B],
        fetch_text=_fetch({SRC_A.url: feed_a, SRC_B.url: FEED_B}),
        buffer_size=10,
    )

    await radar.poll_once(now=NOW)

    digest = radar.digest(now=NOW)
    source_ids = {item.source_id for item in radar._items}
    assert digest["items_buffered"] == 10
    assert source_ids == {"a", "b"}
    assert any(set(topic["sources"]) == {"a", "b"} for topic in digest["trending"])


def test_extract_terms_drops_stopwords_and_builds_bigrams():
    terms = extract_terms("The new model for vector search")
    assert "the" not in terms and "new" not in terms and "model" not in terms
    assert "vector" in terms and "vector search" in terms
