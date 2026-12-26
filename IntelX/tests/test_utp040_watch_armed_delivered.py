"""UTP-040: armed vs delivery-pending vs delivered are distinct states.

Synthetic allowed feed, fixed clock, mock alert sink; no real message.
Unchanged feed -> armed_waiting with watch ID + next due, zero receipts.
Matching observation -> exactly one delivery_pending receipt correlated
by envelope ID with source link + observation timestamp; recording the
mock delivery flips it to delivered; replaying the event and recording
again both leave the count at one.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

from intelx.watches.engine import (
    WATCH_AI_MODEL_RELEASES,
    FeedSource,
    WatchService,
    with_overrides,
)

UTC = timezone.utc
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
FEED_URL = "https://feed.example/utp040.xml"
ITEM_URL = "https://example.com/gpt9-turbo-utp040"

UNCHANGED_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Synthetic</title>
<item><title>Our podcast: a conversation about AI safety</title>
<link>https://example.com/podcast-utp040</link>
<description>Nothing matching.</description>
<pubDate>Thu, 24 Dec 2026 10:00:00 GMT</pubDate></item>
</channel></rss>"""

MATCHING_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Synthetic</title>
<item><title>Introducing GPT-9 Turbo for developers via the API</title>
<link>https://example.com/gpt9-turbo-utp040</link>
<description>The newest model is here.</description>
<pubDate>Thu, 24 Dec 2026 11:30:00 GMT</pubDate></item>
</channel></rss>"""


class FakeFetcher:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    async def fetch(self, url: str) -> tuple[int, bytes]:
        return (200, self.payload) if url == FEED_URL else (404, b"")


def make_watch():
    return with_overrides(
        WATCH_AI_MODEL_RELEASES,
        sources=(FeedSource(FEED_URL, "Synthetic"),),
        enabled=True,
        poll_interval_seconds=1800,
    )


def test_armed_pending_delivered_are_distinct(tmp_path: Path) -> None:
    watch = make_watch()
    fetcher = FakeFetcher(UNCHANGED_FEED)
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=fetcher,
    )

    # Unchanged feed: positive armed evidence, zero delivery receipts.
    asyncio.run(service.poll_once(watch, now=NOW))
    status = service.status(watch)
    assert status["watch_id"] == watch.id
    assert status["armed"] is True
    assert status["state"] == "armed_waiting"
    assert status["last_poll_at"] == NOW.isoformat()
    assert status["next_due_at"] == (NOW + timedelta(seconds=1800)).isoformat()
    assert status["delivery_receipts"] == []

    # Matching observation: exactly one pending receipt, correlated.
    fetcher.payload = MATCHING_FEED
    later = NOW + timedelta(seconds=1800)
    result = asyncio.run(service.poll_once(watch, now=later))
    assert len(result.alerted) == 1
    status = service.status(watch)
    assert status["state"] == "delivery_pending"
    assert len(status["delivery_receipts"]) == 1
    receipt = status["delivery_receipts"][0]
    assert receipt["state"] == "delivery_pending"
    assert receipt["envelope_id"] == result.alerted[0]["envelope_id"]
    assert receipt["url"] == ITEM_URL
    assert receipt["observed_at"] == "2026-12-24T11:30:00+00:00"
    assert receipt["delivered_at"] is None

    # Mock delivery flips pending -> delivered; watch stays armed.
    recorded = service.record_delivery(
        watch, receipt["envelope_id"], delivered_at=later, sink="mock"
    )
    assert recorded["state"] == "delivered"
    status = service.status(watch)
    assert status["armed"] is True
    assert status["state"] == "delivered"
    assert len(status["delivery_receipts"]) == 1
    assert status["delivery_receipts"][0]["delivered_at"] == later.isoformat()
    assert status["delivery_receipts"][0]["sink"] == "mock"

    # Replay of the same event: duplicate, receipt count stays one.
    replay = asyncio.run(
        service.poll_once(watch, now=later + timedelta(seconds=1800))
    )
    assert replay.alerted == []
    assert replay.duplicates == 1
    status = service.status(watch)
    assert status["state"] == "delivered"
    assert len(status["delivery_receipts"]) == 1

    # Recording the same delivery again is idempotent; unknown is None.
    again = service.record_delivery(
        watch, receipt["envelope_id"], delivered_at=NOW, sink="mock"
    )
    assert again["delivered_at"] == later.isoformat()
    assert service.record_delivery(watch, "0" * 64) is None
    assert len(service.status(watch)["delivery_receipts"]) == 1


def test_disabled_watch_is_never_reported_armed(tmp_path: Path) -> None:
    watch = with_overrides(make_watch(), enabled=False)
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    status = service.status(watch)
    assert status["armed"] is False
    assert status["state"] == "disabled"
    assert status["delivery_receipts"] == []


def test_m16_never_polled_not_armed_waiting(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    status = service.status(watch)
    assert status["state"] == "never_polled"
    assert service.record_delivery(watch, ["x"]) is None


def test_m16_record_delivery_bad_sink_rejected(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    assert service.record_delivery(watch, "env-1", sink=["mock"]) is None
    assert service.record_delivery(watch, "env-1", sink=" mock ") is None


def test_m16_status_non_dict_receipts_no_crash(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    asyncio.run(service.poll_once(watch, now=NOW))
    section = service.store.section(watch.id)
    section["delivery_receipts"] = "junk"
    status = service.status(watch)
    assert status["state"] == "armed_waiting"


# -- Muse 3 verdict residuals (hub 8093354927): strict validation --------
# Secret-shaped fixtures are assembled at runtime; no literal
# credential-shaped strings live in this file.

import json as _json


def _secret_shaped() -> str:
    return "".join(["s", "k", "-"]) + "A" * 24


def _service(tmp_path: Path):
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    return watch, service


def _write_envelope(service, watch, **overrides) -> dict:
    env = {
        "schema": "intelx.watch_alert/1",
        "envelope_id": "a" * 64,
        "dedupe_key": f"intelx.watch:{watch.id}:0123456789abcdef",
        "watch_id": watch.id,
        "url": ITEM_URL,
        "published_at": "2026-12-24T11:30:00+00:00",
        "fired_at": NOW.isoformat(),
    }
    env.update(overrides)
    with service.outbox.path.open("a", encoding="utf-8") as fh:
        fh.write(_json.dumps(env) + "\n")
    return env


def test_junk_schedule_never_armed_waiting(tmp_path: Path) -> None:
    secret = _secret_shaped()
    junk_values = [123, True, 1.5, ["x"], {"x": 1}, "junk", secret,
                   "2026-12-24T12:00:00", ""]
    for junk in junk_values:
        watch, service = _service(tmp_path)
        asyncio.run(service.poll_once(watch, now=NOW))
        section = service.store.section(watch.id)
        section["last_poll_at"] = junk
        section["next_due_at"] = junk
        status = service.status(watch)
        assert status["state"] == "schedule_invalid", junk
        assert status["armed"] is False
        assert status["last_poll_at"] is None
        assert status["next_due_at"] is None
        assert secret not in repr(status)
    # One-sided / reversed schedule is invalid too.
    watch, service = _service(tmp_path)
    asyncio.run(service.poll_once(watch, now=NOW))
    section = service.store.section(watch.id)
    section["next_due_at"] = section["last_poll_at"]
    assert service.status(watch)["state"] == "schedule_invalid"


def test_forged_receipt_never_delivered_nor_echoed(tmp_path: Path) -> None:
    secret = _secret_shaped()
    forged = [
        {"x": 1},
        {"envelope_id": "a" * 64, "state": "delivered",
         "delivered_at": secret, "sink": "mock"},
        {"envelope_id": "a" * 64, "state": "delivered",
         "delivered_at": NOW.isoformat(), "sink": secret},
        {"envelope_id": "a" * 64, "state": "delivered",
         "delivered_at": "2026-12-24T12:00:00", "sink": "mock"},
        {"envelope_id": "b" * 64, "state": "delivered",
         "delivered_at": NOW.isoformat(), "sink": "mock"},
        {"envelope_id": "a" * 64, "state": "delivered",
         "delivered_at": NOW.isoformat(), "sink": "mock", "extra": secret},
        "junk",
        42,
    ]
    for rec in forged:
        watch, service = _service(tmp_path)
        _write_envelope(service, watch)
        service.store.section(watch.id)["delivery_receipts"] = {"a" * 64: rec}
        status = service.status(watch)
        assert status["state"] == "delivery_pending", rec
        receipt = status["delivery_receipts"][0]
        assert receipt["state"] == "delivery_pending"
        assert receipt["delivered_at"] is None
        assert receipt["sink"] is None
        assert secret not in repr(status)


def test_secret_shaped_envelope_fields_refused_no_echo(tmp_path: Path) -> None:
    secret = _secret_shaped()
    cases = [
        {"envelope_id": secret},
        {"envelope_id": "́" * 3},
        {"dedupe_key": secret},
        {"url": f"https://example.com/x?to" + "ken=" + secret},
        {"url": "https://user:" + secret + "@example.com/x"},
        {"watch_id": secret},
    ]
    for over in cases:
        watch, service = _service(tmp_path)
        asyncio.run(service.poll_once(watch, now=NOW))
        _write_envelope(service, watch, **over)
        status = service.status(watch)
        assert status["state"] != "delivered", over
        assert all(
            r["state"] == "delivery_pending"
            for r in status["delivery_receipts"]
        )
        assert secret not in repr(status), over
        assert service.record_delivery(
            watch, over.get("envelope_id", "a" * 64), delivered_at=NOW
        ) is None or over.get("watch_id") == secret
    # Combining-only identity can never be recorded.
    watch, service = _service(tmp_path)
    assert service.record_delivery(watch, "́" * 3, delivered_at=NOW) is None


def test_secret_sink_and_naive_delivered_at_refused(tmp_path: Path) -> None:
    secret = _secret_shaped()
    watch, service = _service(tmp_path)
    _write_envelope(service, watch)
    assert service.record_delivery(
        watch, "a" * 64, delivered_at=NOW, sink=secret) is None
    assert service.record_delivery(
        watch, "a" * 64, delivered_at=NOW, sink="ab" * 32) is None
    assert service.record_delivery(
        watch, "a" * 64,
        delivered_at=datetime(2026, 12, 24, 12, 0)) is None
    section = service.store.section(watch.id)
    assert not section.get("delivery_receipts")
    assert secret not in repr(service.status(watch))
    # Valid aware delivery still works afterwards.
    rec = service.record_delivery(watch, "a" * 64, delivered_at=NOW)
    assert rec["state"] == "delivered"


def test_duplicate_envelopes_one_receipt(tmp_path: Path) -> None:
    watch, service = _service(tmp_path)
    _write_envelope(service, watch)
    _write_envelope(service, watch)
    _write_envelope(service, watch)
    status = service.status(watch)
    assert status["state"] == "delivery_pending"
    assert len(status["delivery_receipts"]) == 1
    assert status["receipts_total"] == 1


def test_receipts_capped_with_truncation_reason(tmp_path: Path) -> None:
    watch, service = _service(tmp_path)
    for i in range(150):
        _write_envelope(
            service, watch,
            envelope_id=f"{i:064x}",
            dedupe_key=f"intelx.watch:{watch.id}:{i:016x}",
        )
    status = service.status(watch)
    assert len(status["delivery_receipts"]) == 100
    assert status["receipts_total"] == 150
    assert status["receipts_truncated"] is True
    assert status["truncation_reason"] == "receipt_cap_100"


def test_record_delivery_non_dict_section_typed_refusal(tmp_path: Path) -> None:
    watch, service = _service(tmp_path)
    _write_envelope(service, watch)
    service.store.data["watches"][watch.id] = "junk"
    assert service.record_delivery(watch, "a" * 64, delivered_at=NOW) is None
    status = service.status(watch)
    assert status["state"] in ("delivery_pending", "schedule_invalid")
    assert status["armed"] is False
    service.store.data["watches"] = "junk"
    assert service.record_delivery(watch, "a" * 64, delivered_at=NOW) is None


def test_m16_fragment_semicolon_and_39char_credential_url_refused(tmp_path: Path) -> None:
    opaque = "A" * 39
    urls = [
        f"https://example.com/x#token={opaque}",
        f"https://example.com/x;token={opaque}",
        f"https://example.com/x?next={opaque}",
        f"https://example.com/{opaque}",
    ]
    for url in urls:
        watch, service = _service(tmp_path)
        asyncio.run(service.poll_once(watch, now=NOW))
        _write_envelope(service, watch, url=url)
        status = service.status(watch)
        assert status["delivery_receipts"] == [], url
        assert opaque not in repr(status)


def test_muse11_residual_variants_shadow():
    from intelx.watches.engine import _utp040_valid_identity, _utp040_valid_envelope
    for bad in ("akia123", "aiza123"):
        assert _utp040_valid_identity(bad) is False
    assert _utp040_valid_identity("secretary-1") is True
    assert _utp040_valid_envelope({"watch_id": "w-1", "envelope_id": "env-1", "dedupe_key": "env_1", "url": "https://example.com/x"}, "w-1") is False
