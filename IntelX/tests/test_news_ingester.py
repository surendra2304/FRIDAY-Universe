"""Comprehensive unit and integration tests for NewsIngester and feed parser."""

import asyncio
import logging
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from intelx.db.session import get_sessionmaker
from intelx.ingestion import news_ingester
from intelx.ingestion.news_ingester import (
    NewsIngester,
    _chunk_text,
    _fingerprint,
    _ingest_article,
    _parse_feed,
    _parse_iso_date,
    _parse_rss_date,
    _strip_html,
)


def test_news_feed_registry_uses_live_verified_sources_for_failed_feeds():
    feeds = {feed["publisher"]: feed for feed in news_ingester.FRIDAY_UNIVERSE_FEEDS}

    expected = {
        "Crypto Briefing": ("https://cryptobriefing.com/feed/", "stratex", "crypto_trading"),
        "CryptoSlate": ("https://cryptoslate.com/feed/", "stratex", "crypto_trading"),
        "European Central Bank": (
            "https://www.ecb.europa.eu/rss/press.html",
            "futuris",
            "macro_economics",
        ),
        "Bank of England": (
            "https://www.bankofengland.co.uk/rss/news",
            "futuris",
            "macro_economics",
        ),
        "Federal Reserve Press Releases": (
            "https://www.federalreserve.gov/feeds/press_all.xml",
            "futuris",
            "macro_economics",
        ),
        "Wall Street Journal Markets": (
            "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
            "futuris",
            "macro_economics",
        ),
        "US Energy Information Administration": (
            "https://www.eia.gov/rss/todayinenergy.xml",
            "futuris",
            "macro_economics",
        ),
        "ArXiv CS.AI": (
            "https://rss.arxiv.org/rss/cs.AI",
            "inference",
            "ai_research",
        ),
        "ArXiv ML": (
            "https://rss.arxiv.org/rss/cs.LG",
            "inference",
            "ai_research",
        ),
        "UK NCSC Advisories": (
            "https://www.ncsc.gov.uk/api/1/services/v1/report-rss-feed.xml?type=advisory",
            "sentinel",
            "cybersecurity",
        ),
        "CERT-EU Advisories": (
            "https://cert.europa.eu/publications/security-advisories-rss",
            "sentinel",
            "cybersecurity",
        ),
        "Al Jazeera": (
            "https://www.aljazeera.com/xml/rss/all.xml",
            "friday",
            "world_events",
        ),
        "Android Authority": (
            "https://www.androidauthority.com/feed/",
            "friday",
            "product_launches",
        ),
        "Search Engine Journal": (
            "https://www.searchenginejournal.com/feed/",
            "cortex",
            "web_intelligence",
        ),
        "HubSpot Sales": (
            "https://blog.hubspot.com/sales/rss.xml",
            "cortex",
            "crm_business",
        ),
        "Salesforce Blog": (
            "https://www.salesforce.com/blog/feed/",
            "cortex",
            "crm_business",
        ),
        "TechCrunch Startups": (
            "https://techcrunch.com/category/startups/feed/",
            "cortex",
            "web_intelligence",
        ),
        "Real Python": ("https://realpython.com/atom.xml", "forge", "software_dev"),
        "MIT Technology Review AI": (
            "https://www.technologyreview.com/topic/artificial-intelligence/feed/",
            "friday",
            "ai_tech",
        ),
        "ArXiv Information Retrieval": (
            "https://rss.arxiv.org/rss/cs.IR",
            "memora",
            "memory_research",
        ),
        "Bellingcat": (
            "https://www.bellingcat.com/feed/",
            "intelx",
            "open_source_intelligence",
        ),
        "Variety": (
            "https://variety.com/feed/",
            "vyralx",
            "video_content_trends",
        ),
        "Tubefilter": (
            "https://www.tubefilter.com/feed/",
            "vyralx",
            "creator_video_industry",
        ),
    }

    for publisher, (url, agent, category) in expected.items():
        assert feeds[publisher] == {
            "url": url,
            "publisher": publisher,
            "agent": agent,
            "category": category,
        }

    urls = [feed["url"] for feed in news_ingester.FRIDAY_UNIVERSE_FEEDS]
    assert len(urls) == len(set(urls))
    publishers = {feed["publisher"] for feed in news_ingester.FRIDAY_UNIVERSE_FEEDS}
    assert not {"CNBC Markets", "The Economist", "CISA Advisories"} & publishers
    assert not any(
        dead in urls
        for dead in (
            "https://cryptopanic.com/news/rss/",
            "https://www.coindesk.com/arc/outboundfeeds/rss/?outputType=json",
            "https://feeds.bloomberg.com/markets/news.rss",
            "https://export.arxiv.org/rss/cs.AI",
            "https://export.arxiv.org/rss/cs.LG",
            "https://www.securityweek.com/feed",
            "https://nvd.nist.gov/feeds/json/cve/1.1/nvdcve-1.1-recent.meta",
            "https://feeds.reuters.com/reuters/topNews",
            "https://www.91mobiles.com/feed/",
            "https://searchengineland.com/feed",
            "https://techcrunch.com/startups/feed/",
            "https://feeds.feedburner.com/ThePythonRange",
            "https://www.anthropic.com/news/rss.xml",
            "https://feeds.feedburner.com/aiweekly",
        )
    )


def test_news_feed_registry_covers_all_ten_agents_and_user_domains():
    agents = {feed["agent"] for feed in news_ingester.FRIDAY_UNIVERSE_FEEDS}
    assert agents == {
        "friday",
        "inference",
        "memora",
        "stratex",
        "futuris",
        "intelx",
        "forge",
        "sentinel",
        "cortex",
        "vyralx",
    }

    categories = {
        (feed["agent"], feed["category"])
        for feed in news_ingester.FRIDAY_UNIVERSE_FEEDS
    }
    assert ("cortex", "crm_business") in categories
    assert ("vyralx", "video_content_trends") in categories
    assert ("vyralx", "creator_video_industry") in categories
    assert ("memora", "memory_research") in categories
    assert ("intelx", "open_source_intelligence") in categories


def test_strip_html_and_unescape():
    """Verify HTML tag removal and HTML entity unescaping."""
    raw = "<p>Crypto volatility reaches <b>5.2%</b> on &quot;Binance&quot; &amp; others.</p>"
    clean = _strip_html(raw)
    assert clean == 'Crypto volatility reaches 5.2% on "Binance" & others.'
    assert _strip_html("") == ""
    assert _strip_html(None) == ""


def test_date_parsers():
    """Verify RFC 2822 RSS and ISO 8601 date parsing."""
    # 1. RSS RFC 2822
    rss_str = "Wed, 21 Oct 2026 07:15:00 GMT"
    dt_rss = _parse_rss_date(rss_str)
    assert dt_rss is not None
    assert dt_rss.year == 2026
    assert dt_rss.month == 10
    assert dt_rss.day == 21

    # Invalid / None returns None
    assert _parse_rss_date("not-a-valid-date") is None
    assert _parse_rss_date(None) is None

    # 2. ISO 8601
    iso_str = "2026-10-21T07:15:00Z"
    dt_iso = _parse_iso_date(iso_str)
    assert dt_iso is not None
    assert dt_iso.year == 2026
    assert dt_iso.month == 10

    assert _parse_iso_date("bad-iso-date") is None
    assert _parse_iso_date(None) is None


def test_fingerprint_normalization():
    """Verify URL fingerprinting generates consistent SHA-256 hashes."""
    url1 = "https://example.com/news/article-101"
    url2 = "https://example.com/news/article-101"
    url3 = "https://example.com/news/article-102"

    fp1 = _fingerprint(url1)
    fp2 = _fingerprint(url2)
    fp3 = _fingerprint(url3)

    assert fp1 == fp2
    assert fp1 != fp3
    assert len(fp1) == 64


def test_chunk_text_boundaries():
    """Verify text chunking preserves word boundaries and creates sequential chunks."""
    short_text = "Short text under single chunk threshold."
    chunks_short = _chunk_text(short_text)
    assert len(chunks_short) == 1
    assert chunks_short[0] == short_text

    long_text = "Paragraph one with several words.\n\n" * 150
    chunks_long = _chunk_text(long_text)
    assert len(chunks_long) > 1
    for chunk in chunks_long:
        assert len(chunk) > 0


def test_parse_feed_rss_and_atom():
    """Verify parsing of RSS 2.0 and Atom XML feeds."""
    feed_config = {
        "publisher": "CoinDesk",
        "agent": "stratex",
        "category": "crypto_trading",
    }

    # 1. RSS 2.0 Feed
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <title>CoinDesk Crypto Feed</title>
        <item>
          <title>Bitcoin cross 100k milestone</title>
          <link>https://coindesk.com/article/btc-100k</link>
          <description>&lt;p&gt;Institutional inflows drive record pricing.&lt;/p&gt;</description>
          <pubDate>Wed, 21 Oct 2026 07:15:00 GMT</pubDate>
        </item>
      </channel>
    </rss>
    """
    items_rss = _parse_feed(rss_xml, feed_config)
    assert len(items_rss) == 1
    item = items_rss[0]
    assert item["title"] == "Bitcoin cross 100k milestone"
    assert item["url"] == "https://coindesk.com/article/btc-100k"
    assert "Institutional inflows" in item["summary"]
    assert item["agent"] == "stratex"
    assert item["publisher"] == "CoinDesk"

    # 2. Atom Feed
    atom_xml = """<?xml version="1.0" encoding="utf-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <title>Sentinel CVE Alerts</title>
      <entry>
        <title>CVE-2026-9999 Linux Kernel Vulnerability</title>
        <link href="https://nvd.nist.gov/vuln/detail/CVE-2026-9999"/>
        <summary>Heap buffer overflow in network packet subsystem.</summary>
        <updated>2026-10-21T08:00:00Z</updated>
      </entry>
    </feed>
    """
    atom_config = {
        "publisher": "NVD",
        "agent": "sentinel",
        "category": "security_advisories",
    }
    items_atom = _parse_feed(atom_xml, atom_config)
    assert len(items_atom) == 1
    atom_item = items_atom[0]
    assert atom_item["title"] == "CVE-2026-9999 Linux Kernel Vulnerability"
    assert atom_item["url"] == "https://nvd.nist.gov/vuln/detail/CVE-2026-9999"
    assert atom_item["agent"] == "sentinel"


@pytest.mark.asyncio
async def test_ingest_article_and_deduplication():
    """Verify database persistence of article Source, Document, and Chunks, with deduplication."""
    sessionmaker = get_sessionmaker()
    article = {
        "url": "https://reuters.com/business/finance/ecb-rate-cut-2026-10-21/",
        "title": "ECB signals further interest rate reductions",
        "summary": "Central bank macroeconomic forecast update.",
        "published_at": datetime.now(UTC),
        "publisher": "Reuters",
        "agent": "futuris",
        "category": "macro_forecasts",
    }
    full_text = "Full article body detailing macroeconomic conditions and central bank projections."

    async with sessionmaker() as session:
        # First ingestion -> True
        ingested = await _ingest_article(session, article, full_text)
        assert ingested is True
        await session.commit()

        # Second ingestion with identical URL -> deduplicated -> False
        second_ingested = await _ingest_article(session, article, full_text)
        assert second_ingested is False


@pytest.mark.asyncio
async def test_news_ingester_lifecycle():
    """Verify NewsIngester start, running state, and stop."""
    ingester = NewsIngester(interval_seconds=0.1)
    assert not ingester._running

    await ingester.start()
    assert ingester._running

    # Idempotent start
    await ingester.start()
    assert ingester._running

    await asyncio.sleep(0.05)
    await ingester.stop()
    assert not ingester._running


def test_news_ingester_delay_preserves_start_cadence_without_overlap():
    assert news_ingester._next_cycle_delay(300, 10, 70) == 240
    assert news_ingester._next_cycle_delay(300, 10, 370) == 0


@pytest.mark.asyncio
async def test_crawl_logs_feed_http_errors_with_source_url(monkeypatch, caplog):
    feed_url = "https://unavailable.example/rss"
    monkeypatch.setattr(
        news_ingester,
        "FRIDAY_UNIVERSE_FEEDS",
        [{"url": feed_url, "agent": "futuris"}],
    )

    class FailedFeedFetcher:
        async def fetch(self, _url):
            return SimpleNamespace(status_code=403, content=b"")

    monkeypatch.setattr(news_ingester, "HttpFetchConnector", FailedFeedFetcher)
    with caplog.at_level(logging.WARNING, logger="intelx.ingester"):
        stats = await news_ingester.crawl_once(session_factory=object())

    assert stats["errors"] == 1
    assert "Feed returned HTTP 403" in caplog.text
    assert feed_url in caplog.text


@pytest.mark.asyncio
async def test_crawl_publishes_each_feed_before_fetching_the_next(monkeypatch):
    """One slow later feed cannot delay notices from already-ingested feeds."""
    sequence = []
    feed_configs = [
        {"url": "https://one.example/rss", "agent": "futuris"},
        {"url": "https://two.example/rss", "agent": "stratex"},
    ]
    monkeypatch.setattr(news_ingester, "FRIDAY_UNIVERSE_FEEDS", feed_configs)

    class FakeFetcher:
        async def fetch(self, _url):
            sequence.append("feed_fetch")
            return SimpleNamespace(status_code=200, content=b"<rss />")

    monkeypatch.setattr(news_ingester, "HttpFetchConnector", FakeFetcher)
    parse_count = 0

    def parse_feed(_text, config):
        nonlocal parse_count
        parse_count += 1
        return [
            {
                "url": f"https://news.example/{parse_count}-{index}",
                "title": f"Report {parse_count}-{index}",
                "summary": "Sourced summary",
                "published_at": datetime.now(UTC),
                "publisher": "News source",
                "agent": config["agent"],
                "category": "world_news",
            }
            for index in range(6 if parse_count == 1 else 1)
        ]

    monkeypatch.setattr(news_ingester, "_parse_feed", parse_feed)

    async def fetch_article(*_args):
        sequence.append("article_fetch")
        return "body"

    monkeypatch.setattr(news_ingester, "_fetch_article_text", AsyncMock(side_effect=fetch_article))
    monkeypatch.setattr(news_ingester, "_ingest_article", AsyncMock(return_value=True))

    class FakeSession:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def execute(self, _statement):
            sequence.append("db_batch_lookup")
            return SimpleNamespace(
                scalar_one_or_none=lambda: None,
                scalars=lambda: SimpleNamespace(all=lambda: []),
            )

        async def commit(self):
            return None

    async def publish(**kwargs):
        sequence.append(("publish", len(kwargs["sources"])))
        assert kwargs["target_agent"] == "all"
        return {"status": "accepted"}

    monkeypatch.setattr(news_ingester, "publish_research_notice", publish)
    await news_ingester.crawl_once(session_factory=FakeSession)

    assert sequence[:7] == [
        "feed_fetch",
        "db_batch_lookup",
        "article_fetch",
        "article_fetch",
        "article_fetch",
        "article_fetch",
        "article_fetch",
    ]
    assert sequence[7:10] == [("publish", 5), ("publish", 1), "feed_fetch"]
    assert sequence[10:12] == ["db_batch_lookup", "article_fetch"]
    assert sequence[12:] == [
        ("publish", 1),
    ]
