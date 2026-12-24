"""UTP-200 residual regression."""
from intelx.agents.evidence_producer import attribute_evidence

def test_surrogate_evidence_id_unknown():
    out = attribute_evidence({"evidence_id": "bad\ud800", "producer": "p", "writer": "w"}, {"p": ["w"]})
    assert out["status"] == "unknown" and out["reason"] == "invalid_evidence_id"
