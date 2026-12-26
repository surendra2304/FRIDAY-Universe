"""UTP-012 readiness-evidence fixtures; no live endpoint access.

Regression coverage for the two defects verified in PR #4386 (review
6494516124): the undefined ``logger`` in ecosystem_status (NameError on
probe failure) and classify_readiness_evidence returning journey_verified
for FAILED / future-dated / unbound receipts.
"""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from friday.ecosystem.readiness_evidence import classify_readiness_evidence
from friday.skills.ecosystem_status import EcosystemStatusSkill

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)


def _receipt(**overrides):
    receipt = {
        "task_id": "fixture-task-1",
        "receipt_id": "fixture-receipt-1",
        "revision": "rev-fixture-2",
        "outcome": "passed",
        "timestamp": "2026-12-11T09:30:00Z",
    }
    receipt.update(overrides)
    return receipt


def test_health_degraded_and_journey_evidence_keep_distinct_grades():
    health = classify_readiness_evidence("ONLINE", now=NOW)
    degraded = classify_readiness_evidence("DEGRADED", reason="forecast sample is stale", now=NOW)
    journey = classify_readiness_evidence("HEALTHY", behavioral_receipt=_receipt(), now=NOW)

    assert health.grade == "reachable_only"
    assert health.reason == "health evidence does not verify a behavioral journey"
    assert degraded.grade == "degraded"
    assert degraded.reason == "forecast sample is stale"
    assert journey.grade == "journey_verified"
    assert journey.task_id == "fixture-task-1"
    assert journey.receipt_id == "fixture-receipt-1"
    assert journey.revision == "rev-fixture-2"
    assert journey.timestamp.endswith("+00:00")


def test_missing_or_malformed_receipt_never_upgrades_healthy_endpoint():
    missing = classify_readiness_evidence("HEALTHY", now=NOW)
    malformed = classify_readiness_evidence(
        "ONLINE", behavioral_receipt=_receipt(timestamp="not-a-time"), now=NOW
    )
    no_outcome = _receipt()
    del no_outcome["outcome"]
    outcome_missing = classify_readiness_evidence("ONLINE", behavioral_receipt=no_outcome, now=NOW)

    assert missing.grade == "reachable_only"
    assert malformed.grade == "reachable_only"
    assert outcome_missing.grade == "reachable_only"


def test_failed_receipt_never_verifies_journey():
    for outcome in ("FAILED", "fail", "error", "timeout"):
        claim = classify_readiness_evidence(
            "HEALTHY", behavioral_receipt=_receipt(outcome=outcome), now=NOW
        )
        assert claim.grade != "journey_verified", outcome
        assert claim.grade == "degraded", outcome


def test_future_timestamp_receipt_never_verifies_journey():
    future = (NOW + timedelta(days=1)).isoformat().replace("+00:00", "Z")
    claim = classify_readiness_evidence(
        "HEALTHY", behavioral_receipt=_receipt(timestamp=future), now=NOW
    )
    assert claim.grade == "reachable_only"


def test_unbound_receipt_never_verifies_journey():
    wrong_revision = classify_readiness_evidence(
        "HEALTHY", behavioral_receipt=_receipt(),
        expected_revision="rev-running-9", now=NOW,
    )
    wrong_task = classify_readiness_evidence(
        "HEALTHY", behavioral_receipt=_receipt(),
        expected_task_id="some-other-task", now=NOW,
    )
    bound = classify_readiness_evidence(
        "HEALTHY", behavioral_receipt=_receipt(),
        expected_task_id="fixture-task-1", expected_revision="rev-fixture-2", now=NOW,
    )
    assert wrong_revision.grade == "reachable_only"
    assert wrong_task.grade == "reachable_only"
    assert bound.grade == "journey_verified"


def test_status_view_and_export_report_each_evidence_grade():
    registry = SimpleNamespace(get_ecosystem_status=lambda: {
        "subsystems": {
            "memora": {"display_name": "Memora", "data": {"status": "ONLINE", "evidence": "fixture health"}},
            "futuris": {"display_name": "Futuris", "data": {"status": "DEGRADED", "reason": "fixture source is unavailable"}},
            "forge": {"display_name": "Forge", "data": {
                "status": "HEALTHY", "behavioral_receipt": _receipt(
                    task_id="fixture-build", receipt_id="fixture-r1", revision="rev-fixture",
                ),
            }},
        },
    })
    report = EcosystemStatusSkill(registry=registry).execute("fixture status")

    assert report.success
    assert "| Memora | ONLINE | fixture health | reachable_only" in report.output
    assert "| Futuris | DEGRADED |" in report.output
    assert "degraded: fixture source is unavailable" in report.output
    assert "journey_verified" in report.output
    claims = report.step_results[0]["readiness_claims"]
    assert {row["agent"]: row["grade"] for row in claims}["Memora"] == "reachable_only"
    assert {row["agent"]: row["grade"] for row in claims}["Futuris"] == "degraded"
    assert {row["agent"]: row["grade"] for row in claims}["Forge"] == "journey_verified"


def test_probe_failure_returns_failure_result_not_name_error():
    def _boom():
        raise RuntimeError("fixture probe failure")

    registry = SimpleNamespace(get_ecosystem_status=_boom)
    report = EcosystemStatusSkill(registry=registry).execute("fixture status")

    assert report.success is False
    assert report.error == "RuntimeError"
    assert "could not complete" in report.output
