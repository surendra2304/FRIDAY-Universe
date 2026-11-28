"""TASK-REL-132 — disk guard unit tests.

Covers the pure decision logic of scripts/disk_guard.py: threshold
evaluation (df convention), the WATCH276 bounded-cleanup inventory with
its retain list, dry-run safety (nothing deleted), apply-cleanup scope
(regular files only), alert cooldown/dedupe and state persistence.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import pytest

_GUARD_PATH = Path(__file__).resolve().parents[1] / "scripts" / "disk_guard.py"
_spec = importlib.util.spec_from_file_location("disk_guard", _GUARD_PATH)
guard = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("disk_guard", guard)
_spec.loader.exec_module(guard)

GIB = 1024 ** 3


def snap(used_pct=50.0, avail_gib=20.0, error=""):
    s = guard.FsSnapshot(path="/")
    s.avail = int(avail_gib * GIB)
    # used_pct = used / (used + avail)  =>  used = avail * p / (100 - p)
    s.used = int(s.avail * used_pct / (100.0 - used_pct)) if used_pct < 100 else s.avail * 100
    s.total = s.used + s.avail
    s.error = error
    return s


class TestEvaluate:
    def test_ok_below_warn(self):
        level, _ = guard.evaluate(snap(used_pct=84.0, avail_gib=8.1), 85.0, 92.0, 5.0)
        assert level == guard.LEVEL_OK

    def test_warn_at_threshold(self):
        s = guard.FsSnapshot(path="/")
        s.used, s.avail, s.total = 85 * GIB, 15 * GIB, 100 * GIB  # exactly 85.0%
        level, reason = guard.evaluate(s, 85.0, 92.0, 5.0)
        assert level == guard.LEVEL_WARN
        assert "85" in reason

    def test_critical_pct(self):
        level, _ = guard.evaluate(snap(used_pct=99.0, avail_gib=0.66), 85.0, 92.0, 5.0)
        assert level == guard.LEVEL_CRIT

    def test_critical_avail_floor_even_at_low_pct(self):
        # REL-090 5G line: a big disk can breach the floor before the pct.
        level, reason = guard.evaluate(snap(used_pct=60.0, avail_gib=4.9), 85.0, 92.0, 5.0)
        assert level == guard.LEVEL_CRIT
        assert "floor" in reason

    def test_probe_error_is_warn_not_crash(self):
        level, reason = guard.evaluate(snap(error="OSError: boom"), 85.0, 92.0, 5.0)
        assert level == guard.LEVEL_WARN
        assert "probe failed" in reason

    def test_used_pct_uses_df_convention(self):
        s = guard.FsSnapshot(path="/")
        s.used, s.avail, s.total = 41 * GIB, 8 * GIB, 49 * GIB
        assert s.used_pct == pytest.approx(100.0 * 41 / 49, abs=0.01)


def _age(path: Path, seconds: float) -> None:
    t = time.time() - seconds
    os.utime(path, (t, t))


class TestCleanupInventory:
    def _fixture(self, tmp_path: Path):
        tmp_dir = tmp_path / "tmp"
        log_dir = tmp_path / "log"
        tmp_dir.mkdir()
        log_dir.mkdir()
        old_scratch = tmp_dir / "scratch.bin"
        old_scratch.write_bytes(b"x" * 100)
        _age(old_scratch, 30 * 3600)
        fresh = tmp_dir / "fresh.bin"
        fresh.write_bytes(b"y")
        retained = tmp_dir / "kh_s1"
        retained.write_bytes(b"k" * 142)
        _age(retained, 72 * 3600)
        sysd = tmp_dir / "systemd-private-abc-fwupd.service-Qd0ZO5"
        sysd.mkdir()
        _age(sysd, 72 * 3600)
        old_log = log_dir / "syslog.2.gz"
        old_log.write_bytes(b"z" * 50)
        _age(old_log, 9 * 24 * 3600)
        young_log = log_dir / "auth.log.1"
        young_log.write_bytes(b"z")
        _age(young_log, 2 * 24 * 3600)
        live_log = log_dir / "syslog"
        live_log.write_bytes(b"z" * 999)
        _age(live_log, 30 * 24 * 3600)
        return tmp_dir, log_dir

    def test_inventory_scope_and_retain(self, tmp_path):
        tmp_dir, log_dir = self._fixture(tmp_path)
        cands = guard.inventory_cleanup(tmp_dir, log_dir)
        by_name = {Path(c.path).name: c for c in cands}
        assert set(by_name) == {"scratch.bin", "kh_s1",
                                "systemd-private-abc-fwupd.service-Qd0ZO5", "syslog.2.gz"}
        assert by_name["kh_s1"].retained is True
        assert by_name["systemd-private-abc-fwupd.service-Qd0ZO5"].retained is True
        assert by_name["scratch.bin"].retained is False
        assert by_name["scratch.bin"].size == 100
        assert by_name["syslog.2.gz"].kind == "log"

    def test_apply_deletes_only_non_retained_files(self, tmp_path):
        tmp_dir, log_dir = self._fixture(tmp_path)
        cands = guard.inventory_cleanup(tmp_dir, log_dir)
        deleted, freed, errors = guard.apply_cleanup(cands)
        assert deleted == 2
        assert freed == 150
        assert errors == []
        assert not (tmp_dir / "scratch.bin").exists()
        assert not (log_dir / "syslog.2.gz").exists()
        assert (tmp_dir / "kh_s1").exists()
        assert (tmp_dir / "systemd-private-abc-fwupd.service-Qd0ZO5").exists()
        assert (tmp_dir / "fresh.bin").exists()
        assert (log_dir / "syslog").exists()

    def test_apply_skips_directories_even_if_not_retained(self, tmp_path):
        tmp_dir, log_dir = self._fixture(tmp_path)
        d = tmp_dir / "old-dir"
        d.mkdir()
        _age(d, 72 * 3600)
        cands = guard.inventory_cleanup(tmp_dir, log_dir)
        deleted, _freed, errors = guard.apply_cleanup(cands)
        assert d.exists()
        assert any("skipped non-regular" in e for e in errors)


class TestRunOnce:
    def _args(self, tmp_path: Path, **over):
        import argparse
        base = dict(
            once=True, status=False, dry_run=False, apply_cleanup=False,
            paths=str(tmp_path), warn_pct=85.0, crit_pct=92.0, crit_avail_gib=5.0,
            cooldown=3600, alert_command="", state=str(tmp_path / "state.json"),
            status_max_age=900, tmp_dir=str(tmp_path / "tmp"), log_dir=str(tmp_path / "log"),
        )
        base.update(over)
        (tmp_path / "tmp").mkdir(exist_ok=True)
        (tmp_path / "log").mkdir(exist_ok=True)
        return argparse.Namespace(**base)

    def test_ok_cycle_writes_state_and_exits_zero(self, tmp_path):
        rc = guard.run_once(self._args(tmp_path, crit_avail_gib=0.0))
        assert rc == 0
        data = json.loads((tmp_path / "state.json").read_text())
        assert data["last_level"] == "OK"
        assert data["filesystems"][0]["path"] == str(tmp_path)

    def test_alert_path_fires_and_cooldown_dedupes(self, tmp_path):
        marker = tmp_path / "alerted.txt"
        cmd = f"printf '%s' \"$DISK_ALERT_TEXT\" > {marker}"
        args = self._args(tmp_path, warn_pct=0.0, crit_pct=101.0,
                          crit_avail_gib=0.0, alert_command=cmd)
        assert guard.run_once(args) == 0  # WARN does not fail the cycle
        assert "DISK WARN" in marker.read_text()
        data = json.loads((tmp_path / "state.json").read_text())
        assert data["alerts"][0]["dispatched"] is True
        marker.unlink()
        guard.run_once(args)
        assert not marker.exists()  # cooldown: same alert not re-dispatched
        data = json.loads((tmp_path / "state.json").read_text())
        assert data["alerts"][0]["dispatched"] is False

    def test_critical_exits_two(self, tmp_path):
        rc = guard.run_once(self._args(tmp_path, warn_pct=0.0, crit_pct=0.0,
                                       crit_avail_gib=0.0))
        assert rc == 2

    def test_dry_run_deletes_nothing(self, tmp_path):
        args = self._args(tmp_path, dry_run=True, crit_avail_gib=0.0)
        victim = tmp_path / "tmp" / "scratch.bin"
        victim.write_bytes(b"x" * 10)
        _age(victim, 30 * 3600)
        guard.run_once(args)
        assert victim.exists()
        data = json.loads((tmp_path / "state.json").read_text())
        assert data["cleanup"]["mode"] == "dry-run"
        assert data["cleanup"]["deletable_count"] == 1

    def test_status_exit_codes(self, tmp_path):
        args = self._args(tmp_path, crit_avail_gib=0.0)
        assert guard.run_status(args) == 2  # no state yet
        guard.run_once(args)
        assert guard.run_status(args) == 0  # fresh + OK
