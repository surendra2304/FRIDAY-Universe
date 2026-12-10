"""Tests for durable fixture admission and independent result tracking."""
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import qualification_worker as worker


class QualificationWorkerTests(unittest.TestCase):
    def setUp(self):
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        self.state = Path(state.name)
        self.revision, self.now, self.period = "owned-test-revision", int(time.time()), 300

    def run_cycle(self, database):
        worker.work_cycle(database, self.state, self.revision, self.period, self.now)

    def test_repeat_same_slot_does_not_duplicate_results_and_lanes_are_independent(self):
        barrier = threading.Barrier(2)

        def run(lane, _state):
            barrier.wait(timeout=3)
            return ("passed" if lane == "forge-dag" else "failed", lane, None)

        with worker.open_ledger(self.state) as db, patch.object(worker, "run_fixture", side_effect=run) as invoke:
            self.run_cycle(db)
            self.run_cycle(db)
            rows = db.execute("SELECT lane, status, attempts FROM receipt ORDER BY lane").fetchall()

        self.assertEqual(invoke.call_count, 2)
        self.assertEqual([tuple(r) for r in rows], [("forge-dag", "passed", 1), ("stratex-demo", "failed", 1)])

    def test_restart_reclaims_only_interrupted_fixture_and_keeps_other_receipt(self):
        with worker.open_ledger(self.state) as previous:
            worker.prepare(previous, self.revision, self.period, self.now // self.period, self.now)
            previous.execute("UPDATE receipt SET status = 'running', attempts = 1 WHERE lane = 'forge-dag'")
            previous.execute("UPDATE receipt SET status = 'passed', attempts = 1 WHERE lane = 'stratex-demo'")

        with worker.open_ledger(self.state) as fresh, patch.object(
            worker, "run_fixture", return_value=("passed", "fixture", None)
        ) as invoke:
            self.run_cycle(fresh)
            rows = fresh.execute("SELECT lane, status, attempts FROM receipt ORDER BY lane").fetchall()

        invoke.assert_called_once_with("forge-dag", self.state)
        self.assertEqual([tuple(r) for r in rows], [("forge-dag", "passed", 2), ("stratex-demo", "passed", 1)])

    def test_second_interruption_stops_old_fixture_without_blocking_next_slot(self):
        with worker.open_ledger(self.state) as db:
            worker.prepare(db, self.revision, self.period, self.now // self.period, self.now)
            db.execute("UPDATE receipt SET status = 'running', attempts = 2 WHERE lane = 'forge-dag'")
            db.execute("UPDATE receipt SET status = 'passed', attempts = 1 WHERE lane = 'stratex-demo'")
        self.now += self.period
        with worker.open_ledger(self.state) as fresh, patch.object(
            worker, "run_fixture", return_value=("passed", "fixture", None)
        ) as invoke:
            self.run_cycle(fresh)
            rows = fresh.execute("SELECT status, attempts FROM receipt ORDER BY slot, lane").fetchall()
        self.assertEqual(invoke.call_count, 2)
        self.assertEqual([tuple(r) for r in rows], [
            ("interrupted", 2), ("passed", 1), ("passed", 1), ("passed", 1)
        ])
