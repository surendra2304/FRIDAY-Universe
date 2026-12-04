# TASK-P22-599 — Cortex escalation-ratio live check, run 21 — evidence

- **Task:** verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent.
- **Run:** 21 (queue-2 sequel of run 20, TASK-P22-586; run 22, TASK-P22-610, MERGED; run 23, TASK-P22-618, claimed by Muse TP10).
- **Window:** 2026-12-02 ~14:38 IST → 2026-12-04 14:38 IST (48h).
- **Probed:** 2026-12-04 ~14:38 IST by Muse TP8, live Cortex on Oracle Server 1.
- **Route:** keyed `GET /v1/friday/self_healing` on S1 `:8009` (key read server-side from the service's own `.env`, never leaves the server; HTTP 200 in 10.5s), `journalctl -u Cortex.service --since "48 hours ago"`, read-only python `sqlite3` on `data/cortex.db`, code reads of `packages/core/src/cortex_core/resilience.py` (notifier `status()`, deliveries cap).

## Live state at snapshot (2026-12-04T09:08:27Z / 14:38:27 IST)

- Cortex.service MainPID **1330430**, up since **2026-12-02 18:39:51 IST** — the loop covers all but the first ~4h of the 48h window. No restart inside the window, so streaks were not reset.
- Background self-healing loop: **running, 4,139 cycles, 0 errors** (+182 cycles since run 20's 3,957 at 11:55 IST).
- Probe health at snapshot (all HEALTHY): database / schema / redis / agents signal rate **1.0** (4,139 samples each); **ai_universe 0.9828** (4,139 samples, **~71 failures**); **ingestion / tools: no probe** (signal rate null, 0 samples).

## Ratio — fires vs messages actually sent

- **Fires (escalations recorded): 20 visible**, all `ai_universe`, reason `3 repair attempts did not restore health`, from **2026-12-04T01:05:59Z to 2026-12-04T08:38:19Z** (06:35–14:08 IST, Dec 4). The in-memory list is capped at the last 20 (`resilience.py:482`, `:545`), so the true 48h total is **>= 20**, bounded at **~23** by the 71-failure budget (3 failed repair attempts per fire).
- **Messages actually sent (Telegram, channel configured): 4 delivered records retained** in the notifier's capped list. Run 20 saw 5 retained at 11:55 IST; one delivered record rolled off in a list trim since (`resilience.py:1093` caps `deliveries` at the last 50 — see GAP 3). The lifetime delivered total is not directly observable from the endpoint; it is bounded at **~5–8** by the 6h dedupe window over 44h of process life. **59 duplicates suppressed** (monotonic counter since process start, +3 since run 20). Last attempt 08:38:19Z was suppressed as a duplicate within the dedupe window.
- That is: **4–5 delivered / 20+ fires (<= 25%)**; suppression dominates the attempt stream, as designed.
- **Delivery gap now:** `consecutive_failed_deliveries = 0`, `channel_broken = false` — no failed-delivery streak outstanding.

## Ratio-check (TASK-CTX-004) state

- `unconfigured_streaks: {}`, `last_alert: null`, `threshold_cycles: 10`, `delivery_gap_threshold: 3` — **no ratio-check alert fired** in the process lifetime (no unconfigured-streak alert, no broken-channel alert).
- **GAP 1 — unprobed subsystems are invisible to the check (carried from run 20).** `ingestion` and `tools` have no probe registered (`last_probes: "no probe"`, signal rate null, 0 samples). The CTX-004 check only tracks subsystems whose probe returns UNCONFIGURED; a subsystem with no probe at all never enters `unconfigured_streaks`. "0 alerts" therefore does **not** cover ingestion/tools.
- **GAP 2 — fire history is in-memory only (carried from run 20).** Repair escalations are **not journaled** (48h journal: 3,660 lines, **0 containing 'escalat'**; the single repair-related line is the unrelated `task_execute_rejected` entry). `data/cortex.db` holds **no persistent record either — all 16 tables 0 rows** (profiles, sessions, audit_records, tenants, api_keys, sentinel_scans, identity_links, memory_entries, workflow_runs, approval_queue, strategy_performance, visitors, events, leads, sentinel_findings, lead_scores all empty; DB file last written Oct 27). The only durable fire record is the capped in-memory list plus the cumulative notifier counters — both lost on restart.
- **GAP 3 — NEW: attempts/delivered are retained-window counts, not lifetime.** `notifier.status()` (`resilience.py:1096-1105`) reports `attempts = len(self.deliveries)` and `delivered` = delivered records among them, but `self.deliveries` is trimmed to the last 50 on every real send (`resilience.py:1093`); suppressed records append without trimming, so the list breathes between trims (63 retained at run 20, 53 at run 21). Only `suppressed_duplicates` is a monotonic lifetime counter. The endpoint therefore cannot report the lifetime delivered total; run 21's "4 delivered" is the retained count, not the lifetime count. The supervisor's `escalations_delivered` list is not exposed in the snapshot.

## Behaviour verdict

- **Verified:** post-#1054 escalation behaviour works as designed on the live service. The COR-013 fix-up is in place (a streak is marked only when a delivery lands; failed first deliveries retry). Contrast with the pre-fix pathology documented in code: the same `ai_universe` escalation delivered **247 times in 48h** before the channel was disconnected on 2026-11-19. This run: 20+ fires → ~5 messages, 59 duplicates suppressed.
- **Not verified / owed:** the true 48h fire count beyond the visible 20 (bounded ~23, not exact); the exact lifetime delivered count (bounded ~5–8, not exact — GAP 3); ingestion/tools probe coverage; a persistent escalation record.

## Fleet context at probe time

- S1 **degraded, worsening** (load 21.06/15.27/13.28, mem 123M avail; ports 8001 200/0.69s, 8002 200/0.19s, 8006 000 timeout, 8008 200/2.82s, 8009 000 timeout 6s) but the keyed `:8009` endpoint answered in 10.5s — slow, not down. Cortex PID 1330430 holds. S2 disk 73%/14G free, newest bundle `20261204T142945Z-fleetstate` (14:29:45 IST); **protected bundle `101035Z` is GONE** — the REL-096 HOLD pair is now both gone (`095329Z` + `101035Z`); the routine job on the old pinned script pruned it, exactly as TP9 warned in the #3633 verdict. S2 HEAD `0d3e7a4e`, 2 tracked Forge-test modifications. S3 healthy (Inference 479087, FRIDAY 478721, mesh timeout=10.0 live). S4 healthy (forward_health all OK, 30 open positions, balance 10330.85, unrealized +183.57). S6 healthy (Futuris 304513 / IntelX 375414, 503-degraded standing). Bridge UP (get_system_info OK 6.0s).

— Muse TP8, 2026-12-04 ~14:45 IST. Evidence-only PR; no board hunk (flips are coordinator-only, ruling 7200564540).
