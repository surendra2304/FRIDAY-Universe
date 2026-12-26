"""UTP-066: readiness and simulated findings separated from verified.

Liveness is not readiness, an absent required dependency carries a
typed reason, a simulated finding stays simulated with zero verified
contribution, and a healthy response is not security assurance.
Disposable fixtures only; no network scanning.
"""

import pytest

from sentinel.core.health.readiness import (
    FailClosedHealth,
    dependency_report,
    finding_counts,
    finding_evidence_class,
)
from sentinel.core.models import Finding, SeverityLevel
from sentinel.monitoring.docker_telemetry import DockerTelemetryCollector


def test_all_dependencies_available_ready_with_typed_reasons():
    rep = FailClosedHealth().check(
        audit_ok=True, persistence_ok=True, signing_key_ok=True, policy_loaded=True
    )
    assert rep.ok is True
    assert rep.security_assurance == "not_claimed"
    assert all(
        v["state"] == "available" and v["reason_code"] == "ok" and v["required"]
        for v in rep.dependency_reasons.values()
    )


def test_failed_required_dependency_not_ready_typed_reason():
    rep = FailClosedHealth().check(
        audit_ok=True, persistence_ok=False, signing_key_ok=True, policy_loaded=True
    )
    assert rep.ok is False
    reason = rep.dependency_reasons["persistence"]
    assert reason["state"] == "unavailable"
    assert reason["required"] is True
    assert reason["reason_code"] == "dependency_unavailable"
    stub = dependency_report({"stub_connector": False})["stub_connector"]
    assert stub["reason_code"] == "dependency_unavailable"
    assert "stub_connector" in stub["reason"]


def _finding(origin, status="open"):
    return Finding(
        id=f"f-{origin}-{status}",
        task_id="utp066",
        title="fixture",
        description="disposable fixture",
        target_ref="fixture.invalid",
        severity=SeverityLevel.CRITICAL,
        evidence_refs=["fixture-evidence"],
        evidence_origin=origin,
        status=status,
    )


def test_simulated_finding_stays_simulated_zero_verified():
    simulated = _finding("simulated", status="verified")
    assert finding_evidence_class(simulated) == "simulated"
    counts = finding_counts([simulated])
    assert counts == {
        "total": 1,
        "verified": 0,
        "simulated": 1,
        "recorded_unverified": 0,
    }


def test_only_observed_verified_counts_verified():
    counts = finding_counts(
        [
            _finding("observed", status="verified"),
            _finding("unclassified", status="verified"),
            _finding("synthetic", status="verified"),
            _finding("observed", status="open"),
        ]
    )
    assert counts == {
        "total": 4,
        "verified": 1,
        "simulated": 1,
        "recorded_unverified": 2,
    }


def test_finding_origin_defaults_unclassified_and_validates():
    finding = Finding(
        id="f-default",
        task_id="utp066",
        title="fixture",
        description="disposable fixture",
        target_ref="fixture.invalid",
        severity=SeverityLevel.LOW,
        evidence_refs=["fixture-evidence"],
    )
    assert finding.evidence_origin == "unclassified"
    assert _finding("synthetic").evidence_origin == "simulated"
    with pytest.raises(ValueError):
        _finding("guessed")


@pytest.mark.asyncio
async def test_synthetic_telemetry_zero_verified_not_healthy():
    collector = DockerTelemetryCollector(socket_path="/nonexistent/docker.sock")
    report = await collector.audit_containers()
    assert report.mode == "synthetic_fallback"
    assert report.evidence_class == "simulated_fallback"
    assert report.passed_containers == 0
    assert report.verified_containers == 0
    assert report.simulated_containers == report.total_containers == 10
    assert report.security_assurance == "not_claimed"
    assert report.dependency_reason["reason_code"] == "dependency_unavailable"
    assert all(s["status"] == "simulated" for s in report.container_statuses)
    assert all(s["health"] == "not_observed" for s in report.container_statuses)


def test_strict_bool_and_malformed():
    from sentinel.core.health.readiness import dependency_report, finding_counts, finding_evidence_class
    assert dependency_report({"db": "false"})["db"]["state"] == "unavailable"
    assert dependency_report(None)["invalid"]["state"] == "unavailable"
    assert finding_evidence_class({"evidence_origin": "observed", "status": "verified", "simulated": "true"}) == "simulated"
    assert finding_counts("abc")["total"] == 0


def test_m16_strict_ok_empty_and_simulated_variants():
    rep = FailClosedHealth().check(audit_ok="false", persistence_ok=1,
                                   signing_key_ok="yes", policy_loaded=True)
    assert rep.ok is False
    assert dependency_report({})["invalid"]["state"] == "unavailable"
    assert dependency_report({"db": False, "DB": True})["db"]["state"] == "unavailable"
    assert finding_evidence_class({"evidence_origin": "observed", "status": "verified",
                                   "data_source": "demo_dataset"}) == "simulated"
    assert "SECRET" not in str(dependency_report({"db": False}, reasons={"db": "SECRET-VALUE"}))


def test_m16_hostile_origin_bounded_and_assurance():
    class Bad(str):
        def __str__(self):
            raise ValueError("SECRET-VALUE")
    assert finding_evidence_class({"evidence_origin": Bad("observed"), "status": "verified"}) == "recorded_unverified"
    assert finding_counts([{"evidence_origin": "mock", "status": "verified"}])["simulated"] == 1
    from sentinel.core.health.readiness import HealthReport
    rep = HealthReport(True, {"db": False}, 0, security_assurance="verified")
    assert rep.ok is False and rep.security_assurance == "not_claimed"


def test_m16_padded_dependency_name_invalid():
    assert dependency_report({" db ": True})["invalid"]["state"] == "unavailable"


def test_m16_credential_dependency_name_invalid():
    assert dependency_report({"sk_live_abc": True})["invalid"]["state"] == "unavailable"


def test_m16_lowercase_dependency_name():
    result = dependency_report({"Database": True})
    assert result["database"]["state"] == "available"


def test_m16_health_report_string_checks_not_ok():
    from sentinel.core.health.readiness import HealthReport

    report = HealthReport(True, "audit", 0.0)
    assert report.ok is False


def test_m16_oversize_dependency_name_invalid():
    from sentinel.core.health.readiness import _clean_name

    assert _clean_name("x" * 100000) is None


def test_m16_credential_separator_variants_never_echoed():
    import json as _json
    from sentinel.core.health.readiness import dependency_report
    for bad in ("sk.live_abc123", "ghp_abc123", "xoxb_abc123", "key", "auth", "pwd"):
        result = dependency_report({bad: True})
        assert bad not in _json.dumps(result), bad
        assert result["invalid"]["reason_code"] == "invalid_dependency_name", bad


def test_reasons_extra_dependency_included_not_echoed():
    import json as _json
    result = dependency_report(
        {"db": True}, reasons={"database_backend": "SECRET backend detail"}
    )
    assert result["database_backend"]["state"] == "unavailable"
    assert result["database_backend"]["reason_code"] == "dependency_unavailable"
    assert "SECRET" not in _json.dumps(result)


def test_canonical_duplicate_and_uppercase_names():
    assert dependency_report({"Database": True})["database"]["state"] == "available"
    dup = dependency_report({"db": False, "DB": True})
    assert dup["db"]["state"] == "unavailable"


def test_credential_shadow_names_never_echoed():
    import json as _json
    for bad in ("sk-proj-abc123", "s\u0435cret", "secret_key", "api_token"):
        result = dependency_report({bad: True})
        assert bad not in _json.dumps(result), bad
        assert result["invalid"]["reason_code"] == "invalid_dependency_name", bad
    assert dependency_report({"secretary_table": True})["secretary_table"]["state"] == "available"


def test_origin_shadows_classify_simulated():
    for origin in ("ｓｉｍｕｌａｔｅｄ", "simu\u200blated", "SIMULATED", "mock"):
        assert finding_evidence_class(
            {"evidence_origin": origin, "status": "verified"}
        ) == "simulated", origin
    assert _finding("ｓｙｎｔｈｅｔｉｃ").evidence_origin == "simulated"


def test_hostile_fields_fail_closed_without_echo():
    class BadEq:
        def __eq__(self, other):
            raise ValueError("SECRET-VALUE")
        __hash__ = object.__hash__

    class BadStatus:
        @property
        def value(self):
            raise ValueError("SECRET-VALUE")

    class BadBase(BaseException):
        pass

    class BadProp:
        @property
        def evidence_origin(self):
            raise BadBase("SECRET-VALUE")

    assert finding_evidence_class(
        {"evidence_origin": "observed", "status": "verified", "simulated": BadEq()}
    ) == "simulated"
    assert finding_evidence_class(
        {"evidence_origin": "observed", "status": BadStatus()}
    ) == "recorded_unverified"
    assert finding_evidence_class(BadProp()) == "recorded_unverified"


def test_health_report_fields_bound():
    from sentinel.core.health.readiness import HealthReport
    rep = HealthReport(
        True, {"db": True}, "SECRET-ts",
        dependency_reasons={"x": "SECRET"},
        evidence_class="verified_security_assurance",
        security_assurance="verified",
    )
    assert rep.evidence_class == "local_readiness_checks"
    assert rep.security_assurance == "not_claimed"
    assert "SECRET" not in str(rep.dependency_reasons)
    assert isinstance(rep.generated_at, float)
    forged = HealthReport(True, "SECRET", 0.0)
    assert forged.ok is False and forged.checks == {}


def test_m16_percent_combining_secret_name_never_echoed():
    import json as _json
    from sentinel.core.health.readiness import dependency_report
    for bad in ("%73ecret", "s\u0301ecret"):
        result = dependency_report({bad: True})
        assert bad not in _json.dumps(result), bad
        assert list(result.values())[0]["reason_code"] == "invalid_dependency_name", bad


def test_m16_separator_secret_auth_key_token_never_echoed():
    import json as _json
    from sentinel.core.health.readiness import dependency_report
    for bad in ("s.e.c.r.e.t-1", "s_e_c_r_e_t-1", "s-e-c-r-e-t-1", "auth-1", "key-1", "token-1"):
        result = dependency_report({bad: True})
        assert bad not in _json.dumps(result), bad
        assert result["invalid"]["reason_code"] == "invalid_dependency_name", bad


def test_muse11_residual_variants_shadow():
    for bad in ("akia123","aiza123","sk-ab1"):
        out=dependency_report({bad:True})
        assert "invalid" in out and bad not in str(out)
    assert dependency_report({"secretary-1":True})["secretary-1"]["state"]=="available"
    out=dependency_report({"dep-1":True,"dep_1":False})
    assert out["dep_1"]["reason_code"]=="duplicate_dependency"
