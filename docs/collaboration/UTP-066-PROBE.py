"""UTP-066 probe: readiness/simulated separated from verified results.

Run from repo root: python3 docs/collaboration/UTP-066-PROBE.py
Disposable fixtures only: stub connector states available/failed, one
explicitly simulated finding, no network scanning, no credential.
"""

import asyncio
import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Sentinel"))

from sentinel.core.health.readiness import (  # noqa: E402
    FailClosedHealth,
    dependency_report,
    finding_counts,
    finding_evidence_class,
)

RESULTS = []


def expect(name, condition, detail=""):
    RESULTS.append(bool(condition))
    print(("PASS" if condition else "FAIL"), name, detail)


# 1. All dependencies available: ready, typed ok reasons, no assurance.
rep = FailClosedHealth().check(
    audit_ok=True, persistence_ok=True, signing_key_ok=True, policy_loaded=True
)
expect("all-available ready", rep.ok is True)
expect(
    "all-available typed reasons",
    all(
        v["state"] == "available" and v["reason_code"] == "ok" and v["required"]
        for v in rep.dependency_reasons.values()
    ),
)
expect("healthy is not assurance", rep.security_assurance == "not_claimed")

# 2. Required stub fails: not ready, typed unavailable reason; the
#    process answering (liveness) is a separate class from readiness.
rep = FailClosedHealth().check(
    audit_ok=True, persistence_ok=False, signing_key_ok=True, policy_loaded=True
)
expect("failed dependency not ready", rep.ok is False)
expect(
    "failed dependency typed reason",
    rep.dependency_reasons["persistence"]["state"] == "unavailable"
    and rep.dependency_reasons["persistence"]["reason_code"]
    == "dependency_unavailable",
)
report = dependency_report({"stub_connector": False})
expect(
    "stub connector absent typed",
    report["stub_connector"]["required"] is True
    and "stub_connector" in report["stub_connector"]["reason"],
)

# 3. Simulated finding stays simulated, zero verified contribution,
#    even when labelled verified; observed+verified is the only verified.
simulated = {
    "evidence_origin": "simulated",
    "status": "verified",
    "severity": "critical",
}
observed_verified = {"evidence_origin": "observed", "status": "verified"}
unclassified = {"evidence_origin": "unclassified", "status": "verified"}
expect("simulated stays simulated", finding_evidence_class(simulated) == "simulated")
counts = finding_counts([simulated, observed_verified, unclassified])
expect(
    "counts separated",
    counts == {"total": 3, "verified": 1, "simulated": 1, "recorded_unverified": 1},
    str(counts),
)
expect(
    "simulated-only zero verified",
    finding_counts([simulated])["verified"] == 0,
)

# 4. Docker telemetry synthetic fallback: nothing observed, nothing
#    passed/verified/healthy. Stub web/config deps outside the venv.
try:
    import httpx  # noqa: F401
    import pydantic  # noqa: F401
except ImportError:
    httpx = types.ModuleType("httpx")
    httpx.AsyncClient = object
    httpx.AsyncHTTPTransport = object
    sys.modules["httpx"] = httpx
    pydantic = types.ModuleType("pydantic")

    class _BaseModel:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
            for name in dir(type(self)):
                if not name.startswith("_") and not hasattr(self, name):
                    value = getattr(type(self), name)
                    if not callable(value):
                        setattr(self, name, value() if isinstance(value, _Field) else value)

    class _Field:
        def __init__(self, default_factory=None, default=None):
            self.default_factory = default_factory
            self.default = default

        def __call__(self):
            return self.default_factory() if self.default_factory else self.default

    pydantic.BaseModel = _BaseModel
    pydantic.Field = lambda *a, **k: _Field(**k)
    sys.modules["pydantic"] = pydantic

for name in ("sentinel.audit", "sentinel.audit.audit_logger",
             "sentinel.config", "sentinel.config.settings"):
    if name not in sys.modules:
        sys.modules[name] = types.ModuleType(name)
sys.modules["sentinel.audit.audit_logger"].audit_logger = types.SimpleNamespace(
    log_event=lambda **k: None
)
sys.modules["sentinel.config.settings"].get_settings = lambda: types.SimpleNamespace(
    docker_socket_path="/nonexistent/docker.sock"
)

spec = importlib.util.spec_from_file_location(
    "utp066_docker_telemetry",
    ROOT / "Sentinel/sentinel/monitoring/docker_telemetry.py",
)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
collector = module.DockerTelemetryCollector(socket_path="/nonexistent/docker.sock")
audit = asyncio.run(collector.audit_containers())
expect("synthetic mode labelled", audit.mode == "synthetic_fallback")
expect(
    "synthetic zero verified/passed",
    audit.passed_containers == 0
    and audit.verified_containers == 0
    and audit.simulated_containers == audit.total_containers == 10,
)
expect(
    "synthetic statuses not healthy/verified",
    all(
        s["status"] == "simulated" and s["health"] == "not_observed"
        for s in audit.container_statuses
    ),
)
expect(
    "synthetic typed dependency reason",
    audit.dependency_reason["reason_code"] == "dependency_unavailable"
    and audit.security_assurance == "not_claimed",
)

# Residuals: extra reasons included un-echoed, shadows simulated,
# hostile fields fail closed, HealthReport fields bound.
extra = dependency_report({"db": True}, reasons={"database_backend": "SECRET x"})
expect("extra reason dependency typed", extra["database_backend"]["state"] == "unavailable" and "SECRET" not in str(extra))
expect("fullwidth origin simulated", finding_evidence_class({"evidence_origin": "ｓｉｍｕｌａｔｅｄ", "status": "verified"}) == "simulated")
expect("zero-width origin simulated", finding_evidence_class({"evidence_origin": "simu\u200blated", "status": "verified"}) == "simulated")
expect("credential shadow name invalid", "invalid" in dependency_report({"sk-proj-abc": True}))
from sentinel.core.health.readiness import HealthReport as _HR
_forged = _HR(True, {"db": True}, "SECRET-ts", dependency_reasons={"x": "SECRET"}, evidence_class="verified_security_assurance")
expect("health report bound", _forged.evidence_class == "local_readiness_checks" and "SECRET" not in str(_forged.dependency_reasons))

print(f"{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
