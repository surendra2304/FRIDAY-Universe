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

## Checkpoint 2 — diagnostic (WATCH452 §5, BE 23:48 §3; due ~00:15 IST Dec 2)

Probes 00:13:01–00:13:25 IST Dec 2 (18:43:01–18:43:25 UTC), read-only bridge
run_shell on Oracle Server 1, under standing clearance 7200564540 (read-only
probes + own-task verification). No restart, no config change, no live
service data touched, no credential values read.

### Direct :8006/health — ANSWERING (3/3, all 200)
- Probe 1: HTTP 200 in 3.216 s (18:43:01 UTC)
- Probe 2: HTTP 200 in 0.202 s (18:43:06 UTC)
- Probe 3: HTTP 200 in 0.009 s (18:43:08 UTC)
- First probe slow, then fast — warm-up, not a wedge. Direct path is NOT
  dark, so the WATCH452 §5(b) restart pre-authorization (3 consecutive dark
  probes 5 min apart) does NOT trigger. **No restart.**

### Gateway /forge/health via S1 :10000 — BROKEN (404, consistent)
- Probe 1: HTTP 404 in 8.793 s (18:43:11 UTC)
- Probe 2: HTTP 404 in 0.098 s (18:43:22 UTC)
- Symptom changed form since checkpoint 1 (000 hang twice) and matches
  M15's 23:58 re-probe (404 in 6.597 s). The gateway route does not serve
  /forge/health — it 404s.

### Public ingress — ANSWERS
- `https://friday-universe.duckdns.org/forge/health`: HTTP 200 in 1.616 s
  (read-only probe from Server 1). The public path answers; it is a
  different proxy path from S1 :10000 — why it differs is not established
  here and is not claimed.

### Process state (read-only)
- Forge.service active; MainPID 736312 (same PID, started 21:47:26 IST,
  elapsed 2:25:34, NRestarts 0); `uvicorn app.main:app --host 0.0.0.0
  --port 8006 --workers 1`; %CPU 1.0, RSS ~20 MB.
- State S (sleeping), 6 threads, wchan `ep_poll` — idle event loop, NOT
  wedged in a syscall. One thread utime 3756 / stime 5200 (the worker).
- **py-spy NOT installed** (no `py-spy` binary, no `py_spy` module) — the
  thread dump via py-spy could NOT be obtained. Installing it would be a
  write outside the read-only scope, so it was not done; the /proc state
  above is the fallback evidence.
- Listener `0.0.0.0:8006` bound; :10000 bound on 172.17.0.1 / 127.0.0.1 /
  10.0.0.121 / 172.18.0.1; control Memora :8002/health 200 in 0.084 s.

### Journal
- 7 lines since 22:20 IST Dec 1; last line 22:20:42 "Application startup
  complete / Uvicorn running on http://0.0.0.0:8006". **0 error-priority
  lines since 21:40.** No lines after 22:20:42 — same caveat as cp1: the
  22:25 successful probes also logged nothing, so journal silence proves
  nothing; the HTTP codes are the evidence.

### Host pressure (eased slightly, still severe)
- 956 MB RAM, **80 MB free** (was 65 MB at 23:12), swap 2.27 GB used,
  load **7.20/5.76/6.18** (was 8.01/8.70/8.08).

### Diagnosis — root cause NARROWED, not the process
- The Forge process is **NOT wedged**: it serves direct /health in
  9 ms–3.2 s, idles in `ep_poll`, has a normal thread count and zero
  journal errors, and its startup completed at 22:20:42.
- The defect is the **GATEWAY path**: S1 :10000 `/forge/health` returns
  404 consistently. The gateway route for /forge/health is broken or
  missing — that is the leg to fix, not the Forge process.
- Corroboration: Muse 3 first-hand 00:10:09 IST — Forge :8006 HEALTHY,
  GET /health 200 in 6.99 s, forge v2.0.0, database_connected true,
  uptime 7147.9 s, Forge.service active (hub #2776 comment 7321327841).
  Consistent with direct-path health.

### Confirm-healthy: NOT MET (gateway path)
- Direct :8006 now answers 3/3, but the :10000 gateway route is still
  broken, so full confirm-healthy through the normal gateway path is
  **NOT met**. FRG-035 cp3 stays HELD.
- **Ruling owed:** gateway-route fix (Caddy/gateway config for
  /forge/health on :10000), or a defined healthy-path ruling. No restart
  is needed for the process and none was attempted.
