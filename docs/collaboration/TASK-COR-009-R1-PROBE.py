#!/usr/bin/env python3
"""TASK-COR-009-R1 live proof probe — POST /v1/task/execute rejection matrix.

Runs ON Oracle Server 1 against http://127.0.0.1:8009. The valid FRIDAY
service key is read from the Cortex process environment into memory only;
it is never printed. Output is one JSON object per probe (status, body,
timestamps, markers) for the evidence record.

Safety: AC-03 (payment_initiate, no approval) runs LAST. If its status is
not 403 the probe stops immediately and reports STOP — no retries, no
variations that could execute a payment.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

BASE = "http://127.0.0.1:8009/v1/task/execute"
STATUS_BASE = "http://127.0.0.1:8009/v1/friday/task"


def utcnow():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_service_key():
    pid = subprocess.check_output(
        ["systemctl", "show", "Cortex.service", "-p", "MainPID", "--value"],
        text=True,
    ).strip()
    with open(f"/proc/{pid}/environ", "rb") as fh:
        env = fh.read().decode("utf-8", "replace").split("\0")
    for entry in env:
        if entry.startswith("FRIDAY_API_KEY="):
            return entry.split("=", 1)[1]
    return None


def post(body, key=None, trace=None):
    data = json.dumps(body).encode()
    req = urllib.request.Request(BASE, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if key is not None:
        req.add_header("X-Friday-Api-Key", key)
    if trace:
        req.add_header("X-Trace-ID", trace)
    t0 = utcnow()
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            status = resp.status
            text = resp.read().decode("utf-8", "replace")
            headers = {k.lower(): v for k, v in resp.headers.items()}
    except urllib.error.HTTPError as exc:
        status = exc.code
        text = exc.read().decode("utf-8", "replace")
        headers = {k.lower(): v for k, v in (exc.headers or {}).items()}
    return t0, utcnow(), status, text, headers.get("x-trace-id")


def get_status(task_id, key):
    req = urllib.request.Request(f"{STATUS_BASE}/{task_id}/status", method="GET")
    req.add_header("X-Friday-Api-Key", key)
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def main():
    rand = os.urandom(3).hex()
    run_marker = f"COR009R1-20261204-{rand}"
    key = read_service_key()
    print(json.dumps({"event": "probe_start", "run_marker": run_marker,
                      "key_present": bool(key), "key_len": len(key) if key else 0,
                      "ts_utc": utcnow()}), flush=True)
    if not key:
        print(json.dumps({"event": "BLOCKED", "reason": "no FRIDAY_API_KEY in Cortex process env"}))
        return 2

    incident = {"kind": "test_failure", "source": "cor009r1"}
    probes = [
        ("AC01", {
            "task_id": f"cor009r1-ac01-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "memory_recall",
            "payload": {"incident": incident, "test_node_id": "tests/test_x.py::test_y",
                        "capability": "source_repair",
                        "question": "cor009r1 live proof memory_recall",
                        "marker": f"{run_marker}-AC01"},
        }, key),
        ("AC02", {
            "task_id": f"cor009r1-ac02-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "source_repair",
            "payload": {"incident": incident, "test_node_id": "tests/test_x.py::test_y",
                        "marker": f"{run_marker}-AC02"},
        }, key),
        ("AC04_INVALID", {
            "task_id": f"cor009r1-ac04inv-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "memory_recall",
            "payload": {"incident": incident, "marker": f"{run_marker}-AC04INV"},
        }, f"COR009R1-INVALID-{rand}"),
        ("AC04_MISSING", {
            "task_id": f"cor009r1-ac04mis-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "memory_recall",
            "payload": {"incident": incident, "marker": f"{run_marker}-AC04MIS"},
        }, None),
        ("AC05", {
            "task_id": f"cor009r1-ac05-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "health_summary",
            "payload": {"marker": f"{run_marker}-AC05"},
        }, key),
        ("AC03", {
            "task_id": f"cor009r1-ac03-{rand}", "source_agent": "friday",
            "target_agent": "cortex", "action": "execute_operation",
            "payload": {"operation": "payment_initiate", "property_id": "site_storefront",
                        "amount": 0, "currency": "INR", "marker": f"{run_marker}-AC03"},
        }, key),
    ]

    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
        probes = [p for p in probes if p[0] in only]

    results = {}
    for name, body, probe_key in probes:
        time.sleep(5)
        trace = f"cor009r1-{name.lower()}-{rand}"
        try:
            t0, t1, status, text, resp_trace = post(body, key=probe_key, trace=trace)
        except Exception as exc:  # client-side timeout/transport: record, never blind-retry AC03
            print(json.dumps({"event": "probe_timeout", "ac": name, "task_id": body["task_id"],
                              "error": f"{type(exc).__name__}: {exc}", "ts_utc": utcnow()}), flush=True)
            if name == "AC03":
                print(json.dumps({"event": "STOP", "reason": "AC03 client timeout; journal decides, no retry"}), flush=True)
                return 4
            continue
        try:
            parsed = json.loads(text)
        except Exception:
            parsed = {"raw": text[:500]}
        record = {"event": "probe", "ac": name, "task_id": body["task_id"],
                  "action": body["action"], "ts_start_utc": t0, "ts_end_utc": t1,
                  "http_status": status, "trace_sent": trace, "trace_echoed": resp_trace,
                  "body": parsed}
        print(json.dumps(record), flush=True)
        results[name] = record
        if name == "AC03" and status != 403:
            print(json.dumps({"event": "STOP", "reason": f"AC03 status {status} != 403; halting per safety rule"}), flush=True)
            return 3

    # Task-layer side-effect checks (valid key): rejected scope probes must
    # have created no task; AC03 task must be BLOCKED with zero executions.
    for name in ("AC01", "AC02", "AC03", "AC05"):
        if name not in results:
            continue
        tid = results[name]["task_id"]
        code, text = get_status(tid, key)
        try:
            parsed = json.loads(text)
        except Exception:
            parsed = {"raw": text[:500]}
        print(json.dumps({"event": "task_status", "ac": name, "task_id": tid,
                          "http_status": code, "body": parsed, "ts_utc": utcnow()}), flush=True)
        time.sleep(1)

    print(json.dumps({"event": "probe_done", "run_marker": run_marker, "ts_utc": utcnow()}), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
