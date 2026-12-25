"""UTP-155: unsupported finding stays unverified."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.finding_verification import assess_finding

COMPLETE = {"id": "f1", "evidence": "mock-record", "source": "fixture",
            "observed_at": "2026-12-24T00:00:00Z", "eligible": True}


def test_complete_eligible_gets_fixture_label():
    result = assess_finding(COMPLETE)
    assert result["status"] == "fixture_verified"
    assert result["verified"] is True and result["missing"] == []


def test_incomplete_stays_unverified_with_reasons():
    result = assess_finding({"id": "f2", "eligible": True})
    assert result["status"] == "unverified"
    assert result["verified"] is False
    assert set(result["missing"]) == {"evidence", "source", "observed_at"}


def test_simulated_stays_simulated():
    result = assess_finding({**COMPLETE, "simulated": True})
    assert result["status"] == "simulated"
    assert result["verified"] is False
    assert "non_simulated_evidence" in result["missing"]


def test_ineligible_stays_unverified():
    result = assess_finding({**COMPLETE, "eligible": False})
    assert result["status"] == "unverified"
    assert "eligibility" in result["missing"]


def test_eligible_truthy_unverified():
    out = assess_finding({"id":"a","evidence":"e","source":"s","observed_at":"2026-01-01","eligible":"yes"})
    assert out["verified"] is False
