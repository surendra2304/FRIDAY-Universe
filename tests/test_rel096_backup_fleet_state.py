"""TASK-REL-096 — fleet-state bundle + unified-set finalize.

Covers the REL-096 changes to scripts/backup_fleet_databases.py: the
fleet-state source table and rsync argv construction, the MySQL fleet-record
key parsing, bundle collection with an injected runner (no live rsync),
manifest verification of fleet-state files, the completeness derivation's
fleet-state conditions, and --finalize merging a bundle (+ another set's
agent dumps) into a unified set. No live database, no live SSH: every
external effect is stubbed and all state lives in tmp dirs.
"""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, _ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, mod)
    spec.loader.exec_module(mod)
    return mod


backup_mod = _load("backup_fleet_databases", "scripts/backup_fleet_databases.py")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Source table + argv construction
# ---------------------------------------------------------------------------

def test_source_table_covers_all_six_servers_and_required_state():
    labels = {label for label, _host, _paths, _req in backup_mod.FLEET_STATE_SOURCES}
    assert labels == {"server1", "server3", "server4", "server5", "server6"}
    joined = " ".join(
        path for _l, _h, paths, _r in backup_mod.FLEET_STATE_SOURCES for path in paths)
    for needle in ("Stratex/state", "VyralX/data", "VyralX/renders",
                   "FRIDAY/data", "IntelX/data", "Futuris/data",
                   # TASK-DB-011: Forge working output on Oracle Server 1.
                   "Forge/workspaces", "Forge/artifacts"):
        assert needle in joined
    required_paths = " ".join(
        path for _l, _h, paths, req in backup_mod.FLEET_STATE_SOURCES if req
        for path in paths)
    for needle in ("Stratex/state", "VyralX/data", "FRIDAY/data", "IntelX/data",
                   # TASK-DB-011: the Forge workspace entry is required so a
                   # future omission fails the bundle loudly (DB-003 gap).
                   "Forge/workspaces", "Forge/artifacts"):
        assert needle in required_paths
    # The one named exclusion is recorded with a size, never silent.
    assert backup_mod.FLEET_STATE_EXCLUDED
    assert "GB" in backup_mod.FLEET_STATE_EXCLUDED[0]["size_evidence"]


def test_rsync_argv_shape_and_sudo_variant():
    argv = backup_mod.fleet_state_rsync_argv("13.211.78.20", "/opt/friday_universe/Stratex/state",
                                             Path("/tmp/dest"))
    assert argv[0] == "rsync" and "--relative" in argv
    # TASK-P22-889 fix leg 2: rsync's I/O timeout aborts a stalled
    # transfer into the retry path instead of hanging to the cap.
    assert f"--timeout={backup_mod.RSYNC_IO_TIMEOUT_SECS}" in argv
    assert argv[-2] == "ubuntu@13.211.78.20:/opt/friday_universe/Stratex/state"
    assert argv[-1] == "/tmp/dest"
    assert "--rsync-path=sudo -n rsync" not in argv
    sudo_argv = backup_mod.fleet_state_rsync_argv("32.236.185.237", "/var/lib/x",
                                                  Path("/tmp/dest"), sudo=True)
    assert "--rsync-path=sudo -n rsync" in sudo_argv


# ---------------------------------------------------------------------------
# MySQL fleet-record parsing (labels only — fixture values are dummies)
# ---------------------------------------------------------------------------

def test_parse_mysql_env_extracts_only_mysql_keys():
    text = (
        "## Oracle MySQL HeatWave\n"
        "MYSQL_HOST= 10.0.0.182\n"
        "- MYSQL_PORT= 3306\n"
        "MYSQL_STRATEX_USER= stratex\n"
        "MYSQL_STRATEX_PASSWORD=dummy-not-a-secret\n"
        "MYSQL_STRATEX_DB= stratex_research\n"
        "DB_PASSWORD_STRATEX= oracle-side-value\n"
        "UNRELATED= x\n"
    )
    env = backup_mod.parse_mysql_env(text)
    assert env["MYSQL_HOST"] == "10.0.0.182"
    assert env["MYSQL_PORT"] == "3306"
    assert env["MYSQL_STRATEX_DB"] == "stratex_research"
    assert "DB_PASSWORD_STRATEX" not in env
    assert "UNRELATED" not in env


def test_dump_mysql_stratex_records_unavailable_without_creds(tmp_path):
    result = backup_mod.dump_mysql_stratex(tmp_path, creds_text="nothing here")
    assert result["status"] == "unavailable"
    assert "MYSQL_HOST" in result["reason"]


# ---------------------------------------------------------------------------
# Bundle collection with an injected runner
# ---------------------------------------------------------------------------

class _Result:
    def __init__(self, returncode):
        self.returncode = returncode


def _fake_runner_factory(fail_paths=(), missing_paths=(), exists_paths=(),
                         flaky_paths=None):
    # flaky_paths: {path: [rc, ...]} consumed one per rsync attempt before
    # falling through to the success behaviour (TASK-P22-889 retries).
    flaky = {k: list(v) for k, v in (flaky_paths or {}).items()}

    def runner(argv, **_kwargs):
        if argv[0] == "ssh":
            # TASK-P22-889 existence probe: "test -e <path>" (sudo variant
            # prefixes "sudo -n "). rc 0 = present, rc 1 = absent.
            remote = argv[-1]
            path = remote.rsplit("test -e ", 1)[1].strip("'")
            return _Result(0 if path in exists_paths else 1)
        source = argv[-2].split(":", 1)[1]
        dest = Path(argv[-1])
        if source in fail_paths:
            return _Result(12)
        if source in missing_paths:
            return _Result(23)
        if flaky.get(source):
            nxt = flaky[source].pop(0)
            if nxt == "timeout":
                raise subprocess.TimeoutExpired(argv, timeout=backup_mod.RSYNC_TIMEOUT_SECS)
            return _Result(nxt)
        # Simulate rsync --relative: dest/<source path>/payload.txt
        target = dest / source.lstrip("/")
        target.mkdir(parents=True, exist_ok=True)
        (target / "payload.txt").write_text(f"payload for {source}\n")
        return _Result(0)
    return runner


def _collect(tmp_path, monkeypatch, runner):
    local_record = tmp_path / "CREDENTIALS.md"
    local_record.write_text("fixture fleet record\n")
    monkeypatch.setattr(backup_mod, "FLEET_STATE_LOCAL_FILES", (str(local_record),))
    monkeypatch.setattr(backup_mod, "dump_mysql_stratex",
                        lambda bundle_dir, **kw: {"status": "dumped",
                                                  "file": "mysql/STRATEX_MYSQL.sql.gz",
                                                  "sha256": "0" * 64, "bytes": 3})
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    (bundle / "mysql").mkdir()
    (bundle / "mysql" / "STRATEX_MYSQL.sql.gz").write_bytes(b"sql")
    return backup_mod.collect_fleet_state(bundle, runner=runner, log=lambda *a: None,
                                          sleeper=lambda _s: None)


def test_collect_fleet_state_happy_path(tmp_path, monkeypatch):
    manifest = _collect(tmp_path, monkeypatch, _fake_runner_factory())
    assert manifest["complete"] is True
    assert manifest["failed_required"] == []
    assert manifest["mysql"]["status"] == "dumped"
    assert manifest["excluded"]  # the named VyralX/media exclusion rides along
    paths = {e["path"] for e in manifest["files"]}
    assert any("Stratex/state" in p for p in paths)
    assert any("VyralX/renders" in p for p in paths)
    assert any(p == "mysql/STRATEX_MYSQL.sql.gz" for p in paths)
    for entry in manifest["files"]:
        if entry["path"].startswith("files/"):
            assert entry["sha256"] == _sha(tmp_path / "bundle" / entry["path"])


def test_collect_fleet_state_required_missing_fails(tmp_path, monkeypatch):
    runner = _fake_runner_factory(missing_paths=("/opt/friday_universe/Stratex/state",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is False
    assert any("Stratex/state" in f for f in manifest["failed_required"])


# ---------------------------------------------------------------------------
# TASK-DB-011 — Forge workspaces + artifacts (Oracle Server 1)
# ---------------------------------------------------------------------------

def test_collect_fleet_state_covers_forge_workspaces(tmp_path, monkeypatch):
    # Happy path: both Forge paths are collected and every collected
    # Forge file carries a manifest SHA-256 that verifies on disk.
    manifest = _collect(tmp_path, monkeypatch, _fake_runner_factory())
    assert manifest["complete"] is True
    forge = [e for e in manifest["files"]
             if "Forge/workspaces" in e["path"] or "Forge/artifacts" in e["path"]]
    assert any("Forge/workspaces" in e["path"] for e in forge)
    assert any("Forge/artifacts" in e["path"] for e in forge)
    for entry in forge:
        assert entry["sha256"] == _sha(tmp_path / "bundle" / entry["path"])
    sources = {(s["label"], s["path"]): s["status"] for s in manifest["sources"]}
    assert sources[("server1", "/opt/friday_universe/Forge/workspaces")] == "ok"
    assert sources[("server1", "/opt/friday_universe/Forge/artifacts")] == "ok"


def test_collect_fleet_state_forge_workspaces_missing_fails(tmp_path, monkeypatch):
    # The DB-011 entry is required: a missing Forge/workspaces source
    # must mark the bundle incomplete and name the path, never pass
    # silently (the DB-003 audit gap).
    runner = _fake_runner_factory(
        missing_paths=("/opt/friday_universe/Forge/workspaces",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is False
    assert any("Forge/workspaces" in f for f in manifest["failed_required"])


def test_collect_fleet_state_optional_missing_is_recorded_not_fatal(tmp_path, monkeypatch):
    runner = _fake_runner_factory(missing_paths=("/opt/friday_universe/Memora/data",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is True
    statuses = {(s["label"], s["path"]): s["status"] for s in manifest["sources"]}
    assert statuses[("server1", "/opt/friday_universe/Memora/data")] == "missing"


# ---------------------------------------------------------------------------
# TASK-P22-889 — rsync churn retries + partial-vs-missing; Oracle-drop retry
# ---------------------------------------------------------------------------

def test_exists_argv_shape_and_sudo_variant():
    argv = backup_mod.fleet_state_exists_argv("13.211.162.71",
                                              "/opt/friday_universe/VyralX/data")
    assert argv[0] == "ssh" and "BatchMode=yes" in argv
    assert argv[-2] == "ubuntu@13.211.162.71"
    assert argv[-1] == "test -e /opt/friday_universe/VyralX/data"
    sudo_argv = backup_mod.fleet_state_exists_argv("32.236.185.237", "/var/lib/x",
                                                   sudo=True)
    assert sudo_argv[-1] == "sudo -n test -e /var/lib/x"


def test_collect_rsync_churn_retries_then_succeeds(tmp_path, monkeypatch):
    # rc 24 (vanished files) twice, then a clean copy: the retry converges
    # and the source is a plain "ok" with its attempt count recorded.
    runner = _fake_runner_factory(
        flaky_paths={"/opt/friday_universe/VyralX/data": [24, 24]})
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is True
    assert manifest["failed_required"] == []
    assert manifest["partial_sources"] == []
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/VyralX/data")
    assert entry["status"] == "ok" and entry["attempts"] == 3 and entry["rc"] == 0
    assert any("VyralX/data" in e["path"] for e in manifest["files"])


def test_collect_rsync_churn_exhausted_but_present_is_partial(tmp_path, monkeypatch):
    # The production signature (runs 47348548980 / 47579318924): rc 23 on
    # every attempt while the source directory exists. That is a partial
    # live-churn capture — recorded loudly, never "missing", and the
    # bundle stays complete so unify + re-pin can proceed.
    runner = _fake_runner_factory(
        missing_paths=("/opt/friday_universe/VyralX/data",),
        exists_paths=("/opt/friday_universe/VyralX/data",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is True
    assert manifest["failed_required"] == []
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/VyralX/data")
    assert entry["status"] == "partial" and entry["attempts"] == 3
    assert entry["rc"] == 23
    assert any("VyralX/data" in p for p in manifest["partial_sources"])


def test_collect_rsync_absent_source_stays_missing_and_fails(tmp_path, monkeypatch):
    # Fail-closed: rc 23 with the existence probe reporting absence keeps
    # the pre-fix verdict — a required source fails the bundle.
    runner = _fake_runner_factory(
        missing_paths=("/opt/friday_universe/VyralX/data",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is False
    assert any("VyralX/data" in f for f in manifest["failed_required"])
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/VyralX/data")
    assert entry["status"] == "missing" and entry["attempts"] == 3


def test_collect_rsync_timeout_retries_then_succeeds(tmp_path, monkeypatch):
    # TASK-P22-889 fix leg 2 (run 47605124316): a stalled transfer joins
    # the churn retry path; the retry resumes and the source ends "ok".
    runner = _fake_runner_factory(
        flaky_paths={"/opt/friday_universe/Forge/workspaces": ["timeout"]})
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is True
    assert manifest["failed_required"] == []
    assert manifest["partial_sources"] == []
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/Forge/workspaces")
    assert entry["status"] == "ok" and entry["attempts"] == 2 and entry["rc"] == 0


def test_collect_rsync_timeout_exhausted_but_present_is_partial(tmp_path, monkeypatch):
    # Every attempt stalls while the source exists: partial capture,
    # never "missing", and the required source does not fail the bundle.
    runner = _fake_runner_factory(
        flaky_paths={"/opt/friday_universe/Forge/workspaces":
                     ["timeout", "timeout", "timeout"]},
        exists_paths=("/opt/friday_universe/Forge/workspaces",))
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is True
    assert manifest["failed_required"] == []
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/Forge/workspaces")
    assert entry["status"] == "partial" and entry["attempts"] == 3
    assert entry["rc"] == "timeout"
    assert any("Forge/workspaces" in p and "timeout" in p
               for p in manifest["partial_sources"])


def test_collect_rsync_timeout_absent_is_missing_and_fails(tmp_path, monkeypatch):
    # Fail-closed: exhausted timeouts with the probe reporting absence
    # keep the missing verdict; a required source fails the bundle.
    runner = _fake_runner_factory(
        flaky_paths={"/opt/friday_universe/Forge/workspaces":
                     ["timeout", "timeout", "timeout"]})
    manifest = _collect(tmp_path, monkeypatch, runner)
    assert manifest["complete"] is False
    assert any("Forge/workspaces" in f for f in manifest["failed_required"])
    entry = next(s for s in manifest["sources"]
                 if s["path"] == "/opt/friday_universe/Forge/workspaces")
    assert entry["status"] == "missing" and entry["attempts"] == 3
    assert entry["rc"] == "timeout"


def test_is_transient_oracle_drop_classification():
    drop = Exception("DPY-4011: the database or network closed the connection")
    assert backup_mod.is_transient_oracle_drop(drop) is True
    assert backup_mod.is_transient_oracle_drop(Exception("DPY-4024: timeout")) is True
    assert backup_mod.is_transient_oracle_drop(
        Exception("ORA-01017: invalid username/password")) is False
    assert backup_mod.is_transient_oracle_drop(
        backup_mod.OracleConfigError("no Oracle credentials found")) is False


def test_backup_agent_retry_recovers_from_transient_drop(tmp_path):
    calls = []
    sleeps = []

    def flaky_agent(agent, out_dir, **_kw):
        calls.append(agent)
        agent_dir = out_dir / agent
        agent_dir.mkdir(parents=True, exist_ok=True)
        if len(calls) < 3:
            (agent_dir / "STALE.jsonl.gz").write_bytes(b"partial")
            raise Exception("DPY-4011: the database or network closed the connection")
        # The retry wrapper removed the dropped attempt's partial files.
        assert not (agent_dir / "STALE.jsonl.gz").exists()
        return {"agent": agent, "tables": [{"table": "T1"}]}

    entry = backup_mod.backup_agent_with_retry(
        "FUTURIS", tmp_path, env_file=None, media=False, dry_run=False,
        log=lambda *a: None, sleeper=sleeps.append, agent_fn=flaky_agent)
    assert entry["attempts"] == 3
    assert sleeps == [15, 45]


def test_backup_agent_retry_fails_fast_on_config_error(tmp_path):
    calls = []

    def bad_agent(agent, out_dir, **_kw):
        calls.append(agent)
        raise backup_mod.OracleConfigError("no Oracle credentials found")

    try:
        backup_mod.backup_agent_with_retry(
            "FUTURIS", tmp_path, env_file=None, media=False, dry_run=False,
            log=lambda *a: None, sleeper=lambda _s: None, agent_fn=bad_agent)
        raise AssertionError("expected OracleConfigError to propagate")
    except backup_mod.OracleConfigError:
        pass
    assert len(calls) == 1


def test_backup_agent_retry_exhaustion_raises_last_drop(tmp_path):
    calls = []

    def dropping_agent(agent, out_dir, **_kw):
        calls.append(agent)
        raise Exception("DPY-4011: the database or network closed the connection")

    try:
        backup_mod.backup_agent_with_retry(
            "FUTURIS", tmp_path, env_file=None, media=False, dry_run=False,
            log=lambda *a: None, sleeper=lambda _s: None, agent_fn=dropping_agent)
        raise AssertionError("expected the drop to propagate after retries")
    except Exception as exc:
        assert "DPY-4011" in str(exc)
    assert len(calls) == 3


# ---------------------------------------------------------------------------
# Verify + completeness derivation with fleet-state files
# ---------------------------------------------------------------------------

def _write_set(tmp_path, *, fleet_complete=True, fleet_files=True):
    set_dir = tmp_path / "set"
    set_dir.mkdir()
    agent_dir = set_dir / "MEMORA"
    agent_dir.mkdir()
    dump = agent_dir / "T1.jsonl.gz"
    with gzip.open(dump, "wt", encoding="utf-8") as fh:
        fh.write('{"a": 1}\n')
    manifest = {
        "agents": [{"agent": "MEMORA", "tables": [
            {"table": "T1", "file": "MEMORA/T1.jsonl.gz", "sha256": _sha(dump),
             "row_count": 1}]}],
        "requested_agents": ["MEMORA"],
        "configs": [], "agent_envs": [],
        "verify": {"ok": 1, "failed": 0},
    }
    if fleet_files:
        fs_file = set_dir / "fleet-state" / "files" / "x.txt"
        fs_file.parent.mkdir(parents=True)
        fs_file.write_text("state\n")
        manifest["fleet_state"] = {
            "complete": fleet_complete,
            "files": [{"path": "fleet-state/files/x.txt", "sha256": _sha(fs_file),
                       "bytes": fs_file.stat().st_size}],
            "mysql": {"status": "dumped"},
        }
    (set_dir / "manifest.json").write_text(json.dumps(manifest))
    return set_dir, manifest


def test_verify_backup_counts_fleet_state_files(tmp_path):
    set_dir, manifest = _write_set(tmp_path)
    ok, failed = backup_mod.verify_backup(set_dir, manifest, log=lambda *a: None)
    assert (ok, failed) == (2, 0)
    (set_dir / "fleet-state" / "files" / "x.txt").write_text("tampered\n")
    ok, failed = backup_mod.verify_backup(set_dir, manifest, log=lambda *a: None)
    assert failed == 1


def test_derive_complete_fleet_state_conditions(tmp_path):
    _set_dir, manifest = _write_set(tmp_path)
    complete, reasons = backup_mod.derive_manifest_complete(manifest)
    assert complete, reasons
    manifest2 = json.loads(json.dumps(manifest))
    manifest2["fleet_state"]["complete"] = False
    complete, reasons = backup_mod.derive_manifest_complete(manifest2)
    assert not complete and any("fleet-state" in r for r in reasons)
    manifest3 = json.loads(json.dumps(manifest))
    manifest3["fleet_state"]["mysql"] = {"status": "unavailable"}
    complete, reasons = backup_mod.derive_manifest_complete(manifest3)
    assert not complete and any("MySQL" in r for r in reasons)
    # A manifest with no fleet_state key (pre-REL-096 sets) is unaffected.
    manifest4 = json.loads(json.dumps(manifest))
    del manifest4["fleet_state"]
    complete, _reasons = backup_mod.derive_manifest_complete(manifest4)
    assert complete


# ---------------------------------------------------------------------------
# Finalize: bundle + media set merged into the unified set
# ---------------------------------------------------------------------------

def test_finalize_merges_bundle_and_agents(tmp_path):
    set_dir, _manifest = _write_set(tmp_path, fleet_files=False)
    # Bundle fixture.
    bundle = tmp_path / "bundle"
    payload = bundle / "files" / "server4" / "opt" / "friday_universe" / "Stratex" / "state"
    payload.mkdir(parents=True)
    state_file = payload / "forward_scorecard.json"
    state_file.write_text('{"open": 30}\n')
    (bundle / "mysql").mkdir()
    sql = bundle / "mysql" / "STRATEX_MYSQL.sql.gz"
    sql.write_bytes(b"sql-bytes")
    bundle_manifest = {
        "complete": True,
        "files": [
            {"path": "files/server4/opt/friday_universe/Stratex/state/forward_scorecard.json",
             "sha256": _sha(state_file), "bytes": state_file.stat().st_size},
            {"path": "mysql/STRATEX_MYSQL.sql.gz", "sha256": _sha(sql),
             "bytes": sql.stat().st_size},
        ],
        "sources": [], "mysql": {"status": "dumped"}, "excluded": [],
        "created_at": "2026-11-25T00:00:00Z",
    }
    (bundle / "bundle_manifest.json").write_text(json.dumps(bundle_manifest))
    # Media set fixture (another set holding only VYRALX_MEDIA).
    media_set = tmp_path / "media_set"
    media_dir = media_set / "VYRALX_MEDIA"
    media_dir.mkdir(parents=True)
    media_dump = media_dir / "MEDIA_FILES.jsonl.gz"
    with gzip.open(media_dump, "wt", encoding="utf-8") as fh:
        fh.write('{"id": 1}\n')
    (media_set / "manifest.json").write_text(json.dumps({
        "agents": [{"agent": "VYRALX_MEDIA", "tables": [
            {"table": "MEDIA_FILES", "file": "VYRALX_MEDIA/MEDIA_FILES.jsonl.gz",
             "sha256": _sha(media_dump), "row_count": 1}]}],
    }))
    merged = backup_mod.finalize_unified_set(set_dir, bundle, merge_from=media_set,
                                             log=lambda *a: None)
    assert merged["complete"] is True
    agents = {e["agent"] for e in merged["agents"]}
    assert agents == {"MEMORA", "VYRALX_MEDIA"}
    assert merged["fleet_state"]["complete"] is True
    assert (set_dir / "fleet-state" / "files" / "server4" / "opt" / "friday_universe"
            / "Stratex" / "state" / "forward_scorecard.json").is_file()
    ok, failed = backup_mod.verify_backup(set_dir, merged, log=lambda *a: None)
    assert failed == 0 and ok >= 3


# ---------------------------------------------------------------------------
# Fix round 7 regressions (live run 45587046488)
# ---------------------------------------------------------------------------

def test_fleet_state_ssh_pins_the_universal_key():
    # The collect runs under sudo; root has no default SSH identities,
    # so the rsync ssh string must name the fleet's universal key.
    assert "-i /home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key" in backup_mod.FLEET_STATE_SSH
    argv = backup_mod.fleet_state_rsync_argv("203.0.113.9", "/srv/x", Path("/tmp/d"))
    assert backup_mod.UNIVERSAL_KEY_PATH in " ".join(argv)


def test_fleet_repo_root_falls_back_to_installed_root(tmp_path, monkeypatch):
    # Script downloaded outside the checkout (its own root has no agent
    # dirs): fleet-file lookups must resolve to the installed root.
    bare = tmp_path / "bare"
    (bare / "scripts").mkdir(parents=True)
    installed = tmp_path / "installed"
    (installed / "Stratex").mkdir(parents=True)
    monkeypatch.setattr(backup_mod, "__file__", str(bare / "scripts" / "backup_fleet_databases.py"))
    monkeypatch.setattr(backup_mod, "FLEET_INSTALLED_ROOT", installed)
    assert backup_mod._fleet_repo_root() == installed


def test_fleet_repo_root_prefers_the_checkout_when_present(tmp_path, monkeypatch):
    checkout = tmp_path / "checkout"
    (checkout / "scripts").mkdir(parents=True)
    (checkout / "Stratex").mkdir()
    monkeypatch.setattr(backup_mod, "__file__", str(checkout / "scripts" / "backup_fleet_databases.py"))
    monkeypatch.setattr(backup_mod, "FLEET_INSTALLED_ROOT", tmp_path / "elsewhere")
    assert backup_mod._fleet_repo_root() == checkout


def test_agent_runtime_env_loads_from_installed_root(tmp_path, monkeypatch):
    bare = tmp_path / "bare"
    (bare / "scripts").mkdir(parents=True)
    installed = tmp_path / "installed"
    env_dir = backup_mod.AGENT_ENV_DIRS["STRATEX"]
    (installed / env_dir).mkdir(parents=True)
    (installed / env_dir / ".env").write_text("STRATEX_DATABASE_URL=oracle+oracledb://u:p@dsn\n")
    monkeypatch.setattr(backup_mod, "__file__", str(bare / "scripts" / "backup_fleet_databases.py"))
    monkeypatch.setattr(backup_mod, "FLEET_INSTALLED_ROOT", installed)
    env = backup_mod.agent_runtime_env("STRATEX")
    assert env.get("STRATEX_DATABASE_URL") == "oracle+oracledb://u:p@dsn"


# ---------------------------------------------------------------------------
# TASK-P22-615 — coordinator HOLD on fleet-state bundles
# ---------------------------------------------------------------------------

_HOLD_REASON = "coordinator HOLD TASK-P22-615 hub #3204"


def _fleetstate_bundle(root: Path, stamp: str, *, hold: bool = False) -> Path:
    bundle = root / f"{stamp}-fleetstate"
    bundle.mkdir(parents=True)
    (bundle / "bundle_manifest.json").write_text(
        json.dumps({"complete": True, "created_at": stamp}) + "\n")
    if hold:
        (bundle / "HOLD").write_text(_HOLD_REASON + "\n")
    return bundle


def test_hold_bundles_survive_newest_two_prune(tmp_path):
    # The live pair (095329Z + 101035Z, both held) plus a newer unheld
    # bundle and an older unheld one: only the older unheld bundle goes.
    root = tmp_path / "backups"
    root.mkdir()
    old = _fleetstate_bundle(root, "20261204T090000Z")
    held_old = _fleetstate_bundle(root, "20261204T095329Z", hold=True)
    held_new = _fleetstate_bundle(root, "20261204T101035Z", hold=True)
    mid = _fleetstate_bundle(root, "20261204T100000Z")
    newest = _fleetstate_bundle(root, "20261204T110000Z")
    removed = backup_mod.prune_fleet_state_bundles(root, log=lambda *a: None)
    assert removed == [old]
    assert not old.exists()
    assert held_old.is_dir() and held_new.is_dir()
    assert mid.is_dir() and newest.is_dir()


def test_all_held_bundles_survive(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    held = [_fleetstate_bundle(root, f"20261204T0{i}0000Z", hold=True)
            for i in (9, 10, 11)]
    removed = backup_mod.prune_fleet_state_bundles(root, log=lambda *a: None)
    assert removed == []
    assert all(b.is_dir() for b in held)


def test_unheld_newest_two_kept(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    old = _fleetstate_bundle(root, "20261204T090000Z")
    mid = _fleetstate_bundle(root, "20261204T100000Z")
    new = _fleetstate_bundle(root, "20261204T110000Z")
    removed = backup_mod.prune_fleet_state_bundles(root, log=lambda *a: None)
    assert removed == [old]
    assert mid.is_dir() and new.is_dir()


def test_dry_run_reports_without_deleting(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    old = _fleetstate_bundle(root, "20261204T090000Z")
    _fleetstate_bundle(root, "20261204T100000Z")
    _fleetstate_bundle(root, "20261204T110000Z")
    seen: list[str] = []
    removed = backup_mod.prune_fleet_state_bundles(
        root, dry_run=True,
        log=lambda *a: seen.append(" ".join(str(x) for x in a)))
    assert removed == [old]
    assert old.is_dir()
    assert any("would remove" in line for line in seen)


def test_hold_reason_is_reported(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    held = _fleetstate_bundle(root, "20261204T100000Z", hold=True)
    plain = _fleetstate_bundle(root, "20261204T110000Z")
    assert backup_mod.fleet_state_bundle_held(held) == _HOLD_REASON
    assert backup_mod.fleet_state_bundle_held(plain) is None


def _write_proof_pair(root: Path, stamp: str, *, hold: bool = False):
    bundle = _fleetstate_bundle(root, stamp, hold=hold)
    payload = b"fleet-state-data"
    payload_path = bundle / "files" / "server1" / "state.json"
    payload_path.parent.mkdir(parents=True)
    payload_path.write_bytes(payload)
    entry = {"path": "files/server1/state.json",
             "sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload)}
    (bundle / "bundle_manifest.json").write_text(json.dumps({
        "complete": True, "created_at": stamp, "files": [entry]}) + "\n")
    unified = root / stamp
    (unified / "fleet-state").mkdir(parents=True)
    unified_entry = {**entry, "path": f"fleet-state/{entry['path']}"}
    (unified / "manifest.json").write_text(json.dumps({
        "complete": True,
        "fleet_state": {"complete": True, "bundled_at": stamp,
                        "files": [unified_entry]},
        "verify": {"failed": 0}}) + "\n")
    return bundle, unified


def test_verified_unified_copy_proves_and_discards_staging_bundle(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    bundle, unified = _write_proof_pair(root, "20261208T100000Z")
    proof = backup_mod.finalized_bundle_proof(unified)
    backup_mod.discard_finalized_bundle(bundle, proof, root=root, log=lambda *_: None)
    assert not bundle.exists()
    assert unified.is_dir()


def test_estimated_staging_size_falls_back_to_complete_bundle_manifest(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    bundle = _fleetstate_bundle(root, "20261208T100000Z")
    payload = b"measured-fleet-state"
    (bundle / "payload.bin").write_bytes(payload)
    (bundle / "bundle_manifest.json").write_text(json.dumps({
        "complete": True,
        "created_at": "2026-12-08T10:00:00Z",
        "files": [{"path": "payload.bin",
                   "sha256": hashlib.sha256(payload).hexdigest(),
                   "bytes": len(payload)}],
    }) + "\n")
    assert backup_mod.estimate_latest_fleet_state_bytes(root) == len(payload)


def test_preflight_cleanup_preserves_held_and_unmatched_bundles(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    matching, _ = _write_proof_pair(root, "20261208T100000Z")
    held, _ = _write_proof_pair(root, "20261208T110000Z", hold=True)
    unmatched = _fleetstate_bundle(root, "20261208T120000Z")
    removed = backup_mod.discard_already_finalized_bundles(root, log=lambda *_: None)
    assert removed == [matching]
    assert not matching.exists()
    assert held.is_dir() and unmatched.is_dir()


def test_unified_pruner_never_treats_held_staging_as_backup(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    held, _ = _write_proof_pair(root, "20261208T100000Z", hold=True)
    backup_mod.prune_old_backups(root, keep=1, log=lambda *_: None)
    assert held.is_dir()


def test_media_intermediate_cleanup_only_removes_newest_standalone_media_dump(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    older = root / "20261208T100000Z"
    newer = root / "20261208T110000Z"
    unified = root / "20261208T120000Z"
    for directory in (older, newer, unified):
        directory.mkdir()
    for directory in (older, newer):
        (directory / "manifest.json").write_text(json.dumps({
            "complete": True, "agents": [{"agent": "VYRALX_MEDIA"}]}) + "\n")
    (unified / "manifest.json").write_text(json.dumps({
        "complete": True, "agents": [{"agent": "VYRALX_MEDIA"}],
        "fleet_state": {"complete": True}}) + "\n")
    removed = backup_mod.discard_latest_media_intermediate(root, log=lambda *_: None)
    assert removed == newer
    assert older.is_dir() and unified.is_dir() and not newer.exists()


def test_fleet_state_only_dry_run_keeps_live_bundles(tmp_path, monkeypatch):
    # The CLI path: --fleet-state-only --dry-run evaluates the HOLD rule
    # against the live root shape and writes/deletes nothing.
    root = tmp_path / "backups"
    root.mkdir()
    held_old = _fleetstate_bundle(root, "20261204T095329Z", hold=True)
    held_new = _fleetstate_bundle(root, "20261204T101035Z", hold=True)
    _fleetstate_bundle(root, "20261204T090000Z")
    monkeypatch.setattr(sys, "argv", ["backup_fleet_databases.py",
                                      "--fleet-state-only", "--dry-run",
                                      "--out", str(root)])
    assert backup_mod.main() == 0
    assert held_old.is_dir() and held_new.is_dir()
    assert (root / "20261204T090000Z-fleetstate").is_dir()
    assert len(list(root.iterdir())) == 3


def test_estimate_bootstraps_when_no_measured_manifest(tmp_path):
    root = tmp_path / "backups"
    media = root / "20261228T213311Z"
    media.mkdir(parents=True)
    (media / "manifest.json").write_text(json.dumps({
        "complete": True, "agents": [{"agent": "VYRALX_MEDIA"}],
        "verify": {"failed": 0}}) + "\n")
    assert (backup_mod.estimate_latest_fleet_state_bytes(root)
            == backup_mod.BOOTSTRAP_FLEET_STATE_BYTES)


def test_prune_never_removes_newest_verified_unified_set(tmp_path):
    root = tmp_path / "backups"
    root.mkdir()
    _, unified = _write_proof_pair(root, "20261225T000424Z")
    for stamp in ("20261228T201846Z", "20261228T204223Z",
                  "20261228T212416Z", "20261228T213311Z"):
        media = root / stamp
        media.mkdir()
        (media / "manifest.json").write_text(json.dumps({
            "complete": True, "agents": [{"agent": "VYRALX_MEDIA"}],
            "verify": {"failed": 0}}) + "\n")
    backup_mod.prune_old_backups(root, keep=4, log=lambda *_: None)
    assert unified.is_dir()
