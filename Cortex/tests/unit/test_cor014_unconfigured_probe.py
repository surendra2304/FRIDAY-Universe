"""TASK-COR-014: unconfigured probes are a configuration notice, not a failure.

Root cause of the 2026-11-17→19 Telegram spam (247 sends): ``probe_ai_universe``
returned ``False`` whenever ``INFERENCE_BASE_URL`` / ``AI_UNIVERSE_BASE_URL``
were unset (both unset in production), so the supervisor treated "never
configured" as "down", burned its repair budget and escalated every cycle.

These tests pin the tri-state contract at three levels:

* probe — unset env / unparseable URL → ``ProbeResult.UNCONFIGURED``;
  set-but-unresolvable → ``UNHEALTHY``; set-and-resolving → ``HEALTHY``.
* registry — UNCONFIGURED records no circuit success/failure outcome.
* supervisor — UNCONFIGURED is listed as ``unconfigured`` (never
  ``unhealthy``), logged once per streak, and never repaired, counted as a
  repair failure or escalated; the configured paths are unchanged.

TASK-CTX-002: the probe is a real HTTP check now, not DNS-only — it does
``GET {base}/ready`` (5s timeout, no proxy env) and reports HEALTHY only
on HTTP 200 from a gateway that says it is ready. With both env URLs
unset it probes the fleet-default Inference gateway
(``http://10.0.0.121:8001``) instead of reporting UNCONFIGURED: in
production the probe observes the real dependency instead of nothing.
The tri-state contract above is unchanged for the unparseable-URL case.

TASK-CTX-003 (G1): ``/health`` is liveness only, so the probe moved to
``/ready`` — Inference's readiness verdict (``status`` ``"ready"``,
``evidence_class`` ``"service_readiness"``, database connected, model
routing ready). Liveness-only responses cannot establish readiness.
"""

from __future__ import annotations

import asyncio
import logging
from unittest.mock import MagicMock

import httpx
import pytest
from cortex_core.resilience import (
    CircuitState,
    EscalationNotifier,
    HealthRegistry,
    ProbeResult,
    SelfHealingSupervisor,
    SelfHealingLoop,
)


def _run(coro):
    return asyncio.run(coro)


# ── probe level: cortex_api.self_healing.probe_ai_universe ──────────────────


class _FakeProbeResponse:
    """Minimal stand-in for the httpx response of ``GET {base}/ready``."""

    def __init__(
        self, status_code: int = 200, json_body=None, json_raises: bool = False
    ):
        self.status_code = status_code
        self._json_body = json_body
        self._json_raises = json_raises

    def json(self):
        if self._json_raises:
            raise ValueError("not JSON")
        return self._json_body


class _FakeAsyncClient:
    """Fake ``httpx.AsyncClient`` recording the URLs it is asked to GET."""

    def __init__(
        self, response: _FakeProbeResponse | None = None, exc: Exception | None = None
    ):
        self._response = response
        self._exc = exc
        self.get_calls: list[str] = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def get(self, url: str):
        self.get_calls.append(url)
        if self._exc is not None:
            raise self._exc
        assert self._response is not None
        return self._response


def _patch_http(
    monkeypatch,
    *,
    status: int = 200,
    json_body=None,
    json_raises: bool = False,
    exc: Exception | None = None,
):
    """Point the probe's ``httpx.AsyncClient`` at a fake; return (client, ctor_kwargs).

    ``ctor_kwargs`` captures the keyword arguments the probe passed to the
    client constructor (timeout, trust_env) so tests can pin them.
    """
    client = _FakeAsyncClient(
        response=_FakeProbeResponse(status, json_body, json_raises), exc=exc
    )
    ctor_kwargs: dict = {}

    def _factory(*args, **kwargs):
        ctor_kwargs.update(kwargs)
        return client

    monkeypatch.setattr("httpx.AsyncClient", _factory)
    return client, ctor_kwargs


def _clear_url_env(monkeypatch):
    monkeypatch.delenv("INFERENCE_BASE_URL", raising=False)
    monkeypatch.delenv("AI_UNIVERSE_BASE_URL", raising=False)


def test_probe_uses_fleet_default_when_both_urls_unset(monkeypatch):
    """TASK-CTX-002: unset env no longer means "nothing to probe".

    The probe checks the fleet-default Inference gateway (Server 1:8001)
    and reports what it finds there — in production this is the live
    dependency, not a standing unconfigured notice.
    """
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    client, _ctor = _patch_http(
        monkeypatch, status=200, json_body={"status": "ready", "ready": True}
    )

    assert _run(probe_ai_universe()) is ProbeResult.HEALTHY
    assert client.get_calls == ["http://10.0.0.121:8001/ready"]


def test_probe_unhealthy_when_fleet_default_is_down(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    client, _ctor = _patch_http(
        monkeypatch, exc=httpx.ConnectError("refused", request=MagicMock())
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY
    assert client.get_calls == ["http://10.0.0.121:8001/ready"]


def test_probe_unconfigured_when_url_has_no_host(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "not-a-url")
    assert _run(probe_ai_universe()) is ProbeResult.UNCONFIGURED


def test_probe_prefers_inference_url_over_legacy(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    monkeypatch.setenv("AI_UNIVERSE_BASE_URL", "http://legacy:8000")
    client, _ctor = _patch_http(
        monkeypatch, status=200, json_body={"status": "ready"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.HEALTHY
    assert client.get_calls == ["http://inference:8001/ready"]


def test_probe_uses_legacy_url_when_inference_unset(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("AI_UNIVERSE_BASE_URL", "http://ai-universe.local:8000")
    client, _ctor = _patch_http(
        monkeypatch, status=200, json_body={"status": "ready"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.HEALTHY
    assert client.get_calls == ["http://ai-universe.local:8000/ready"]


def test_probe_unhealthy_when_ready_endpoint_unreachable(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference.invalid:8001")
    client, _ctor = _patch_http(
        monkeypatch,
        exc=httpx.ConnectError("name resolution failed", request=MagicMock()),
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY
    assert client.get_calls == ["http://inference.invalid:8001/ready"]


def test_probe_unhealthy_on_timeout(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(
        monkeypatch, exc=httpx.TimeoutException("timed out", request=MagicMock())
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


def test_probe_unhealthy_when_ready_status_is_not_ready(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(
        monkeypatch, status=200, json_body={"status": "degraded"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


def test_probe_healthy_when_ready_status_is_ready(monkeypatch):
    """TASK-CTX-003 (G1): the /ready verdict — status "ready" is HEALTHY."""
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(
        monkeypatch,
        status=200,
        json_body={
            "status": "ready",
            "evidence_class": "service_readiness",
            "ready": True,
        },
    )

    assert _run(probe_ai_universe()) is ProbeResult.HEALTHY


def test_probe_unhealthy_on_non_200(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(
        monkeypatch, status=503, json_body={"status": "unhealthy"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


def test_probe_unhealthy_on_200_without_status_field(monkeypatch):
    """A 200 whose body carries no readiness verdict is not healthy."""
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(
        monkeypatch, status=200, json_body={"service": "inference"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


def test_probe_unhealthy_on_200_non_json_body(monkeypatch):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    monkeypatch.setenv("INFERENCE_BASE_URL", "http://inference:8001")
    _client, _ctor = _patch_http(monkeypatch, status=200, json_raises=True)

    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


@pytest.mark.parametrize("payload", [
    {"status": "healthy", "evidence_class": "process_liveness"},
    {"status": "ready", "ready": False},
    {"status": "ready", "ready": "true"},
    {"status": "ready", "evidence_class": "process_liveness"},
    {"status": "ready", "service": "other"},
    [],
])
def test_probe_rejects_unverified_or_contradictory_readiness(monkeypatch, payload):
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    _patch_http(monkeypatch, status=200, json_body=payload)
    assert _run(probe_ai_universe()) is ProbeResult.UNHEALTHY


def test_probe_uses_short_timeout_without_proxy_env(monkeypatch):
    """The probe must not hang the 30s loop tick or be proxy-intercepted."""
    from cortex_api.self_healing import PROBE_TIMEOUT_SECONDS, probe_ai_universe

    _clear_url_env(monkeypatch)
    _client, ctor = _patch_http(
        monkeypatch, status=200, json_body={"status": "ready"}
    )

    assert _run(probe_ai_universe()) is ProbeResult.HEALTHY
    assert ctor.get("timeout") == PROBE_TIMEOUT_SECONDS == 5.0
    assert ctor.get("trust_env") is False


def test_probe_result_coerce_keeps_bool_probes_working():
    assert ProbeResult.coerce(True) is ProbeResult.HEALTHY
    assert ProbeResult.coerce(False) is ProbeResult.UNHEALTHY
    assert ProbeResult.coerce(ProbeResult.UNCONFIGURED) is ProbeResult.UNCONFIGURED


# ── registry level: UNCONFIGURED records no circuit outcome ─────────────────


def test_registry_records_no_failure_for_unconfigured():
    registry = HealthRegistry()

    async def unconfigured() -> ProbeResult:
        return ProbeResult.UNCONFIGURED

    registry.register_probe("ai_universe", unconfigured)

    async def scenario():
        for _ in range(5):
            result = await registry.run_probe_result("ai_universe")
            assert result is ProbeResult.UNCONFIGURED
        # The bool view still reads "not healthy" for legacy callers…
        assert await registry.run_probe("ai_universe") is False

    _run(scenario())
    circuit = registry.circuit("ai_universe")
    snapshot = circuit.snapshot()
    assert snapshot["samples"] == 0
    assert snapshot["total_failures"] == 0
    assert snapshot["total_successes"] == 0
    assert snapshot["consecutive_failures"] == 0
    assert circuit.state is CircuitState.CLOSED
    last = registry.snapshot()["last_probes"]["ai_universe"]
    assert last["result"] == "UNCONFIGURED"
    assert last["healthy"] is None


def test_registry_bool_probe_still_records_outcomes():
    registry = HealthRegistry()

    async def down() -> bool:
        return False

    registry.register_probe("redis", down)
    _run(registry.run_probe_result("redis"))
    snapshot = registry.circuit("redis").snapshot()
    assert snapshot["samples"] == 1
    assert snapshot["total_failures"] == 1


# ── supervisor level ────────────────────────────────────────────────────────


def _supervisor_with_probe(probe, *, max_repairs=2):
    registry = HealthRegistry()
    registry.register_probe("ai_universe", probe)
    supervisor = SelfHealingSupervisor(
        registry,
        repair_cooldown_seconds=0.0,
        max_repairs_per_subsystem=max_repairs,
        notifier=EscalationNotifier(webhook_url=""),
    )
    repairs = {"attempts": 0}

    async def repair() -> bool:
        repairs["attempts"] += 1
        return False

    supervisor.register_repair("ai_universe", repair)
    return registry, supervisor, repairs


def test_unconfigured_never_escalates_repairs_or_counts_failures(caplog):
    async def unconfigured() -> ProbeResult:
        return ProbeResult.UNCONFIGURED

    registry, supervisor, repairs = _supervisor_with_probe(unconfigured)

    with caplog.at_level(logging.INFO, logger="cortex-core.resilience"):
        runs = [_run(supervisor.run_cycle()) for _ in range(6)]

    for run in runs:
        assert run.checked == ["ai_universe"]
        assert run.unconfigured == ["ai_universe"]
        assert run.unhealthy == []
        assert run.repairs == []
        assert run.escalated == []
        assert run.escalations_delivered == []
        assert run.as_dict()["unconfigured"] == ["ai_universe"]
    assert repairs["attempts"] == 0, "unconfigured must not consume repair attempts"
    assert supervisor.escalations == []
    assert supervisor._attempts.get("ai_universe", 0) == 0
    circuit = registry.circuit("ai_universe")
    assert circuit.state is CircuitState.CLOSED
    assert circuit.snapshot()["total_failures"] == 0

    notices = [r for r in caplog.records if "not configured" in r.getMessage()]
    assert len(notices) == 1, f"notice must log once per streak, got {len(notices)}"


def test_unconfigured_notice_repeats_only_after_a_new_streak(caplog):
    state = {"result": ProbeResult.UNCONFIGURED}

    async def probe() -> ProbeResult:
        return state["result"]

    _registry, supervisor, _repairs = _supervisor_with_probe(probe)

    with caplog.at_level(logging.INFO, logger="cortex-core.resilience"):
        _run(supervisor.run_cycle())  # streak 1: notice
        _run(supervisor.run_cycle())  # streak 1: silent
        state["result"] = ProbeResult.HEALTHY
        _run(supervisor.run_cycle())  # configured again: streak ends
        state["result"] = ProbeResult.UNCONFIGURED
        _run(supervisor.run_cycle())  # streak 2: notice again

    notices = [r for r in caplog.records if "not configured" in r.getMessage()]
    assert len(notices) == 2


def test_configured_but_down_keeps_the_existing_failure_path():
    async def down() -> ProbeResult:
        return ProbeResult.UNHEALTHY

    registry, supervisor, repairs = _supervisor_with_probe(down)

    _run(supervisor.run_cycle())  # repair attempt 1
    _run(supervisor.run_cycle())  # repair attempt 2
    third = _run(supervisor.run_cycle())  # budget exhausted -> escalate

    assert repairs["attempts"] == 2
    assert third.unconfigured == []
    assert third.unhealthy == ["ai_universe"]
    assert third.escalated == ["ai_universe"]
    assert registry.circuit("ai_universe").state is CircuitState.OPEN


def test_configured_and_healthy_is_a_plain_pass():
    async def up() -> ProbeResult:
        return ProbeResult.HEALTHY

    registry, supervisor, repairs = _supervisor_with_probe(up)
    run = _run(supervisor.run_cycle())

    assert run.unconfigured == []
    assert run.unhealthy == []
    assert run.repairs == []
    assert repairs["attempts"] == 0
    assert registry.circuit("ai_universe").snapshot()["samples"] == 1


def test_unconfigured_recovers_to_healthy_without_a_repair():
    state = {"result": ProbeResult.UNCONFIGURED}

    async def probe() -> ProbeResult:
        return state["result"]

    registry, supervisor, repairs = _supervisor_with_probe(probe)
    _run(supervisor.run_cycle())
    state["result"] = ProbeResult.HEALTHY
    run = _run(supervisor.run_cycle())

    assert run.unconfigured == []
    assert run.unhealthy == []
    assert repairs["attempts"] == 0
    assert registry.circuit("ai_universe").snapshot()["total_successes"] == 1


@pytest.mark.parametrize(
    "env,http_kwargs,expect",
    [
        # A legacy liveness-only response cannot establish readiness.
        # The supervisor must observe failure and escalate after its repair budget.
        ({}, {"status": 200, "json_body": {"status": "healthy"}}, "escalated"),
        # TASK-CTX-003 (G1): the /ready verdict — status "ready" is a pass.
        ({}, {"status": 200, "json_body": {"status": "ready", "ready": True}}, "healthy"),
        # Same setup, gateway down: the failure path still escalates once
        # the repair budget is exhausted.
        ({}, {"exc": httpx.ConnectError("refused", request=MagicMock())}, "escalated"),
        # An explicitly configured gateway that is down escalates the same way.
        (
            {"INFERENCE_BASE_URL": "http://inference.invalid:8001"},
            {"exc": httpx.ConnectError("down", request=MagicMock())},
            "escalated",
        ),
    ],
)
def test_end_to_end_probe_through_supervisor(monkeypatch, env, http_kwargs, expect):
    """The real probe + registry + supervisor, driven only by env + HTTP."""
    from cortex_api.self_healing import probe_ai_universe

    _clear_url_env(monkeypatch)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    _patch_http(monkeypatch, **http_kwargs)

    registry, supervisor, repairs = _supervisor_with_probe(probe_ai_universe)
    runs = [_run(supervisor.run_cycle()) for _ in range(4)]

    if expect == "healthy":
        assert all(run.unconfigured == [] for run in runs)
        assert all(run.unhealthy == [] for run in runs)
        assert repairs["attempts"] == 0
        assert supervisor.escalations == []
    else:
        assert all(run.unconfigured == [] for run in runs)
        assert runs[-1].escalated == ["ai_universe"]

class _OfflineNotifier:
    channel = "fixture"

    async def deliver(self, _escalation):
        return {"delivered": False, "detail": "offline test fixture"}


def test_concurrent_healing_cycles_do_not_overlap_repair():
    async def scenario():
        registry = HealthRegistry()
        entered = asyncio.Event()
        release = asyncio.Event()
        state = {"healthy": False, "probes": 0, "repairs": 0}

        async def probe():
            state["probes"] += 1
            return state["healthy"]

        async def repair():
            state["repairs"] += 1
            entered.set()
            await release.wait()
            state["healthy"] = True
            return True

        registry.register_probe("fixture", probe)
        supervisor = SelfHealingSupervisor(
            registry, repair_cooldown_seconds=0, notifier=_OfflineNotifier()
        )
        supervisor.register_repair("fixture", repair)
        first = asyncio.create_task(supervisor.run_cycle())
        await entered.wait()
        second = asyncio.create_task(supervisor.run_cycle())
        try:
            await asyncio.sleep(0)
            assert state["probes"] == 1
            assert state["repairs"] == 1
            assert not second.done()
        finally:
            release.set()
            first_run, second_run = await asyncio.gather(first, second)
        assert first_run.repairs[0].repaired is True
        assert second_run.unhealthy == []
        assert state["repairs"] == 1

    _run(scenario())


def test_cancelled_waiting_cycle_does_not_release_active_cycle():
    async def scenario():
        registry = HealthRegistry()
        entered = asyncio.Event()
        release = asyncio.Event()
        state = {"probes": 0}

        async def probe():
            state["probes"] += 1
            entered.set()
            await release.wait()
            return True

        registry.register_probe("fixture", probe)
        supervisor = SelfHealingSupervisor(registry, notifier=_OfflineNotifier())
        first = asyncio.create_task(supervisor.run_cycle())
        await entered.wait()
        second = asyncio.create_task(supervisor.run_cycle())
        try:
            await asyncio.sleep(0)
            second.cancel()
            with pytest.raises(asyncio.CancelledError):
                await second
            third = asyncio.create_task(supervisor.run_cycle())
            await asyncio.sleep(0)
            assert state["probes"] == 1
            assert not third.done()
        finally:
            release.set()
            await first
            if "third" in locals():
                await third
        assert state["probes"] == 2

    _run(scenario())


def test_cancelled_active_cycle_releases_for_future_cycle():
    async def scenario():
        registry = HealthRegistry()
        entered = asyncio.Event()
        state = {"probes": 0}

        async def probe():
            state["probes"] += 1
            if state["probes"] == 1:
                entered.set()
                await asyncio.Event().wait()
            return True

        registry.register_probe("fixture", probe)
        supervisor = SelfHealingSupervisor(registry, notifier=_OfflineNotifier())
        first = asyncio.create_task(supervisor.run_cycle())
        await entered.wait()
        second = asyncio.create_task(supervisor.run_cycle())
        try:
            await asyncio.sleep(0)
            assert state["probes"] == 1
        finally:
            first.cancel()
            with pytest.raises(asyncio.CancelledError):
                await first
            run = await asyncio.wait_for(second, timeout=1)
        assert run.unhealthy == []
        assert state["probes"] == 2

    _run(scenario())

def test_escalation_history_bounded_lifetime_counts_without_channel():
    # Offline absence of a configured channel must record failed delivery,
    # never notify, and keep lifetime counters after retention truncation.
    async def scenario():
        notifier = EscalationNotifier(webhook_url=None)
        for _ in range(60):
            receipt = await notifier.deliver({"subsystem":"fixture","reason":"offline"})
            assert receipt["delivered"] is False
        status = notifier.status()
        assert status["channel_configured"] is False
        assert status["attempts"] == 60
        assert status["delivered"] == 0
        assert status["retained_attempts"] == 50
        assert status["retained_delivered"] == 0
        assert len(notifier.deliveries) == 50
    _run(scenario())


@pytest.mark.parametrize("settings", [
    ("true", 1.0), (True, float("nan")), (True, float("inf")), (True, -1.0),
])
def test_invalid_runtime_settings_do_not_start_repairs(monkeypatch, settings):
    async def scenario():
        calls = []
        sleeps = []
        class FixtureSupervisor:
            async def run_cycle(self):
                calls.append(True)
                raise AssertionError("invalid settings initiated repair")
        async def fake_sleep(seconds):
            sleeps.append(seconds)
        import cortex_core.resilience as resilience
        monkeypatch.setattr(resilience.asyncio, "sleep", fake_sleep)
        loop = SelfHealingLoop(FixtureSupervisor(), settings_provider=lambda: settings)
        await loop.tick()
        assert calls == []
        assert loop.cycles == 0 and loop.errors == 1
        assert sleeps == [30.0]
        assert loop.last_error == "ValueError: invalid self-healing settings"
    _run(scenario())


def test_settings_provider_exception_survives_then_valid_disabled_tick(monkeypatch):
    async def scenario():
        calls = []
        sleeps = []
        sequence = iter([RuntimeError("fixture-private-text"), (False, 12.0)])
        def settings():
            value = next(sequence)
            if isinstance(value, Exception):
                raise value
            return value
        class FixtureSupervisor:
            async def run_cycle(self):
                calls.append(True)
                raise AssertionError("disabled loop initiated repair")
        async def fake_sleep(seconds):
            sleeps.append(seconds)
        import cortex_core.resilience as resilience
        monkeypatch.setattr(resilience.asyncio, "sleep", fake_sleep)
        loop = SelfHealingLoop(FixtureSupervisor(), settings_provider=settings)
        await loop.tick()
        assert "fixture-private-text" not in loop.last_error
        await loop.tick()
        assert calls == []
        assert loop.errors == 1 and loop.skipped_disabled == 1
        assert sleeps == [30.0, 12.0]
    _run(scenario())


def test_verified_spontaneous_recovery_resets_attempt_budget():
    async def scenario():
        registry = HealthRegistry()
        healthy = False
        repairs = []
        async def probe():
            return healthy
        async def repair():
            repairs.append(1)
            return False
        registry.register_probe("fixture", probe)
        supervisor = SelfHealingSupervisor(
            registry, max_repairs_per_subsystem=1, repair_cooldown_seconds=0,
            notifier=_OfflineNotifier(),
        )
        supervisor.register_repair("fixture", repair)
        await supervisor.run_cycle()
        await supervisor.run_cycle()
        assert len(repairs) == 1
        healthy = True
        await supervisor.run_cycle()
        healthy = False
        await supervisor.run_cycle()
        assert len(repairs) == 2
    _run(scenario())


@pytest.fixture
def self_control_fixture(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import AsyncMock
    from cortex_api import friday_router as routes
    from cortex_core.self_model import SelfModificationEngine
    from cortex_upgrade.runtime_knobs import RuntimeKnobs
    from fastapi.security import HTTPAuthorizationCredentials

    knobs = RuntimeKnobs()
    engine = SelfModificationEngine(knobs)
    accepted, _ = engine.evaluate([{"knob": "self_healing_interval_seconds", "value": 45}])
    engine.apply(accepted)
    run = SimpleNamespace(checked=["fixture"], repaired=[], escalated=[], as_dict=lambda: {"checked": ["fixture"]})
    supervisor = SimpleNamespace(run_cycle=AsyncMock(return_value=run))
    model = SimpleNamespace(engine=engine)
    monkeypatch.setattr(routes, "_self_state", lambda: (knobs, supervisor, model))
    monkeypatch.setattr(routes, "_self_control_lock", asyncio.Lock())
    monkeypatch.setenv("FRIDAY_ALLOWED_TENANTS", "system")
    auth = {"tenant_id": "system", "role": "friday_system"}
    actor = {"sub": "fixture-platform-admin", "role": "cortex_platform_admin"}
    credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="synthetic")
    async def verify(_credentials):
        return actor
    monkeypatch.setattr(routes, "verify_jwt_token", verify)

    class FixtureDB:
        def __init__(self):
            self.records = []
            self.commits = 0
            self.fail_on = None
        def add(self, record):
            self.records.append(record)
        async def commit(self):
            self.commits += 1
            if self.commits == self.fail_on:
                raise RuntimeError("fixture audit unavailable")
        async def rollback(self):
            pass

    return routes, knobs, engine, supervisor, auth, actor, credentials, FixtureDB()


@pytest.mark.asyncio
async def test_manual_healing_defaults_to_no_operation_and_checks_authority(self_control_fixture):
    from fastapi import HTTPException
    routes, knobs, engine, supervisor, auth, actor, credentials, db = self_control_fixture
    dry = await routes.self_healing_run(None, auth, None, db)
    assert dry["executed"] is False and db.commits == 0
    apply = routes.SelfHealingRequest(apply=True, scope="system")
    with pytest.raises(HTTPException) as no_token:
        await routes.self_healing_run(apply, auth, None, db)
    assert no_token.value.status_code == 401
    actor["role"] = "cortex_admin"
    with pytest.raises(HTTPException) as not_platform:
        await routes.self_healing_run(apply, auth, credentials, db)
    assert not_platform.value.status_code == 403
    actor["role"] = "cortex_platform_admin"
    knobs.set("self_healing_enabled", False)
    with pytest.raises(HTTPException) as disabled:
        await routes.self_healing_run(apply, auth, credentials, db)
    assert disabled.value.status_code == 409
    assert supervisor.run_cycle.await_count == 0 and db.commits == 0


@pytest.mark.asyncio
async def test_manual_healing_durable_audit_before_execution_and_after_result(self_control_fixture):
    from fastapi import HTTPException
    routes, knobs, engine, supervisor, auth, actor, credentials, db = self_control_fixture
    apply = routes.SelfHealingRequest(apply=True, scope="system")
    db.fail_on = 1
    with pytest.raises(HTTPException) as audit:
        await routes.self_healing_run(apply, auth, credentials, db)
    assert audit.value.status_code == 503 and supervisor.run_cycle.await_count == 0
    db.fail_on = 3
    with pytest.raises(HTTPException) as completion:
        await routes.self_healing_run(apply, auth, credentials, db)
    assert completion.value.status_code == 503
    assert "completion unverified" in completion.value.detail
    assert supervisor.run_cycle.await_count == 1
    assert db.records[1].action == "self_healing_authorized"
    assert db.records[1].verification_status == "unverified"
    assert db.records[2].action == "self_healing_observed"
    assert db.records[2].verification_status == "verified"
    db.fail_on = None
    result = await routes.self_healing_run(apply, auth, credentials, db)
    assert result["mode"] == "applied" and result["completion_audit_id"]


@pytest.mark.asyncio
async def test_self_modification_rollback_dry_run_and_failed_audit_are_non_mutating(self_control_fixture):
    from fastapi import HTTPException
    routes, knobs, engine, supervisor, auth, actor, credentials, db = self_control_fixture
    before = knobs.snapshot()
    history = [dict(item) for item in engine.history]
    request = routes.SelfModificationRequest(rollback=["self_healing_interval_seconds"])
    dry = await routes.self_modify_endpoint(request, auth, None, db)
    assert dry["mode"] == "dry_run" and dry["rolled_back"] == []
    assert dry["rollback_preview"][0]["restored"] == 30
    assert knobs.snapshot() == before and engine.history == history and db.commits == 0
    apply = routes.SelfModificationRequest(apply=True, scope="system", rollback=["self_healing_interval_seconds"])
    db.fail_on = 1
    with pytest.raises(HTTPException) as audit:
        await routes.self_modify_endpoint(apply, auth, credentials, db)
    assert audit.value.status_code == 503
    assert knobs.snapshot() == before and engine.history == history
    db.fail_on = None
    applied = await routes.self_modify_endpoint(apply, auth, credentials, db)
    assert applied["rolled_back"][0]["restored"] == 30
    assert knobs.get("self_healing_interval_seconds") == 30
    assert db.records[-1].action == "self_modification_authorized"
    assert db.records[-1].verification_status == "unverified"
    assert db.records[-1].changes["plan_status"] == "authorized_not_yet_applied"
    assert applied["authorization_audit_id"]


@pytest.mark.asyncio
async def test_self_modification_denies_unscoped_and_unaudited_apply(self_control_fixture):
    from fastapi import HTTPException
    routes, knobs, engine, supervisor, auth, actor, credentials, db = self_control_fixture
    proposals = [{"knob": "self_healing_interval_seconds", "value": 60}]
    for scope, creds, expected in [(None, credentials, 403), ("system", None, 401)]:
        with pytest.raises(HTTPException) as denied:
            await routes.self_modify_endpoint(routes.SelfModificationRequest(apply=True, scope=scope, proposals=proposals), auth, creds, db)
        assert denied.value.status_code == expected
    assert db.commits == 0 and knobs.get("self_healing_interval_seconds") == 45
    db.fail_on = 1
    with pytest.raises(HTTPException) as unaudited:
        await routes.self_modify_endpoint(routes.SelfModificationRequest(apply=True, scope="system", proposals=proposals), auth, credentials, db)
    assert unaudited.value.status_code == 503 and knobs.get("self_healing_interval_seconds") == 45
