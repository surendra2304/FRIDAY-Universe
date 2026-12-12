"""UTP-012 local evidence-grade fixtures; no live endpoint access."""
from types import SimpleNamespace

from friday.ecosystem.readiness_evidence import classify_readiness_evidence
from friday.skills.ecosystem_status import EcosystemStatusSkill


def test_health_degraded_and_journey_evidence_keep_distinct_grades():
    health = classify_readiness_evidence("ONLINE")
    degraded = classify_readiness_evidence("DEGRADED", reason="forecast sample is stale")
    journey = classify_readiness_evidence(
        "HEALTHY",
        behavioral_receipt={
            "task_id": "fixture-task-1",
            "receipt_id": "fixture-receipt-1",
            "revision": "rev-fixture-2",
            "timestamp": "2026-12-08T09:30:00Z",
        },
    )

    assert health.grade == "reachable_only"
    assert health.reason == "health evidence does not verify a behavioral journey"
    assert degraded.grade == "degraded"
    assert degraded.reason == "forecast sample is stale"
    assert journey.grade == "receipt_reported"
    assert journey.task_id == "fixture-task-1"
    assert journey.receipt_id == "fixture-receipt-1"
    assert journey.revision == "rev-fixture-2"
    assert journey.timestamp.endswith("+00:00")


def test_missing_or_malformed_receipt_never_upgrades_healthy_endpoint():
    missing = classify_readiness_evidence("HEALTHY")
    malformed = classify_readiness_evidence(
        "ONLINE",
        behavioral_receipt={
            "task_id": "fixture-task",
            "receipt_id": "fixture-receipt",
            "revision": "rev-1",
            "timestamp": "not-a-time",
        },
    )

    assert missing.grade == "reachable_only"
    assert malformed.grade == "reachable_only"


def test_status_view_and_export_report_each_evidence_grade():
    registry = SimpleNamespace(get_ecosystem_status=lambda: {
        "subsystems": {
            "memora": {"display_name": "Memora", "data": {"status": "ONLINE", "evidence": "fixture health"}},
            "futuris": {"display_name": "Futuris", "data": {"status": "DEGRADED", "reason": "fixture source is unavailable"}},
            "forge": {"display_name": "Forge", "data": {
                "status": "HEALTHY", "behavioral_receipt": {
                    "task_id": "fixture-build", "receipt_id": "fixture-r1",
                    "revision": "rev-fixture", "timestamp": "2026-12-08T09:30:00Z",
                },
            }},
        },
    })
    report = EcosystemStatusSkill(registry=registry).execute("fixture status")

    assert report.success
    assert "| Memora | ONLINE | fixture health | reachable_only" in report.output
    assert "| Futuris | DEGRADED |" in report.output
    assert "degraded: fixture source is unavailable" in report.output
    assert "receipt_reported" in report.output
    claims = report.step_results[0]["readiness_claims"]
    assert {row["agent"]: row["grade"] for row in claims}["Memora"] == "reachable_only"
    assert {row["agent"]: row["grade"] for row in claims}["Futuris"] == "degraded"
    assert {row["agent"]: row["grade"] for row in claims}["Forge"] == "receipt_reported"
