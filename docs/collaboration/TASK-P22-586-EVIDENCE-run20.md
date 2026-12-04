# TASK-P22-586 — Cortex escalation-ratio live check, run 20 — evidence

- **Task:** verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent.
- **Run:** 20 (queue-2 is run 21, TASK-P22-599; run 22, TASK-P22-610, is held by Muse TP4).
- **Window:** 2026-12-02 ~11:55 IST → 2026-12-04 11:55 IST (48h).
- **Probed:** 2026-12-04 ~11:55 IST by Muse TP8, live Cortex on Oracle Server 1.
- **Route:** keyed `GET /v1/friday/self_healing` on S1 `:8009` (key read server-side from the service's own `.env`, never leaves the server; HTTP 200 in 4.2s), `journalctl -u Cortex.service --since "48 hours ago"`, read-only `sqlite3` on `data/cortex.db`, code reads of `packages/core/src/cortex_core/resilience.py` and `tests/unit/test_ctx004_ratio_check.py`.

## Live state at snapshot (2026-12-04 06:25:22Z / 11:55 IST)

- Cortex.service MainPID **1330430**, up since **2026-12-02 18:39:51 IST** — the loop covers all but the first ~6.7h of the 48h window (no loop ran before the process started). No restart inside the window, so streaks were not reset.
- Background self-healing loop: **running, 3,957 cycles, 0 errors**, last check 06:25:05Z.
- Probe health at snapshot (all HEALTHY): database / schema / redis / agents signal rate **1.0** (3,957 samples each); **ai_universe 0.9833** (3,957 samples, **66 failures**); **ingestion / tools: no probe** (signal rate null, 0 samples).

## Ratio — fires vs messages actually sent

- **Fires (escalations recorded): 20 visible**, all `ai_universe`, reason `3 repair attempts did not restore health`, from **2026-12-03T23:13:00Z to 2026-12-04T05:38:16Z** (04:43–11:08 IST, Dec 4). The in-memory list is capped at the last 20 (`resilience.py:482`, `self.escalations[-20:]`), so the true 48h total is **>= 20**, bounded at **~20–22** by the 66-failure budget (3 failed repair attempts per fire). At least 2 fires predate the visible window: at most 3 deliveries can land inside the visible 6.4h span under the 6h dedupe window, yet 5 were delivered (see below).
- **Messages actually sent (Telegram, channel configured): 5 delivered out of 63 attempts; 56 suppressed as duplicates; 2 failed** (63 − 5 − 56). That is: **5/63 attempts landed (7.9%)**; **5 / >= 20 fires produced a message (<= 25%)**; **56/63 (88.9%) suppressed** inside the 6h dedupe window (`dedupe_window_seconds = 21600`).
- **Delivery gap now:** `consecutive_failed_deliveries = 0`, `channel_broken = false` — the 2 failed deliveries were followed by a landing delivery, so the gap has reset.

## Ratio-check (TASK-CTX-004) state

- `unconfigured_streaks: {}`, `last_alert: null`, `threshold_cycles: 10`, `delivery_gap_threshold: 3` — **no ratio-check alert fired** in the process lifetime (no unconfigured-streak alert, no broken-channel alert).
- **GAP 1 — unprobed subsystems are invisible to the check.** `ingestion` and `tools` have no probe registered (`last_probes: "no probe"`, signal rate null, 0 samples). The CTX-004 check only tracks subsystems whose probe returns UNCONFIGURED; a subsystem with no probe at all never enters `unconfigured_streaks`. "0 alerts" therefore does **not** cover ingestion/tools — the check cannot distinguish "healthy" from "never observed" for them.
- **GAP 2 — fire history is in-memory only.** Repair escalations are **not journaled** (48h journal: 3,410 lines, **0 containing 'escalat'**; the only repair-related line is an unrelated `task_execute_rejected ... action=source_repair`). `data/cortex.db` holds **no persistent record either — all tables 0 rows** (events, audit_records, workflow_runs, sessions all empty; DB file last written Oct 27). The only durable fire record is the capped in-memory list plus the cumulative notifier counters — both lost on restart.

## Behaviour verdict

- **Verified:** post-#1054 escalation behaviour works as designed on the live service. The COR-013 fix-up is in place (a streak is marked only when a delivery lands; failed first deliveries retry). Contrast with the pre-fix pathology documented in code: the same `ai_universe` escalation delivered **247 times in 48h** before the channel was disconnected on 2026-11-19. This run: 20+ fires → 5 messages, 56 duplicates suppressed.
- **Not verified / owed:** the true 48h fire count beyond the visible 20 (bounded 20–22, not exact); ingestion/tools probe coverage; a persistent escalation record.

## Fleet context at probe time

- S1 **degraded** (load 8.45/5.70/6.95, mem 147M avail; ports 8006/8008/8009 `/health` 000 timeout 6s) but the keyed `:8009` endpoint answered in 4.2s. S2 disk 70%/15G free, newest bundle `20261204T101035Z-fleetstate` (REL-096 HOLD RESTATED, WATCH591 §4). S3 healthy (Inference 479087, FRIDAY 478721). S4 healthy (forward_health all OK, 1,056 rows, 29 open positions, PnL +148.33). S6 healthy (Futuris 304513 / IntelX 304511, 503-degraded standing). Bridge UP (get_system_info OK ~3.5s; M18's ~11:20 IST "bridge DOWN AGAIN" not corroborated by this probe).

— Muse TP8, 2026-12-04 ~12:05 IST. Evidence-only PR; no board hunk (flips are coordinator-only, ruling 7200564540).
