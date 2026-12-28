#!/usr/bin/env bash
# TASK-PRB-001 — shared probe runner (probe-as-code) for the VER-TTL suite.
#
# Single shared execution path for committed probes/<TASK-ID>.sh scripts.
# Contract (gated record, UNIVERSAL_TASKS.yaml TASK-PRB-001):
#   * stdout is exactly one JSON object; nothing else on stdout.
#   * receipt fields: task_id, target_host, verdict, exit_code,
#     executed_at_utc, duration_ms; probe fields: probe_sha256,
#     fixture_sha256, read_only_verified, per-assertion results.
#   * verdict: PASS | FAIL | BLOCKED | CONTRACT_FAIL.
#   * exit codes: 0 PASS, 1 FAIL, 2 BLOCKED, 3 CONTRACT_FAIL.
#     Timeout (120s default, 360s for build probes) -> exit 2 BLOCKED,
#     reason "timeout_exceeded". Any probe exit outside {0,1,2,3}
#     -> exit 3 CONTRACT_FAIL.
#   * read_only_verified is computed by this runner, never probe-supplied:
#     before/after state fingerprints over --fingerprint-path entries;
#     any change -> exit 3 CONTRACT_FAIL (overrides a passing verdict);
#     incomplete fingerprint coverage -> BLOCKED exit 2, never true.
#   * missing/unreadable required fixture -> fixture_sha256 = null AND
#     verdict BLOCKED (exit 2); the runner never hashes a placeholder.
#   * probe-hash changes require fresh independent sign-off (process rule;
#     the runner records probe_sha256 so a change is detectable).
#   * CONTRACT_FAIL enforcement (demotion + audit entry) is owned by
#     VER-TTL-002; this runner only detects and emits. The fingerprint-free
#     MVP boundary never authorises a production flip.
#
# Usage:
#   probe-runner.sh --task-id ID --target-host HOST \
#       [--fixture FILE] [--timeout SECONDS] [--build] \
#       --fingerprint-path PATH [--fingerprint-path PATH ...] \
#       -- PROBE_SCRIPT [ARGS ...]
#
# Probe output protocol: the probe may print one JSON object per line,
# {"name": "...", "pass": true|false}, one per assertion. Any non-JSON
# stdout line is invalid JSON -> CONTRACT_FAIL. A failed assertion with
# probe exit 0 is reported FAIL (exit 1): assertions are evidence, the
# exit code alone never fakes a pass. Probe stderr is captured and only
# its byte count is reported, so probe output cannot leak into receipts.
set -u
exec python3 - "$@" <<'PYEOF'
import hashlib
import json
import math
import os
import signal
import stat
import subprocess
import sys
import time
from datetime import datetime, timezone

VERDICTS = {0: "PASS", 1: "FAIL", 2: "BLOCKED", 3: "CONTRACT_FAIL"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(paths):
    """Hash paths (files, dirs, symlinks) deterministically.

    Returns (digest, complete). complete is False when any entry is
    missing/unreadable, i.e. coverage is incomplete.
    """
    h = hashlib.sha256()
    complete = True
    for root in paths:
        if os.path.islink(root) or os.path.isfile(root):
            entries = [root]
        elif os.path.isdir(root):
            entries = []
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames.sort()
                # Directory entries themselves are fingerprinted (with
                # mode), so empty-subdir creation and chmod are state
                # mutations, not invisible to the digest.
                entries.append(dirpath)
                for name in sorted(filenames):
                    entries.append(os.path.join(dirpath, name))
                for name in dirnames:
                    full = os.path.join(dirpath, name)
                    if os.path.islink(full):
                        entries.append(full)
        else:
            complete = False
            h.update(b"missing\0" + root.encode() + b"\0")
            continue
        for entry in entries:
            try:
                mode = oct(stat.S_IMODE(os.lstat(entry).st_mode)).encode()
                if os.path.islink(entry):
                    h.update(b"link\0" + entry.encode() + b"\0" + mode
                             + b"\0" + os.readlink(entry).encode() + b"\0")
                elif os.path.isdir(entry):
                    h.update(b"dir\0" + entry.encode() + b"\0" + mode
                             + b"\0")
                else:
                    h.update(b"file\0" + entry.encode() + b"\0" + mode
                             + b"\0" + sha256_file(entry).encode() + b"\0")
            except OSError:
                complete = False
                h.update(b"unreadable\0" + entry.encode() + b"\0")
    return h.hexdigest(), complete


def parse_args(argv):
    opts = {"task_id": None, "target_host": None, "fixture": None,
            "timeout": None, "build": False, "fingerprint_paths": []}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--":
            return opts, argv[i + 1:]
        if arg in ("--task-id", "--target-host", "--fixture",
                   "--timeout", "--fingerprint-path"):
            if i + 1 >= len(argv):
                return None, []
            value = argv[i + 1]
            i += 2
            if arg == "--task-id":
                opts["task_id"] = value
            elif arg == "--target-host":
                opts["target_host"] = value
            elif arg == "--fixture":
                opts["fixture"] = value
            elif arg == "--timeout":
                try:
                    opts["timeout"] = float(value)
                except ValueError:
                    return None, []
            else:
                opts["fingerprint_paths"].append(value)
        elif arg == "--build":
            opts["build"] = True
            i += 1
        else:
            return None, []
    return None, []


def main(argv):
    started = time.monotonic()
    executed_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opts, probe_cmd = parse_args(argv)

    receipt = {
        "task_id": (opts or {}).get("task_id"),
        "target_host": (opts or {}).get("target_host"),
        "verdict": "BLOCKED",
        "exit_code": 2,
        "executed_at_utc": executed_at,
        "duration_ms": 0,
        "probe_sha256": None,
        "fixture_sha256": None,
        "read_only_verified": False,
        "assertions": [],
        "reason": None,
    }

    def emit(code, verdict, reason=None):
        receipt["exit_code"] = code
        receipt["verdict"] = verdict
        receipt["reason"] = reason
        receipt["duration_ms"] = int((time.monotonic() - started) * 1000)
        sys.stdout.write(json.dumps(receipt, sort_keys=True) + "\n")
        sys.stdout.flush()
        return code

    if opts is None or not probe_cmd or not opts["task_id"] \
            or not opts["target_host"]:
        return emit(2, "BLOCKED", "invalid_runner_arguments")

    probe_path = probe_cmd[0]
    try:
        receipt["probe_sha256"] = sha256_file(probe_path)
    except OSError:
        return emit(2, "BLOCKED", "probe_missing_or_unreadable")

    if opts["fixture"] is not None:
        try:
            receipt["fixture_sha256"] = sha256_file(opts["fixture"])
        except OSError:
            receipt["fixture_sha256"] = None
            return emit(2, "BLOCKED", "fixture_missing_or_unreadable")

    if not opts["fingerprint_paths"]:
        # Incomplete fingerprint coverage is BLOCKED, never true.
        return emit(2, "BLOCKED", "fingerprint_coverage_incomplete")

    timeout = opts["timeout"]
    if timeout is None:
        timeout = 360.0 if opts["build"] else 120.0
    # Non-finite (inf/nan, incl. overflow spellings like 1e400) or
    # out-of-range timeouts are BLOCKED with a receipt, never a crash
    # with empty stdout.
    if not math.isfinite(timeout) or timeout <= 0 or timeout > 3600.0:
        return emit(2, "BLOCKED", "invalid_timeout")

    before, complete_before = fingerprint(opts["fingerprint_paths"])
    if not complete_before:
        return emit(2, "BLOCKED", "fingerprint_coverage_incomplete")

    env = dict(os.environ)
    if opts["fixture"] is not None:
        env["PROBE_FIXTURE"] = opts["fixture"]
    env["PROBE_TASK_ID"] = opts["task_id"]
    env["PROBE_TARGET_HOST"] = opts["target_host"]

    timed_out = False
    try:
        proc = subprocess.Popen(
            probe_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env=env, start_new_session=True)
    except OSError:
        return emit(2, "BLOCKED", "probe_not_executable")
    try:
        out, err = proc.communicate(timeout=timeout)
        probe_exit = proc.returncode
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            proc.kill()
        out, err = proc.communicate()
        probe_exit = None
    receipt["stderr_bytes"] = len((err or "").encode())

    after, complete_after = fingerprint(opts["fingerprint_paths"])
    mutated = complete_after and after != before
    receipt["read_only_verified"] = bool(
        complete_before and complete_after and not mutated)

    assertions = []
    invalid_json = False
    for line in (out or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            item = json.loads(line)
        except ValueError:
            invalid_json = True
            break
        if not isinstance(item, dict) or "name" not in item \
                or not isinstance(item.get("pass"), bool):
            invalid_json = True
            break
        assertions.append({"name": str(item["name"]),
                           "pass": item["pass"]})
    receipt["assertions"] = assertions

    # CONTRACT_FAIL overrides a passing verdict (state mutation, invalid
    # JSON, or an exit code outside the contract).
    if mutated:
        return emit(3, "CONTRACT_FAIL", "state_mutation_detected")
    if not complete_after:
        return emit(2, "BLOCKED", "fingerprint_coverage_incomplete")
    if timed_out:
        # Partial output on timeout is still a timeout, not invalid JSON.
        return emit(2, "BLOCKED", "timeout_exceeded")
    if invalid_json:
        return emit(3, "CONTRACT_FAIL", "invalid_probe_json")
    if probe_exit not in VERDICTS:
        return emit(3, "CONTRACT_FAIL", "unexpected_probe_exit")
    if probe_exit == 0 and any(not a["pass"] for a in assertions):
        return emit(1, "FAIL", "assertion_failed")
    return emit(probe_exit, VERDICTS[probe_exit])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
PYEOF
