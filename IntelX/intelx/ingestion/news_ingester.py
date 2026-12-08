"""INTELX — FRIDAY Universe Intelligence Ingestion Engine.

Collects domain-targeted intelligence for all 10 FRIDAY Universe agents.
Every notice is shared with the whole Universe; each feed's target marks
the specialist for which it is especially relevant.

  Stratex   → Crypto prices, Binance signals, trading news, market moves
  Futuris   → Economic forecasts, macro trends, upcoming events, earnings
  Sentinel  → CVEs, security advisories, breach reports, threat intel
  FRIDAY    → AI/LLM news, product launches, world events, announcements
  Cortex    → Web trends, competitor moves, marketing intelligence
  Forge     → Dev tools, GitHub releases, framework updates, APIs
  Inference → AI model releases, research papers, benchmarks
  Memora    → Information retrieval and memory-system research
  IntelX    → Open-source investigation and research methods
  VyralX    → Audience trends and creator/video industry news

All feeds are curated for signal quality — no noise, only actionable intel.
Deduplication by URL fingerprint. Runs every 5 minutes, 24/7.
"""

import asyncio
import hashlib
import html
import logging
import re
from datetime import datetime, timezone
UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from email.utils import parsedate_to_datetime
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import select

from intelx.connectors.web import HttpFetchConnector
from intelx.core.enums import SourceKind, TrustTier
from intelx.db.models import Chunk, Document, Source
from intelx.db.session import get_sessionmaker
from intelx.integrations.memora_events import publish_research_notice

logger = logging.getLogger("intelx.ingester")

# ---------------------------------------------------------------------------
# FRIDAY Universe — Targeted Intelligence Feeds per Agent
# ---------------------------------------------------------------------------

FRIDAY_UNIVERSE_FEEDS: list[dict[str, str]] = [
    # ── STRATEX: Crypto & Algorithmic Trading ──────────────────────────────
    # Stratex runs Binance Futures 24/7. Needs price movements, whale alerts,
    # exchange news, regulatory actions, upcoming token events.
    {
        "url": "https://cointelegraph.com/rss",
        "publisher": "CoinTelegraph",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    {
        "url": "https://cryptoslate.com/feed/",
        "publisher": "CryptoSlate",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    {
        "url": "https://cryptobriefing.com/feed/",
        "publisher": "Crypto Briefing",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    {
        "url": "https://thedefiant.io/api/feed",
        "publisher": "The Defiant",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    {
        "url": "https://bitcoinmagazine.com/.rss/full/",
        "publisher": "Bitcoin Magazine",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    {
        "url": "https://www.theblock.co/rss.xml",
        "publisher": "The Block",
        "agent": "stratex",
        "category": "crypto_trading",
    },
    # ── FUTURIS: Forecasting & Market Macro ───────────────────────────────
    # Futuris builds probabilistic forecasts. Needs economic data, earnings
    # calendars, macro shifts, analyst forecasts, upcoming events.
    {
        "url": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
        "publisher": "Wall Street Journal Markets",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.ecb.europa.eu/rss/press.html",
        "publisher": "European Central Bank",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.bankofengland.co.uk/rss/news",
        "publisher": "Bank of England",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.eia.gov/rss/todayinenergy.xml",
        "publisher": "US Energy Information Administration",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.ft.com/rss/home",
        "publisher": "Financial Times",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.federalreserve.gov/feeds/press_all.xml",
        "publisher": "Federal Reserve Press Releases",
        "agent": "futuris",
        "category": "macro_economics",
    },
    {
        "url": "https://www.investing.com/rss/news.rss",
        "publisher": "Investing.com",
        "agent": "futuris",
        "category": "macro_economics",
    },
    # ── SENTINEL: Cybersecurity Threat Intelligence ────────────────────────
    # Sentinel is the security shield. Needs CVE alerts, breach reports,
    # malware campaigns, zero-days, threat actor activities.
    {
        "url": "https://feeds.feedburner.com/TheHackersNews",
        "publisher": "The Hacker News",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://www.bleepingcomputer.com/feed/",
        "publisher": "BleepingComputer",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://krebsonsecurity.com/feed/",
        "publisher": "Krebs on Security",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://www.darkreading.com/rss.xml",
        "publisher": "Dark Reading",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://www.ncsc.gov.uk/api/1/services/v1/report-rss-feed.xml?type=advisory",
        "publisher": "UK NCSC Advisories",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://cert.europa.eu/publications/security-advisories-rss",
        "publisher": "CERT-EU Advisories",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    {
        "url": "https://isc.sans.edu/rssfeed_full.xml",
        "publisher": "SANS ISC",
        "agent": "sentinel",
        "category": "cybersecurity",
    },
    # ── FRIDAY (Master Orchestrator): AI, World, Tech Announcements ────────
    # FRIDAY is the central OS assistant. Needs general AI news, product
    # launches, world events, government actions, upcoming announcements.
    {
        "url": "https://feeds.feedburner.com/TechCrunch",
        "publisher": "TechCrunch",
        "agent": "friday",
        "category": "ai_tech",
    },
    {
        "url": "https://www.theverge.com/rss/index.xml",
        "publisher": "The Verge",
        "agent": "friday",
        "category": "ai_tech",
    },
    {
        "url": "https://www.technologyreview.com/topic/artificial-intelligence/feed/",
        "publisher": "MIT Technology Review AI",
        "agent": "friday",
        "category": "ai_tech",
    },
    {
        "url": "https://www.wired.com/feed/rss",
        "publisher": "Wired",
        "agent": "friday",
        "category": "ai_tech",
    },
    {
        "url": "http://feeds.bbci.co.uk/news/rss.xml",
        "publisher": "BBC News",
        "agent": "friday",
        "category": "world_events",
    },
    {
        "url": "https://www.aljazeera.com/xml/rss/all.xml",
        "publisher": "Al Jazeera",
        "agent": "friday",
        "category": "world_events",
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/296589292.cms",
        "publisher": "Times of India",
        "agent": "friday",
        "category": "world_events",
    },
    {
        "url": "https://www.gsmarena.com/rss-news-reviews.php3",
        "publisher": "GSMArena",
        "agent": "friday",
        "category": "product_launches",
    },
    {
        "url": "https://www.androidauthority.com/feed/",
        "publisher": "Android Authority",
        "agent": "friday",
        "category": "product_launches",
    },
    {
        "url": "https://www.engadget.com/rss.xml",
        "publisher": "Engadget",
        "agent": "friday",
        "category": "product_launches",
    },
    # ── CORTEX: Website Visitor Intelligence & Lead Generation ─────────────
    # Cortex is the Website Agent: manages incoming site visitors, captures and
    # qualifies leads, answers visitor queries, and optimizes site conversions.
    # Needs visitor intent signals, SaaS/B2B trends, SEO changes, business news.
    {
        "url": "https://www.searchenginejournal.com/feed/",
        "publisher": "Search Engine Journal",
        "agent": "cortex",
        "category": "web_intelligence",
    },
    {
        "url": "https://techcrunch.com/category/startups/feed/",
        "publisher": "TechCrunch Startups",
        "agent": "cortex",
        "category": "web_intelligence",
    },
    {
        "url": "https://www.producthunt.com/feed",
        "publisher": "Product Hunt",
        "agent": "cortex",
        "category": "web_intelligence",
    },
    {
        "url": "https://blog.hubspot.com/sales/rss.xml",
        "publisher": "HubSpot Sales",
        "agent": "cortex",
        "category": "crm_business",
    },
    {
        "url": "https://www.salesforce.com/blog/feed/",
        "publisher": "Salesforce Blog",
        "agent": "cortex",
        "category": "crm_business",
    },
    # ── FORGE: Software Engineering & Dev Tools ────────────────────────────
    # Forge builds software autonomously. Needs framework releases,
    # language updates, GitHub trending, dev tools, API changes.
    {
        "url": "https://feeds.arstechnica.com/arstechnica/index",
        "publisher": "Ars Technica",
        "agent": "forge",
        "category": "software_dev",
    },
    {
        "url": "https://github.blog/feed/",
        "publisher": "GitHub Blog",
        "agent": "forge",
        "category": "software_dev",
    },
    {
        "url": "https://www.infoq.com/feed/?variant=rss",
        "publisher": "InfoQ",
        "agent": "forge",
        "category": "software_dev",
    },
    {
        "url": "https://realpython.com/atom.xml",
        "publisher": "Real Python",
        "agent": "forge",
        "category": "software_dev",
    },
    {
        "url": "https://simonwillison.net/atom/everything/",
        "publisher": "Simon Willison",
        "agent": "forge",
        "category": "software_dev",
    },
    # ── INFERENCE: AI Research & Model Updates ─────────────────────────────
    # Inference is the LLM gateway. Needs model releases, benchmarks,
    # provider changes, pricing updates, new API capabilities.
    {
        "url": "https://openai.com/blog/rss.xml",
        "publisher": "OpenAI Blog",
        "agent": "inference",
        "category": "ai_research",
    },
    {
        "url": "https://blog.google/technology/ai/rss/",
        "publisher": "Google AI Blog",
        "agent": "inference",
        "category": "ai_research",
    },
    {
        "url": "https://huggingface.co/blog/feed.xml",
        "publisher": "Hugging Face Blog",
        "agent": "inference",
        "category": "ai_research",
    },
    {
        "url": "https://rss.arxiv.org/rss/cs.AI",
        "publisher": "ArXiv CS.AI",
        "agent": "inference",
        "category": "ai_research",
    },
    {
        "url": "https://rss.arxiv.org/rss/cs.LG",
        "publisher": "ArXiv ML",
        "agent": "inference",
        "category": "ai_research",
    },
    # ── MEMORA: Memory Systems & Information Retrieval ─────────────────────
    {
        "url": "https://rss.arxiv.org/rss/cs.IR",
        "publisher": "ArXiv Information Retrieval",
        "agent": "memora",
        "category": "memory_research",
    },
    # ── INTELX: Open-Source Investigation & Research Methods ───────────────
    {
        "url": "https://www.bellingcat.com/feed/",
        "publisher": "Bellingcat",
        "agent": "intelx",
        "category": "open_source_intelligence",
    },
    # ── VYRALX: Audience Trends & Creator/Video Industry ────────────────────
    {
        "url": "https://variety.com/feed/",
        "publisher": "Variety",
        "agent": "vyralx",
        "category": "video_content_trends",
    },
    {
        "url": "https://www.tubefilter.com/feed/",
        "publisher": "Tubefilter",
        "agent": "vyralx",
        "category": "creator_video_industry",
    },
]

CRAWL_INTERVAL_SECONDS = 300  # Every 5 minutes
MAX_ITEMS_PER_FEED = 25
MAX_ARTICLE_BYTES = 400_000  # 400 KB
# RSS summaries are sufficient when they meet the ingestion minimum. Fetch
# page text only for a small prefix of entries whose summaries are too short,
# so slow article pages cannot keep later domains out of the current cycle.
MAX_ENRICHED_ARTICLES_PER_FEED = 5
MIN_INGESTIBLE_SUMMARY_CHARS = 50
NEWS_DIGEST_BATCH_SIZE = 5
CHUNK_SIZE = 600
CHUNK_OVERLAP = 80


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------


def _strip_html(text: str | None) -> str:
    if not text:
        return ""
    # First unwrap CDATA sections so content inside is preserved
    text = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", text, flags=re.DOTALL)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def _parse_rss_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        # Strip CDATA if present
        date_str = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", date_str, flags=re.DOTALL).strip()
        dt = parsedate_to_datetime(date_str)
        return dt.astimezone(UTC)
    except Exception:
        return None


def _parse_iso_date(date_str: str | None) -> datetime | None:
    if not date_str:
        return None
    try:
        date_str = re.sub(r"<!\[CDATA\[(.*?)\]\]>", r"\1", date_str, flags=re.DOTALL).strip()
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.astimezone(UTC)
    except Exception:
        return None


def _fingerprint(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()


def _chunk_text(text: str) -> list[str]:
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunk_words = words[i : i + CHUNK_SIZE]
        chunks.append(" ".join(chunk_words))
        i += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks or [text[:CHUNK_SIZE]]


# ---------------------------------------------------------------------------
# RSS / Atom parser
# ---------------------------------------------------------------------------


def _parse_feed(xml_text: str, feed_config: dict[str, str]) -> list[dict[str, Any]]:
    publisher = feed_config["publisher"]
    agent = feed_config["agent"]
    category = feed_config["category"]
    items: list[dict[str, Any]] = []

    is_atom = "<feed" in xml_text[:500]

    if is_atom:
        entries = re.findall(r"<entry[^>]*>(.*?)</entry>", xml_text, re.DOTALL)
        for entry in entries[:MAX_ITEMS_PER_FEED]:
            title_m = re.search(r"<title[^>]*>(.*?)</title>", entry, re.DOTALL)
            link_m = re.search(r'<link[^>]+href=["\']([^"\']+)["\']', entry)
            if not link_m:
                link_m = re.search(r"<link[^>]*>(.*?)</link>", entry, re.DOTALL)
            if not link_m:
                link_m = re.search(r"<id[^>]*>(.*?)</id>", entry, re.DOTALL)
            summary_m = re.search(r"<summary[^>]*>(.*?)</summary>", entry, re.DOTALL) or re.search(
                r"<content[^>]*>(.*?)</content>", entry, re.DOTALL
            )
            date_m = re.search(r"<published[^>]*>(.*?)</published>", entry, re.DOTALL) or re.search(
                r"<updated[^>]*>(.*?)</updated>", entry, re.DOTALL
            )

            url = _strip_html(link_m.group(1) if link_m else "").strip()
            if not url or not url.startswith("http"):
                continue
            items.append(
                {
                    "url": url,
                    "title": _strip_html(title_m.group(1)) if title_m else "Untitled",
                    "summary": _strip_html(summary_m.group(1)) if summary_m else "",
                    "published_at": _parse_iso_date(date_m.group(1) if date_m else None),
                    "publisher": publisher,
                    "agent": agent,
                    "category": category,
                }
            )
    else:
        for item in re.findall(r"<item[^>]*>(.*?)</item>", xml_text, re.DOTALL)[
            :MAX_ITEMS_PER_FEED
        ]:
            title_m = re.search(r"<title[^>]*>(.*?)</title>", item, re.DOTALL)
            link_m = re.search(r"<link[^>]*>(.*?)</link>", item, re.DOTALL)
            if not link_m:
                link_m = re.search(r'<link[^>]+href=["\']([^"\']+)["\']', item)
            if not link_m:
                link_m = re.search(r"<guid[^>]*>(.*?)</guid>", item, re.DOTALL)
            desc_m = re.search(r"<description[^>]*>(.*?)</description>", item, re.DOTALL)
            date_m = re.search(r"<pubDate[^>]*>(.*?)</pubDate>", item, re.DOTALL)

            url = _strip_html(link_m.group(1) if link_m else "").strip()
            if not url or not url.startswith("http"):
                continue
            items.append(
                {
                    "url": url,
                    "title": _strip_html(title_m.group(1)) if title_m else "Untitled",
                    "summary": _strip_html(desc_m.group(1)) if desc_m else "",
                    "published_at": _parse_rss_date(date_m.group(1) if date_m else None),
                    "publisher": publisher,
                    "agent": agent,
                    "category": category,
                }
            )

    return items


async def _fetch_article_text(fetcher: HttpFetchConnector, url: str) -> str:
    try:
        result = await fetcher.fetch(url, max_bytes=MAX_ARTICLE_BYTES)
        if result.status_code != 200:
            return ""
        content = result.content.decode("utf-8", errors="replace")
        for tag in ("article", "main", "body"):
            m = re.search(rf"<{tag}[^>]*>(.*?)</{tag}>", content, re.DOTALL | re.IGNORECASE)
            if m:
                return _strip_html(m.group(1))
        return _strip_html(content)
    except Exception:
        return ""


async def _ingest_article(session: Any, article: dict[str, Any], full_text: str) -> bool:
    url = article["url"]
    fp = _fingerprint(url)

    existing = await session.execute(select(Source).where(Source.fingerprint == fp))
    if existing.scalar_one_or_none():
        return False

    text_body = full_text.strip() or article["summary"]
    if not text_body or len(text_body) < 50:
        return False

    # Build richly tagged document for search
    full_doc = (
        f"[FRIDAY_AGENT:{article['agent'].upper()}] "
        f"[CATEGORY:{article['category'].upper()}]\n"
        f"TITLE: {article['title']}\n"
        f"SOURCE: {article['publisher']} | {url}\n"
        f"PUBLISHED: {article['published_at'].isoformat() if article['published_at'] else 'Unknown'}\n\n"
        f"{text_body}"
    )

    source = Source(
        kind=SourceKind.WEB,
        location=url,
        domain=urlparse(url).netloc or article["publisher"],
        publisher=article["publisher"],
        title=article["title"],
        published_at=article["published_at"],
        retrieved_at=datetime.now(UTC),
        content_type="text/html",
        fingerprint=fp,
        trust_tier=TrustTier.STANDARD,
        robots_ok=True,
        injection_risk=False,
    )
    session.add(source)
    await session.flush()

    doc = Document(source_id=source.id, text=full_doc, language="en")
    session.add(doc)
    await session.flush()

    for idx, chunk_text in enumerate(_chunk_text(full_doc)):
        chunk = Chunk(
            document_id=doc.id,
            text=chunk_text,
            idx=idx,
            start_char=0,
            end_char=len(chunk_text),
        )
        session.add(chunk)

    return True


# ---------------------------------------------------------------------------
# Main crawl cycle
# ---------------------------------------------------------------------------


async def crawl_once(session_factory: Any | None = None) -> dict[str, Any]:
    factory = session_factory or get_sessionmaker()
    stats: dict[str, Any] = {
        "feeds_crawled": 0,
        "articles_new": 0,
        "articles_skipped": 0,
        "errors": 0,
        "by_agent": {},
    }
    pending_articles_by_agent: dict[str, list[dict[str, Any]]] = {}

    fetcher = HttpFetchConnector()
    for feed_config in FRIDAY_UNIVERSE_FEEDS:
        agent = feed_config["agent"]
        feed_url = feed_config["url"]
        try:
            result = await fetcher.fetch(feed_url)
            if result.status_code != 200:
                stats["errors"] += 1
                logger.warning(
                    "[NewsIngester] Feed returned HTTP %s: %s",
                    result.status_code,
                    feed_url,
                )
                articles = []
            else:
                feed_text = result.content.decode("utf-8", errors="replace")
                articles = _parse_feed(feed_text, feed_config)
                stats["feeds_crawled"] += 1

            fingerprints = {
                _fingerprint(article["url"])
                for article in articles
                if article.get("url")
            }
            if fingerprints:
                async with factory() as session:
                    existing_result = await session.execute(
                        select(Source.fingerprint).where(
                            Source.fingerprint.in_(fingerprints)
                        )
                    )
                    existing_fingerprints = set(existing_result.scalars().all())
            else:
                existing_fingerprints = set()

            for article_index, article in enumerate(articles):
                try:
                    fp = _fingerprint(article["url"])
                    if fp in existing_fingerprints:
                        stats["articles_skipped"] += 1
                        continue

                    full_text = ""
                    summary = article.get("summary", "").strip()
                    if (
                        article_index < MAX_ENRICHED_ARTICLES_PER_FEED
                        and len(summary) < MIN_INGESTIBLE_SUMMARY_CHARS
                    ):
                        full_text = await _fetch_article_text(fetcher, article["url"])

                    async with factory() as session:
                        is_new = await _ingest_article(session, article, full_text)
                        await session.commit()

                    if is_new:
                        stats["articles_new"] += 1
                        stats["by_agent"][agent] = stats["by_agent"].get(agent, 0) + 1
                        pending_articles_by_agent.setdefault(agent, []).append(article)
                        logger.info(f"[{agent.upper()}] Ingested: {article['title'][:70]}")
                        pending = pending_articles_by_agent[agent]
                        if len(pending) % NEWS_DIGEST_BATCH_SIZE == 0:
                            batch = pending[:NEWS_DIGEST_BATCH_SIZE]
                            if await _publish_news_digest(agent, batch):
                                del pending[:NEWS_DIGEST_BATCH_SIZE]
                    else:
                        stats["articles_skipped"] += 1

                except Exception as ex:
                    logger.debug(f"Article error: {ex}")
                    stats["errors"] += 1

        except Exception as ex:
            logger.warning(f"Feed error {feed_url}: {ex}")
            stats["errors"] += 1

        # Publish after each source feed finishes. A slow or unavailable later
        # feed must not hold already-collected intelligence from every agent
        # until the full 46-feed crawl completes.
        pending = pending_articles_by_agent.get(agent, [])
        if pending and await _publish_news_digest(agent, pending):
            pending_articles_by_agent[agent] = []

    # Retry any bounded digest retained after a transient Memora failure.
    for agent, pending in pending_articles_by_agent.items():
        if pending:
            await _publish_news_digest(agent, pending)

    logger.info(
        f"[NewsIngester] Cycle done — "
        f"new={stats['articles_new']}, skipped={stats['articles_skipped']}, "
        f"errors={stats['errors']} | by_agent={stats['by_agent']}"
    )
    return stats


async def _publish_news_digest(agent: str, agent_articles: list[dict[str, Any]]) -> bool:
    """Publish bounded, sourced news digests and report whether all were accepted."""
    accepted_all = True
    for batch_start in range(0, len(agent_articles), 20):
        articles = agent_articles[batch_start : batch_start + 20]
        sources = [
            {
                "title": article["title"],
                "url": article["url"],
                "domain": urlparse(article["url"]).netloc,
                "publisher": article["publisher"],
                "published_at": (
                    article["published_at"].isoformat() if article.get("published_at") else None
                ),
                # Preserve the persisted provenance tier; ingestion is not
                # an independent source validation step.
                "trust_tier": TrustTier.STANDARD.value,
            }
            for article in articles
        ]
        notice_id = hashlib.sha256(
            "\n".join(sorted(_fingerprint(article["url"]) for article in articles)).encode()
        ).hexdigest()
        summary = (
            "New feed items collected by IntelX; claims have not been independently verified.\n"
        )
        summary += "\n".join(
            f"- {article['title']}: {(article.get('summary') or '')[:160]}"
            for article in articles
        )
        try:
            notice = await publish_research_notice(
                target_agent="all",
                run_id=f"news-{agent}-{notice_id}",
                finding_summary=summary,
                category=articles[0]["category"],
                domain="intelx.news",
                # Neutral relevance placeholder; not a truth probability.
                confidence=0.5,
                recommended_targets=[agent],
                sources=sources,
            )
            if notice.get("status") != "accepted":
                accepted_all = False
                logger.warning(
                    "[NewsIngester] Memora digest for %s was not accepted: %s",
                    agent,
                    notice.get("status", "unknown"),
                )
        except Exception:
            accepted_all = False
            # A temporary mesh outage must not roll back stored articles or halt crawling.
            logger.exception("[NewsIngester] Failed to publish Memora digest for %s", agent)
    return accepted_all


# ---------------------------------------------------------------------------
# Background Loop
# ---------------------------------------------------------------------------


def _next_cycle_delay(
    interval_seconds: float,
    cycle_started_at: float,
    cycle_finished_at: float,
) -> float:
    """Keep cycle starts on the configured cadence without overlapping crawls."""
    return max(0.0, interval_seconds - (cycle_finished_at - cycle_started_at))


class NewsIngester:
    """Continuously crawls FRIDAY Universe targeted feeds."""

    def __init__(self, interval_seconds: float = CRAWL_INTERVAL_SECONDS) -> None:
        self.interval_seconds = interval_seconds
        self._task: asyncio.Task | None = None
        self._running = False

    async def _loop(self) -> None:
        logger.info(
            f"[NewsIngester] FRIDAY Universe intelligence ingestion started "
            f"({len(FRIDAY_UNIVERSE_FEEDS)} feeds, target start interval "
            f"{self.interval_seconds}s)."
        )
        loop = asyncio.get_running_loop()
        while self._running:
            cycle_started_at = loop.time()
            try:
                await crawl_once()
            except Exception as ex:
                logger.error(f"[NewsIngester] Crawl loop error: {ex}", exc_info=True)
            if self._running:
                delay = _next_cycle_delay(self.interval_seconds, cycle_started_at, loop.time())
                if delay:
                    await asyncio.sleep(delay)

    async def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except (asyncio.CancelledError, Exception):
                pass
        logger.info("[NewsIngester] Stopped.")
