"""UTP-004 regression: cited findings reach only subscribed consumers once."""

from __future__ import annotations

import asyncio

from intelx.feed import FeedConsumerRouter, IntelFeedEntry

OBSERVED_AT = "2026-12-11T17:30:00+00:00"
CORRELATION_ID = "fixture-journey-utp004"


def finding(
    entry_id: str,
    *,
    domain: str,
    headline: str,
    url: str,
    verification_status: str = "verified",
) -> IntelFeedEntry:
    return IntelFeedEntry(
        entry_id=entry_id,
        headline=headline,
        summary=f"Offline evidence for {entry_id}.",
        domain=domain,
        topics=[domain],
        sources=[{"url": url, "title": headline}],
        observed_at=OBSERVED_AT,
        correlation_id=CORRELATION_ID,
        verification_status=verification_status,
    )


def test_routes_three_cited_findings_and_deduplicates_replay() -> None:
    seen: dict[str, list[dict]] = {
        "friday": [],
        "futuris": [],
        "stratex": [],
    }

    def sink_for(agent: str):
        async def sink(payload: dict) -> dict:
            seen[agent].append(payload)
            return {
                "status": "accepted",
                "receipt_id": f"{agent}:{payload['entry_id']}",
            }

        return sink

    router = FeedConsumerRouter(
        {agent: sink_for(agent) for agent in seen}
    )
    crm = finding(
        "crm-001",
        domain="general",
        headline="Fixture CRM renewal is due",
        url="https://fixture.local/crm/renewal",
    )
    ai = finding(
        "ai-001",
        domain="ai_models",
        headline="Fixture AI model release",
        url="https://fixture.local/ai/model",
    )
    market = finding(
        "market-001",
        domain="markets",
        headline="Fixture demo-market observation",
        url="https://fixture.local/markets/demo",
    )

    outcomes = asyncio.run(_deliver_all(router, crm, ai, market))
    assert [outcome["status"] for outcome in outcomes] == [
        "delivered",
        "delivered",
        "delivered",
    ]

    assert [item["entry_id"] for item in seen["friday"]] == [
        "crm-001",
        "ai-001",
        "market-001",
    ]
    assert [item["entry_id"] for item in seen["futuris"]] == [
        "crm-001",
        "ai-001",
        "market-001",
    ]
    assert [item["entry_id"] for item in seen["stratex"]] == ["market-001"]

    replay = asyncio.run(router.deliver(crm))
    assert replay["status"] == "duplicate"
    assert sorted(replay["duplicates"]) == ["friday", "futuris"]
    assert len(seen["friday"]) == 3
    assert len(seen["futuris"]) == 3
    assert len(seen["stratex"]) == 1

    friday_ai = router.entries_for("friday", domain="ai_models")
    assert len(friday_ai) == 1 and friday_ai[0].entry_id == "ai-001"
    assert [item.entry_id for item in router.trace_for(
        "futuris", CORRELATION_ID
    )] == ["crm-001", "ai-001", "market-001"]

    for payloads in seen.values():
        for payload in payloads:
            assert payload["correlation_id"] == CORRELATION_ID
            assert payload["observed_at"] == OBSERVED_AT
            assert payload["sources"][0]["url"].startswith("https://fixture.local/")


async def _deliver_all(
    router: FeedConsumerRouter, *entries: IntelFeedEntry
) -> list[dict]:
    return [await router.deliver(entry) for entry in entries]


def test_unverified_or_unsourced_findings_never_reach_a_sink() -> None:
    calls: list[dict] = []

    async def sink(payload: dict) -> dict:
        calls.append(payload)
        return {"status": "accepted", "receipt_id": "should-not-exist"}

    router = FeedConsumerRouter({"friday": sink, "futuris": sink})
    unverified = finding(
        "crm-unverified",
        domain="general",
        headline="Unavailable CRM fixture",
        url="https://fixture.local/crm/unavailable",
        verification_status="unverified",
    )
    unsourced = IntelFeedEntry(
        entry_id="ai-unsourced",
        headline="Unsupported AI claim",
        summary="No source fixture was supplied.",
        domain="ai_models",
        observed_at=OBSERVED_AT,
        correlation_id=CORRELATION_ID,
    )

    first = asyncio.run(router.deliver(unverified))
    second = asyncio.run(router.deliver(unsourced))

    assert first["status"] == "unverified"
    assert "source status" in first["reason"]
    assert second["status"] == "unverified"
    assert second["reason"] == "at least one source is required"
    assert calls == []
    assert router.trace_for("futuris", CORRELATION_ID) == ()
