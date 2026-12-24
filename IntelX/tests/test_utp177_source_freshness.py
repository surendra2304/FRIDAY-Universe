"""UTP-177: per-item source freshness in a mixed result."""

import math

from intelx.feed.source_freshness import synthesize_with_freshness

NOW = "2026-12-24T12:00:00Z"
ITEMS = [
    {"item_id": "fresh", "claim": "new fact", "source": "fixture-a",
     "observed_at": "2026-12-24T11:30:00Z",
     "retrieved_at": "2026-12-24T11:31:00Z",
     "supported": True, "refresh_status": "available"},
    {"item_id": "stale", "claim": "old but relevant", "source": "fixture-b",
     "observed_at": "2026-12-20T12:00:00Z",
     "retrieved_at": "2026-12-20T12:05:00Z",
     "supported": True, "refresh_status": "unavailable"},
    {"item_id": "unsupported", "claim": "rumour", "source": "fixture-c",
     "observed_at": "2026-12-24T11:45:00Z",
     "retrieved_at": "2026-12-24T11:46:00Z",
     "supported": False, "refresh_status": "available"},
]


def _report(items=ITEMS, now=NOW):
    return synthesize_with_freshness(
        items, now=now, stale_after_seconds=86_400)


def test_each_item_labelled_with_own_observation_facts():
    report = _report()
    by_id = {i["item_id"]: i for i in report["items"]}
    assert by_id["fresh"]["freshness"] == "current"
    assert by_id["fresh"]["observed_at"] == "2026-12-24T11:30:00Z"
    assert by_id["stale"]["freshness"] == "stale"
    assert by_id["stale"]["observed_at"] == "2026-12-20T12:00:00Z"
    assert by_id["stale"]["age_seconds"] == 4 * 86_400
    assert report["mixed_freshness"] is True
    assert report["synthesized_at"] == NOW


def test_unavailable_refresh_keeps_context_and_notes_missing():
    report = _report()
    by_id = {i["item_id"]: i for i in report["items"]}
    assert by_id["stale"]["claim"] == "old but relevant"
    assert by_id["stale"]["corroboration"] == "missing"
    assert "stale" in report["missing_corroboration"]
    assert by_id["stale"]["verified"] is False


def test_unsupported_claim_never_promoted_to_verified():
    report = _report()
    by_id = {i["item_id"]: i for i in report["items"]}
    assert by_id["unsupported"]["reliability"] == "unsupported"
    assert by_id["unsupported"]["verified"] is False
    assert report["verified_claims"] == ["fresh"]


def test_clock_move_and_invalid_inputs_never_fabricate_freshness():
    later = _report(now="2026-12-26T12:00:00Z")
    by_id = {i["item_id"]: i for i in later["items"]}
    assert by_id["fresh"]["freshness"] == "stale"
    assert by_id["fresh"]["observed_at"] == "2026-12-24T11:30:00Z"
    bad = _report([{"item_id": "x", "observed_at": "not-a-date",
                    "supported": True}, "junk", None])
    assert all(i["freshness"] == "unknown" for i in bad["items"])
    assert bad["verified_claims"] == []
    assert synthesize_with_freshness(
        ITEMS, now="junk", stale_after_seconds=10)["status"] == \
        "invalid_request"


def test_nonfinite_threshold_is_invalid_request():
    old = [{"item_id": "old", "claim": "c", "source": "s",
            "observed_at": "2020-01-01T00:00:00Z",
            "retrieved_at": "2020-01-01T00:01:00Z",
            "supported": True, "refresh_status": "available"}]
    for threshold in (math.nan, math.inf, -math.inf, 10 ** 400, True, 0):
        report = synthesize_with_freshness(
            old, now=NOW, stale_after_seconds=threshold)
        assert report["status"] == "invalid_request"
        assert report["verified_claims"] == []


def test_blank_or_unhashable_identity_never_verified():
    base = {"claim": "c", "observed_at": "2026-12-24T11:30:00Z",
            "retrieved_at": "2026-12-24T11:31:00Z",
            "supported": True, "refresh_status": "available"}
    bad = [dict(base, item_id=" ", source="s"),
           dict(base, item_id="x", source=" "),
           dict(base, item_id=[], source="s"),
           dict(base, item_id="x", source=None)]
    report = _report(bad)
    assert all(i["freshness"] == "unknown" for i in report["items"])
    assert all(i["verified"] is False for i in report["items"])
    assert report["verified_claims"] == []


def test_whitespace_claim_never_verified():
    item = {"item_id": "fresh", "claim": "   ", "source": "a",
            "observed_at": "2026-12-24T11:30:00Z",
            "supported": True, "refresh_status": "available"}
    report = synthesize_with_freshness(
        [item], now=NOW, stale_after_seconds=3600)
    assert report["items"][0]["freshness"] == "unknown"
    assert report["items"][0]["reliability"] == "unsupported"
    assert report["items"][0]["verified"] is False
    assert report["verified_claims"] == []


def test_bare_string_items_rejected_not_char_split():
    for bad_items in ("abc", b"abc", {"item_id": "x"}):
        report = synthesize_with_freshness(
            bad_items, now=NOW, stale_after_seconds=3600)
        assert report["status"] == "invalid_request"
        assert report["items"] == []
        assert report["verified_claims"] == []


def test_padded_unavailable_refresh_is_missing_corroboration():
    item = {"item_id": "stale", "claim": "old", "source": "b",
            "observed_at": "2026-12-20T12:00:00Z",
            "retrieved_at": "2026-12-20T12:05:00Z",
            "supported": True, "refresh_status": " unavailable "}
    report = _report([item])
    assert report["items"][0]["refresh_status"] == "unavailable"
    assert report["items"][0]["corroboration"] == "missing"
    assert report["missing_corroboration"] == ["stale"]
