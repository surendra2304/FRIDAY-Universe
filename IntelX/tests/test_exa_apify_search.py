"""Tests for Exa search provider and Apify scraping connector.

Owner order 2026-12-18: Exa and Apify are real IntelX providers,
mirroring the Tavily pattern (see test_tavily_search.py). All HTTP is
mocked via httpx.MockTransport — no live keys, no network.
"""

import json

import httpx
import pytest

from intelx.connectors.apify import ApifyScrapeConnector
from intelx.connectors.search import ExaSearchConnector, WebSearchConnector
from intelx.core.errors import ProviderError
from intelx.core.settings import Settings


@pytest.mark.asyncio
async def test_exa_connector_empty_key():
    """Exa returns empty results when no API key is configured."""
    connector = ExaSearchConnector(api_key=None)
    assert await connector.fetch("test query") == []


@pytest.mark.asyncio
async def test_exa_connector_success_mock_transport():
    """Exa parses structured responses and sends the key as a header."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        assert request.url == "https://api.exa.ai/search"
        assert request.headers.get("x-api-key") == "test-exa-key"
        payload = json.loads(request.content)
        assert payload["query"] == "autonomous AI"
        assert payload["numResults"] == 5
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "url": "https://example.com/ai-research",
                        "title": "AI Research Breakthrough",
                        "text": "A major breakthrough in multi-agent intelligence.",
                    },
                    {
                        "url": "https://example.com/battery-tech",
                        "title": "Solid State Battery Testing",
                        "highlights": ["Energy density reached 450 Wh/kg."],
                    },
                ]
            },
        )

    transport = httpx.MockTransport(mock_handler)
    connector = ExaSearchConnector(api_key="test-exa-key", transport=transport)
    results = await connector.fetch("autonomous AI", max_results=5)

    assert len(results) == 2
    assert results[0].title == "AI Research Breakthrough"
    assert results[0].url == "https://example.com/ai-research"
    assert "450 Wh/kg" in results[1].snippet


@pytest.mark.asyncio
async def test_exa_connector_news_topic_maps_to_category():
    """News-intent topic passes through as the Exa news category."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        payload = json.loads(request.content)
        assert payload["category"] == "news"
        return httpx.Response(200, json={"results": []})

    transport = httpx.MockTransport(mock_handler)
    connector = ExaSearchConnector(api_key="test-exa-key", transport=transport)
    assert await connector.fetch("today's headlines", topic="news") == []


@pytest.mark.asyncio
async def test_exa_connector_http_error():
    """Exa raises ProviderError with status, never the key, on HTTP errors."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "Invalid API key"})

    transport = httpx.MockTransport(mock_handler)
    connector = ExaSearchConnector(api_key="test-exa-key", transport=transport)

    with pytest.raises(ProviderError) as exc_info:
        await connector.fetch("query")

    assert "exa" in str(exc_info.value).lower()
    assert exc_info.value.details.get("status_code") == 401
    assert "test-exa-key" not in str(exc_info.value.details)


@pytest.mark.asyncio
async def test_exa_connector_network_exception():
    """Exa wraps transport exceptions in ProviderError."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("Connection timed out")

    transport = httpx.MockTransport(mock_handler)
    connector = ExaSearchConnector(api_key="test-exa-key", transport=transport)

    with pytest.raises(ProviderError) as exc_info:
        await connector.fetch("query")

    assert "exa" in str(exc_info.value).lower()


@pytest.mark.asyncio
async def test_unified_search_uses_exa_when_no_tavily_key():
    """WebSearchConnector falls to Exa as primary when only EXA_API_KEY is set."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        if "exa.ai" in str(request.url):
            return httpx.Response(
                200,
                json={
                    "results": [
                        {
                            "url": "https://example.com/exa-1",
                            "title": "Exa Primary Result",
                            "text": "Primary search results returned from Exa.",
                        }
                    ]
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(mock_handler)
    settings = Settings(
        INTELX_MOCK_MODE=False,
        TAVILY_API_KEY=None,
        EXA_API_KEY="test-exa-key",
        SEARXNG_URL=None,
    )

    connector = WebSearchConnector(settings=settings, transport=transport)
    results = await connector.fetch("quantum computing breakthroughs")

    assert len(results) >= 1
    assert results[0].url == "https://example.com/exa-1"
    assert results[0].title == "Exa Primary Result"


@pytest.mark.asyncio
async def test_apify_connector_empty_token():
    """Apify returns empty results when no token is configured."""
    connector = ApifyScrapeConnector(api_token=None)
    assert await connector.fetch("https://example.com/page") == []


@pytest.mark.asyncio
async def test_apify_connector_success_mock_transport():
    """Apify runs the default actor and normalises dataset items."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        assert request.url == (
            "https://api.apify.com/v2/acts/"
            "apify~website-content-crawler/run-sync-get-dataset-items"
        )
        assert request.headers.get("authorization") == "Bearer test-apify-token"
        payload = json.loads(request.content)
        assert payload["startUrls"] == [{"url": "https://example.com/page"}]
        assert payload["maxCrawlPages"] == 1
        return httpx.Response(
            201,
            json=[
                {
                    "url": "https://example.com/page",
                    "title": "Example Page",
                    "text": "Scraped page body text.",
                }
            ],
        )

    transport = httpx.MockTransport(mock_handler)
    connector = ApifyScrapeConnector(api_token="test-apify-token", transport=transport)
    results = await connector.fetch("https://example.com/page")

    assert len(results) == 1
    assert results[0].url == "https://example.com/page"
    assert results[0].title == "Example Page"
    assert "Scraped page body" in results[0].snippet


@pytest.mark.asyncio
async def test_apify_connector_custom_actor_and_input():
    """Callers can run a different actor with its own input shape."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        assert "apidojo~tweet-scraper" in str(request.url)
        payload = json.loads(request.content)
        assert payload == {"searchTerms": ["hang seng"]}
        return httpx.Response(
            200,
            json=[{"url": "https://x.example/post/1", "fullText": "Market sentiment post"}],
        )

    transport = httpx.MockTransport(mock_handler)
    connector = ApifyScrapeConnector(api_token="test-apify-token", transport=transport)
    results = await connector.fetch(
        "hang seng",
        actor_id="apidojo/tweet-scraper",
        actor_input={"searchTerms": ["hang seng"]},
    )

    assert len(results) == 1
    assert results[0].snippet == "Market sentiment post"


@pytest.mark.asyncio
async def test_apify_connector_http_error():
    """Apify raises ProviderError with status, never the token, on HTTP errors."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": {"message": "Invalid token"}})

    transport = httpx.MockTransport(mock_handler)
    connector = ApifyScrapeConnector(api_token="test-apify-token", transport=transport)

    with pytest.raises(ProviderError) as exc_info:
        await connector.fetch("https://example.com/page")

    assert "apify" in str(exc_info.value).lower()
    assert exc_info.value.details.get("status_code") == 401
    assert "test-apify-token" not in str(exc_info.value.details)


@pytest.mark.asyncio
async def test_apify_connector_network_exception():
    """Apify wraps transport exceptions in ProviderError."""

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectTimeout("Connection timed out")

    transport = httpx.MockTransport(mock_handler)
    connector = ApifyScrapeConnector(api_token="test-apify-token", transport=transport)

    with pytest.raises(ProviderError) as exc_info:
        await connector.fetch("https://example.com/page")

    assert "apify" in str(exc_info.value).lower()


def test_settings_exa_apify_env_aliases(monkeypatch):
    """EXA_API_KEY / APIFY_API_TOKEN load from plain and INTELX_ env names."""
    monkeypatch.setenv("EXA_API_KEY", "env-exa")
    monkeypatch.setenv("INTELX_APIFY_API_TOKEN", "env-apify")
    settings = Settings()
    assert settings.EXA_API_KEY == "env-exa"
    assert settings.APIFY_API_TOKEN == "env-apify"
