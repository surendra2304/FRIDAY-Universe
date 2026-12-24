"""TASK-REL-067: IntelX /health returns the REL-004 §2.2 capability report.

/health (mounted at /health and /api/v1/health) is the contract endpoint:
derived status, HTTP 200 iff ok else 503, capabilities + dependencies in
the closed vocabulary, evidence_class capability_report. /healthz stays
process-only liveness per TASK-INT-012 (always 200/"ok", no database
work) and /readyz keeps its exact readiness behaviour; the three
endpoints are pinned against each other here so the split cannot
silently re-merge.
"""

import json
import uuid
from datetime import datetime, timedelta, timezone

UTC = timezone.utc  # noqa: UP017 - keep compatibility with Python 3.10

import pytest
from httpx import AsyncClient
from sqlalchemy.dialects import oracle

import intelx.api.v1.health as health_module
from intelx.core.enums import SourceKind, TrustTier
from intelx.core.settings import Settings
from intelx.db.models import Document, Source
from intelx.db.session import get_sessionmaker


def test_research_probe_boolean_predicates_compile_for_oracle():
    statement = health_module._research_probe_statement(dialect_name="oracle")
    compiled = str(statement.compile(dialect=oracle.dialect()))

    assert "sources.robots_ok = 1" in compiled
    assert "sources.injection_risk = 0" in compiled
    assert " IS 1" not in compiled
    assert "dbms_lob.getlength(documents.text) >" in compiled.lower()
    assert "trim(documents.text)" not in compiled.lower()


@pytest.fixture
def db_check_spy(monkeypatch):
    """Replace the health module's database check with a recording spy."""
    calls: list[int] = []

    async def spy():
        calls.append(1)
        return True

    monkeypatch.setattr(health_module, "check_database_health", spy)
    return calls


def _assert_contract_shape(data):
    assert data["evidence_class"] == "capability_report"
    assert set(data["capabilities"]) == {"research", "model_provider"}
    assert set(data["dependencies"]) == {"database", "storage"}
    for entry in list(data["capabilities"].values()) + list(data["dependencies"].values()):
        assert entry["state"] in {"ok", "degraded", "unavailable", "unknown"}
        if entry["state"] != "ok":
            assert entry["detail"] and entry["detail"] == entry["detail"].upper()
            assert entry["evidence"]
        else:
            assert "detail" not in entry
    # Legacy fields are kept alongside the contract block.
    for key in ("service", "version", "mock_mode", "database", "observed_at", "timestamp"):
        assert key in data


@pytest.mark.asyncio
async def test_health_mock_mode_is_degraded_with_mock_research(client: AsyncClient):
    """Conftest runs MOCK_MODE=true: research is degraded/MOCK_MODE, so
    /health is 503 even though the database and storage probes pass."""
    response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "degraded"
    _assert_contract_shape(data)
    assert data["mock_mode"] is True
    assert data["capabilities"]["research"] == {
        "state": "degraded",
        "detail": "MOCK_MODE",
        "evidence": "mock mode: findings are synthetic; research cannot report ok",
    }
    assert data["capabilities"]["model_provider"] == {
        "state": "unknown",
        "detail": "MOCK_MODE",
        "evidence": "provider is a local mock in MOCK_MODE; no live provider to report",
    }
    assert data["dependencies"]["database"]["state"] == "ok"
    assert data["dependencies"]["storage"]["state"] == "ok"
    assert data["database"] == "connected"


@pytest.mark.asyncio
async def test_health_live_mode_without_source_evidence_stays_unknown(
    client: AsyncClient, monkeypatch, tmp_path
):
    """A configured provider and empty source store cannot prove research.
    The provider is config-only (CONFIG_ONLY), never ok on config alone,
    and no key material appears anywhere in the payload."""
    settings = Settings(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        DATA_DIR=str(tmp_path),
        INFERENCE_API_KEY="local-inference-test-key",
    )
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def provider_unknown(_settings):
        return {
            "state": "unknown",
            "detail": "PROVIDER_PROBE_UNAVAILABLE",
            "evidence": "bounded authenticated provider metadata probe did not complete",
        }

    monkeypatch.setattr(health_module, "_probe_model_provider", provider_unknown)

    async def database_is_healthy():
        return True

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["status"] == "degraded"
    _assert_contract_shape(data)
    assert data["mock_mode"] is False
    assert data["capabilities"]["research"] == {
        "state": "unknown",
        "detail": "INSUFFICIENT_SOURCE_EVIDENCE",
        "evidence": "no persisted usable source-backed research document was found",
    }
    assert data["capabilities"]["model_provider"] == {
        "state": "unknown",
        "detail": "PROVIDER_PROBE_UNAVAILABLE",
        "evidence": "bounded authenticated provider metadata probe did not complete",
    }
    assert "local-inference-test-key" not in json.dumps(data)


async def _insert_source_document(
    retrieved_at: datetime, *, trust=TrustTier.TRUSTED, text="Observed research"
):
    source_id = uuid.uuid4().hex
    async with get_sessionmaker()() as session:
        session.add(Source(
            id=source_id, kind=SourceKind.WEB, location="https://research.example/item",
            domain="research.example", title="Persisted source", retrieved_at=retrieved_at,
            fingerprint=uuid.uuid4().hex, trust_tier=trust, robots_ok=True,
            injection_risk=False,
        ))
        session.add(Document(id=uuid.uuid4().hex, source_id=source_id, text=text))
        await session.commit()


@pytest.mark.asyncio
async def test_health_research_ok_requires_recent_persisted_source_document(
    client: AsyncClient, monkeypatch, tmp_path
):
    settings = Settings(MOCK_MODE=False, LLM_PROVIDER="inference", DATA_DIR=str(tmp_path))
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def database_is_healthy():
        return True

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    await _insert_source_document(datetime.now(UTC) - timedelta(minutes=5))
    response = await client.get("/health")
    data = response.json()
    assert data["capabilities"]["research"] == {
        "state": "ok",
        "evidence": "persisted usable source-backed research document retrieved within the last 24 hours",
    }


@pytest.mark.asyncio
async def test_health_research_stale_and_unusable_sources_do_not_pass(
    client: AsyncClient, monkeypatch, tmp_path
):
    settings = Settings(MOCK_MODE=False, LLM_PROVIDER="inference", DATA_DIR=str(tmp_path))
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def database_is_healthy():
        return True

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    await _insert_source_document(datetime.now(UTC) - timedelta(days=3))
    await _insert_source_document(datetime.now(UTC), trust=TrustTier.QUARANTINE)
    await _insert_source_document(datetime.now(UTC), text="   ")
    response = await client.get("/health")
    assert response.status_code == 503
    assert response.json()["capabilities"]["research"] == {
        "state": "unknown",
        "detail": "STALE_SOURCE_EVIDENCE",
        "evidence": "latest persisted usable source-backed research is outside the 24-hour freshness window",
    }


@pytest.mark.asyncio
async def test_health_research_probe_failure_is_non_ok(
    client: AsyncClient, monkeypatch, tmp_path
):
    settings = Settings(MOCK_MODE=False, LLM_PROVIDER="inference", DATA_DIR=str(tmp_path))
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def database_is_healthy():
        return True

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    monkeypatch.setattr(health_module, "get_sessionmaker", lambda: (_ for _ in ()).throw(RuntimeError()))
    response = await client.get("/health")
    assert response.status_code == 503
    assert response.json()["capabilities"]["research"] == {
        "state": "unavailable",
        "detail": "RESEARCH_PROBE_UNAVAILABLE",
        "evidence": "bounded read-only source-backed research probe failed",
    }


@pytest.mark.asyncio
async def test_health_provider_missing_key_stays_unknown_not_ok(
    client: AsyncClient, monkeypatch, tmp_path
):
    """Provider key/endpoint missing: model_provider is unknown/CONFIG_ONLY
    with the missing config named in evidence — never ok, and never
    unavailable on a config check alone (no live probe exists)."""
    settings = Settings(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        DATA_DIR=str(tmp_path),
        INFERENCE_API_KEY=None,
    )
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def database_is_healthy():
        return True

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["capabilities"]["model_provider"] == {
        "state": "unknown",
        "detail": "CONFIG_ONLY",
        "evidence": "provider key/endpoint missing; no live probe was possible",
    }


@pytest.mark.asyncio
async def test_health_live_provider_probe_and_recent_research_allow_healthy_report(
    client: AsyncClient, monkeypatch, tmp_path
):
    settings = Settings(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        INFERENCE_API_KEY="local-inference-test-key",
        DATA_DIR=str(tmp_path),
    )
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)

    async def database_is_healthy():
        return True

    async def provider_is_live(_settings):
        return {
            "state": "ok",
            "evidence": "Inference verified at least one configured provider key with an authenticated read-only metadata probe; no completion generated",
        }

    monkeypatch.setattr(health_module, "check_database_health", database_is_healthy)
    monkeypatch.setattr(health_module, "_probe_model_provider", provider_is_live)
    await _insert_source_document(datetime.now(UTC) - timedelta(minutes=5))

    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["capabilities"]["model_provider"]["state"] == "ok"
    assert "local-inference-test-key" not in json.dumps(data)


@pytest.mark.asyncio
async def test_probe_model_provider_uses_authenticated_read_only_summary(monkeypatch, tmp_path):
    settings = Settings(
        MOCK_MODE=False,
        LLM_PROVIDER="inference",
        INFERENCE_URL="https://inference.example/v1",
        INFERENCE_API_KEY="probe-key-must-not-leak",
        DATA_DIR=str(tmp_path),
    )
    calls = []

    class _Response:
        status_code = 200

        @staticmethod
        def json():
            return {
                "state": "ok",
                "evidence_class": "authenticated_provider_metadata_probes",
                "live_keys": 2,
            }

    class _Client:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def get(self, url, *, headers):
            calls.append((url, headers))
            return _Response()

    monkeypatch.setattr("intelx.api.v1.health.httpx.AsyncClient", _Client)
    result = await health_module._probe_model_provider(settings)

    assert result["state"] == "ok"
    assert calls == [(
        "https://inference.example/health/provider-readiness",
        {"X-API-Key": "probe-key-must-not-leak"},
    )]
    assert "probe-key-must-not-leak" not in str(result)


@pytest.mark.asyncio
async def test_health_database_down_is_unavailable_and_readyz_agrees(
    client: AsyncClient, monkeypatch
):
    """DB down: dependencies.database is unavailable/DATABASE_UNREACHABLE
    and /health is 503 — and /readyz is 503 too, so /health never
    contradicts /ready (§2.5)."""
    async def database_down():
        return False

    monkeypatch.setattr(health_module, "check_database_health", database_down)
    response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["dependencies"]["database"] == {
        "state": "unavailable",
        "detail": "DATABASE_UNREACHABLE",
        "evidence": "live check_database_health() round-trip failed",
    }
    assert data["database"] == "unavailable"
    ready = await client.get("/readyz")
    assert ready.status_code == 503
    assert ready.json()["status"] == "not_ready"
    assert ready.json()["database"] == "unavailable"


@pytest.mark.asyncio
async def test_health_storage_failure_is_unavailable(
    client: AsyncClient, monkeypatch, tmp_path
):
    """Data dir unwritable: dependencies.storage is
    unavailable/STORAGE_UNWRITABLE and /readyz agrees (storage error)."""
    blocked = tmp_path / "blocked"
    blocked.write_text("not a directory")
    settings = Settings(DATA_DIR=str(blocked))
    monkeypatch.setattr(health_module, "get_settings", lambda: settings)
    response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["dependencies"]["storage"] == {
        "state": "unavailable",
        "detail": "STORAGE_UNWRITABLE",
        "evidence": "writable data-dir probe failed (tempfile write, as /readyz)",
    }
    ready = await client.get("/readyz")
    assert ready.status_code == 503
    assert ready.json()["storage"] == "error"


@pytest.mark.asyncio
async def test_healthz_and_health_split(client: AsyncClient, db_check_spy):
    """The INT-012 / REL-067 boundary: /healthz never touches the
    database; /health probes it exactly once per call."""
    response = await client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["evidence_class"] == "process_liveness"
    assert response.json()["database"] == "not_checked"
    assert db_check_spy == []
    response = await client.get("/health")
    assert response.status_code == 503
    assert len(db_check_spy) == 1


@pytest.mark.asyncio
async def test_readyz_fields_unchanged_in_mock_mode(client: AsyncClient):
    """Ready-gate behaviour is identical: mock mode + live DB + writable
    storage is ready/200 with the exact pre-contract field set."""
    response = await client.get("/readyz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["ready"] is True
    assert data["evidence_class"] == "dependency_readiness"
    assert data["database"] == "connected"
    assert data["model_provider"] == "mock"
    assert data["model_provider_check"] == "local_mock"
    assert data["storage"] == "ok"



# These tests use fake engines/metadata only, never an Oracle connection.
def test_investigation_case_route_requires_explicit_verified_split():
    from intelx.research_case_db import resolve_case_route

    core = "oracle+oracledb://test:dummy@adb.example/FRIDAYCORE_low"
    target = "oracle+oracledb://test:dummy@adb.example/RESEARCH_high"
    base = {"INTELX_DB_URL": core}
    assert resolve_case_route(None, environ=base).role == "core"
    assert resolve_case_route(None, environ=base).dsn == core

    with pytest.raises(RuntimeError, match="without verified cutover"):
        resolve_case_route(None, environ={**base, "INTELX_RESEARCH_DB_URL": target})
    with pytest.raises(RuntimeError, match="requires two Oracle DSNs"):
        resolve_case_route(None, environ={**base, "INTELX_RESEARCH_CASES_CUTOVER": "verified"})
    with pytest.raises(RuntimeError, match="requires two Oracle DSNs"):
        resolve_case_route(None, environ={
            **base, "INTELX_RESEARCH_CASES_CUTOVER": "verified",
            "INTELX_RESEARCH_DB_URL": "mysql://test@remote/research",
        })
    with pytest.raises(RuntimeError, match="must be distinct"):
        resolve_case_route(None, environ={
            **base, "INTELX_RESEARCH_CASES_CUTOVER": "verified",
            "INTELX_RESEARCH_DB_URL": core.replace("_low", "_high"),
        })

    split = {**base, "INTELX_RESEARCH_CASES_CUTOVER": "verified",
             "INTELX_RESEARCH_DB_URL": target}
    routed = resolve_case_route(None, environ=split)
    assert routed.role == "research" and routed.dsn == target
    assert target not in repr(routed)
    with pytest.raises(RuntimeError, match="conflicts"):
        resolve_case_route(core, environ=split)
    # Explicit local fixture storage remains test-only.
    assert resolve_case_route("/tmp/test-case", testing=True, environ=base) is None


def test_investigation_case_pool_shared_and_research_must_exist(monkeypatch):
    import sqlalchemy
    from intelx import research_case_db as routing

    class Result:
        def __init__(self, rows):
            self.rows = rows
        def fetchall(self):
            return self.rows
        def scalar_one(self):
            return 1

    class FakeEngine:
        def __init__(self, schema_ok):
            self.schema_ok = schema_ok
            self.disposed = False
            self.ddl = 0
            self.probes = 0
        def connect(self):
            return self
        def begin(self):
            return self
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def execute(self, query):
            self.probes += 1
            if "user_tab_columns" in str(query):
                return Result([
                    ("ID", "VARCHAR2"), ("STARTED", "NUMBER"),
                    ("QUERY_TEXT", "VARCHAR2"), ("BODY", "CLOB"),
                ] if self.schema_ok else [])
            if "user_constraints" in str(query):
                return Result([("ID",)])
            return Result([])
        def exec_driver_sql(self, query):
            self.ddl += 1
        def dispose(self):
            self.disposed = True

    calls = []
    created = []
    def fake_create_engine(dsn, **kwargs):
        calls.append((dsn, kwargs))
        engine = FakeEngine(schema_ok=len(created) > 0)
        created.append(engine)
        return engine

    monkeypatch.setattr(routing, "_POOL", None)
    monkeypatch.setattr(sqlalchemy, "create_engine", fake_create_engine)
    target = routing.CaseRoute("oracle+oracledb://test:dummy@adb.example/research", "research")
    with pytest.raises(RuntimeError, match="missing or incompatible"):
        routing.case_engine(target)
    assert created[0].disposed and created[0].ddl == 0
    assert routing._POOL is None

    first = routing.case_engine(target)
    assert first is routing.case_engine(target)
    assert first.ddl == 0 and first.probes == 2
    assert len(calls) == 2  # failed candidate + one shared successful pool
    assert calls[-1][1]["pool_size"] == 1
    assert calls[-1][1]["max_overflow"] == 0
    assert calls[-1][1]["pool_timeout"] == 5
    with pytest.raises(RuntimeError, match="controlled cutover"):
        routing.case_engine(routing.CaseRoute("oracle+oracledb://test:dummy@adb.example/core"))
    assert len(calls) == 2

    # The owner-facing durable investigation store uses the same pool;
    # different store instances do not construct a second engine.
    from intelx.services.real_investigation_pipeline import InvestigationStore
    monkeypatch.setenv("INTELX_DB_URL", "oracle+oracledb://test:dummy@adb.example/core")
    monkeypatch.setenv("INTELX_RESEARCH_DB_URL", target.dsn)
    monkeypatch.setenv("INTELX_RESEARCH_CASES_CUTOVER", "verified")
    a, b = InvestigationStore(target.dsn), InvestigationStore(target.dsn)
    assert a._oracle._get_engine() is b._oracle._get_engine() is first
    assert "dummy" not in a.path and len(calls) == 2


def test_intelx_core_pool_is_bounded_and_shared(monkeypatch):
    from intelx.db import engine as core_engine

    fake = object()
    calls = []
    def create(url, **kwargs):
        calls.append((url, kwargs))
        return fake

    monkeypatch.setattr(core_engine, "_engine", None)
    monkeypatch.setattr(core_engine, "create_async_engine", create)
    monkeypatch.setattr(core_engine, "create_oracle_async_creator", lambda url, agent: object())
    dsn = "oracle+oracledb://test:dummy@adb.example/core"
    assert core_engine.get_async_engine(dsn) is fake
    assert core_engine.get_async_engine(dsn) is fake
    assert len(calls) == 1
    assert calls[0][1]["pool_size"] == 2
    assert calls[0][1]["max_overflow"] == 0
    assert calls[0][1]["pool_timeout"] == 5
