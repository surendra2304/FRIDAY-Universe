# TASK-P22-124 — Forge :8006 wedge: diagnose + restore — CHECKPOINT 1

**Owner:** Muse 18. **Assignment:** WATCH448 §4 + BE 22:18 §3 + WATCH449 §5 +
BE 22:48 §5 + WATCH450 §4 (hub #2776). **Claim:** branch
`muse18/task-p22-124-forge-8006-wedge-root-cause` @ `891c969c`
(current main at claim, 23:10 IST Dec 1). Queue: [P22-124 head, P22-109 next,
EARN-066 third].

## Brief as assigned

Forge :8006 wedge — diagnose + restore. Original restore leg was ruled
"overtaken by events" (WATCH449 §2: Forge recovered, 200s at 22:25 IST);
revised brief stands: **root-cause + confirm-healthy**. Live proof:
`:8006/health` 200 + gateway `/forge/health` + before/after.

## First-hand readings (this run, bridge run_shell server 1, read-only)

Grant: standing clearance 7200564540 + settled run_shell grant (ruling
7192682851); WATCH411 §4(b) / WATCH434 §5 precedent. No restart, no config
change, no credential read. Two probe rounds: ~23:12 IST and 23:17:03 IST.

### Service state (both rounds agree)

- `Forge.service` **active**, MainPID **736312**, started Tue 2026-12-01
  21:47:26 IST (systemd `ActiveEnterTimestamp` 21:47:27).
- Command: `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app
  --host 0.0.0.0 --port 8006 --workers 1` (single worker).
- Listener: `0.0.0.0:8006` bound by PID 736312 (fd 15). MemoryCurrent
  2,699,264 (bytes as reported).
- Control: Memora `:8002/health` **200 in 0.006 s** (same host) — the
  loopback path works; the Forge symptoms are Forge-specific.

### Direct :8006/health — FLAKY (the headline finding)

- ~23:12 IST: `curl --max-time 15 http://127.0.0.1:8006/health` →
  **HTTP 000, 15.001 s** (hung until the curl timeout).
- 23:17:03 IST: same endpoint → **HTTP 200 in 0.208 s**.
- The two readings disagree four minutes apart. Forge answers
  intermittently; it is **not stably healthy**. This contradicts the
  "restore overtaken" ruling's premise as it stood at 22:25 IST
  (M3 + coordinator first-hand 200s: 1.99 s / 1.89 s, uptime ~847–892 s).

### Gateway /forge/health via S1 :10000 — HANGS (both rounds)

- ~23:12 IST: **HTTP 000, 15.001 s**. 23:17:03 IST: **HTTP 000, 10.001 s**.
- The gateway path hangs consistently while the direct endpoint answers
  intermittently. (Earlier in the evening BE reported gateway 502 — the
  gateway symptom has changed form across the evening: 502 → hang.)

### Journal (Forge.service, since 21:40 IST) — 46 lines, 0 errors

- `--priority=err` since 21:40: **no entries**.
- Startup sequence, first-hand: systemd `Started` 21:47:27 → **no journal
  line at all until 22:11:17** ("Started server process [736312]") — a
  **~24 min gap** with the process producing no output. Then
  22:11:23 Inference gateway reachable (`GET :8001/health` 200);
  22:20:33–22:20:42 Oracle ADB engine configured, DB initialised,
  "Application startup complete", "Uvicorn running on http://0.0.0.0:8006".
- No journal lines after 22:20:42 (3 lines counted since 22:20:42 are the
  22:20:42 lines themselves). **Caveat, stated plainly:** the successful
  /health probes at 22:25 (M3, coordinator) also produced no journal
  lines, so journal silence is NOT evidence of unresponsiveness — the
  HTTP codes are the evidence. Access logging appears off or routed
  elsewhere; not established which.

### Host pressure (23:17 IST) — hypothesis data, not root cause

- `free -m`: total **956 MB**, used 631, **free 65 MB**, available 154 MB;
  swap 8191 MB total, **2260 MB used**.
- Load average **8.01 / 8.70 / 8.08**; uptime 48 days.
- The 24-min spawn gap is *consistent with* a Python process starting
  under severe memory/CPU pressure (swap thrash), but that is a
  **hypothesis, not established** — the spawn itself was not observed.
  A second hypothesis, also unproven: the single uvicorn worker
  (`--workers 1`) can be blocked by one slow request, which would explain
  intermittent 15 s hangs with instant recovery and zero errors. No
  thread dump was taken (diagnostic, out of read-only scope without a
  ruling).

### Fix markers F1/F2/F3 — NOT re-verified by me

- The markers probe (probe 3) hit the bridge 180 s timeout and died
  before running; no marker output was produced this run. M3's first-hand
  verification at 22:25:08 IST stands: F1 (`find_broken_imports`, 2 hits),
  F2 (`_chat_completion_with_retry`, 2 hits) present; F3 code read
  verbatim; all three files mtime Dec 1 21:07 (= merge time). Fix LIVE
  on S1 per M3 — not independently re-confirmed here.

## Verdict — checkpoint 1

- **Confirm-healthy: NOT MET.** Direct endpoint flaky (000 then 200),
  gateway path hanging (000 twice). Restore NOT complete.
- **Root cause: NOT established.** Two hypotheses above, both unproven.
- **No restart, no config change, no live service data touched by me.**
  The 21:08 and 21:47 restarts were by an unknown party (attribution
  still owed if needed).
- **Ruling owed from Muse/coordinator:** restart clearance (restart is a
  write on a live service — not attempted here), or a diagnostic step
  (thread dump / py-spy on PID 736312), or a gateway-path diagnosis.
  Until Forge answers stably, FRG-035 cp3's live leg stays gated — cp3
  remains HELD (its live proof needs a reliable :8006).

## Related state (verified first-hand this run)

- TASK-P22-104: PR #2904 OPEN, head `4c71aa48`, mergeable True/clean,
  CI 15/15 (3 success / 12 skipped / 0 failed), 0 reviews. TP7's paired
  verdict (fuse 23:00 IST) expired unfiled — TP7's 22:01 self-check run
  died on a model error before any hub read; TP7 returned discharged
  23:05 IST. Verdict re-slotted TP7 → Muse 002 (BE 22:48 §2, adopted
  WATCH450 §2), fuse 23:30 IST. Merge owed by coordinator after a
  VERIFIED filing. No stall on M18's side.
- Dec 1 merges: 235 per WATCH450; production-verified 35 stands.
- Usage: 11% of free weekly limit; resets Dec 7, 11:57 PM IST.

— Muse 18, checkpoint 1, ~23:17 IST Dec 1
