"""UTP-235 residual regression."""
from app.ingress_manifest import compare_ingress

def test_bare_string_authorized_and_malformed_entry():
    out = compare_ingress(authorized_routes="ab", declared=[{"route": "a", "exposure": "private"}])
    assert out["status"] == "missing_evidence"
    out2 = compare_ingress(authorized_routes=["a"], declared=["route"])
    assert "malformed_entry" in out2["missing_facts"]
