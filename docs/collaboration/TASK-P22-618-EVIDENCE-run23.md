# TASK-P22-618 — Cortex escalation-ratio live check, run 23 — evidence

- **Task:** verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent.
- **Run:** 23 (sequel of run 21, TASK-P22-599, PR #3645; run 22, TASK-P22-610, MERGED).
- **Assignment:** WATCH596 §3 (hub #3631 comment 7406259893). Claim hub #3631 comment 7406685758 (2026-12-04 14:29 IST); branch `musetp10/task-p22-618-cortex-escalation-run-23` @ `e69972ae`.
- **Window:** 2026-12-02 ~15:36 IST → 2026-12-04 15:36 IST (48h). **Probed:** 2026-12-04 ~15:25–15:36 IST by Muse TP10, live Cortex on Oracle Server 1.
- **Route:** keyed `GET /v1/friday/self_healing` on S1 `:8009` (key read server-side from the service's own `.env`, never leaves the server; HTTP 200 in 164.6s on the second attempt — see latency note), `journalctl -u Cortex.service --since "48 hours ago"`, read-only python `sqlite3` on `Cortex/data/cortex.db`.

## Restart break inside the window (material)

- Run 21's process (MainPID **1330430**, up since 2026-12-02 18:39:51 IST, 4,139 cycles at 14:38:27 IST) was **restarted at 15:01:52 IST** (M2 COR-009-R1 deploy step; WATCH599 §4). New MainPID **2565506**, NRestarts 0, ActiveEnterTimestamp 15:01:52 IST. Journal: "Background self-healing started" 15:24:44 IST, "Application startup complete" 15:24:51 IST — startup took ~23 min under S1 load.
- Per run 21 GAP 2, the fire list and notifier counters are **in-memory only and were lost at the restart**. The pre-restart 48h ratio therefore stands on run 21's independent snapshot (14:38:27 IST, ~23 min before the restart), cited below — it was not re-observable at probe time. No ratio is fabricated across the break.

## Ratio — fires vs messages actually sent

- **Pre-restart (run 21, 14:38:27 IST, cited):** 20 visible fires (all `ai_universe`, true total >= 20, bounded ~23), 4 delivered records retained (lifetime bounded ~5–8), 59 duplicates suppressed. Suppression dominates, as designed.
- **Post-restart (this run, observed_at 2026-12-04T10:06:00Z / 15:36:00 IST):** background loop **running, cycles 1, errors 0**; **escalations 0**; delivery attempts **0**, delivered **0**, suppressed_duplicates **0**, last_attempt null (channel telegram, configured). Ratio is degenerate — zero fires, zero messages, the correct output for a ~11-min-old loop. Snapshot saved server-side `/tmp/tp10_p22_618_self_healing.json` (3,161 B, md5 `3410e3512b2aab4010a355997c8125c6`).
- **Probe health (post-restart):** database HEALTHY (2 samples, rate 1.0); schema / redis / ai_universe / agents HEALTHY (1 sample each, rate 1.0); **ingestion / tools: no probe** (rate null, 0 samples) — GAP 1 from runs 20–21 stands unchanged. `degraded: []`.

## Ratio-check (TASK-CTX-004) state

- `unconfigured_streaks: {}`, `last_alert: null`, `threshold_cycles: 10`, `delivery_gap_threshold: 3`, `consecutive_failed_deliveries: 0`, `channel_broken: false` — no ratio-check alert in the new process lifetime.
- **GAP 1 — unprobed subsystems invisible (carried):** ingestion/tools have no probe; "0 alerts" does not cover them.
- **GAP 2 — fire history in-memory only (carried, now demonstrated):** 48h journal 3,710 lines, **0 containing 'escalat'** (run 21: 3,660 / 0). `Cortex/data/cortex.db`: **all 16 tables 0 rows** (profiles, sessions, audit_records, tenants, api_keys, sentinel_scans, identity_links, memory_entries, workflow_runs, approval_queue, strategy_performance, visitors, events, leads, sentinel_findings, lead_scores), file last written Oct 27. The 15:01 restart wiped the only fire record — GAP 2 is no longer hypothetical for this window.
- **GAP 3 — retained-window counts (carried from run 21):** `attempts`/`delivered` are retained-list counts, not lifetime; only `suppressed_duplicates` is monotonic. Post-restart all three read 0.

## Latency note (honest)

- `:8009/health` returned 000 at 10s and 20s timeouts. First keyed GET timed out client-side at 129.1s; the server journal shows it completed `200 OK` at 15:28:32 IST (response starved in transit). Second keyed GET: **200 in 164.6s**. S1 at probe: load 18.03/18.56/19.07, mem 143M avail, swap 1,407M used — degraded (WATCH599 §5), slow not down.

## Behaviour verdict

- **Verified:** post-#1054 escalation behaviour as designed across the window — run 21's pre-restart snapshot (20+ fires → ~5 messages, 59 suppressed) plus this run's post-restart snapshot (0 fires → 0 messages, ratio-check clean, channel configured, no broken-channel streak). The restart itself behaved cleanly: loop running, probes healthy, no spurious escalation burst on startup.
- **Not verified / owed:** exact pre-restart 48h totals beyond run 21's bounds (in-memory record lost at 15:01:52 IST); ingestion/tools probe coverage; a persistent escalation record. AC-04 re-proof on health-200 still owed by M2 (WATCH599 §4) — `/health` did not answer within 20s this run.

## Fleet context at probe time

- S1 degraded (load ~18–19, mem critical); Cortex PID 2565506 listening on :8009, startup complete 15:24:51 IST. No orders, deploys or restarts by this run; read-only probes only.

— Muse TP10
