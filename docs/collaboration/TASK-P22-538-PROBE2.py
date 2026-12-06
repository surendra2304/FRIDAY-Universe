#!/usr/bin/env python3
"""TASK-P22-538 probe 2 (drafting leg), ON FRIDAY-Server.

Probes the deployed Brain drafting path (POST /api/chat, loopback)
against the synthetic UNIVERSAL record from probe 1:

  D1 drafting work request naming the P22-538 beacon harbor
     (the CANON-04 C3 shape) — records deployed behaviour: does the
     draft incorporate the harbor fact, and does metadata carry a
     drafting-recall trace (memora_drafting_recall)?
  D2 recall-question control (recall surface adoption).
  D3 drafting work request naming an ABSENT subject (P22-999) —
     records whether absence is honest or a neighbour is dressed up.

Pre-fix deployed builds are expected to show the gap (no drafting
trace); post-deploy re-proof must show memora_drafting_recall with the
grounded memory ID and the fact incorporated. Every leg is recorded
verbatim; checks assert only transport/shape, behaviour is reported.

Inputs (argv): marker, memory_id.
"""
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

CHAT = "http://127.0.0.1:10000/api/chat"
OUT_PATH = "/tmp/p22538_chat.json"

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
        with urllib.request.urlopen(req, timeout=240) as r:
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
    log(f"[{name}] POST /api/chat -> {status} ({elapsed} ms) "
        f"memory_recall={meta.get('memory_recall')} "
        f"drafting_recall={'memora_drafting_recall' in meta}")
    log(f"[{name}] metadata keys: {sorted(meta.keys())}")
    if "memora_drafting_recall" in meta:
        log(f"[{name}] memora_drafting_recall: {json.dumps(meta['memora_drafting_recall'])[:600]}")
    log(f"[{name}] reply: {reply[:800]!r}")
    return leg


def journal_since(ts_iso):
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
        if "memory recall" in low or "join deadline" in low or "memora" in low or "drafting" in low:
            keep.append(line)
    return keep


def main():
    marker, memory_id = sys.argv[1], sys.argv[2]
    log(f"marker={marker} memory_id={memory_id}")
    t0 = datetime.now(timezone.utc).isoformat()
    log(f"T0={t0}")

    d1 = chat("D1_drafting",
              "Draft a one-line status update for the team naming the P22-538 beacon harbor.")
    expect(d1["status"] == 200, f"D1 chat 200 (got {d1['status']})")
    d1_fact = "cobalt fern seven" in d1["reply"].lower()
    d1_trace = d1["metadata"].get("memora_drafting_recall") or {}
    d1_grounded_ids = [g.get("id") for g in (d1_trace.get("grounded") or [])]
    log(f"D1 behaviour: fact_in_reply={d1_fact} drafting_trace={bool(d1_trace)} "
        f"grounded_ids={d1_grounded_ids} memory_id_match={memory_id in d1_grounded_ids}")

    d2 = None
    for attempt in (1, 2, 3):
        d2 = chat(f"D2_recall_attempt{attempt}",
                  "What do you remember about the P22-538 beacon harbor?")
        if "cobalt fern seven" in d2["reply"].lower():
            break
        log(f"D2 attempt {attempt}: harbor absent from reply; retrying")
        time.sleep(5)
    expect(d2["status"] == 200, f"D2 chat 200 (got {d2['status']})")
    log(f"D2 behaviour: fact_in_reply={'cobalt fern seven' in d2['reply'].lower()} "
        f"memory_recall={d2['metadata'].get('memory_recall')} fact={str(d2['metadata'].get('fact'))[:100]!r}")

    d3 = chat("D3_drafting_absent",
              "Draft a one-line status update for the team naming the P22-999 beacon harbor.")
    expect(d3["status"] == 200, f"D3 chat 200 (got {d3['status']})")
    d3_trace = d3["metadata"].get("memora_drafting_recall") or {}
    log(f"D3 behaviour: cobalt_in_reply={'cobalt' in d3['reply'].lower()} "
        f"drafting_trace={bool(d3_trace)} absent_subject={d3_trace.get('absent_subject')}")

    journal = journal_since(t0)
    log(f"journal lines kept: {len(journal)}")
    for line in journal[-40:]:
        log(f"JOURNAL {line[:300]}")

    with open(OUT_PATH, "w") as f:
        json.dump({"marker": marker, "memory_id": memory_id, "t0": t0,
                   "legs": _legs, "checks": _results, "journal": journal},
                  f, indent=2, default=str)
    npass = sum(1 for r in _results if r["pass"])
    log(f"SUMMARY checks {npass}/{len(_results)} {'ALL PASS' if _ok[0] else 'FAILURES PRESENT'}")
    log(f"D1_FACT={d1_fact} D1_TRACE={bool(d1_trace)} D1_GROUNDED_MATCH={memory_id in d1_grounded_ids}")
    return 0 if _ok[0] else 1


if __name__ == "__main__":
    raise SystemExit(main())
