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

def test_bare_string_authorized_and_malformed_entry():
    out = compare_ingress(authorized_routes="ab", declared=[{"route": "a", "exposure": "private"}])
    assert out["status"] == "missing_evidence"
    out2 = compare_ingress(authorized_routes=["a"], declared=["route"])
    assert "malformed_entry" in out2["missing_facts"]


def test_manifest_present_string_and_surrogate():
    out = compare_ingress(authorized_routes=["a"], declared=[{"route": "a", "exposure": "private"}], manifest_present="false")
    assert out["status"] == "missing_evidence"
    out2 = compare_ingress(authorized_routes=["bad\ud800"], declared=[])
    assert out2["status"] == "missing_evidence"
