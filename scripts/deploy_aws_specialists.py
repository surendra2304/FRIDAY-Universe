"""Safely synchronize AWS agents from Oracle Server 2 to their live hosts.

The active AWS checkout is a plain source tree, not a Git checkout. This
deploys tracked application files without deleting remote files, touching
runtime state, or copying environment files. A code-only snapshot is retained
for rollback if the service fails its post-deploy health probe.
"""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

REPOSITORY_ROOT = Path("/opt/friday_universe")
SSH_KEY = "/home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key"
SSH_OPTIONS = (
    "-o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10"
)
TARGETS = {
    "VyralX": {
        "host": "13.211.162.71",  # VyralX-Server (server 5)
        "unit": "VyralX.service",
        "port": 8010,
        "service": "vyralx",
        "health_evidence_class": "process_liveness",
        "health_success_codes": [200],
    },
    "Futuris": {
        "host": "32.236.185.237",
        "unit": "Futuris.service",
        "port": 8004,
        "service": "futuris",
        "health_evidence_class": "capability_report",
        "health_success_codes": [200, 503],
    },
    "IntelX": {
        "host": "32.236.185.237",
        "unit": "IntelX.service",
        "port": 8005,
        "service": "intelx",
        "health_evidence_class": "capability_report",
        "health_success_codes": [200, 503],
    },
}
# Live tree blobs confirmed on IntelX-Server immediately before these changes.
# Any mismatch is unreviewed drift and must stop deployment before writes.
EXPECTED_PREIMAGES = {
    "VyralX": {
        # VyralX live app preimages re-read on VyralX-Server (server 5),
        # 2026-12-09; deployment refuses any mismatch before writing.
        # Refreshed after the subtitle-only application rollout (commit 1a1c40b17).
        "app/main.py": "e237ea8376dcede4fe2d455a51e9d48875459618",
        "app/models.py": "a3661095cf99cc50122d8a71f39c5a7038740485",
        "app/schemas.py": "2ef2f74e61e6c4a0765f459df02189a460ef6ef4",
        "app/worker.py": "832f35c88355eb6c03b718f396cff8d0bddf2ad6",
        "app/services/autonomous_daemon.py": "b2dc228d3b9f5da79359b52abfb0fa59a6c3e182",
        "app/services/autonomous_orchestrator.py": "6e7592929111383ea2444503d8008ffe63f1ce7b",
        "app/services/project_pipeline.py": "b616a7f01fb6f6cdabcf26859195e0dbab11c8025",
        "app/services/remix_flow.py": "c1f7b2c13d9b35ccf0a00e39353dc959bf021689",
        "app/services/shorts_live_path.py": "db972dd0b70d624ac083ade1d880998a8a976143",
        "app/services/task_dispatch.py": "fbc9ba041dfbbf0d5473e525d7657c3ff3accaeb",
        "app/services/viral_longform.py": "edbd2cdd1ae6730ee328a5226dad67ce4352d9ff",
        "app/services/viral_remix.py": "0f49cc61ff5ebe449ab94c0889c261921fc712ed",
        "app/services/viral_framing.py": "310bbe45f14b20af567598fa955795a7c0e61a32",
    },
    "Futuris": {
        # Live Futuris API blob re-read on IntelX-Server; it matches main.
        "futuris/api/app.py": "789b97aab458b4cb059e5aaca6e8c31964ec8906",
        # Live factory blob re-read on IntelX-Server; it matches the current
        # deployment base and is unchanged by this patch.
        "futuris/connectors/factory.py": "d3b2393f562c966d63a44a37d51f4cd0800f4c61",
        # Exact live blob re-read from IntelX-Server before the fail-closed update.
        "futuris/connectors/market_target.py": "5a7848428ce09896c3186f94e42f7de9fb3f01a5",
        # Live copy matches the tracked main blob; production synthetic
        # fallback must be replaced together with the source factory.
        "futuris/connectors/synthetic_telemetry.py": "da57c95c35e3de0defc9836811c0e4d10f30c54f",
        "futuris/core/universe_domains.py": "beed0ce0729798132ea43dc4c84727f944397f65",
        # Re-read immediately before this change: the live engine matches
        # current main, so stale preimage e2b1e6bd must not block deployment.
        "futuris/core/engine.py": "b76334a7eb916a1461a9db5000c8d6f349b4e163",
        # Re-read on IntelX-Server after #4378; the live scheduler matches main.
        "futuris/infra/scheduler.py": "c37feb6dbed86fc492daa23a2650b0f8d50fd701",
        # Current live VyralX connector blob after the fail-closed outage fix.
        "futuris/connectors/vyralx.py": "a48622568ae8a727ef00d54a10fa0a6182e95dd2",
        # Live resolution-rule registry blob on IntelX-Server.
        "futuris/core/resolution.py": "91b87568eaa02f61f788b1f113280c2572abe121",
        # Live IntelX notice-series provider blob on IntelX-Server.
        "futuris/core/series_providers.py": "b6e559e52854533223a9c12565f8168e11c92c14",
        # Futuris category registry blob re-read on IntelX-Server; it matches
        # the current main preimage before adding the five missing feeds.
        "futuris/core/intelx_categories.py": "68b9d770580d0d24ca1331728a0d55dc330a912a",
    },
    "IntelX": {
        # Current live blob is the previously deployed and production-verified
        # capability report; future specialist deploys must start from it.
        "intelx/api/v1/health.py": "c923e5cb3cdf084610e57baafbff3dd217bb70bf",
    },
}
PRESERVED_DIRECTORY_NAMES = {
    ".data",
    "data",
    "diary",
    "notes",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
}
PRESERVED_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".log", ".tmp"}


class DeployError(RuntimeError):
    """Raised when a deploy precondition or remote operation fails."""


def _run(command: list[str], *, input_text: str | None = None) -> str:
    result = subprocess.run(
        command,
        input=input_text,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise DeployError(
            f"command failed ({result.returncode}): {command[0]}"
            + (f": {detail[-1200:]}" if detail else "")
        )
    if result.stdout.strip():
        print(result.stdout.rstrip())
    return result.stdout


def _git(root: Path, *args: str) -> str:
    return _run(["git", "-C", str(root), *args]).strip()


def _is_preserved(path: str) -> bool:
    item = PurePosixPath(path)
    if any(part in PRESERVED_DIRECTORY_NAMES for part in item.parts):
        return True
    if item.name == ".env" or item.name.startswith(".env."):
        return True
    return item.suffix.lower() in PRESERVED_SUFFIXES


def collect_agent_files(root: Path, agent: str) -> list[str]:
    """Return only reviewed source deltas, excluding files that hold state."""
    if agent not in TARGETS:
        raise DeployError(f"unsupported AWS agent: {agent}")
    raw = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z", "--", f"{agent}/"],
        check=True,
        capture_output=True,
    ).stdout
    tracked: list[str] = []
    for encoded in raw.split(b"\0"):
        if not encoded:
            continue
        relative = encoded.decode("utf-8")
        if "\n" in relative or "\r" in relative:
            raise DeployError("tracked paths containing line breaks are unsupported")
        if _is_preserved(relative):
            continue
        source = root / relative
        if source.is_symlink():
            raise DeployError(f"refusing to deploy symlink: {relative}")
        if not source.is_file():
            raise DeployError(f"tracked source file is missing: {relative}")
        tracked.append(relative)
    files = [
        relative for relative in tracked
        if Path(relative).relative_to(agent).as_posix() in EXPECTED_PREIMAGES[agent]
    ]
    if not files:
        raise DeployError(f"no reviewed deployable source deltas found for {agent}")
    return files


def _stage_files(root: Path, agent: str, files: list[str], destination: Path) -> None:
    destination.mkdir(parents=True)
    for relative in files:
        source = root / relative
        target = destination / Path(relative).relative_to(agent)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    (destination / ".codex-files").write_text(
        "".join(f"{Path(path).relative_to(agent)}\n" for path in files),
        encoding="utf-8",
    )


def _ssh_base(host: str) -> list[str]:
    return [
        "ssh",
        "-i",
        SSH_KEY,
        *SSH_OPTIONS.split(),
        f"ubuntu@{host}",
    ]


REMOTE_TRANSACTION = r'''from __future__ import annotations
import fcntl
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path, PurePosixPath

agent, revision, stage_arg, unit, port, service, health_evidence_class, health_success_codes_b64, expected_preimages_b64 = sys.argv[1:]
health_success_codes = set(json.loads(base64.b64decode(health_success_codes_b64, validate=True)))
root = Path("/opt/friday_universe") / agent
stage = Path(stage_arg)
expected_stage = Path("/var/tmp") / f"friday-deploy-{revision}" / agent
manifest_path = stage / ".codex-files"
if agent not in {"VyralX", "Futuris", "IntelX"} or not (len(revision) == 40 and all(c in "0123456789abcdef" for c in revision)):
    raise SystemExit("invalid deploy target")
if stage != expected_stage:
    raise SystemExit("invalid staging directory")
if root.is_symlink() or not root.is_dir() or not (root / ".env").is_file():
    raise SystemExit(f"target preflight failed for {agent}: source root or environment file missing")
working = subprocess.run(["systemctl", "show", unit, "--property=WorkingDirectory", "--value"], capture_output=True, text=True, check=True).stdout.strip()
if Path(working) != root:
    raise SystemExit(f"target preflight failed for {agent}: WorkingDirectory does not match")
subprocess.run(["systemctl", "is-active", "--quiet", unit], check=True)
files = manifest_path.read_text(encoding="utf-8").splitlines()
if not files:
    raise SystemExit("empty deploy manifest")
for relative in files:
    rel = PurePosixPath(relative)
    if rel.is_absolute() or ".." in rel.parts or not (stage / rel).is_file():
        raise SystemExit(f"invalid staged path: {relative}")
expected_preimages = json.loads(base64.b64decode(expected_preimages_b64, validate=True))
if set(files) != set(expected_preimages):
    raise SystemExit("staged file set does not match reviewed deployment delta")
for relative, expected in expected_preimages.items():
    current = root / relative
    if expected is None:
        if current.exists() or current.is_symlink():
            raise SystemExit(f"target preimage should be absent for {relative}; refusing deployment")
        continue
    if current.is_symlink() or not current.is_file():
        raise SystemExit(f"target preimage is absent or unsafe for {relative}")
    contents = current.read_bytes()
    digest = hashlib.sha1(b"blob " + str(len(contents)).encode() + b"\0" + contents).hexdigest()
    if digest != expected:
        raise SystemExit(f"target preimage differs for {relative}; refusing deployment")
lock_path = Path("/var/tmp") / f"friday-deploy-{agent}.lock"
lock_handle = lock_path.open("a+")
fcntl.flock(lock_handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
backup_parent = Path("/home/ubuntu/.friday-deploy-backups") / agent
backup_parent.mkdir(parents=True, mode=0o700, exist_ok=True)
os.chmod(backup_parent, 0o700)
backup_root = backup_parent / f"{revision}-{time.time_ns()}"
backup_root.mkdir(mode=0o700)
os.chmod(backup_root, 0o700)
existing, added = [], []
for relative in files:
    current = root
    for part in PurePosixPath(relative).parts:
        current = current / part
        if current.is_symlink():
            raise SystemExit(f"target contains a symlink at managed path: {relative}")
    current = root / relative
    if current.is_file():
        saved = backup_root / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(current, saved)
        existing.append(relative)
    else:
        added.append(relative)
(backup_root / ".codex-existing").write_text("".join(f"{p}\n" for p in existing), encoding="utf-8")
(backup_root / ".codex-added").write_text("".join(f"{p}\n" for p in added), encoding="utf-8")
changed = False
def service_action(action):
    subprocess.run(["sudo", "-n", "systemctl", action, unit], check=True, timeout=45)
def health_probe():
    url = f"http://127.0.0.1:{port}/health"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    last = "no-response"
    for _ in range(12):
        try:
            with opener.open(url, timeout=4) as response:
                code, body = response.status, response.read()
        except urllib.error.HTTPError as exc:
            code, body = exc.code, exc.read()
        except Exception:
            last = "no-response"
            time.sleep(5)
            continue
        valid_json = False
        service_match = False
        capability_report = False
        try:
            payload = json.loads(body)
            valid_json = isinstance(payload, dict)
            service_match = valid_json and payload.get("service") == service
            capability_report = (
                valid_json and payload.get("evidence_class") == health_evidence_class
            )
        except Exception:
            pass
        last = (
            f"http={code};json={valid_json};service_match={service_match};"
            f"capability_report={capability_report}"
        )
        if code in health_success_codes:
            process_ok = (
                health_evidence_class != "process_liveness"
                or (valid_json and payload.get("status") == "ok")
            )
            if service_match and capability_report and process_ok:
                return True, last
        time.sleep(5)
    state = subprocess.run(
        [
            "systemctl", "show", unit,
            "--property=ActiveState,SubState,Result,ExecMainCode,ExecMainStatus,MainPID,NRestarts",
            "--value",
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=5,
    )
    fields = ";".join(state.stdout.splitlines())[:240] or "unit-state-unavailable"
    return False, f"{last};unit={fields}"
def rollback():
    try:
        service_action("stop")
    except Exception:
        pass
    for relative in existing:
        saved, current = backup_root / relative, root / relative
        current.parent.mkdir(parents=True, exist_ok=True)
        temp = current.with_name(current.name + ".codex-rollback")
        shutil.copy2(saved, temp)
        os.replace(temp, current)
    for relative in added:
        current = root / relative
        if current.is_file() and not current.is_symlink():
            current.unlink()
    service_action("start")
try:
    service_action("stop")
    changed = True
    for relative in files:
        source, target = stage / relative, root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        temp = target.with_name(target.name + ".codex-deploy")
        shutil.copy2(source, temp)
        os.replace(temp, target)
    service_action("start")
    healthy, probe_detail = health_probe()
    if not healthy:
        raise RuntimeError(f"post-deploy health probe failed for {agent}: {probe_detail}")
    snapshots = sorted(
        (
            path for path in backup_parent.iterdir()
            if path.is_dir() and re.fullmatch(r"[0-9a-f]{40}-[0-9]+", path.name)
        ),
        key=lambda path: path.stat().st_mtime_ns,
        reverse=True,
    )
    for stale in snapshots[5:]:
        shutil.rmtree(stale)
except Exception as exc:
    if changed:
        try:
            rollback()
        except Exception as rollback_error:
            raise SystemExit(f"deploy failed for {agent}; rollback also failed: {rollback_error}") from exc
    raise SystemExit(f"deploy failed for {agent}; code snapshot retained at {backup_root}: {exc}") from exc
print(f"deployed {agent} revision {revision}; health contract verified; code rollback at {backup_root}")
'''


def deploy_agent(root: Path, agent: str, revision: str) -> None:
    if agent not in TARGETS:
        raise DeployError(f"unsupported AWS agent: {agent}")
    if len(revision) != 40 or any(char not in "0123456789abcdef" for char in revision):
        raise DeployError("revision must be a full 40-character commit SHA")
    if _git(root, "branch", "--show-current") != "main":
        raise DeployError("Oracle Server 2 checkout is not on main")
    if _git(root, "rev-parse", "HEAD") != revision:
        raise DeployError("Oracle Server 2 checkout does not match deploy revision")
    if subprocess.run(
        ["git", "-C", str(root), "diff", "--quiet"], check=False
    ).returncode or subprocess.run(
        ["git", "-C", str(root), "diff", "--cached", "--quiet"], check=False
    ).returncode:
        raise DeployError("Oracle Server 2 checkout has tracked modifications")

    target = TARGETS[agent]
    host = target["host"]
    stage_path = f"/var/tmp/friday-deploy-{revision}/{agent}"
    with tempfile.TemporaryDirectory(prefix=f"friday-{agent.lower()}-deploy-") as temporary:
        staged = Path(temporary) / agent
        files = collect_agent_files(root, agent)
        if {Path(path).relative_to(agent).as_posix() for path in files} != set(EXPECTED_PREIMAGES[agent]):
            raise DeployError(f"reviewed deploy delta is incomplete for {agent}")
        _stage_files(root, agent, files, staged)
        stage_parent = str(Path(stage_path).parent)
        _run(_ssh_base(host) + [f"mkdir -m 700 -p {stage_parent} && test ! -e {stage_path} && mkdir -m 700 {stage_path}"])
        rsync_ssh = f"ssh -i {SSH_KEY} {SSH_OPTIONS}"
        _run(
            ["rsync", "-a", "--checksum", "-e", rsync_ssh,
             f"{staged}/", f"ubuntu@{host}:{stage_path}/"]
        )
        try:
            _run(
                _ssh_base(host) + [
                    "python3",
                    "-",
                    agent,
                    revision,
                    stage_path,
                    target["unit"],
                    str(target["port"]),
                    target["service"],
                    target["health_evidence_class"],
                    base64.b64encode(
                        json.dumps(target["health_success_codes"]).encode()
                    ).decode("ascii"),
                    base64.b64encode(
                        json.dumps(EXPECTED_PREIMAGES[agent], sort_keys=True, separators=(",", ":")).encode()
                    ).decode("ascii"),
                ],
                input_text=REMOTE_TRANSACTION,
            )
        finally:
            try:
                _run(_ssh_base(host) + [f"rm -rf -- {stage_path}"])
            except DeployError as exc:
                print(f"warning: remote stage cleanup failed for {agent}: {exc}", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--agent", action="append", choices=sorted(TARGETS), required=True)
    parser.add_argument("--repo-root", type=Path, default=REPOSITORY_ROOT)
    args = parser.parse_args()
    failures = []
    for agent in dict.fromkeys(args.agent):
        try:
            deploy_agent(args.repo_root, agent, args.revision)
        except DeployError as exc:
            failures.append(agent)
            print(f"AWS specialist deploy refused for {agent}: {exc}", file=sys.stderr)
    if failures:
        print(f"AWS specialist deploy incomplete: failed targets {', '.join(failures)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
