#!/usr/bin/env python3
"""Worker-run dispatch channel for FRIDAY Universe collaboration.

TASK-P22-383. The channel is a structured GitHub hub-comment protocol:
a coordinator (or a worker acting on a coordinator assignment) posts a
dispatch packet, the addressed worker acknowledges it, executes the
bounded leg, and posts a completion acknowledgement with evidence and
the five states. This script renders packets, parses them back out of
GitHub comment JSON, and validates that a dispatch trace is complete.

The protocol exists because claimed implementation tasks stalled when
the only scheduled run left for a worker was a check-only self-check:
the work-request cycle is cancelled while a task is claimed, so no
implementation-capable run was ever dispatched. A dispatch packet makes
the implementation leg explicit, addressed, and traceable on the hub.

Stdlib only. No network access: callers fetch hub comments through the
sanctioned GitHub connector and pass the JSON in.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DISPATCH_MARKER = "FRIDAY-WORKER-DISPATCH v1"
ACK_MARKER = "FRIDAY-WORKER-DISPATCH-ACK v1"

RUN_KINDS = {"implementation", "live_proof", "verification", "repair"}
ACK_STATUSES = {"accepted", "blocked", "completed"}
FIVE_STATES = ("implemented", "tested", "merged", "deployed", "production_verified")
STATE_VALUES = {"YES", "NO", "PARTIAL", "N/A"}
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")


class DispatchError(ValueError):
    """Raised when a packet or trace fails validation."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise DispatchError(message)


def _require_str(data: dict[str, Any], field: str) -> str:
    value = data.get(field)
    _require(isinstance(value, str) and bool(value.strip()),
             f"{field} must be a non-empty string")
    return value


def _require_str_list(data: dict[str, Any], field: str, *, allow_empty: bool = False) -> list[str]:
    value = data.get(field)
    _require(isinstance(value, list), f"{field} must be a list")
    _require(all(isinstance(item, str) and item.strip() for item in value),
             f"{field} must contain only non-empty strings")
    if not allow_empty:
        _require(bool(value), f"{field} must not be empty")
    return value


def validate_dispatch(packet: dict[str, Any]) -> dict[str, Any]:
    """Validate a dispatch packet and return it unchanged."""
    _require(isinstance(packet, dict), "dispatch packet must be a JSON object")
    _require_str(packet, "dispatch_id")
    _require_str(packet, "task_id")
    _require_str(packet, "worker")
    _require_str(packet, "objective")
    _require_str(packet, "issued_by")
    _require_str(packet, "authority")
    run_kind = _require_str(packet, "run_kind")
    _require(run_kind in RUN_KINDS,
             f"run_kind must be one of {sorted(RUN_KINDS)}")
    _require_str_list(packet, "acceptance")
    _require_str_list(packet, "constraints", allow_empty=True)
    base_sha = _require_str(packet, "base_sha")
    _require(bool(SHA40_RE.match(base_sha)),
             "base_sha must be a full 40-character commit SHA")
    _require_str(packet, "branch")
    return packet


def validate_ack(ack: dict[str, Any]) -> dict[str, Any]:
    """Validate an acknowledgement packet and return it unchanged."""
    _require(isinstance(ack, dict), "ack packet must be a JSON object")
    _require_str(ack, "dispatch_id")
    _require_str(ack, "worker")
    status = _require_str(ack, "status")
    _require(status in ACK_STATUSES,
             f"status must be one of {sorted(ACK_STATUSES)}")
    _require_str_list(ack, "evidence", allow_empty=(status == "accepted"))
    if status == "completed":
        states = ack.get("five_states")
        _require(isinstance(states, dict),
                 "completed ack must carry five_states")
        for key in FIVE_STATES:
            _require(states.get(key) in STATE_VALUES,
                     f"five_states.{key} must be one of {sorted(STATE_VALUES)}")
    return ack


def render_packet(kind: str, data: dict[str, Any]) -> str:
    """Render a validated packet as a hub-comment markdown block."""
    if kind == "dispatch":
        validate_dispatch(data)
        marker = DISPATCH_MARKER
        title = f"Worker-run dispatch — {data['task_id']} → {data['worker']}"
    elif kind == "ack":
        validate_ack(data)
        marker = ACK_MARKER
        title = f"Worker-run dispatch ack — {data['dispatch_id']} ({data['status']})"
    else:
        raise DispatchError(f"unknown packet kind: {kind}")
    body = json.dumps(data, indent=2, sort_keys=True)
    return f"**{title}**\n\n{marker}\n\n```json\n{body}\n```\n"


def extract_packets(text: str) -> list[dict[str, Any]]:
    """Extract dispatch/ack packets from one comment body.

    Returns a list of {"kind": ..., "data": {...}} entries. Malformed
    JSON after a marker raises DispatchError: a packet that cannot be
    parsed must fail loudly, never be silently skipped.
    """
    packets: list[dict[str, Any]] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        kind = None
        if line == DISPATCH_MARKER:
            kind = "dispatch"
        elif line == ACK_MARKER:
            kind = "ack"
        if kind is None:
            index += 1
            continue
        # Find the fenced JSON block that follows the marker.
        cursor = index + 1
        while cursor < len(lines) and lines[cursor].strip() != "```json":
            cursor += 1
        _require(cursor < len(lines),
                 f"{kind} marker at line {index + 1} has no JSON block")
        cursor += 1
        block: list[str] = []
        while cursor < len(lines) and lines[cursor].strip() != "```":
            block.append(lines[cursor])
            cursor += 1
        _require(cursor < len(lines),
                 f"{kind} JSON block at line {index + 1} is unterminated")
        try:
            data = json.loads("\n".join(block))
        except json.JSONDecodeError as exc:
            raise DispatchError(f"{kind} packet JSON is invalid: {exc}") from exc
        if kind == "dispatch":
            validate_dispatch(data)
        else:
            validate_ack(data)
        packets.append({"kind": kind, "data": data})
        index = cursor + 1
    return packets


def parse_comments(comments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parse every packet in a GitHub comments array, in comment order."""
    parsed: list[dict[str, Any]] = []
    for comment in comments:
        body = comment.get("body") or ""
        for packet in extract_packets(body):
            parsed.append({
                "comment_id": comment.get("id"),
                "created_at": comment.get("created_at"),
                "kind": packet["kind"],
                "data": packet["data"],
            })
    return parsed


def validate_trace(
    comments: list[dict[str, Any]],
    dispatch_id: str,
    facts: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate one dispatch trace end to end.

    A complete trace is: exactly one dispatch packet, an accepted ack
    and a completed ack from the addressed worker (in that order, after
    the dispatch), and — when facts are supplied — a claim comment and
    branch facts that match the packet. Returns a report dict; the
    trace passes only when every check passes.
    """
    facts = facts or {}
    packets = parse_comments(comments)
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    dispatches = [p for p in packets
                  if p["kind"] == "dispatch" and p["data"]["dispatch_id"] == dispatch_id]
    check("single_dispatch", len(dispatches) == 1,
          f"{len(dispatches)} dispatch packet(s) for {dispatch_id}")
    if len(dispatches) != 1:
        return {"dispatch_id": dispatch_id, "pass": False, "checks": checks}
    dispatch = dispatches[0]
    worker = dispatch["data"]["worker"]
    task_id = dispatch["data"]["task_id"]

    acks = [p for p in packets
            if p["kind"] == "ack" and p["data"]["dispatch_id"] == dispatch_id]
    accepted = [a for a in acks
                if a["data"]["status"] == "accepted" and a["data"]["worker"] == worker]
    completed = [a for a in acks
                 if a["data"]["status"] == "completed" and a["data"]["worker"] == worker]
    wrong_worker = [a for a in acks if a["data"]["worker"] != worker]
    check("accepted_ack", bool(accepted),
          f"{len(accepted)} accepted ack(s) from {worker}")
    check("completed_ack", bool(completed),
          f"{len(completed)} completed ack(s) from {worker}")
    check("no_wrong_worker_ack", not wrong_worker,
          f"{len(wrong_worker)} ack(s) from a worker other than {worker}")
    if accepted and completed:
        ordered = (dispatch["comment_id"] < accepted[0]["comment_id"]
                   < completed[-1]["comment_id"])
        check("trace_order", ordered,
              "dispatch < accepted < completed by comment id")
        evidence = completed[-1]["data"].get("evidence") or []
        check("completion_evidence", bool(evidence),
              f"{len(evidence)} evidence item(s) on the completed ack")

    claim_id = facts.get("claim_comment_id")
    if claim_id is not None:
        claim = next((c for c in comments if c.get("id") == claim_id), None)
        ok = bool(claim) and task_id in (claim.get("body") or "")
        check("claim_comment", ok,
              f"claim comment {claim_id} names {task_id}" if ok
              else f"claim comment {claim_id} missing or does not name {task_id}")
    if facts.get("branch") is not None:
        check("branch_match", facts["branch"] == dispatch["data"]["branch"],
              f"branch {facts['branch']} vs packet {dispatch['data']['branch']}")
    if facts.get("base_sha") is not None:
        check("base_match", facts["base_sha"] == dispatch["data"]["base_sha"],
              f"base {facts['base_sha']} vs packet {dispatch['data']['base_sha']}")

    return {
        "dispatch_id": dispatch_id,
        "task_id": task_id,
        "worker": worker,
        "pass": all(c["ok"] for c in checks),
        "checks": checks,
    }


def _load_json(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    render = sub.add_parser("render", help="render a packet as hub markdown")
    render.add_argument("--kind", choices=["dispatch", "ack"], required=True)
    render.add_argument("--input", required=True, help="packet JSON file")

    parse = sub.add_parser("parse", help="parse packets from comments JSON")
    parse.add_argument("--comments", required=True, help="GitHub comments JSON file")

    trace = sub.add_parser("validate-trace", help="validate one dispatch trace")
    trace.add_argument("--comments", required=True, help="GitHub comments JSON file")
    trace.add_argument("--dispatch-id", required=True)
    trace.add_argument("--facts", help="optional facts JSON (claim/branch/base)")

    args = parser.parse_args(argv)
    try:
        if args.command == "render":
            print(render_packet(args.kind, _load_json(args.input)), end="")
            return 0
        comments = _load_json(args.comments)
        if args.command == "parse":
            print(json.dumps(parse_comments(comments), indent=2, sort_keys=True))
            return 0
        facts = _load_json(args.facts) if args.facts else None
        report = validate_trace(comments, args.dispatch_id, facts)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["pass"] else 1
    except DispatchError as exc:
        print(f"DISPATCH ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
