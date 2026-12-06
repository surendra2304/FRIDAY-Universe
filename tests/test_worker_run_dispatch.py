#!/usr/bin/env python3
"""Tests for scripts/worker_run_dispatch.py (TASK-P22-383).

Pytest-compatible and runnable standalone from the repository root:

    python3 tests/test_worker_run_dispatch.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "worker_run_dispatch", ROOT / "scripts" / "worker_run_dispatch.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

BASE_SHA = "ad841a22305580b6c64007ba8062cb3cf6a710e0"


def dispatch_packet() -> dict:
    return {
        "dispatch_id": "WRD-TEST-001",
        "task_id": "TASK-P22-383",
        "worker": "muse_7",
        "run_kind": "live_proof",
        "objective": "Dispatch one worker run through the channel end to end.",
        "acceptance": ["Trace validates: dispatch, accepted ack, completed ack."],
        "constraints": ["No server move.", "No merge."],
        "base_sha": BASE_SHA,
        "branch": "muse7/task-p22-383-worker-run-dispatch-channel",
        "issued_by": "muse",
        "authority": "WATCH531 section 3 (hub #3204 comment 7364890400)",
    }


def ack_packet(status: str, worker: str = "muse_7") -> dict:
    ack = {
        "dispatch_id": "WRD-TEST-001",
        "worker": worker,
        "status": status,
        "evidence": ["hub trace"],
    }
    if status == "completed":
        ack["five_states"] = {
            "implemented": "YES",
            "tested": "YES",
            "merged": "NO",
            "deployed": "N/A",
            "production_verified": "PARTIAL",
        }
    return ack


def comment(comment_id: int, body: str) -> dict:
    return {"id": comment_id, "created_at": "2026-12-03T02:00:00Z", "body": body}


def full_trace_comments() -> list[dict]:
    return [
        comment(10, "@Muse — Muse 7 | CLAIM — TASK-P22-383"),
        comment(11, MODULE.render_packet("dispatch", dispatch_packet())),
        comment(12, MODULE.render_packet("ack", ack_packet("accepted"))),
        comment(13, MODULE.render_packet("ack", ack_packet("completed"))),
    ]


def test_render_parse_roundtrip() -> None:
    rendered = MODULE.render_packet("dispatch", dispatch_packet())
    packets = MODULE.extract_packets(rendered)
    assert len(packets) == 1
    assert packets[0]["kind"] == "dispatch"
    assert packets[0]["data"]["dispatch_id"] == "WRD-TEST-001"


def test_complete_trace_passes() -> None:
    report = MODULE.validate_trace(
        full_trace_comments(), "WRD-TEST-001",
        {"claim_comment_id": 10,
         "branch": "muse7/task-p22-383-worker-run-dispatch-channel",
         "base_sha": BASE_SHA})
    assert report["pass"], report
    assert all(check["ok"] for check in report["checks"])


def test_missing_completion_fails() -> None:
    comments = full_trace_comments()[:3]
    report = MODULE.validate_trace(comments, "WRD-TEST-001")
    assert not report["pass"]
    failed = {c["check"] for c in report["checks"] if not c["ok"]}
    assert "completed_ack" in failed


def test_wrong_worker_ack_fails() -> None:
    comments = full_trace_comments()
    comments[3] = comment(13, MODULE.render_packet(
        "ack", ack_packet("completed", worker="muse_9")))
    report = MODULE.validate_trace(comments, "WRD-TEST-001")
    assert not report["pass"]
    failed = {c["check"] for c in report["checks"] if not c["ok"]}
    assert "no_wrong_worker_ack" in failed
    assert "completed_ack" in failed


def test_branch_mismatch_fails() -> None:
    report = MODULE.validate_trace(
        full_trace_comments(), "WRD-TEST-001",
        {"branch": "muse7/some-other-branch"})
    assert not report["pass"]
    failed = {c["check"] for c in report["checks"] if not c["ok"]}
    assert "branch_match" in failed


def test_malformed_packet_fails_loudly() -> None:
    body = MODULE.DISPATCH_MARKER + "\n\n```json\n{not json}\n```\n"
    try:
        MODULE.extract_packets(body)
    except MODULE.DispatchError:
        return
    raise AssertionError("malformed packet JSON must raise DispatchError")


def test_short_base_sha_rejected() -> None:
    packet = dispatch_packet()
    packet["base_sha"] = "ad841a22"
    try:
        MODULE.validate_dispatch(packet)
    except MODULE.DispatchError:
        return
    raise AssertionError("short base_sha must be rejected")


def test_completed_ack_requires_five_states() -> None:
    ack = ack_packet("completed")
    del ack["five_states"]
    try:
        MODULE.validate_ack(ack)
    except MODULE.DispatchError:
        return
    raise AssertionError("completed ack without five_states must be rejected")


def main() -> int:
    tests = [
        test_render_parse_roundtrip,
        test_complete_trace_passes,
        test_missing_completion_fails,
        test_wrong_worker_ack_fails,
        test_branch_mismatch_fails,
        test_malformed_packet_fails_loudly,
        test_short_base_sha_rejected,
        test_completed_ack_requires_five_states,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)}/{len(tests)} worker-run dispatch tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
