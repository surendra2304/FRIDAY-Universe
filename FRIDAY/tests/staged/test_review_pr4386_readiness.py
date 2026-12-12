from types import SimpleNamespace

from friday.ecosystem.readiness_evidence import classify_readiness_evidence
from friday.skills.ecosystem_status import EcosystemStatusSkill


def test_status_probe_exception_returns_error_result():
    def failed_probe():
        raise ConnectionError("controlled status fixture")
    skill = EcosystemStatusSkill(registry=SimpleNamespace(get_ecosystem_status=failed_probe))
    assert skill.execute("check status").success is False


def test_failed_future_receipt_cannot_verify_a_journey():
    receipt = {
        "task_id": "owned-fixture",
        "receipt_id": "failed-fixture",
        "revision": "candidate",
        "timestamp": "2099-01-01T00:00:00Z",
        "status": "FAILED",
    }
    assert classify_readiness_evidence("ONLINE", behavioral_receipt=receipt).grade == "reachable_only"
