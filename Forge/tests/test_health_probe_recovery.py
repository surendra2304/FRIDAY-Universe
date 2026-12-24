"""Cache-only liveness and probe recovery; synthetic connections, no Oracle."""
from __future__ import annotations

import asyncio
import threading
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api import health


class FakeConnection:
    def __init__(self, *, dead_ping=False, dead_query=False, row=(1,)):
        self.dead_ping = dead_ping
        self.dead_query = dead_query
        self.row = row
        self.closed = False
        self.call_timeout = 0

    def ping(self):
        if self.dead_ping:
            raise RuntimeError("synthetic dead connection")

    def cursor(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def execute(self, sql):
        assert sql == "SELECT 1 FROM DUAL"
        if self.dead_query:
            raise RuntimeError("synthetic query failure")

    def fetchone(self):
        return self.row

    def close(self):
        self.closed = True


class TestProbeRecovery(unittest.TestCase):
    def setUp(self):
        pending = {"state":False,"evidence":"no probe yet","checked_at":0.0,
                   "observed_at":None,"detail":"probe_pending","error":"storage_unavailable"}
        self.manager = SimpleNamespace(db_available=True, get_effective_url=lambda: "fixture")
        self.patch = patch.multiple(health, _LAST_PROBE=pending, _PROBE_CONNECTION=None,
                                    _CURRENT_PROBE_RUN_ID=None, _NEXT_PROBE_RUN_ID=0,
                                    db_manager=self.manager)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        app = FastAPI()
        app.include_router(health.health_router)
        self.client = TestClient(app)

    def probe(self, fake_opener):
        failure = []
        def run():
            try:
                health._run_probe_sync(self.manager)
            except BaseException as exc:
                failure.append(exc)
        with patch.object(health,"_open_probe_connection",fake_opener):
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            thread.join(1)
            self.assertFalse(thread.is_alive(), "probe locked while closing a dead connection")
        self.assertEqual(failure, [])

    def assert_health(self, expected, detail=None):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, expected)
        body = r.json()
        self.assertEqual(body["database_connected"], expected==200)
        self.assertEqual(body["evidence_class"], "capability_report")
        if detail:
            self.assertEqual(body["capabilities"]["database"]["detail"], detail)
        return body

    def test_dead_ping_replaced_and_observed_success(self):
        dead, replacement = FakeConnection(dead_ping=True), FakeConnection()
        health._PROBE_CONNECTION = dead
        self.probe(lambda _: replacement)
        self.assertTrue(dead.closed)
        self.assertIs(health._PROBE_CONNECTION, replacement)
        self.assert_health(200)

    def test_failed_query_closes_then_recovers(self):
        dead = FakeConnection(dead_query=True)
        self.probe(lambda _: dead)
        self.assertTrue(dead.closed)
        self.assertIsNone(health._PROBE_CONNECTION)
        data=self.assert_health(503,"DATABASE_UNREACHABLE")
        self.assertEqual(data["error"], "RuntimeError")
        replacement=FakeConnection()
        self.probe(lambda _: replacement)
        self.assert_health(200)

    def test_refused_logon_and_bad_result_are_not_healthy(self):
        def rejected(_):
            raise RuntimeError("synthetic refusal")
        self.probe(rejected)
        self.assert_health(503,"DATABASE_UNREACHABLE")
        self.probe(lambda _: FakeConnection(row=(0,)))
        self.assert_health(503,"DATABASE_UNREACHABLE")

    def test_pending_stale_startup_and_fresh_cache_no_foreground_io(self):
        def unexpected(*_):
            raise AssertionError("health caused foreground I/O")
        with patch.object(health, "_run_probe_sync", unexpected), patch.object(
            health.production_monitor, "get_system_metrics", unexpected
        ):
            self.assert_health(503,"probe_stale")
            health._LAST_PROBE={"state":True,"evidence":"SELECT 1 succeeded",
                                "checked_at":time.monotonic()-100,
                                "observed_at":health._observed_at(),"detail":None,"error":None}
            self.assert_health(503,"probe_stale")
            health._LAST_PROBE={**health._LAST_PROBE,"checked_at":time.monotonic()}
            self.assert_health(200)
            self.manager.db_available=False
            self.assert_health(503,"storage_unavailable")

    def test_timeout_generation_never_reused_and_late_result_denied(self):
        ids=[]
        started=threading.Event()
        release=threading.Event()
        late_published=[]
        def delayed_worker(_manager, run_id):
            ids.append(run_id)
            started.set()
            release.wait(1)
            late_published.append(health._publish_probe_result({"state":True},run_id))
        def next_worker(_manager, run_id):
            ids.append(run_id)
        async def exercise():
            with patch.object(health,"HEALTH_PROBE_WAIT_SECONDS",0.03), patch.object(
                health,"_run_probe_sync",delayed_worker
            ):
                await health._run_probe()
            self.assertTrue(started.is_set())
            self.assertIsNone(health._CURRENT_PROBE_RUN_ID)
            self.assertEqual(health._LAST_PROBE["detail"], "probe_timeout")
            with patch.object(health,"_run_probe_sync",next_worker):
                await health._run_probe()
            release.set()
        try:
            asyncio.run(exercise())
        finally:
            release.set()
        self.assertEqual(len(ids),2)
        self.assertGreater(ids[1],ids[0])
        self.assertEqual(late_published,[False])
        self.assert_health(503,"probe_timeout")

    def test_unexpected_worker_exception_replaces_previous_success(self):
        self.probe(lambda _: FakeConnection())
        self.assert_health(200)
        def unexpected(*_):
            raise RuntimeError("synthetic unexpected worker error")
        with patch.object(health,"_run_probe_sync",unexpected):
            asyncio.run(health._run_probe())
        self.assert_health(503,"DATABASE_UNREACHABLE")
