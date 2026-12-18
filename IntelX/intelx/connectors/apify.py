"""INTELX Apify scraping connector (owner order 2026-12-18).

Apify runs hosted scraping "actors" (e.g. website-content-crawler,
tweet/reddit scrapers). This connector mirrors the Tavily/Exa search
provider pattern: no token -> empty list (graceful degradation),
HTTP/transport failures raise ProviderError carrying provider/status
details only. The token is sent in the Authorization header and is
never logged, never placed in a URL, and never embedded in errors.

The default actor is Apify's website-content-crawler, so
``fetch(url)`` returns the page as a SearchResult (url/title/text
snippet) that drops into the existing research pipeline. Callers may
pass ``actor_id`` / ``actor_input`` kwargs to run a different actor
(e.g. a social scraper) with its own input shape; dataset items are
normalised from the common url/title/text field spellings.
"""

import logging
import urllib.parse
from typing import Any

import httpx

from intelx.connectors.base import BaseConnector
from intelx.connectors.search import SearchResult
from intelx.core.errors import ProviderError

logger = logging.getLogger(__name__)

DEFAULT_ACTOR_ID = "apify/website-content-crawler"
_API_BASE = "https://api.apify.com/v2"


class ApifyScrapeConnector(BaseConnector):
    """Apify actor-based scraping integration."""

    def __init__(
        self,
        api_token: str | None = None,
        actor_id: str | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        **kwargs: Any,
    ) -> None:
        super().__init__(
            name="apify_scrape",
            capabilities=["web_scrape", "actor_scrape", "structured_extraction"],
            required_credentials=["APIFY_API_TOKEN"],
            classification="EXTERNAL_SCRAPE",
            **kwargs,
        )
        self.api_token = api_token
        self.actor_id = actor_id or DEFAULT_ACTOR_ID
        self._transport = transport

    async def fetch(self, target: str, **kwargs: Any) -> list[SearchResult]:
        """Run an Apify actor synchronously and normalise dataset items.

        ``target`` is the URL to scrape with the default actor input.
        ``actor_id`` overrides the configured actor; ``actor_input``
        replaces the default input entirely (for actors whose input is
        not a start-URL list). ``max_results`` caps returned items.
        """
        if not self.api_token:
            return []

        actor_id = kwargs.get("actor_id") or self.actor_id
        actor_input = kwargs.get("actor_input")
        if actor_input is None:
            actor_input = {
                "startUrls": [{"url": target}],
                "maxCrawlPages": 1,
            }
        max_results = kwargs.get("max_results", 10)
        # Apify actor ids in URLs use "~" between owner and name.
        actor_path = urllib.parse.quote(actor_id.replace("/", "~"), safe="~")
        url = f"{_API_BASE}/acts/{actor_path}/run-sync-get-dataset-items"
        try:
            async with httpx.AsyncClient(transport=self._transport, timeout=120.0) as client:
                resp = await client.post(
                    url,
                    json=actor_input,
                    headers={"Authorization": f"Bearer {self.api_token}"},
                )
                if resp.status_code not in (200, 201):
                    raise ProviderError(
                        "Apify actor run returned non-success status",
                        details={"provider": "apify", "status_code": resp.status_code},
                    )
                items = resp.json()
                if not isinstance(items, list):
                    raise ProviderError(
                        "Apify actor run returned an invalid dataset payload",
                        details={"provider": "apify"},
                    )
                results: list[SearchResult] = []
                for item in items:
                    if not isinstance(item, dict):
                        continue
                    item_url = item.get("url") or item.get("loadedUrl") or target
                    title = item.get("title") or item.get("name") or ""
                    text = (
                        item.get("text")
                        or item.get("markdown")
                        or item.get("content")
                        or item.get("fullText")
                        or ""
                    )
                    results.append(
                        SearchResult(url=item_url, title=title, snippet=text[:500])
                    )
                    if len(results) >= max_results:
                        break
                return results
        except ProviderError:
            raise
        except Exception as e:
            logger.warning("Apify scrape request failed (%s)", type(e).__name__)
            raise ProviderError(
                "Apify scrape request failed",
                details={"provider": "apify", "error_class": type(e).__name__},
            ) from e
