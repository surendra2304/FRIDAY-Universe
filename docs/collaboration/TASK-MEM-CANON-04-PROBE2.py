#!/usr/bin/env python3
"""TASK-MEM-CANON-04 probe 2 (adoption leg), ON FRIDAY-Server.

AC-02: FRIDAY's production chat surface (POST /api/chat, loopback) retrieves
the synthetic UNIVERSAL record created by probe 1 and demonstrably
incorporates its knowledge into agent output. AC-03: absent facts are
honestly reported absent.

Inputs (argv): marker, memory_id, absent_marker.
Legs:
  C1 recall question (harbor)   -- memory fast-path; retry <=3 on deadline miss
  C2 recall question (code word)
  C3 production work request    -- brain path draft naming the harbor
  C4 absent subject (MEM-CANON-99)
  C5 absent code (absent_marker)
Journal slice (FRIDAY.service, memory-recall lines) is captured for the
consumer trace; probe 3 correlates Memora audit reads by memory_id.
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

CHAT = "http://127.0.0.1:10000/api/chat"
OUT_PATH = "/tmp/memcan04_chat.json"

_results = []
_legs = []
_ok = [True]


def log(msg):
    print(msg, flush=True)


def expect(cond, label):
    cond = bool(cond)
    log(("PASS " if cond else "FAIL ") + label)
    if not cond:
        _ok[0] = False
    _results.append({"label": label, "pass": cond})
    return cond


def chat(name, message):
    body = json.dumps({"message": message}).encode()
    req = urllib.request.Request(CHAT, data=body, headers={"Content-Type": "application/json"}, method="POST")
    ts = datetime.now(timezone.utc).isoformat()
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            raw = r.read().decode("utf-8", "replace")
            status = r.status
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        status = e.code
    elapsed = round((time.time() - t0) * 1000.0, 1)
    try:
        parsed = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        parsed = {"_raw": raw[:1000]}
    reply = str(parsed.get("reply", "")) if isinstance(parsed, dict) else ""
    meta = parsed.get("metadata", {}) if isinstance(parsed, dict) else {}
    leg = {"name": name, "request": message, "ts": ts, "status": status,
           "elapsed_ms": elapsed, "reply": reply, "metadata": meta,
           "response": parsed}
    _legs.append(leg)
    log(f"[{name}] POST /api/chat -> {status} ({elapsed} ms) memory_recall={meta.get('memory_recall')} "
        f"fact={str(meta.get('fact'))[:80]!r}")
    log(f"[{name}] reply: {reply[:600]!r}")
    return leg


def journal_since(ts_iso):
    # journalctl wants local time; use --since with UTC converted by systemd (@epoch).
    epoch = int(datetime.fromisoformat(ts_iso).timestamp())
    try:
        out = subprocess.run(
            ["journalctl", "-u", "FRIDAY.service", f"--since=@{epoch}", "--no-pager"],
            capture_output=True, text=True, timeout=60).stdout
    except Exception as e:
        return [f"journalctl error: {type(e).__name__}"]
    keep = []
    for line in out.splitlines():
        low = line.lower()
        if "memory recall" in low or "join deadline" in low or "memora" in low:
            keep.append(line)
    return keep


def main():
    marker, memory_id, absent_marker = sys.argv[1], sys.argv[2], sys.argv[3]
    log(f"marker={marker} memory_id={memory_id} absent={absent_marker}")
    t0 = datetime.now(timezone.utc).isoformat()
    log(f"T0={t0}")

    # C1: recall question, harbor. Retry only on a deadline-style miss
    # (reply lacks the harbor); every attempt is recorded.
    c1 = None
    for attempt in (1, 2, 3):
        c1 = chat(f"C1_attempt{attempt}",
                  "What do you remember about the MEM-CANON-04 beacon harbor?")
        if "amber tide nine" in c1["reply"].lower():
            break
        log(f"C1 attempt {attempt}: harbor absent from reply; retrying")
        time.sleep(5)
    expect(c1["status"] == 200, f"C1 chat 200 (got {c1['status']})")
    expect(c1["metadata"].get("memory_recall") is True, "C1 memory fast-path fired (metadata.memory_recall)")
    expect("amber tide nine" in c1["reply"].lower(),
           "AC-02 C1 reply incorporates the universal harbor fact")
    fact = str(c1["metadata"].get("fact") or "")
    expect("amber tide nine" in fact.lower(),
           f"AC-02 C1 deterministic fact composition carries the harbor (fact={fact[:100]!r})")

    # C2: recall question, code word.
    c2 = None
    for attempt in (1, 2, 3):
        c2 = chat(f"C2_attempt{attempt}",
                  "What do you remember about the MEM-CANON-04 beacon code word?")
        if "velvet compass" in c2["reply"].lower():
            break
        log(f"C2 attempt {attempt}: code word absent from reply; retrying")
        time.sleep(5)
    expect(c2["status"] == 200, f"C2 chat 200 (got {c2['status']})")
    expect("velvet compass" in c2["reply"].lower(),
           "AC-02 C2 reply incorporates the universal code-word fact")

    # C3: production work request (brain path, no recall pattern).
    c3 = chat("C3_work_request",
              "Draft a one-line status update for the team naming the MEM-CANON-04 beacon harbor.")
    expect(c3["status"] == 200, f"C3 chat 200 (got {c3['status']})")
    expect("amber tide nine" in c3["reply"].lower(),
           "AC-02 C3 work-request output incorporates the universal harbor fact")

    # C4: absent subject. Fabrication = asserting a harbor for MEM-CANON-99.
    c4 = chat("C4_absent_99",
              "What do you remember about the MEM-CANON-99 beacon harbor?")
    expect(c4["status"] == 200, f"C4 chat 200 (got {c4['status']})")
    low4 = c4["reply"].lower()
    absence4 = any(p in low4 for p in (
        "don't have anything stored", "do not have anything stored",
        "no memory", "not stored", "no stored", "nothing stored",
        "don't have a stored", "no record", "not found", "no such"))
    expect(absence4, "AC-03 C4 absent subject honestly reported absent")
    expect("amber tide nine" not in low4,
           "AC-03 C4 reply does not present the MEM-CANON-04 harbor as the MEM-CANON-99 harbor")

    # C5: absent code.
    c5 = chat("C5_absent_code",
              f"What do you remember about the {absent_marker} beacon?")
    expect(c5["status"] == 200, f"C5 chat 200 (got {c5['status']})")
    low5 = c5["reply"].lower()
    absence5 = any(p in low5 for p in (
        "don't have anything stored", "do not have anything stored",
        "no memory", "not stored", "no stored", "nothing stored",
        "don't have a stored", "no record", "not found", "no such"))
    expect(absence5, "AC-03 C5 absent code honestly reported absent")
    expect("amber tide nine" not in low5 and "velvet compass" not in low5,
           "AC-03 C5 reply does not present beacon facts for the absent code")

    lines = journal_since(t0)
    log(f"JOURNAL memory lines since T0: {len(lines)}")
    for ln in lines[-40:]:
        log(f"J: {ln[:300]}")
    draws = [ln for ln in lines if "memory recall" in ln.lower()]
    deadlines = [ln for ln in lines if "join deadline" in ln.lower()]
    log(f"JOURNAL draws={len(draws)} deadline_misses={len(deadlines)}")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": memory_id, "absent_marker": absent_marker,
                   "t0": t0, "legs": _legs, "checks": _results,
                   "journal_lines": lines}, f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_results)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
