"""TASK-PRB-001 shared probe runner contract tests.

Runner: probes/lib/probe-runner.sh. Stdout is exactly one JSON object;
exit codes 0 PASS / 1 FAIL / 2 BLOCKED / 3 CONTRACT_FAIL.
"""
import hashlib
import json
import os
import subprocess
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(REPO, "probes", "lib", "probe-runner.sh")


def write_probe(tmp_path, body, name="probe.sh"):
    path = tmp_path / name
    path.write_text("#!/usr/bin/env bash\n" + body)
    path.chmod(0o755)
    return str(path)


def run_runner(tmp_path, probe, extra=(), fingerprint=True):
    state = tmp_path / "state"
    state.mkdir(exist_ok=True)
    (state / "marker.txt").write_text("stable")
    args = ["bash", RUNNER, "--task-id", "TASK-PRB-001",
            "--target-host", "test-host"]
    if fingerprint:
        args += ["--fingerprint-path", str(state)]
    args += list(extra) + ["--", probe]
    proc = subprocess.run(args, capture_output=True, text=True, timeout=60)
    lines = [ln for ln in proc.stdout.splitlines() if ln.strip()]
    assert len(lines) == 1, proc.stdout
    return proc.returncode, json.loads(lines[0])


def test_pass_receipt_fields_and_hashes(tmp_path):
    probe = write_probe(
        tmp_path,
        'echo \'{"name": "health", "pass": true}\'\nexit 0\n')
    fixture = tmp_path / "fixture.json"
    fixture.write_text("{}")
    code, receipt = run_runner(tmp_path, probe,
                               extra=("--fixture", str(fixture)))
    assert code == 0
    assert receipt["verdict"] == "PASS"
    assert receipt["exit_code"] == 0
    assert receipt["task_id"] == "TASK-PRB-001"
    assert receipt["target_host"] == "test-host"
    assert receipt["executed_at_utc"].endswith("Z")
    assert receipt["duration_ms"] >= 0
    assert receipt["probe_sha256"] == hashlib.sha256(
        open(probe, "rb").read()).hexdigest()
    assert receipt["fixture_sha256"] == hashlib.sha256(b"{}").hexdigest()
    assert receipt["read_only_verified"] is True
    assert receipt["assertions"] == [{"name": "health", "pass": True}]


def test_failed_assertion_overrides_probe_exit_zero(tmp_path):
    probe = write_probe(
        tmp_path,
        'echo \'{"name": "health", "pass": false}\'\nexit 0\n')
    code, receipt = run_runner(tmp_path, probe)
    assert code == 1
    assert receipt["verdict"] == "FAIL"


@pytest.mark.parametrize("probe_exit,verdict", [
    (1, "FAIL"), (2, "BLOCKED"), (3, "CONTRACT_FAIL")])
def test_probe_exit_mapping(tmp_path, probe_exit, verdict):
    probe = write_probe(tmp_path, f"exit {probe_exit}\n")
    code, receipt = run_runner(tmp_path, probe)
    assert code == probe_exit
    assert receipt["verdict"] == verdict


def test_unexpected_probe_exit_is_contract_fail(tmp_path):
    probe = write_probe(tmp_path, "exit 7\n")
    code, receipt = run_runner(tmp_path, probe)
    assert code == 3
    assert receipt["verdict"] == "CONTRACT_FAIL"
    assert receipt["reason"] == "unexpected_probe_exit"


def test_invalid_probe_json_is_contract_fail(tmp_path):
    probe = write_probe(tmp_path, "echo not-json\nexit 0\n")
    code, receipt = run_runner(tmp_path, probe)
    assert code == 3
    assert receipt["reason"] == "invalid_probe_json"


def test_state_mutation_is_contract_fail_overriding_pass(tmp_path):
    state = tmp_path / "state"
    probe = write_probe(
        tmp_path,
        f'echo changed > "{state}/marker.txt"\n'
        'echo \'{"name": "health", "pass": true}\'\nexit 0\n')
    code, receipt = run_runner(tmp_path, probe)
    assert code == 3
    assert receipt["verdict"] == "CONTRACT_FAIL"
    assert receipt["reason"] == "state_mutation_detected"
    assert receipt["read_only_verified"] is False


def test_missing_fixture_blocked_with_null_hash(tmp_path):
    probe = write_probe(tmp_path, "exit 0\n")
    code, receipt = run_runner(
        tmp_path, probe,
        extra=("--fixture", str(tmp_path / "absent.json")))
    assert code == 2
    assert receipt["verdict"] == "BLOCKED"
    assert receipt["fixture_sha256"] is None


def test_no_fingerprint_coverage_blocked_never_true(tmp_path):
    probe = write_probe(tmp_path, "exit 0\n")
    code, receipt = run_runner(tmp_path, probe, fingerprint=False)
    assert code == 2
    assert receipt["verdict"] == "BLOCKED"
    assert receipt["read_only_verified"] is False
    assert receipt["reason"] == "fingerprint_coverage_incomplete"


def test_timeout_blocked_timeout_exceeded(tmp_path):
    probe = write_probe(tmp_path, "sleep 5\nexit 0\n")
    code, receipt = run_runner(tmp_path, probe,
                               extra=("--timeout", "0.2"))
    assert code == 2
    assert receipt["verdict"] == "BLOCKED"
    assert receipt["reason"] == "timeout_exceeded"


@pytest.mark.parametrize("bad_timeout",
                         ["inf", "-inf", "nan", "1e400", "0", "-1", "3601"])
def test_invalid_timeout_blocked_with_receipt(tmp_path, bad_timeout):
    probe = write_probe(tmp_path, "exit 0\n")
    code, receipt = run_runner(tmp_path, probe,
                               extra=("--timeout", bad_timeout))
    assert code == 2
    assert receipt["verdict"] == "BLOCKED"
    assert receipt["reason"] == "invalid_timeout"


def test_timeout_partial_json_is_timeout_not_invalid_json(tmp_path):
    probe = write_probe(tmp_path, "echo '{\"name\": \"hea'\nsleep 5\n")
    code, receipt = run_runner(tmp_path, probe,
                               extra=("--timeout", "0.2"))
    assert code == 2
    assert receipt["verdict"] == "BLOCKED"
    assert receipt["reason"] == "timeout_exceeded"


def test_empty_subdir_creation_is_mutation(tmp_path):
    state = tmp_path / "state"
    probe = write_probe(tmp_path, f'mkdir "{state}/newdir"\nexit 0\n')
    code, receipt = run_runner(tmp_path, probe)
    assert code == 3
    assert receipt["reason"] == "state_mutation_detected"


def test_chmod_under_fingerprint_path_is_mutation(tmp_path):
    state = tmp_path / "state"
    probe = write_probe(
        tmp_path, f'chmod 600 "{state}/marker.txt"\nexit 0\n')
    code, receipt = run_runner(tmp_path, probe)
    assert code == 3
    assert receipt["reason"] == "state_mutation_detected"


def test_missing_probe_blocked(tmp_path):
    code, receipt = run_runner(tmp_path, str(tmp_path / "absent.sh"))
    assert code == 2
    assert receipt["probe_sha256"] is None


def test_probe_stderr_not_in_receipt(tmp_path):
    probe = write_probe(
        tmp_path,
        'echo secret-shaped-noise >&2\n'
        'echo \'{"name": "health", "pass": true}\'\nexit 0\n')
    code, receipt = run_runner(tmp_path, probe)
    assert code == 0
    assert "secret-shaped-noise" not in json.dumps(receipt)
    assert receipt["stderr_bytes"] > 0


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
