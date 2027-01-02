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


def test_credential_shaped_pool_id_refused_never_echoed():
    bad_ids = [
        "sk-abcdefghijklmnop", "ghp_abcdefghijklmnop",
        "AKIAIOSFODNN7EXAMPLE", "xoxb-123-abc",
        "Bearer abcdefghij", "https://user:passw0rd@example.com",
        "ｓｋ-abcdefghij", "ѕk-abcdefghij", "token=abcdefghij",
        "eyJabcdefghij.klmnop",
    ]
    for bad in bad_ids:
        view = aggregate_readiness(
            [{"pool_id": bad, "configured": 1, "eligible": 1}])
        assert view["pools"][0]["status"] == "unknown", bad
        assert view["pools"][0]["pool_id"] is None
        assert bad not in str(view)
        assert view["total_configured"] == 0


def test_duplicate_variants_never_double_count():
    import unicodedata
    pairs = [
        ("Pool-A", "pool-a"),
        ("pool-a", "ｐool-a"),
        (unicodedata.normalize("NFC", "café"),
         unicodedata.normalize("NFD", "café")),
        ("pool-a", " pool-a "),
    ]
    for first, second in pairs:
        view = aggregate_readiness([
            {"pool_id": first, "configured": 3, "eligible": 2},
            {"pool_id": second, "configured": 3, "eligible": 2}])
        assert view["total_configured"] == 3, (first, second)
        assert view["pools"][1]["status"] == "unknown"


def test_conflicting_duplicates_all_unknown():
    view = aggregate_readiness([
        {"pool_id": "a", "configured": 3, "eligible": 2},
        {"pool_id": "A", "configured": 9, "eligible": 9}])
    assert all(p["status"] == "unknown" for p in view["pools"])
    assert view["total_configured"] == 0
    assert view["unknown_pools"] == 2


def test_non_sequence_input_explicit_unknown_not_empty():
    for bad in [(x for x in [{"pool_id": "a", "configured": 1,
                               "eligible": 1}]),
                {"pool_id": "a", "configured": 1, "eligible": 1},
                "pool-a", None, 42]:
        view = aggregate_readiness(bad)
        assert view["unknown_pools"] == 1
        assert view["pools"][0]["status"] == "unknown"
        assert view["total_configured"] == 0


def test_unsafe_identity_refused():
    for bad in ["po\u200bol", "po\x00ol", "pool a", "pool\ta",
                "p" * 513, "pool-\ud800", "pооl-a"]:
        view = aggregate_readiness(
            [{"pool_id": bad, "configured": 1, "eligible": 1}])
        assert view["pools"][0]["status"] == "unknown", repr(bad)
        assert view["pools"][0]["pool_id"] is None


def test_bounds_and_hostile_subclasses_typed():
    many = [{"pool_id": f"p{i}", "configured": 1, "eligible": 1}
            for i in range(5000)]
    view = aggregate_readiness(many)
    assert view["total_configured"] == 0
    assert view["unknown_pools"] == 5000
    assert len(view["pools"]) == 1

    class EvilInt(int):
        def __float__(self):
            raise RuntimeError("secret-evil")

    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("secret-strip")

    class EvilMap(dict):
        def get(self, *args):
            raise RuntimeError("secret-map")

    for bad in [
            [{"pool_id": "a", "configured": EvilInt(3), "eligible": 1}],
            [{"pool_id": EvilStr("a"), "configured": 1, "eligible": 1}],
            [EvilMap(pool_id="a", configured=1, eligible=1)],
            [{"pool_id": "a", "configured": 10**18, "eligible": 1}],
            [{"pool_id": "a", "configured": 1_000_001, "eligible": 1}],
    ]:
        view = aggregate_readiness(bad)
        assert view["pools"][0]["status"] == "unknown"
        assert "secret-" not in str(view)


def test_m16_credential_separator_variants_refused_never_echoed():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "api+key=abc123", "bearer.abc123", "github-pat-abc123", "xoxb_abc123", "eyJabc.def", "s\u043a_live_abc123"):
        result = aggregate_readiness([{"pool_id": bad, "configured": 1, "eligible": 1}])
        assert result["pools"][0]["status"] == "unknown", bad
        assert bad not in _json.dumps(result), bad


def test_m16_combining_only_identity_refused():
    result = aggregate_readiness([{"pool_id": "\u0301\u0302", "configured": 1, "eligible": 1}])
    assert result["pools"][0]["status"] == "unknown"
    assert result["pools"][0]["pool_id"] is None


def test_muse11_residual_variants_shadow():
    for bad in ("auth-1","key-1","s.e.c.r.e.t-1","akia123","aiza123"):
        out=aggregate_readiness([{"pool_id":bad,"configured":1,"eligible":1}])
        assert out["pools"][0]["pool_id"] is None
    out=aggregate_readiness([{"pool_id":"secretary-1","configured":1,"eligible":1}])
    assert out["pools"][0]["status"]=="available"
    out=aggregate_readiness([{"pool_id":"pool-1","configured":1,"eligible":1},{"pool_id":"pool_1","configured":1,"eligible":1}])
    assert out["total_configured"]==1
