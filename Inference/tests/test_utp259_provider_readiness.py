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
