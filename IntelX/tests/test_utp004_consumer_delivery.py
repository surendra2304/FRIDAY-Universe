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
                "entry_id": payload["entry_id"],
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
        verification_status="verified",
    )

    first = asyncio.run(router.deliver(unverified))
    second = asyncio.run(router.deliver(unsourced))

    assert first["status"] == "unverified"
    assert "source status" in first["reason"]
    assert second["status"] == "unverified"
    assert second["reason"] == "at least one source is required"
    assert calls == []
    assert router.trace_for("futuris", CORRELATION_ID) == ()


def _verified_fixture():
    return finding(
        "id-ack", domain="general", headline="Fixture cited finding",
        url="https://fixture.local/evidence",
    )


def test_missing_ack_does_not_consume_the_delivery_key() -> None:
    calls = []
    entry = _verified_fixture()

    def sink(payload):
        calls.append(payload)
        if len(calls) == 1:
            return None
        if len(calls) == 2:
            return {"status": "accepted", "receipt_id": "wrong",
                    "entry_id": "different-finding"}
        return {"status": "accepted", "receipt_id": "fixture-ack",
                "entry_id": payload["entry_id"]}

    router = FeedConsumerRouter({"friday": sink})
    first = asyncio.run(router.deliver(entry))
    assert first["status"] == "failed"
    assert first["receipts"] == []
    assert router.entries_for("friday") == ()
    second = asyncio.run(router.deliver(entry))
    assert second["status"] == "failed"
    assert second["receipts"] == []
    third = asyncio.run(router.deliver(entry))
    assert third["status"] == "delivered"
    assert len(calls) == 3


def test_concurrent_poll_does_not_call_the_same_sink_twice() -> None:
    async def exercise():
        entered = asyncio.Event()
        release = asyncio.Event()
        calls = []
        entry = _verified_fixture()

        async def sink(payload):
            calls.append(payload)
            entered.set()
            await release.wait()
            return {"status": "accepted", "receipt_id": "fixture-ack",
                    "entry_id": payload["entry_id"]}

        router = FeedConsumerRouter({"friday": sink})
        first = asyncio.create_task(router.deliver(entry))
        await entered.wait()
        overlap = asyncio.create_task(router.deliver(entry))
        await asyncio.sleep(0)
        release.set()
        original, concurrent = await asyncio.gather(first, overlap)
        assert original["status"] == "delivered"
        assert concurrent["status"] == "in_flight"
        assert len(calls) == 1

    asyncio.run(exercise())


def test_omitted_verification_never_reaches_the_sink() -> None:
    entry = IntelFeedEntry(
        entry_id="implicit", headline="Not verified", summary="Fixture only",
        domain="general", observed_at=OBSERVED_AT,
        sources=[{"url": "https://fixture.local/evidence"}],
    )
    calls = []

    def sink(payload):
        calls.append(payload)
        return {"status": "accepted", "receipt_id": "fixture-ack",
                "entry_id": payload["entry_id"]}

    router = FeedConsumerRouter({"friday": sink})
    assert asyncio.run(router.deliver(entry))["status"] == "unverified"
    assert calls == []
