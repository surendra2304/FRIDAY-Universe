"""IntelX standing research watches — TASK-INT-007.

A *standing watch* is a narrow, always-on question IntelX keeps asking a
small set of high-signal feeds: "did something the owner would actually
want to know just happen?" A watch is NOT the news ingester (which files
everything into the research corpus). A watch emits at most a few alert
envelopes per day, and only for items that clear a deterministic
significance bar. Silence is the default state.

Design rules (see IntelX/docs/STANDING_WATCHES.md for the full design):

  * Dedupe is structural, not best-effort: every fetched item is
    fingerprinted (normalised URL, plus a normalised-title fingerprint
    for cross-posts) and recorded in a persistent seen-store. An item can
    alert at most once, ever.
  * Noise budget is explicit per watch: a significance threshold, a
    per-poll alert cap, and a per-day alert cap. Significant items that
    arrive over budget are marked ``suppressed_budget`` — counted and
    reported in the poll result, never drip-fed later.
  * First contact is a baseline: on a watch's first-ever poll, items
    older than ``baseline_max_age_hours`` are recorded silently so
    enabling a watch never floods the owner with history.
  * Alerts leave IntelX as envelopes on an outbox (JSONL). Delivery to
    the owner is owned by TASK-PRO-001 (Proactive FRIDAY), whose
    dedupe + quiet-hours (23:00-07:00 IST) rules apply downstream.
    Watch envelopes are never quiet-hours exempt.

This module is deliberately standard-library only: no database, no web
framework, no third-party imports. It runs inside the IntelX process
behind ``ENABLE_STANDING_WATCHES`` and standalone via
``python -m intelx.watches.run_once`` for proofs and operations.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone

UTC = timezone.utc  # 3.11+ name: datetime.UTC is timezone.utc
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

logger = logging.getLogger("intelx.watches")

IST = ZoneInfo("Asia/Kolkata")
STATE_VERSION = 1
ENVELOPE_SCHEMA = "intelx.watch_alert/1"
TRACKING_PARAMS = {
    "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "referrer", "source",
    "cmpid", "ito", "outputType",
}
TITLE_DEDUPE_MIN_CHARS = 40  # shorter titles are too generic to cross-match
PRUNE_DAYS = 90


# ---------------------------------------------------------------------------
# Watch definitions (data, not code — tuning a watch never edits the engine)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FeedSource:
    url: str
    publisher: str


@dataclass(frozen=True)
class ScoreRule:
    """One significance rule. ``where`` is "title" or "title_summary"."""

    name: str
    pattern: str
    weight: int
    where: str = "title"


@dataclass(frozen=True)
class WatchDefinition:
    id: str
    title: str
    owner_value: str  # why the owner would want this watch, in one line
    sources: tuple[FeedSource, ...]
    rules: tuple[ScoreRule, ...]
    excludes: tuple[str, ...]  # regexes; a title match hard-excludes the item
    min_score: int = 4
    max_alerts_per_poll: int = 1
    max_alerts_per_day: int = 3
    baseline_max_age_hours: int = 72
    poll_interval_seconds: int = 1800
    enabled: bool = False
    # Topic domain (TASK-INT-013): every watch declares exactly one domain
    # from intelx.watches.domains.DOMAINS. The domain is the subscription
    # unit for the Universe intel feed (TASK-INT-014) and is stamped on
    # every envelope. "general" is the undeclared fallback, not a home.
    domain: str = "general"
    # Alert policy (TASK-INT-015): an alert scoring at or above this bar is
    # an INSTANT alert (severity "high", quiet-hours exempt, also written
    # to the instant outbox); below it, alerts ride the digest as before.
    # None = this watch never alerts instantly. Per-watch derivation: the
    # watch's heaviest rule plus independent corroboration — a big break,
    # not a routine pass over min_score.
    instant_min_score: int | None = None


_AI_RELEASE_RULES = (
    ScoreRule(
        "release_language",
        r"\b(introducing|announcing|announces|now available|available today|"
        r"available now|launching|releasing|we(?:'re| are) releasing|"
        r"unveiling|open[- ]sourcing|open weights|say hello to|meet the new)\b",
        3,
    ),
    ScoreRule(
        "model_name_with_version",
        r"\b(gpt[-\s]?[0-9]|chatgpt[-\s]?[0-9]|claude\s+(opus|sonnet|haiku)\s+[0-9]|"
        r"claude\s+[0-9]|gemini\s+[0-9]|llama\s+[0-9]|qwen\s*[0-9]|"
        r"deepseek[-\s]?[rv]?[0-9]|grok\s*[0-9]|mistral\s+(large|medium|small))\b",
        3,
    ),
    ScoreRule(
        "developer_availability",
        r"\b(api|developers?|fine[- ]tuning|context window|open[- ]source|"
        r"pricing|per million tokens)\b",
        2,
        where="title_summary",
    ),
    ScoreRule("mentions_model", r"\bmodels?\b", 1),
)

_AI_EXCLUDES = (
    r"\bpodcast\b", r"\bwebinar\b", r"\brecap\b", r"\bnewsletter\b",
    r"\bsponsored\b", r"\bcareers?\b", r"\bhiring\b", r"\bconference\b",
    r"\bsummit\b", r"\bmeetup\b", r"\blivestream\b", r"\binterview\b",
)

WATCH_AI_MODEL_RELEASES = WatchDefinition(
    id="ai_model_releases",
    title="AI model releases",
    owner_value=(
        "FRIDAY and Inference run on Gemini/Groq/OpenRouter models; a new "
        "frontier model, an API change, or an open-weights drop can change "
        "what the fleet should route to — the owner hears about it the "
        "day it ships, not weeks later."
    ),
    sources=(
        FeedSource("https://openai.com/blog/rss.xml", "OpenAI Blog"),
        FeedSource("https://blog.google/technology/ai/rss/", "Google AI Blog"),
        FeedSource("https://huggingface.co/blog/feed.xml", "Hugging Face Blog"),
        # Anthropic is deliberately absent: it has discontinued its public
        # RSS (news/rss.xml, rss.xml, feed.xml, news/feed.xml all 404,
        # probed 2026-11-15 for TASK-INT-007). Claude-release coverage is
        # a known gap — see STANDING_WATCHES.md §5. The news ingester's
        # Anthropic entry carries the same dead URL.
    ),
    rules=_AI_RELEASE_RULES,
    excludes=_AI_EXCLUDES,
    min_score=4,
    max_alerts_per_poll=1,
    max_alerts_per_day=3,
    baseline_max_age_hours=72,
    poll_interval_seconds=1800,
    enabled=True,
    domain="ai_models",
    instant_min_score=6,  # release_language(3) + model_name_with_version(3)
)

WATCH_CRYPTO_MARKET_STRUCTURE = WatchDefinition(
    id="crypto_market_structure",
    title="Crypto market-structure changes",
    owner_value=(
        "Stratex trades Binance demo futures under a strict rulebook; ETF "
        "decisions, listing/delisting notices, leverage or margin rule "
        "changes, and stablecoin regulation change the ground it trades "
        "on. Price chatter is explicitly excluded — structure only."
    ),
    sources=(
        FeedSource("https://www.theblock.co/rss.xml", "The Block"),
        FeedSource("https://www.coindesk.com/arc/outboundfeeds/rss/", "CoinDesk"),
        FeedSource("https://cointelegraph.com/rss", "CoinTelegraph"),
    ),
    rules=(
        ScoreRule(
            "etf_decision",
            r"\b(etf|etn)\b.*\b(approv|reject|delay|filing|launch)|\b(approv|reject).*\betf\b",
            3,
        ),
        ScoreRule(
            "exchange_structure",
            r"\b(delist|delisting|lists?|listing)\b.*\b(binance|coinbase|kraken|exchange)\b|"
            r"\b(binance|coinbase|kraken|exchange)\b.*\b(delist|delisting|lists?|listing)\b|"
            r"\b(leverage|margin)\b.*\b(change|limit|cap|rule|reduc|increas)",
            3,
        ),
        ScoreRule(
            "regulation",
            r"\b(sec|cftc|mica|stablecoin (act|law|bill)|regulat(or|ion|ory))\b",
            2,
            where="title_summary",
        ),
        ScoreRule(
            "venue_incident",
            # Venue set aligned with exchange_structure (kraken included).
            # Mirrored: event-first wire order ("Hack forces Kraken ...")
            # fires just as venue-first does. The withdrawal branches are
            # the D2 fix from the 2026-11-17 shadow proof: a withdrawal
            # suspension IS a venue incident even when the venue is not a
            # named one ("Lighter suspends all withdrawals ..." scored 0).
            # The block stem is closed (block/blocks/blocked/blocking):
            # block\w* also matched "blockchain" (supervisor F1, PR #876).
            r"\b(exchange|binance|coinbase|kraken)\b.*\b(halt|insolvency|breach|hack|outage)\b|"
            r"\b(halt|insolvency|breach|hack|outage)\b.*\b(exchange|binance|coinbase|kraken)\b|"
            r"\b(suspen\w*|halt\w*|paus\w*|freez\w*|frozen|block(?:s|ed|ing)?)\b[^.]{0,40}\bwithdrawals?\b|"
            r"\bwithdrawals?\b[^.]{0,40}\b(suspen\w*|halt\w*|paus\w*|freez\w*|frozen|block(?:s|ed|ing)?)\b",
            3,
        ),
    ),
    excludes=(
        r"\bprice (prediction|analysis|target)\b", r"\bcould (reach|hit|soar)\b",
        r"\banalysts? (say|says|predict)\b", r"\bwhale\b", r"\bmemecoin\b",
        # D1 (shadow proof 2026-11-17): commentary about PAST incidents is
        # not an incident — the FalconX interview ("Binance hack may push
        # institutions to outside custody, FalconX exec says") alerted at 3.
        # Same opinion-guard family as "analysts say" above, plus the AI
        # watch's interview guard.
        r"\b(execs?|executives?|ceo|cfo|founders?|co-founders?) (says|say)\b",
        r"\binterview\b",
        # D3 (shadow proof 2026-11-17): daily roundups reach score 2 via
        # summary regulation mentions and sit one keyword from a false
        # alert; exclude the digest forms outright, as the AI watch
        # excludes newsletters.
        r"\b(roundup|recap|newsletter|digest)\b",
        r"\bwhat happened in crypto today\b",
    ),
    min_score=3,
    max_alerts_per_poll=1,
    max_alerts_per_day=3,
    baseline_max_age_hours=72,
    poll_interval_seconds=1800,
    enabled=True,  # flipped per WATCH350 + BE 01:18 ruling (INT-877 §5.1, behavioral parity); live proof passed
    domain="markets",
    instant_min_score=6,  # any two of the three weight-3 structure rules
)

WATCH_INDIA_TECH_REGULATORY = WatchDefinition(
    id="india_tech_regulatory",
    title="India tech & regulatory news",
    owner_value=(
        "The owner is India-based: DPDP rules, MeitY actions, RBI/SEBI "
        "digital rules, UPI changes, and app bans land directly on his "
        "projects and accounts. Only regulator/structure items pass; "
        "general tech news does not."
    ),
    sources=(
        # Fetch-verified at design time against the ingester's curated set;
        # re-verified live 2026-11-17 before enabling (all three feeds
        # serving fresh items).
        FeedSource("https://timesofindia.indiatimes.com/rssfeeds/296589292.cms", "Times of India"),
        FeedSource("https://inc42.com/feed/", "Inc42"),
        FeedSource("https://yourstory.com/feed", "YourStory"),
    ),
    rules=(
        ScoreRule(
            "regulator_action",
            r"\b(meity|rbi|sebi|trai|cci|dpdp|ministry of electronics)\b",
            3,
        ),
        ScoreRule(
            "rule_change",
            r"\b(draft (bill|rules)|gazette|notification|compliance|mandator|"
            r"ban(s|ned)?|block(s|ed)?|takedown|licen[cs]e)\b",
            2,
            where="title_summary",
        ),
        ScoreRule(
            "payments_structure",
            r"\b(upi|npci|payment aggregator|kyc)\b.*\b(rule|limit|change|mandat|deadline)",
            3,
        ),
    ),
    excludes=(r"\bfunding\b", r"\braises?\b", r"\bstartup\b.*\b(launch|app)\b", r"\breview\b"),
    min_score=3,
    max_alerts_per_poll=1,
    max_alerts_per_day=2,
    baseline_max_age_hours=72,
    poll_interval_seconds=3600,
    enabled=True,  # live proof passed 2026-11-15/16: 1 alert + 1 cap-suppressed, dedupe exact, zero false positives (design doc §5)
    domain="india_regulatory",
    instant_min_score=6,  # regulator_action(3) + payments_structure(3)
)

WATCH_PLATFORM_POLICY = WatchDefinition(
    id="platform_policy",
    title="Creator-platform policy & monetisation changes",
    owner_value=(
        "VyralX publishes on YouTube and the owner's presence runs on "
        "Meta's platforms; partner-programme, monetisation, recommendation "
        "and community-guideline changes decide what she may post and "
        "whether it earns. Product launches and creator marketing do not "
        "pass — policy only."
    ),
    sources=(
        # Fetch-verified 2026-11-18 for TASK-INT-013 (both feeds serving
        # fresh items the same day).
        FeedSource("https://blog.youtube/rss/", "YouTube Official Blog"),
        FeedSource("https://about.fb.com/news/feed/", "Meta Newsroom"),
    ),
    rules=(
        ScoreRule(
            "policy_surface",
            r"\b(partner program(me)?|monetization|monetisation|community "
            r"guidelines|community standards|recommendation guidelines|"
            r"content polic\w+|copyright polic\w+|policies)\b",
            3,
        ),
        ScoreRule("recommendation_system", r"\brecommend\w*\b", 2),
        ScoreRule(
            "change_language",
            r"\b(chang(e|es|ing|ed)|updat(e|es|ing|ed)|new (rule|policy|"
            r"requirement|guideline)s?|eligibility|enforcement|"
            r"demonetiz\w+|demonetis\w+|takedown)\b",
            2,
            where="title_summary",
        ),
        ScoreRule(
            "platform_name",
            r"\b(youtube|instagram|facebook|meta|shorts|reels)\b",
            1,
        ),
    ),
    excludes=(
        r"\bsurvey\w*\b", r"\bpodcast\b", r"\bwebinar\b", r"\brecap\b",
        r"\bsponsored\b", r"\bcelebrat\w+\b", r"\bawards?\b",
    ),
    min_score=4,
    max_alerts_per_poll=1,
    max_alerts_per_day=2,
    baseline_max_age_hours=72,
    poll_interval_seconds=3600,
    enabled=False,  # designed (TASK-INT-013); enables after its own live proof
    domain="platforms_policy",
    instant_min_score=6,  # policy_surface(3) + change_language(2) + platform_name(1)
)

WATCH_FLEET_TOOLS = WatchDefinition(
    id="fleet_tools",
    title="Fleet tools & infrastructure changes",
    owner_value=(
        "Every agent in the Universe is Python on GitHub: CPython security "
        "releases, end-of-life notices and GitHub platform deprecations land "
        "directly on the fleet's runtime and CI. Language-summit talks, "
        "elections and pre-releases do not pass."
    ),
    sources=(
        # Fetch-verified 2026-11-18 for TASK-INT-013 (both feeds serving
        # fresh items the same day; Python Insider carried the 3.12.16
        # security release the fleet's cutover depends on).
        FeedSource("https://blog.python.org/feeds/posts/default", "Python Insider"),
        FeedSource("https://github.blog/feed/", "GitHub Blog"),
    ),
    rules=(
        ScoreRule(
            "security_event",
            r"\b(vulnerabilit\w+|authentication bypass|compromised|"
            r"security advisory|cve-\d{4})\b",
            3,
        ),
        ScoreRule(
            "platform_breaking",
            r"\b(deprecat\w+|sunset|breaking change|end[- ]of[- ]life)\b",
            3,
        ),
        ScoreRule("python_version", r"\bpython 3\.\d+(\.\d+)?\b", 2),
        ScoreRule(
            "release_event",
            r"\b(security (release|update|advisory|fix)|are out|"
            r"now available|is here|released|final release)\b",
            2,
            where="title_summary",
        ),
        ScoreRule(
            "infra_name",
            r"\b(python\.org|pypi|cpython|github)\b",
            1,
            where="title_summary",
        ),
    ),
    excludes=(
        r"\balpha\b", r"\bbeta\b", r"\bcandidate\b", r"\bpreview\b",
        r"\bsummit\b", r"\blightning talks\b", r"\belection\b",
        r"\bnominations?\b", r"\bsponsors?\b",
    ),
    min_score=4,
    max_alerts_per_poll=1,
    max_alerts_per_day=2,
    baseline_max_age_hours=72,
    poll_interval_seconds=3600,
    enabled=False,  # designed (TASK-INT-013); enables after its own live proof
    domain="tools_infra",
    instant_min_score=7,  # security_event(3) + python_version(2) + release_event(2)
)

WATCH_WORLD_EVENTS = WatchDefinition(
    id="world_events",
    title="World events with fleet impact",
    owner_value=(
        "Submarine-cable cuts, large Internet or cloud outages, major cyber "
        "events, disasters and escalations can take fleet infrastructure, "
        "exchanges or the owner's connectivity down with no warning. Only "
        "events with that blast radius pass; general world news, opinion "
        "and sport do not."
    ),
    sources=(
        # Fetch-verified 2026-11-18 for TASK-INT-013 (feed serving fresh
        # items the same day). BBC World was the first choice but its feed
        # could not be verified from the build environment, so it is not
        # shipped on faith.
        FeedSource("https://www.aljazeera.com/xml/rss/all.xml", "Al Jazeera"),
    ),
    rules=(
        ScoreRule(
            "infra_outage",
            r"\b(outage|blackout|internet shutdown|undersea cable|"
            r"submarine cable|data ?cent(re|er) fire|offline across)\b",
            3,
        ),
        ScoreRule(
            "cyber_event",
            r"\b(cyberattack|cyber attack|ransomware|internet disruption|ddos)\b",
            3,
        ),
        ScoreRule(
            "disaster",
            r"\b(earthquake|tsunami|hurricane|cyclone|typhoon|wildfire|floods?)\b",
            2,
        ),
        ScoreRule(
            "escalation",
            r"\b(missile strike|airstrikes?|blockade|invasion|"
            r"ceasefire\b[^.]{0,30}\bcollaps\w+)\b",
            2,
        ),
        ScoreRule(
            "impact_scale",
            r"\b(millions? (without|lose|left)|power grid|state of "
            r"emergency|evacuat\w+|death toll|without (power|internet|"
            r"electricity))\b",
            2,
            where="title_summary",
        ),
        ScoreRule("sanctions", r"\bsanctions\b", 2, where="title_summary"),
    ),
    excludes=(
        # Denials and commentary about an event are not the event (the
        # crypto watch's D1 lesson, applied here from day one).
        r"\brules out\b", r"\bdenies\b", r"\bdenied\b",
        r"\bopinion\b", r"\bpodcast\b", r"\binterview\b", r"\bexplainer\b",
    ),
    min_score=4,
    max_alerts_per_poll=1,
    max_alerts_per_day=2,
    baseline_max_age_hours=72,
    poll_interval_seconds=1800,
    enabled=False,  # designed (TASK-INT-013); enables after its own live proof
    domain="world_events",
    instant_min_score=5,  # infra_outage(3) + impact_scale(2): an outage WITH impact
)

WATCHES: dict[str, WatchDefinition] = {
    w.id: w
    for w in (
        WATCH_AI_MODEL_RELEASES,
        WATCH_CRYPTO_MARKET_STRUCTURE,
        WATCH_INDIA_TECH_REGULATORY,
        WATCH_PLATFORM_POLICY,
        WATCH_FLEET_TOOLS,
        WATCH_WORLD_EVENTS,
    )
}


# ---------------------------------------------------------------------------
# Feed items and parsing (RSS 2.0 + Atom, namespace-tolerant)
# ---------------------------------------------------------------------------


@dataclass
class FeedItem:
    url: str
    title: str
    summary: str
    published_at: datetime | None
    publisher: str
    source_feed: str


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _child_text(el: ET.Element, name: str) -> str:
    for child in el:
        if _local(child.tag) == name:
            return (child.text or "").strip()
    return ""


def _parse_date(raw: str) -> datetime | None:
    raw = (raw or "").strip()
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
        if dt is not None:
            return dt.astimezone(UTC) if dt.tzinfo else dt.replace(tzinfo=UTC)
    except (TypeError, ValueError):
        pass
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt.astimezone(UTC) if dt.tzinfo else dt.replace(tzinfo=UTC)
    except ValueError:
        return None


_WS = re.compile(r"\s+")


def _clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text or "")
    return _WS.sub(" ", text).strip()


def parse_feed(xml_bytes: bytes, source: FeedSource) -> list[FeedItem]:
    """Parse one RSS/Atom document into FeedItems. Never raises on bad XML."""
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        logger.warning("[Watch] Unparseable feed from %s", source.publisher)
        return []
    items: list[FeedItem] = []
    for el in root.iter():
        kind = _local(el.tag)
        if kind == "item":  # RSS 2.0
            url = _child_text(el, "link") or _child_text(el, "guid")
            title = _clean(_child_text(el, "title"))
            summary = _clean(_child_text(el, "description"))
            published = _parse_date(_child_text(el, "pubdate") or _child_text(el, "date"))
        elif kind == "entry":  # Atom
            url = ""
            for child in el:
                if _local(child.tag) == "link":
                    href = child.get("href") or ""
                    rel = child.get("rel") or "alternate"
                    if href and rel in ("alternate", ""):
                        url = href
                        break
                    url = url or href
            title = _clean(_child_text(el, "title"))
            summary = _clean(_child_text(el, "summary") or _child_text(el, "content"))
            published = _parse_date(
                _child_text(el, "published") or _child_text(el, "updated")
            )
        else:
            continue
        if url.startswith("http") and title:
            items.append(
                FeedItem(
                    url=url,
                    title=title,
                    summary=summary[:600],
                    published_at=published,
                    publisher=source.publisher,
                    source_feed=source.url,
                )
            )
    return items


# ---------------------------------------------------------------------------
# Fingerprints and dedupe
# ---------------------------------------------------------------------------


def normalize_url(url: str) -> str:
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").lower()
    netloc = host
    if parts.port and parts.port not in (80, 443):
        netloc = f"{host}:{parts.port}"
    path = parts.path or "/"
    if path != "/" and path.endswith("/"):
        path = path.rstrip("/")
    params = [
        (k, v)
        for k, v in parse_qsl(parts.query, keep_blank_values=True)
        if k.lower() not in TRACKING_PARAMS and not k.lower().startswith("utm_")
    ]
    query = urlencode(sorted(params))
    return urlunsplit((parts.scheme.lower() or "https", netloc, path, query, ""))


def url_fingerprint(url: str) -> str:
    return hashlib.sha256(normalize_url(url).encode("utf-8")).hexdigest()


def normalize_title(title: str) -> str:
    return _WS.sub(" ", re.sub(r"[^a-z0-9 ]", " ", title.lower())).strip()


def title_fingerprint(title: str) -> str | None:
    """Cross-post dedupe key; None for titles too generic to trust."""
    norm = normalize_title(title)
    if len(norm) < TITLE_DEDUPE_MIN_CHARS:
        return None
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Significance scoring (deterministic; every point is explained)
# ---------------------------------------------------------------------------


def score_item(watch: WatchDefinition, item: FeedItem) -> tuple[int, list[str], bool]:
    title_l = item.title.lower()
    for pattern in watch.excludes:
        if re.search(pattern, title_l):
            return 0, [f"excluded:{pattern}"], True
    haystacks = {"title": title_l, "title_summary": f"{title_l} {item.summary.lower()}"}
    score, reasons = 0, []
    for rule in watch.rules:
        if re.search(rule.pattern, haystacks[rule.where]):
            score += rule.weight
            reasons.append(f"{rule.name}:+{rule.weight}")
    return score, reasons, False


# ---------------------------------------------------------------------------
# Persistent seen-store (JSON file, atomic replace, pruned)
# ---------------------------------------------------------------------------


class SeenStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.data: dict[str, Any] = {"version": STATE_VERSION, "watches": {}}
        if path.exists():
            try:
                loaded = json.loads(path.read_text(encoding="utf-8"))
                if loaded.get("version") == STATE_VERSION:
                    self.data = loaded
            except (json.JSONDecodeError, OSError):
                logger.warning("[Watch] Seen-store unreadable; starting fresh: %s", path)

    def section(self, watch_id: str) -> dict[str, Any]:
        section = self.data["watches"].setdefault(
            watch_id,
            {
                "seen": {},
                "title_fps": {},
                "alerts_by_day": {},
                # UTP-026: envelopes persisted with the seen-record and
                # cursor BEFORE outbox delivery, so an interrupt between
                # persist and delivery resumes with exactly one delivery.
                "pending_envelopes": [],
                # UTP-026: durable intake cursor. last_successful_fetch_at
                # (fetch freshness) and newest_observation_at (observation
                # freshness) are tracked separately; an unavailable source
                # advances last_poll_at only, never last_successful_fetch_at.
                "cursor": {},
            },
        )
        # Corrupt persisted shapes degrade to empty, never iterate junk.
        if not isinstance(section.get("pending_envelopes"), list):
            section["pending_envelopes"] = []
        section["pending_envelopes"] = [
            e for e in section["pending_envelopes"] if isinstance(e, dict)
        ]
        if not isinstance(section.get("cursor"), dict):
            section["cursor"] = {}
        return section

    def mark(
        self,
        watch_id: str,
        item: FeedItem,
        status: str,
        *,
        fired_at: datetime | None = None,
    ) -> None:
        section = self.section(watch_id)
        fp = url_fingerprint(item.url)
        section["seen"][fp] = {
            "status": status,
            "title": item.title,
            "url": item.url,
            "first_seen": datetime.now(UTC).isoformat(),
            "published_at": item.published_at.isoformat() if item.published_at else None,
            "fired_at": fired_at.isoformat() if fired_at else None,
        }
        tfp = title_fingerprint(item.title)
        if tfp:
            section["title_fps"][tfp] = fp
        if status == "alerted" and fired_at is not None:
            day = fired_at.astimezone(IST).date().isoformat()
            section["alerts_by_day"][day] = section["alerts_by_day"].get(day, 0) + 1

    def alerts_today(self, watch_id: str, now: datetime) -> int:
        day = now.astimezone(IST).date().isoformat()
        return int(self.section(watch_id)["alerts_by_day"].get(day, 0))

    def save(self) -> None:
        cutoff = datetime.now(UTC) - timedelta(days=PRUNE_DAYS)
        for section in self.data["watches"].values():
            seen = section.get("seen", {})
            for fp in [
                fp
                for fp, rec in seen.items()
                if rec.get("status") not in ("alerted", "suppressed_budget")
                and (rec.get("first_seen") or "") < cutoff.isoformat()
            ]:
                del seen[fp]
            live = set(seen)
            section["title_fps"] = {
                t: f for t, f in section.get("title_fps", {}).items() if f in live
            }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)


# ---------------------------------------------------------------------------
# Alert outbox (JSONL envelopes for TASK-PRO-001 to drain and deliver)
# ---------------------------------------------------------------------------


class Outbox:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, envelope: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(envelope, ensure_ascii=False) + "\n")


def read_outbox_envelopes(path: Path) -> dict[str, Any]:
    """Read-only outbox snapshot for the TASK-INT-060 HTTP handoff.

    The FRIDAY drainer no longer shares a filesystem with this
    producer (fleet split), so envelopes cross over HTTP instead of
    a sibling-file tail. Returns every complete, parseable envelope
    line plus the file size and a malformed count; a missing outbox
    is the normal watches-not-enabled state (empty, size 0). The
    consumer dedupes on ``dedupe_key``, so returning the full list
    every poll is safe.
    """
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return {"size": 0, "envelopes": [], "malformed": 0}
    envelopes: list[dict[str, Any]] = []
    malformed = 0
    for raw_line in data.split(b"\n"):
        line = raw_line.strip()
        if not line:
            continue
        try:
            row = json.loads(line.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            malformed += 1
            continue
        if not isinstance(row, dict) or row.get("schema") != ENVELOPE_SCHEMA:
            malformed += 1
            continue
        envelopes.append(row)
    return {"size": len(data), "envelopes": envelopes, "malformed": malformed}


def build_envelope(
    watch: WatchDefinition,
    item: FeedItem,
    score: int,
    reasons: list[str],
    now: datetime,
    *,
    alert_class: str = "digest",
) -> dict[str, Any]:
    # TASK-INT-015: two alert classes. "digest" is the historical envelope
    # (severity info, quiet hours apply). "instant" is a big break:
    # severity high (the fleet's existing severity vocabulary), exempt
    # from quiet hours, and additionally written to the instant outbox.
    instant = alert_class == "instant"
    fp = url_fingerprint(item.url)
    return {
        "schema": ENVELOPE_SCHEMA,
        "envelope_id": hashlib.sha256(f"{watch.id}:{fp}".encode()).hexdigest(),
        "dedupe_key": f"intelx.watch:{watch.id}:{fp[:16]}",
        "watch_id": watch.id,
        "domain": watch.domain,
        "alert_class": alert_class,
        "severity": "high" if instant else "info",
        "quiet_hours_exempt": instant,
        "title": item.title,
        "summary": item.summary[:300],
        "url": item.url,
        "publisher": item.publisher,
        "published_at": item.published_at.isoformat() if item.published_at else None,
        "fired_at": now.isoformat(),
        "score": score,
        "score_reasons": reasons,
        "provenance": {
            "source_feed": item.source_feed,
            "fetched_at": now.isoformat(),
            "task": "TASK-INT-007",
        },
    }


# ---------------------------------------------------------------------------
# Fetching (injectable; stdlib default)
# ---------------------------------------------------------------------------


class Fetcher(Protocol):
    async def fetch(self, url: str) -> tuple[int, bytes]: ...


class UrllibFetcher:
    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    async def fetch(self, url: str) -> tuple[int, bytes]:
        return await asyncio.to_thread(self._fetch_sync, url)

    def _fetch_sync(self, url: str) -> tuple[int, bytes]:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "IntelX-Watch/1.0 (FRIDAY Universe; TASK-INT-007)",
                "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as err:
            return err.code, b""
        except (urllib.error.URLError, TimeoutError, OSError):
            return 0, b""


# ---------------------------------------------------------------------------
# The watch service
# ---------------------------------------------------------------------------


@dataclass
class PollResult:
    watch_id: str
    fetched: int = 0
    duplicates: int = 0
    baselined: int = 0
    below_threshold: int = 0
    suppressed_budget: list[dict[str, Any]] = field(default_factory=list)
    alerted: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    # TASK-INT-014: Universe intel feed accounting (0 unless the feed hook
    # is enabled). feed_errors counts exceptions AND publisher verdicts
    # that mean "not delivered" — a silent feed is a visible feed here.
    feed_published: int = 0
    feed_errors: int = 0
    # TASK-INT-015: how many of this poll's alerts were instant-class.
    alerted_instant: int = 0
    # UTP-026: source freshness, explicit so an unavailable source never
    # reads as fresh zero findings.
    source_state: str = "ok"
    last_successful_fetch_at: str | None = None
    newest_observation_at: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "watch_id": self.watch_id,
            "fetched": self.fetched,
            "duplicates": self.duplicates,
            "baselined": self.baselined,
            "below_threshold": self.below_threshold,
            "suppressed_budget": self.suppressed_budget,
            "alerted": self.alerted,
            "errors": self.errors,
            "feed_published": self.feed_published,
            "feed_errors": self.feed_errors,
            "alerted_instant": self.alerted_instant,
            "source_state": self.source_state,
            "last_successful_fetch_at": self.last_successful_fetch_at,
            "newest_observation_at": self.newest_observation_at,
        }


def default_state_path() -> Path:
    return Path(os.environ.get("INTELX_WATCH_STATE_PATH", "./data/watches/state.json"))


def default_outbox_path() -> Path:
    return Path(os.environ.get("INTELX_WATCH_OUTBOX_PATH", "./data/watches/outbox.jsonl"))


def default_instant_outbox_path(outbox_path: Path) -> Path:
    """The instant lane (TASK-INT-015): sibling of the main outbox unless
    INTELX_WATCH_INSTANT_OUTBOX_PATH says otherwise."""
    override = os.environ.get("INTELX_WATCH_INSTANT_OUTBOX_PATH")
    if override:
        return Path(override)
    return outbox_path.parent / "instant_outbox.jsonl"


# ---------------------------------------------------------------------------
# UTP-040 validation helpers: persisted/outbox data is untrusted input.
# Junk or secret-shaped values are refused and never echoed back.
# ---------------------------------------------------------------------------

_UTP040_MAX_RECEIPTS = 100
_UTP040_MAX_STORED_RECEIPTS = 1000
_UTP040_IDENTITY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,511}$")
_UTP040_SINK_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{0,63}$")
_UTP040_JWT_RE = re.compile(
    r"^[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}$"
)
_UTP040_SECRET_MARKER_RE = re.compile(
    r"(?i)(bearer\s|api[_-]?key|access[_-]?token|refresh[_-]?token"
    r"|client[_-]?secret|password|passwd|private[_-]?key|github_pat_"
    r"|gh[pousr]_|sk-[A-Za-z0-9]|xox[baprs]-|AKIA[0-9A-Z]{16}|-----BEGIN)"
)
_UTP040_SECRET_QUERY_NAMES = {
    "token", "key", "secret", "password", "passwd", "api_key", "apikey",
    "access_token", "auth", "authorization", "signature", "sig",
    "client_secret", "private_key",
}
_UTP040_OPAQUE_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_-]{32,}$")


def _utp040_secret_shaped(value: str) -> bool:
    return bool(
        _UTP040_SECRET_MARKER_RE.search(value) or _UTP040_JWT_RE.match(value)
    )


def _utp040_valid_identity(value: Any, max_len: int = 512) -> bool:
    """ASCII-only identity (envelope/dedupe/watch id); no combining marks,
    no whitespace, no secret-shaped values."""
    return (
        type(value) is str
        and 0 < len(value) <= max_len
        and value.isascii()
        and bool(_UTP040_IDENTITY_RE.match(value))
        and not _utp040_secret_shaped(value)
    )


def _utp040_valid_sink(value: Any) -> bool:
    if type(value) is not str or not value.isascii():
        return False
    if not _UTP040_SINK_RE.match(value) or _utp040_secret_shaped(value):
        return False
    # A long hex/base64 blob is a credential shape, not a sink name.
    if len(value) >= 32 and re.fullmatch(r"[A-Fa-f0-9]+", value):
        return False
    return True


def _utp040_parse_aware_iso(value: Any) -> datetime | None:
    """Timezone-aware ISO timestamp or None; junk/naive/secret refused."""
    if type(value) is not str or not value.isascii() or len(value) > 64:
        return None
    if "T" not in value or _utp040_secret_shaped(value):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed


def _utp040_valid_url(value: Any) -> bool:
    if type(value) is not str or not value.isascii() or len(value) > 2048:
        return False
    if _utp040_secret_shaped(value):
        return False
    try:
        parts = urlsplit(value)
        _ = parts.port
    except ValueError:
        return False
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    if parts.username or parts.password:
        return False
    # Query, fragment and semicolon path parameters are all places a
    # credential can hide; check every name/value shape in each.
    param_texts = [parts.query, parts.fragment]
    param_texts += [seg.split(";", 1)[1] for seg in parts.path.split("/")
                    if ";" in seg]
    for text in param_texts:
        for pair in re.split(r"[&;]", text):
            if not pair:
                continue
            name, _, val = pair.partition("=")
            if unquote(name).lower() in _UTP040_SECRET_QUERY_NAMES:
                return False
            if _UTP040_OPAQUE_SEGMENT_RE.match(unquote(val)):
                return False
            if _UTP040_OPAQUE_SEGMENT_RE.match(unquote(pair)):
                return False
    for segment in parts.path.split("/"):
        if _UTP040_OPAQUE_SEGMENT_RE.match(unquote(segment.split(";", 1)[0])):
            return False
    return True


def _utp040_valid_receipt(rec: Any, envelope_id: str) -> dict[str, Any] | None:
    """Strict stored-receipt shape; anything forged/junk is not delivered."""
    if not isinstance(rec, dict):
        return None
    if set(rec.keys()) != {"envelope_id", "state", "delivered_at", "sink"}:
        return None
    if rec.get("envelope_id") != envelope_id or rec.get("state") != "delivered":
        return None
    delivered = _utp040_parse_aware_iso(rec.get("delivered_at"))
    if delivered is None or not _utp040_valid_sink(rec.get("sink")):
        return None
    return {
        "envelope_id": envelope_id,
        "state": "delivered",
        "delivered_at": delivered.isoformat(),
        "sink": rec["sink"],
    }


def _utp040_valid_envelope(env: Any, watch_id: str) -> bool:
    return (
        isinstance(env, dict)
        and env.get("watch_id") == watch_id
        and _utp040_valid_identity(env.get("envelope_id"))
        and _utp040_valid_identity(env.get("dedupe_key"))
        and _utp040_valid_url(env.get("url"))
    )


def _utp040_schedule(
    section: dict[str, Any], poll_interval: Any
) -> tuple[str, str | None, str | None]:
    """('absent'|'valid'|'invalid', last_poll_at, next_due_at).

    Both timestamps must be timezone-aware ISO strings with next after
    last, and the poll interval a sane positive int; typed junk (ints,
    bools, lists, naive/secret strings) is 'invalid', never armed.
    """
    if (
        type(poll_interval) is not int
        or not 1 <= poll_interval <= 7 * 86400
    ):
        return ("invalid", None, None)
    last_raw = section.get("last_poll_at")
    next_raw = section.get("next_due_at")
    if last_raw is None and next_raw is None:
        return ("absent", None, None)
    last = _utp040_parse_aware_iso(last_raw)
    nxt = _utp040_parse_aware_iso(next_raw)
    if last is None or nxt is None or nxt <= last:
        return ("invalid", None, None)
    if nxt - last > timedelta(days=7):
        return ("invalid", None, None)
    return ("valid", last.isoformat(), nxt.isoformat())



class WatchService:
    def __init__(
        self,
        *,
        state_path: Path | None = None,
        outbox_path: Path | None = None,
        fetcher: Fetcher | None = None,
        feed_publisher: Any = None,
        feed_enabled: bool | None = None,
        instant_outbox_path: Path | None = None,
    ) -> None:
        self.store = SeenStore(state_path or default_state_path())
        self.outbox = Outbox(outbox_path or default_outbox_path())
        # TASK-INT-015: instant-class envelopes are ALSO appended here, so
        # a fast-lane drainer can deliver big breaks immediately while the
        # main outbox remains the complete record (consumers dedupe on
        # dedupe_key, the field's documented purpose).
        self.instant_outbox = Outbox(
            instant_outbox_path or default_instant_outbox_path(self.outbox.path)
        )
        self.fetcher = fetcher or UrllibFetcher()
        # TASK-INT-014: optional Universe intel feed hook. feed_publisher is
        # an async callable taking an IntelFeedEntry; feed_enabled=None
        # defers to INTELX_WATCH_FEED_ENABLED (default off, so deploying
        # this code changes nothing until the coordinator enables it).
        self.feed_publisher = feed_publisher
        self.feed_enabled = feed_enabled

    def _flush_pending_envelopes(self, watch_id: str) -> list[dict[str, Any]]:
        """Deliver persisted pending envelopes to the outbox exactly once."""
        section = self.store.section(watch_id)
        pending = section.get("pending_envelopes") or []
        if not pending:
            return []
        existing = {
            e.get("dedupe_key")
            for e in read_outbox_envelopes(self.outbox.path)["envelopes"]
        }
        existing_instant = {
            e.get("dedupe_key")
            for e in read_outbox_envelopes(self.instant_outbox.path)["envelopes"]
        }
        flushed: list[dict[str, Any]] = []
        for envelope in pending:
            if envelope.get("dedupe_key") not in existing:
                self.outbox.append(envelope)
            if (
                envelope.get("alert_class") == "instant"
                and envelope.get("dedupe_key") not in existing_instant
            ):
                self.instant_outbox.append(envelope)
            flushed.append(envelope)
        section["pending_envelopes"] = []
        self.store.save()
        return flushed

    async def poll_once(
        self, watch: WatchDefinition, *, now: datetime | None = None
    ) -> PollResult:
        now = now or datetime.now(UTC)
        result = PollResult(watch_id=watch.id)
        section = self.store.section(watch.id)
        first_run = not section["seen"]
        self._flush_pending_envelopes(watch.id)

        items: list[FeedItem] = []
        fetch_successes = 0
        for source in watch.sources:
            try:
                status, payload = await self.fetcher.fetch(source.url)
                if status != 200 or not payload:
                    result.errors.append(f"{source.publisher}: HTTP {status}")
                    continue
                fetch_successes += 1
                items.extend(parse_feed(payload, source))
            except Exception as err:  # a dead feed must not kill the watch
                result.errors.append(f"{source.publisher}: {err!r}")
        result.fetched = len(items)

        baseline_cutoff = now - timedelta(hours=watch.baseline_max_age_hours)
        candidates: list[tuple[FeedItem, int, list[str]]] = []
        for item in items:
            fp = url_fingerprint(item.url)
            tfp = title_fingerprint(item.title)
            if fp in section["seen"] or (tfp and tfp in section["title_fps"]):
                result.duplicates += 1
                continue
            if first_run and (
                item.published_at is None or item.published_at < baseline_cutoff
            ):
                self.store.mark(watch.id, item, "baseline")
                result.baselined += 1
                continue
            score, reasons, excluded = score_item(watch, item)
            if excluded or score < watch.min_score:
                self.store.mark(
                    watch.id, item, "excluded" if excluded else "below_threshold"
                )
                result.below_threshold += 1
                continue
            candidates.append((item, score, reasons))

        # TASK-INT-879: suppression order is score-first, recency second.
        # The INT-876 soak's day-7 anomaly (a score-5 item suppressed by
        # budget while a newer score-3 item alerted) showed newest-first
        # lets a lower-value alert take the single per-poll slot. Score is
        # the watch's judgement of importance, so the highest score takes
        # the slot; ties still break newest-first (the v1 behaviour). An
        # instant-class item (score >= instant_min_score) can therefore
        # never lose its slot to a lower-score digest item in the same poll.
        candidates.sort(
            key=lambda c: (
                c[1],
                c[0].published_at or datetime.min.replace(tzinfo=UTC),
            ),
            reverse=True,
        )
        budget_left = watch.max_alerts_per_day - self.store.alerts_today(watch.id, now)
        allowance = max(0, min(watch.max_alerts_per_poll, budget_left))
        feed_envelopes: list[dict[str, Any]] = []
        for idx, (item, score, reasons) in enumerate(candidates):
            if idx < allowance:
                # TASK-INT-015: classify against the watch's instant bar.
                alert_class = (
                    "instant"
                    if watch.instant_min_score is not None
                    and score >= watch.instant_min_score
                    else "digest"
                )
                envelope = build_envelope(
                    watch, item, score, reasons, now, alert_class=alert_class
                )
                if alert_class == "instant":
                    result.alerted_instant += 1
                self.store.mark(watch.id, item, "alerted", fired_at=now)
                section["pending_envelopes"].append(envelope)
                result.alerted.append(envelope)
                feed_envelopes.append(envelope)
            else:
                self.store.mark(watch.id, item, "suppressed_budget")
                result.suppressed_budget.append(
                    {"title": item.title, "url": item.url, "score": score}
                )
        # UTP-040: persist the observation schedule so "armed" is
        # positive evidence (watch ID + next due), not silence.
        if (
            now.tzinfo is not None
            and now.utcoffset() is not None
            and type(watch.poll_interval_seconds) is int
            and 1 <= watch.poll_interval_seconds <= 7 * 86400
        ):
            section["last_poll_at"] = now.isoformat()
            section["next_due_at"] = (
                now + timedelta(seconds=watch.poll_interval_seconds)
            ).isoformat()
        cursor = section["cursor"]
        cursor["last_poll_at"] = now.isoformat()
        if fetch_successes:
            cursor["last_successful_fetch_at"] = now.isoformat()
            observed = [
                item.published_at for item in items if item.published_at is not None
            ]
            if observed:
                newest = max(observed).isoformat()
                if newest > (cursor.get("newest_observation_at") or ""):
                    cursor["newest_observation_at"] = newest
            result.source_state = "ok" if not result.errors else "degraded"
        else:
            result.source_state = (
                "stale" if cursor.get("last_successful_fetch_at") else "unavailable"
            )
        cursor["last_error"] = "; ".join(result.errors)
        cursor["source_state"] = result.source_state
        result.last_successful_fetch_at = cursor.get("last_successful_fetch_at")
        result.newest_observation_at = cursor.get("newest_observation_at")
        self.store.save()
        self._flush_pending_envelopes(watch.id)
        for envelope in feed_envelopes:
            await self._publish_to_feed(watch, envelope, result)
        logger.info(
            "[Watch:%s] fetched=%d alerted=%d suppressed=%d dup=%d baseline=%d below=%d",
            watch.id,
            result.fetched,
            len(result.alerted),
            len(result.suppressed_budget),
            result.duplicates,
            result.baselined,
            result.below_threshold,
        )
        return result

    # -- UTP-040: armed vs delivery-pending vs delivered ------------------

    def status(self, watch: WatchDefinition) -> dict[str, Any]:
        """Positive watch evidence, with delivery states kept distinct.

        ``armed_waiting`` means the watch is enabled, has a persisted
        valid next-due observation, and has zero delivery receipts —
        silence alone is never reported as armed, and junk/typed-junk
        persisted schedule data is ``schedule_invalid`` (not armed,
        never echoed). An outbox envelope is ``delivery_pending`` until
        a strictly-valid delivery receipt is recorded for it; only then
        is it ``delivered``. Secret-shaped envelope/dedupe/url/watch-id
        values are refused (counted, never echoed). Duplicate envelopes
        collapse to one receipt; the receipt list is capped with a
        truncation reason. ``armed`` stays True in the pending/delivered
        states: delivery does not disarm the watch.
        """
        watch_id = getattr(watch, "id", None)
        poll_interval = getattr(watch, "poll_interval_seconds", None)
        interval_ok = (
            type(poll_interval) is int and 1 <= poll_interval <= 7 * 86400
        )
        base: dict[str, Any] = {
            "watch_id": None,
            "armed": False,
            "state": "invalid_identity",
            "poll_interval_seconds": poll_interval if interval_ok else None,
            "last_poll_at": None,
            "next_due_at": None,
            "delivery_receipts": [],
            "receipts_total": 0,
            "receipts_truncated": False,
            "truncation_reason": None,
            "invalid_envelope_count": 0,
        }
        if not _utp040_valid_identity(watch_id, max_len=128):
            return base
        base["watch_id"] = watch_id
        section_invalid = False
        try:
            section = self.store.section(watch_id)
        except (AttributeError, TypeError, KeyError):
            section, section_invalid = {}, True
        if not isinstance(section, dict):
            section, section_invalid = {}, True
        recorded = section.get("delivery_receipts", {})
        if not isinstance(recorded, dict):
            recorded = {}
        receipts: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        invalid_envelopes = 0
        try:
            envelopes = read_outbox_envelopes(self.outbox.path)["envelopes"]
        except (OSError, AttributeError, TypeError, KeyError):
            envelopes = []
        for env in envelopes:
            if not isinstance(env, dict) or env.get("watch_id") != watch_id:
                continue
            if not _utp040_valid_envelope(env, watch_id):
                invalid_envelopes += 1
                continue
            envelope_id = env["envelope_id"]
            if envelope_id in seen_ids:
                continue
            seen_ids.add(envelope_id)
            rec = _utp040_valid_receipt(recorded.get(envelope_id), envelope_id)
            observed = _utp040_parse_aware_iso(env.get("published_at"))
            fired = _utp040_parse_aware_iso(env.get("fired_at"))
            receipts.append(
                {
                    "envelope_id": envelope_id,
                    "dedupe_key": env["dedupe_key"],
                    "url": env["url"],
                    "observed_at": observed.isoformat() if observed else None,
                    "fired_at": fired.isoformat() if fired else None,
                    "state": "delivered" if rec else "delivery_pending",
                    "delivered_at": rec["delivered_at"] if rec else None,
                    "sink": rec["sink"] if rec else None,
                }
            )
        schedule_kind, last_poll_at, next_due_at = _utp040_schedule(
            section, poll_interval
        )
        if section_invalid:
            schedule_kind, last_poll_at, next_due_at = "invalid", None, None
        enabled = getattr(watch, "enabled", None) is True
        if not enabled:
            state = "disabled"
        elif any(r["state"] == "delivery_pending" for r in receipts):
            state = "delivery_pending"
        elif receipts:
            state = "delivered"
        elif schedule_kind == "valid":
            state = "armed_waiting"
        elif schedule_kind == "invalid":
            state = "schedule_invalid"
        else:
            state = "never_polled"
        total = len(receipts)
        truncated = total > _UTP040_MAX_RECEIPTS
        base.update(
            {
                "armed": enabled and schedule_kind != "invalid",
                "state": state,
                "last_poll_at": last_poll_at,
                "next_due_at": next_due_at,
                "delivery_receipts": receipts[:_UTP040_MAX_RECEIPTS],
                "receipts_total": total,
                "receipts_truncated": truncated,
                "truncation_reason": (
                    f"receipt_cap_{_UTP040_MAX_RECEIPTS}" if truncated else None
                ),
                "invalid_envelope_count": invalid_envelopes,
            }
        )
        return base

    def record_delivery(
        self,
        watch: WatchDefinition,
        envelope_id: str,
        *,
        delivered_at: datetime | None = None,
        sink: str = "mock",
    ) -> dict[str, Any] | None:
        """Record one delivery receipt for an outbox envelope.

        Idempotent: recording the same envelope again returns the
        existing valid receipt and never creates a second one. Typed
        refusal (None, never an exception, nothing stored/echoed) for:
        non-ASCII/secret-shaped envelope id or sink, naive delivered_at,
        unknown or invalid envelope, non-dict persisted section, or a
        full receipt store.
        """
        watch_id = getattr(watch, "id", None)
        if not _utp040_valid_identity(watch_id, max_len=128):
            return None
        if not _utp040_valid_identity(envelope_id):
            return None
        if delivered_at is not None and (
            not isinstance(delivered_at, datetime)
            or delivered_at.tzinfo is None
            or delivered_at.utcoffset() is None
        ):
            return None
        if not _utp040_valid_sink(sink):
            return None
        try:
            section = self.store.section(watch_id)
        except (AttributeError, TypeError, KeyError):
            return None
        if not isinstance(section, dict):
            return None
        recorded = section.get("delivery_receipts", {})
        if not isinstance(recorded, dict):
            recorded = {}
            section["delivery_receipts"] = recorded
        existing = _utp040_valid_receipt(recorded.get(envelope_id), envelope_id)
        if existing is not None:
            return dict(existing)
        try:
            envelopes = read_outbox_envelopes(self.outbox.path)["envelopes"]
        except (OSError, AttributeError, TypeError, KeyError):
            return None
        known = {
            env["envelope_id"]
            for env in envelopes
            if _utp040_valid_envelope(env, watch_id)
        }
        if envelope_id not in known:
            return None
        if (
            envelope_id not in recorded
            and len(recorded) >= _UTP040_MAX_STORED_RECEIPTS
        ):
            return None
        receipt = {
            "envelope_id": envelope_id,
            "state": "delivered",
            "delivered_at": (delivered_at or datetime.now(UTC)).isoformat(),
            "sink": sink,
        }
        recorded[envelope_id] = receipt
        section["delivery_receipts"] = recorded
        try:
            self.store.save()
        except (AttributeError, TypeError, KeyError, OSError):
            return None
        return dict(receipt)

    # -- TASK-INT-014: Universe intel feed --------------------------------

    #: Publisher verdicts that mean the entry did NOT reach the feed.
    _FEED_NOT_DELIVERED = frozenset(
        {"disabled", "skipped_mock", "blocked_missing_credential", "error", "failed_upstream"}
    )

    def _feed_hook_enabled(self) -> bool:
        if self.feed_enabled is not None:
            return self.feed_enabled
        return os.environ.get("INTELX_WATCH_FEED_ENABLED", "").lower() in {
            "1",
            "true",
            "yes",
        }

    async def _publish_to_feed(
        self, watch: WatchDefinition, envelope: dict[str, Any], result: PollResult
    ) -> None:
        """Broadcast one alerted envelope to the Universe intel feed.

        Failure-isolated by design: the outbox (TASK-PRO-001's channel) is
        already written when this runs, and a feed failure must never fail
        the poll — it is counted in the PollResult and logged instead. The
        feed package is imported lazily so this engine stays importable
        with the standard library alone (its INT-007 design rule); with
        the hook off, the import never happens.
        """
        if not self._feed_hook_enabled():
            return
        try:
            from intelx.feed.entries import IntelFeedEntry, publish_feed_entry

            entry = IntelFeedEntry(
                entry_id=envelope["dedupe_key"],
                headline=envelope["title"],
                summary=envelope["summary"],
                domain=watch.domain,
                category="watch_alert",
                topics=[watch.domain, watch.id],
                sources=[
                    {
                        "url": envelope["url"],
                        "title": envelope["title"],
                        "publisher": envelope["publisher"],
                    }
                ],
            )
            if self.feed_publisher is not None:
                outcome = await self.feed_publisher(entry)
            else:
                outcome = await publish_feed_entry(entry)
            status = outcome.get("status") if isinstance(outcome, dict) else None
            if status in self._FEED_NOT_DELIVERED:
                result.feed_errors += 1
                logger.warning(
                    "[Watch:%s] intel feed did not deliver %s: status=%s",
                    watch.id,
                    entry.entry_id,
                    status,
                )
            else:
                result.feed_published += 1
        except Exception:  # the feed must never break the watch
            result.feed_errors += 1
            logger.exception(
                "[Watch:%s] intel feed publish failed for %s",
                watch.id,
                envelope.get("dedupe_key"),
            )


class WatchRunner:
    """Background loop over enabled watches; mirrors NewsIngester's shape."""

    def __init__(
        self,
        service: WatchService | None = None,
        *,
        domains: set[str] | None = None,
    ) -> None:
        self.service = service or WatchService()
        # TASK-INT-013: a runner can be scoped to a set of domains (e.g. a
        # second process that owns only the new domains while they prove
        # themselves). None = every domain, the historical behaviour.
        self.domains = domains
        self._task: asyncio.Task | None = None
        self._running = False

    async def _loop(self) -> None:
        enabled = [
            w
            for w in WATCHES.values()
            if w.enabled and (self.domains is None or w.domain in self.domains)
        ]
        logger.info(
            "[WatchRunner] Standing watches started: %s",
            ", ".join(w.id for w in enabled) or "(none enabled)",
        )
        while self._running:
            for watch in enabled:
                try:
                    await self.service.poll_once(watch)
                except Exception:
                    logger.exception("[WatchRunner] Poll failed for %s", watch.id)
            if self._running:
                await asyncio.sleep(min(w.poll_interval_seconds for w in enabled))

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
        logger.info("[WatchRunner] Stopped.")


def with_overrides(watch: WatchDefinition, **overrides: Any) -> WatchDefinition:
    """Return a copy of a watch definition with config overrides (ops/proofs)."""
    return replace(watch, **overrides)
