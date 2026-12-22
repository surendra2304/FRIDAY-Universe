"""The Memora /health database probe must answer fast and honestly, never hang."""
import time
import json

from apps.api.routers import health


class _HealthyCircuits:
    def healthy(self):
        return True

    def snapshot(self):
        return {}


class _BlockingSession:
    def execute(self, _statement):
        time.sleep(0.5)

    def close(self):
        pass


def test_health_returns_fast_503_when_db_probe_exceeds_deadline(monkeypatch):
    monkeypatch.setattr(health, "HEALTH_DB_DEADLINE_SECONDS", 0.05)
    monkeypatch.setattr(
        health,
        "storage_receipt",
        lambda: {"backend": "oracle", "durable": True, "durability": "shared_durable"},
    )
    monkeypatch.setattr(
        health.oracle_vector_adapter,
        "readiness",
        lambda: {"status": "available", "available": True, "backend": "oracle_23ai_native_vector"},
    )
    monkeypatch.setattr(health, "circuit_registry", _HealthyCircuits())
    import storage.relational.session as session_mod

    monkeypatch.setattr(session_mod, "SessionLocal", lambda: _BlockingSession())

    started = time.monotonic()
    response = health.health_check()
    elapsed = time.monotonic() - started

    body = json.loads(response.body)
    assert elapsed < 0.4
    assert response.status_code == 503
    assert body["status"] == "degraded"
    assert body["capabilities"]["memory_store"]["state"] == "unavailable"
    assert body["capabilities"]["memory_store"]["detail"] == "DATABASE_UNREACHABLE"
    assert "TimeoutError" in body["database"], body
    assert body["evidence_class"] == "capability_report"


def test_health_rejects_failing_probe_without_hiding_error(monkeypatch):
    class _Failing:
        def execute(self, _statement):
            raise RuntimeError("listener refused connection")

    monkeypatch.setattr(
        health,
        "storage_receipt",
        lambda: {"backend": "oracle", "durable": True, "durability": "shared_durable"},
    )
    monkeypatch.setattr(
        health.oracle_vector_adapter,
        "readiness",
        lambda: {"status": "available", "available": True, "backend": "oracle_23ai_native_vector"},
    )
    monkeypatch.setattr(health, "circuit_registry", _HealthyCircuits())

    response = health.health_check(db=_Failing())
    body = json.loads(response.body)
    assert response.status_code == 503
    assert body["status"] == "degraded"
    assert body["database"] == "degraded (RuntimeError)"
    assert "listener refused connection" not in json.dumps(body)


def test_async_health_endpoint_returns_fast_503_when_db_probe_exceeds_deadline(monkeypatch):
    import asyncio

    monkeypatch.setattr(health, "HEALTH_DB_DEADLINE_SECONDS", 0.05)
    monkeypatch.setattr(
        health,
        "storage_receipt",
        lambda: {"backend": "oracle", "durable": True, "durability": "shared_durable"},
    )
    monkeypatch.setattr(
        health.oracle_vector_adapter,
        "readiness",
        lambda: {"status": "available", "available": True, "backend": "oracle_23ai_native_vector"},
    )
    monkeypatch.setattr(health, "circuit_registry", _HealthyCircuits())
    import storage.relational.session as session_mod

    monkeypatch.setattr(session_mod, "SessionLocal", lambda: _BlockingSession())

    started = time.monotonic()
    response = asyncio.run(health.health_endpoint(db=None))
    elapsed = time.monotonic() - started
    body = json.loads(response.body)
    assert elapsed < 0.4
    assert response.status_code == 503
    assert body["status"] == "degraded"
    assert body["capabilities"]["memory_store"]["detail"] == "DATABASE_UNREACHABLE"
    assert "TimeoutError" in body["database"]
