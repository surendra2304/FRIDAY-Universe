"""UTP-259: aggregate provider readiness without credentials."""

from app.providers.provider_readiness import aggregate_readiness

MARKER = "fixture-sentinel-marker"
POOLS = [
    {"pool_id": "dummy-pool-a", "configured": 3, "eligible": 2,
     "internal_note": MARKER},
    {"pool_id": "dummy-pool-b", "configured": 2, "eligible": 0,
     "internal_note": MARKER},
]


def test_names_and_counts_match_fixture_metadata():
    view = aggregate_readiness(POOLS)
    assert [p["pool_id"] for p in view["pools"]] == [
        "dummy-pool-a", "dummy-pool-b"]
    assert view["total_configured"] == 5
    assert view["total_eligible"] == 2
    assert view["pools"][0]["status"] == "available"
    assert view["pools"][1]["status"] == "unavailable"


def test_marker_and_internal_fields_never_leak():
    view = aggregate_readiness(POOLS)
    assert MARKER not in str(view)
    assert "internal_note" not in str(view)
    assert view["credential_material_included"] is False


def test_absent_metadata_unknown_not_zero():
    view = aggregate_readiness([POOLS[0], None,
                                {"pool_id": "dummy-pool-c"}])
    assert view["pools"][1]["status"] == "unknown"
    assert view["pools"][1]["configured"] is None
    assert view["pools"][2]["status"] == "unknown"
    assert view["unknown_pools"] == 2
    # Totals cover known pools only; unknown is not counted as zero
    # evidence of readiness.
    assert view["total_configured"] == 3


def test_unavailable_state_distinct_from_unknown():
    view = aggregate_readiness(
        [{"pool_id": "dummy-pool-b", "configured": 2, "eligible": 0}])
    assert view["pools"][0]["status"] == "unavailable"
    assert view["unknown_pools"] == 0


def test_invalid_pools_unknown_never_crash_or_fabricate():
    bad = [
        {"pool_id": "a", "configured": "x", "eligible": 1},
        {"pool_id": "a", "configured": float("nan"), "eligible": 1},
        "a",
        {"pool_id": "a", "configured": -3, "eligible": -1},
        {"pool_id": "a", "configured": 1, "eligible": 99},
        {"pool_id": "   ", "configured": 1, "eligible": 1},
        {"pool_id": "a", "configured": True, "eligible": True},
        {"pool_id": "a", "configured": 10**400, "eligible": 1},
    ]
    view = aggregate_readiness(bad)
    assert all(p["status"] == "unknown" for p in view["pools"])
    assert all(p["configured"] is None for p in view["pools"])
    assert view["unknown_pools"] == len(bad)
    assert view["total_configured"] == 0
    assert view["total_eligible"] == 0


def test_m16_bool_count():
    from app.providers.provider_readiness import aggregate_readiness
    assert aggregate_readiness([{"pool_id":"p","configured":True,"eligible":0}])["pools"][0]["status"]=="unknown"


def test_m16_duplicate_pool_unknown():
    view = aggregate_readiness([{"pool_id": "a", "configured": 3, "eligible": 2}, {"pool_id": " a ", "configured": 3, "eligible": 2}])
    assert view["pools"][1]["status"] == "unknown"
    assert view["total_configured"] == 3
    assert aggregate_readiness([{"pool_id": "sk_live_x", "configured": 1, "eligible": 1}])["pools"][0]["pool_id"] is None


def test_m16_credential_pool_never_available():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123"):
        result = aggregate_readiness([{"pool_id": bad, "configured": 2, "eligible": 1}])
        assert result["pools"][0]["status"] == "unknown", bad
        assert bad not in _json.dumps(result), bad
