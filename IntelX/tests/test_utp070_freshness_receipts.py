"""UTP-070: freshness from persisted writer/consumer receipts only."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelx.freshness_receipts import FreshnessStore


def _seeded():
    store = FreshnessStore()
    receipt = store.write(source="synthetic-feed", observed_at="2026-12-24T10:00:00Z",
                          revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
    return store, receipt


def test_success_reads_back_source_observed_revision_and_correlation():
    store, receipt = _seeded()
    assert receipt["status"] == "persisted"
    delivered = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert delivered["record"] == {
        "source": "synthetic-feed",
        "source_observed_at": "2026-12-24T10:00:00Z",
        "authoring_revision": "rev-1",
    }
    assert delivered["consumer_correlation"] == "digest:synthetic-feed:rev-1"
    assert delivered["last_successfully_persisted_at"] == "2026-12-24T10:01:00Z"


def test_failed_write_does_not_advance_persisted_or_delivered():
    store, _ = _seeded()
    store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    failed = store.write(source="synthetic-feed", observed_at="2026-12-24T11:00:00Z",
                         revision="rev-2", attempted_at="2026-12-24T11:01:00Z",
                         fail=True)
    assert failed["status"] == "write_failed"
    assert failed["last_successfully_persisted_at"] == "2026-12-24T10:01:00Z"
    assert failed["last_delivered_at"] == "2026-12-24T10:02:00Z"
    fresh = store.freshness()
    assert fresh["record"]["authoring_revision"] == "rev-1"
    assert fresh["source_observed_at"] == "2026-12-24T10:00:00Z"
    assert fresh["last_attempted_processing_at"] == "2026-12-24T11:01:00Z"


def test_observation_and_attempt_shown_separately():
    store, _ = _seeded()
    fresh = store.freshness()
    assert fresh["source_observed_at"] == "2026-12-24T10:00:00Z"
    assert fresh["last_attempted_processing_at"] == "2026-12-24T10:01:00Z"
    assert fresh["source_observed_at"] != fresh["last_attempted_processing_at"]


def test_empty_store_missing_evidence_not_fresh():
    store = FreshnessStore()
    delivered = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert delivered["status"] == "missing_evidence"
    assert delivered["record"] is None
    assert store.freshness()["last_successfully_persisted_at"] is None


def test_m16_oversize_source_rejected():
    store = FreshnessStore()
    r = store.write(source="x" * 100000, observed_at="2026-12-01T00:00:00+00:00", revision="r1", attempted_at="2026-12-01T01:00:00+00:00")
    assert r["status"] == "write_rejected"


def test_m16_padded_source_write_rejected():
    from intelx.freshness_receipts import FreshnessStore

    store = FreshnessStore()
    out = store.write(source=" src ", observed_at="2026-12-26T00:00:00Z", revision="r1", attempted_at="2026-12-26T00:00:00Z")
    assert out["status"] == "write_rejected"


def test_m16_rejected_write_does_not_advance_attempt():
    from intelx.freshness_receipts import FreshnessStore

    store = FreshnessStore()
    out = store.write(source=" src ", observed_at="2026-12-26T00:00:00Z", revision="r1", attempted_at="2026-12-26T00:00:00Z")
    assert out["status"] == "write_rejected"
    assert store._last_attempted_at is None


def test_m16_akia_source_write_rejected():
    from intelx.freshness_receipts import FreshnessStore

    store = FreshnessStore()
    out = store.write(source="AKIA1234567890ABCDEF", observed_at="2026-12-26T00:00:00Z", revision="r1", attempted_at="2026-12-26T00:00:00Z")
    assert out["status"] == "write_rejected"


def test_m16_attempted_recorded_and_credential_variants_rejected():
    import json as _json
    store = FreshnessStore()
    ok = store.write(source="feed-a", observed_at="2026-12-26T08:00:00Z", revision="r1", attempted_at="2026-12-26T08:01:00Z")
    assert ok["status"] == "persisted"
    assert store.freshness()["last_attempted_processing_at"] == "2026-12-26T08:01:00Z"
    for bad in ("sk.live_abc123", "eyJabc.def.ghi", "api+key=abc", "\u0301\u0302"):
        result = FreshnessStore().write(source=bad, observed_at="2026-12-26T08:00:00Z", revision="r1", attempted_at="2026-12-26T08:01:00Z")
        assert result["status"] == "write_rejected", bad
        assert bad not in _json.dumps(result), bad
