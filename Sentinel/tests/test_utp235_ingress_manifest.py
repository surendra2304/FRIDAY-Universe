"""UTP-235: declared ingress vs local manifest, distinct labels."""

from app.ingress_manifest import compare_ingress

AUTH = ["route:private-a", "route:private-b"]


def test_matching_not_called_external_test_or_secure():
    r = compare_ingress(authorized_routes=AUTH, declared=[
        {"route": "route:private-a", "exposure": "private"},
        {"route": "route:private-b", "exposure": "private"},
    ])
    assert r["status"] == "matching"
    assert r["external_test"] is False and r["secure"] is False
    assert r["changes_applied"] == 0


def test_unexpected_public_obsolete_missing_distinct():
    r = compare_ingress(
        authorized_routes=AUTH,
        retired_routes=["route:old"],
        declared=[
            {"route": "route:private-a", "exposure": "private"},
            {"route": "route:public-x", "exposure": "public"},
            {"route": "route:old", "exposure": "private"},
            {"route": "route:no-exposure"},
        ])
    assert r["unexpected_public"] == ["route:public-x"]
    assert r["obsolete_entries"] == ["route:old"]
    assert "route:no-exposure" in r["missing_facts"]
    assert "route:private-b" in r["missing_facts"]
    assert r["status"] == "deviations_found"


def test_missing_manifest_never_secure():
    r = compare_ingress(authorized_routes=AUTH, declared=None,
                        manifest_present=False)
    assert r["status"] == "missing_evidence"
    assert r["secure"] is False
    assert r["missing_facts"] == ["configuration_manifest"]


def test_m16_manifest_present_must_be_exact_true():
    r = compare_ingress(authorized_routes=["a"], declared=[{"route": "a", "exposure": "private"}], manifest_present="false")
    assert r["status"] == "missing_evidence"
    r = compare_ingress(authorized_routes="a", declared=[{"route": "a", "exposure": "private"}])
    assert "a" not in r["matching"]


def test_m16_surrogate_route_not_echoed():
    r = compare_ingress(authorized_routes=["a"], declared=[{"route": "\ud800", "exposure": "private"}])
    assert "\ud800" not in str(r)
    assert r["status"] == "deviations_found"


def test_m16_oversize_route_not_echoed():
    r = compare_ingress(authorized_routes=["a"], declared=[{"route": "x" * 100000, "exposure": "private"}])
    assert "x" * 1000 not in str(r)


def test_m16_exact_str_route_required():
    class Hostile(str):
        pass
    r = compare_ingress(authorized_routes=["a"], declared=[{"route": Hostile("a"), "exposure": "private"}])
    assert "a" not in r["matching"]


def test_m16_padded_route_not_matching():
    r = compare_ingress(authorized_routes=AUTH, declared=[
        {"route": " route:private-a ", "exposure": "private"},
        {"route": "route:private-b", "exposure": "private"},
    ])
    assert r["status"] != "matching"
    assert "route:private-a" not in r["matching"]


def test_m16_padded_authorized_route_not_matching():
    r = compare_ingress(authorized_routes=[" route:private-a "], declared=[
        {"route": "route:private-a", "exposure": "private"},
    ])
    assert r["matching"] == []


def test_m16_padded_retired_route_not_obsolete():
    r = compare_ingress(authorized_routes=AUTH, retired_routes=[" route:old "], declared=[
        {"route": "route:old", "exposure": "private"},
    ])
    assert r["obsolete_entries"] == []


def test_m16_credential_routes_never_matching_or_echoed():
    import json as _json
    for bad in ("sk.live_abc123", "ghp.abc123", "xoxb_abc123", "eyJabc.def.ghi", "\u0301\u0302"):
        result = compare_ingress(authorized_routes=[bad], declared=[{"route": bad, "exposure": "private"}])
        assert bad not in _json.dumps(result), bad
        assert result["matching"] == [], bad
