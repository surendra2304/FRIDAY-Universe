"""Stage 2 exit proof: durable supervisor tasks and distinct degraded states."""

from __future__ import annotations

import asyncio
import threading
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import httpx
import pytest

from friday.ecosystem.fleet_client import (
    AgentStatus,
    FleetClient,
    classify_issue,
)
from friday.proactive.supervisor_tasks import (
    DEFAULT_HANDLERS,
    SupervisorTaskStore,
)

pytestmark = [pytest.mark.unit]


def _utc(hour: int = 0, minute: int = 0) -> datetime:
    return datetime(2026, 12, 21, hour, minute, tzinfo=timezone.utc)


def _store(tmp_path) -> SupervisorTaskStore:
    return SupervisorTaskStore(tmp_path / "supervisor" / "tasks.json")


def test_accepted_task_survives_recreation_and_restart_then_runs_once(tmp_path):
    store = _store(tmp_path)
    task, duplicate = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="stage2-restart-key",
        payload={"nonce": "abc123"},
        now=_utc(0, 0),
    )
    assert duplicate is False
    task_id = task["task_id"]

    reopened = _store(tmp_path)
    assert reopened.get_task(task_id)["status"] == "accepted"

    recovery = reopened.recover_on_startup("worker-new", now=_utc(0, 1))
    assert recovery["recovered_pending"] == 1
    assert recovery["interrupted_running"] == 0
    persisted = reopened.get_task(task_id)
    assert persisted["status"] == "accepted"
    assert persisted["recoveries"][-1]["action"] == "kept_pending_for_execution_once"

    calls: list[str] = []

    def handler(task_arg):
        calls.append(task_arg["task_id"])
        return {"handled": task_arg["task_id"], "execution_id": task_arg["claim_id"]}

    report = reopened.process_due_tasks(
        {"stage2_probe": handler}, "worker-new", now=_utc(0, 2)
    )
    assert report["completed"] == 1
    assert calls == [task_id]

    done = _store(tmp_path).get_task(task_id)
    assert done["task_id"] == task_id
    assert done["status"] == "completed"
    assert done["execution_count"] == 1
    assert len(done["executions"]) == 1
    assert done["executions"][0]["status"] == "completed"
    assert done["result"]["execution_id"] == done["claim_id"]

    # A later restart/recovery must not re-run completed work.
    second_recovery = _store(tmp_path).recover_on_startup("worker-newer", now=_utc(0, 3))
    assert second_recovery["recovered_pending"] == 0
    second_report = _store(tmp_path).process_due_tasks(
        {"stage2_probe": handler}, "worker-newer", now=_utc(0, 4)
    )
    assert second_report["executed"] == 0
    assert calls == [task_id]


def test_duplicate_idempotency_key_returns_same_task_and_one_execution(tmp_path):
    store = _store(tmp_path)
    first, duplicate_first = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="same-key",
        payload={"nonce": "one"},
        now=_utc(0, 0),
    )
    second, duplicate_second = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="same-key",
        payload={"nonce": "two"},
        now=_utc(0, 0),
    )
    assert duplicate_first is False
    assert duplicate_second is True
    assert second["task_id"] == first["task_id"]
    assert store.count_tasks() == 1

    calls: list[str] = []
    report = store.process_due_tasks(
        {"stage2_probe": lambda t: calls.append(t["task_id"]) or {"ok": True}},
        "worker-1",
        now=_utc(0, 1),
    )
    assert report["completed"] == 1

    replay, replay_duplicate = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="same-key",
        payload={"nonce": "three"},
        now=_utc(0, 2),
    )
    assert replay_duplicate is True
    assert replay["task_id"] == first["task_id"]
    assert replay["status"] == "completed"
    assert replay["execution_count"] == 1
    assert len(replay["executions"]) == 1
    assert calls == [first["task_id"]]

    replay_report = store.process_due_tasks(
        {"stage2_probe": lambda t: calls.append(t["task_id"]) or {"ok": True}},
        "worker-2",
        now=_utc(0, 3),
    )
    assert replay_report["executed"] == 0
    assert calls == [first["task_id"]]


def test_overlapping_claimers_cannot_both_claim_same_task(tmp_path):
    store = _store(tmp_path)
    task, _ = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="overlap-key",
        payload={},
        now=_utc(0, 0),
    )
    barrier = threading.Barrier(2)
    results: list[dict | None] = []
    lock = threading.Lock()

    def claimer(worker_id):
        local_store = _store(tmp_path)
        barrier.wait(timeout=5)
        claimed = local_store.claim_next(worker_id, now=_utc(0, 1))
        with lock:
            results.append(claimed)

    threads = [threading.Thread(target=claimer, args=(f"w{i}",)) for i in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
        assert not thread.is_alive()

    claimed = [r for r in results if r is not None]
    assert len(claimed) == 1
    assert claimed[0]["task_id"] == task["task_id"]
    record = store.get_task(task["task_id"])
    assert record["execution_count"] == 1
    assert len(record["executions"]) == 1


def test_restart_during_running_task_marks_interrupted_and_does_not_rerun(tmp_path):
    store = _store(tmp_path)
    task, _ = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="interrupted-key",
        payload={},
        now=_utc(0, 0),
    )
    claimed = store.claim_next("worker-old", now=_utc(0, 1))
    assert claimed is not None
    assert claimed["status"] == "running"

    new_store = _store(tmp_path)
    recovery = new_store.recover_on_startup("worker-new", now=_utc(0, 2))
    assert recovery["interrupted_running"] == 1
    assert recovery["recovered_pending"] == 0

    record = new_store.get_task(task["task_id"])
    assert record["status"] == "failed"
    assert record["interrupted_by_restart"] is True
    assert "interrupted_by_restart" in record["error"]
    assert record["execution_count"] == 1
    assert record["executions"][0]["status"] == "failed"

    calls: list[str] = []
    report = new_store.process_due_tasks(
        {"stage2_probe": lambda t: calls.append(t["task_id"]) or {"ok": True}},
        "worker-new",
        now=_utc(0, 3),
    )
    assert report["executed"] == 0
    assert calls == []

    # Stale completion from the old claim is rejected.
    assert new_store.complete_task(task["task_id"], claimed["claim_id"], {"late": True}) is None


def test_handler_failure_is_recorded_once_and_not_retried(tmp_path):
    store = _store(tmp_path)
    task, _ = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="failure-key",
        payload={},
        now=_utc(0, 0),
    )
    calls: list[str] = []

    def failing(task_arg):
        calls.append(task_arg["task_id"])
        raise ValueError("probe failed for a real reason")

    report = store.process_due_tasks({"stage2_probe": failing}, "worker-1", now=_utc(0, 1))
    assert report["failed"] == 1
    assert calls == [task["task_id"]]
    record = store.get_task(task["task_id"])
    assert record["status"] == "failed"
    assert record["execution_count"] == 1
    assert "ValueError: probe failed for a real reason" in record["error"]
    assert record["result"] is None

    replay, duplicate = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="failure-key",
        payload={},
        now=_utc(0, 2),
    )
    assert duplicate is True
    assert replay["task_id"] == task["task_id"]
    assert replay["status"] == "failed"
    assert store.process_due_tasks({"stage2_probe": failing}, "worker-2", now=_utc(0, 3))["executed"] == 0
    assert calls == [task["task_id"]]


def test_not_before_delays_claim_and_delete_cleans_up(tmp_path):
    store = _store(tmp_path)
    task, _ = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="delayed-key",
        payload={},
        not_before_utc=(_utc(0, 0) + timedelta(minutes=5)).isoformat(),
        now=_utc(0, 0),
    )
    assert store.claim_next("worker", now=_utc(0, 1)) is None
    claimed = store.claim_next("worker", now=_utc(0, 5))
    assert claimed is not None
    assert claimed["task_id"] == task["task_id"]
    assert store.delete_task(task["task_id"]) is True
    assert store.count_tasks() == 0
    assert store.get_task(task["task_id"]) is None
    assert store.delete_task("missing") is False


def test_default_probe_handler_returns_traceable_result(tmp_path):
    store = _store(tmp_path)
    task, _ = store.accept_task(
        task_type="stage2_probe",
        idempotency_key="probe-key",
        payload={"nonce": "n-1"},
        now=_utc(0, 0),
    )
    report = store.process_due_tasks(DEFAULT_HANDLERS, "worker-1", now=_utc(0, 1))
    assert report["completed"] == 1
    done = store.get_task(task["task_id"])
    assert done["status"] == "completed"
    assert done["execution_count"] == 1
    assert done["result"]["task_id"] == task["task_id"]
    assert done["result"]["idempotency_key"] == "probe-key"
    assert done["result"]["execution_id"] == done["claim_id"]
    assert done["result"]["nonce"] == "n-1"
    assert done["result"]["handled_at_utc"].endswith("Z")


# ------------------------------------------------- distinct degraded states


def _fleet() -> FleetClient:
    fleet = FleetClient(
        settings=SimpleNamespace(
            intelx_url="http://intelx:8000",
            intelx_api_key="unit-test-key",
            memora_url="http://memora:8000",
            memora_api_key="unit-test-key",
            stratex_url="http://stratex:8000",
            stratex_api_key="unit-test-key",
            futuris_url="http://futuris:8000",
            futuris_api_key="unit-test-key",
            vyralx_url="http://vyralx:8000",
            vyralx_api_key="unit-test-key",
        )
    )
    fleet.futuris_local_url = ""
    return fleet


def _probe_intelx(handler):
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            return await _fleet().probe_intelx(client)

    return asyncio.run(run())


def test_degraded_states_are_distinct_with_evidence():
    def down(request):
        raise httpx.ConnectError("[Errno 111] Connection refused", request=request)

    def slow(request):
        raise httpx.ReadTimeout("", request=request)

    def unauthorised(request):
        return httpx.Response(401, json={"detail": "missing key"}, request=request)

    def bad_data(request):
        return httpx.Response(200, content=b"not json at all", headers={"content-type": "text/plain"}, request=request)

    def healthy(request):
        return httpx.Response(
            200,
            json={
                "status": "ok",
                "capabilities": {
                    "health": {"state": "ok"},
                    "research": {"state": "ok"},
                },
            },
            request=request,
        )

    cases = [
        ("down", down, "UNREACHABLE", "down", "ConnectError"),
        ("slow", slow, "DEGRADED", "slow", "probe timed out"),
        ("unauthorised", unauthorised, "REACHABLE", "unauthorised", "auth required"),
        ("bad_data", bad_data, "DEGRADED", "bad_data", "not valid JSON"),
        ("healthy", healthy, "ONLINE", "healthy", "capabilities ok"),
    ]
    for label, handler, expected_status, expected_issue, evidence in cases:
        status = _probe_intelx(handler)
        assert status.status == expected_status, label
        assert classify_issue(status) == expected_issue, (label, status.details)
        assert evidence.lower() in status.details.lower(), (label, status.details)


def test_issue_classification_for_sweep_deadline_is_slow_not_down():
    status = AgentStatus(
        id="intelx",
        name="IntelX",
        role="Research",
        icon="?",
        status="UNREACHABLE",
        latency_ms=8000,
        endpoint="http://intelx:8000",
        details="Health probe exceeded the 8s fleet deadline.",
        last_checked="2026-12-21T00:00:00Z",
    )
    assert classify_issue(status) == "slow"

    connect = AgentStatus(
        id="intelx",
        name="IntelX",
        role="Research",
        icon="?",
        status="UNREACHABLE",
        latency_ms=10,
        endpoint="http://intelx:8000",
        details="IntelX health probe could not complete (ConnectError).",
        last_checked="2026-12-21T00:00:00Z",
    )
    assert classify_issue(connect) == "down"
