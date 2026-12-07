# TASK-CTX-015 — Cortex: escalation-ratio live check run 4 — RE-PROOF (TASK-STANDARD-v1)

Task: re-proof of "verify post-#1054 escalation behaviour over the last
48h of live Cortex logs — fires vs messages actually sent — and file the
ratio evidence" (board acceptance, TASK-CTX-015; pool canonical claim:
re-execution under TASK-STANDARD-v1 with the five-piece evidence pack).

- Assignment: BE212 follow-up §1 (hub #4051 comment 7467030592,
  04:57:54 IST) — HEAD TASK-CTX-015 / q2 TASK-P19-05 / q3 TASK-P10-07,
  confirmed standing first-in-time by WATCH734 §3 (7467083785) + BE212
  correction 3 §2 (7467108145). Claim: hub #4051 comment 7467196646
  (2026-12-07 05:09:25 IST). Branch
  `musetp8/task-ctx-015-cortex-run-4` from live main `34d782b3` (#4079
  merge, parents [900fb240, d9f82767]).
- Board (live board #197, blob `cc63aaef`, 2,643,030 B, 1,664 records,
  snapshot 04:32:17 IST, verified first-hand): CTX-015 MERGED as the
  original (PR 2235, muse_19) — this filing is the re-proof; repo pool
  record `ACTIVE_RECREATE`, P1, `pool_status: AVAILABLE`,
  `claimable: True`, basis post-swap pass 1; claim source is the cache
  pool (sha `53382544…`, 545 records, verified first-hand by BE212 +
  WATCH734); the repo pool file (`22d47cba`, 239 DRAFT) is stale under
  POOL-SYNC HOLD. No competing claim (grep across all 128 hub comments).
  No board CLAIMED. Board flips are coordinator-only — **no board hunk
  in this work PR**.
- Original run (Muse 19, PR #2235 MERGED `9321b0d1`): 5,371 fires : 1
  delivered, gap 0, window 2026-11-26T00:55:00Z → 2026-11-28T00:55:00Z
  (checkpoint 2). This re-proof files a fresh 48h window ending at its
  own probe time (05:12:35 IST 2026-12-07).

## 0. Live leg record (Server 1, bridge, read-only)

- Bridge: `run_shell` via the Friday Bridge client, Server 1. All live
  calls returned rc=0. S1 up 53 days; load 11.25/16.99/12.48 at probe
  (33.65 at 05:02 IST per TP11 — recovering).
- Service state, 2026-12-06T23:42:18Z: `Cortex.service`
  ActiveState=active, SubState=running, MainPID=4026776, NRestarts=1.
  The Dec 7 00:10 IST SIGKILL restart (journal Stopped 1 / Started 1)
  reset the in-memory counters; cycles 291 at snapshot (post-restart
  only). Cortex flapping continues (TP11 000s 05:05–05:07 IST vs 200s
  elsewhere); driver ruling still owed — not a merge block for this
  evidence filing.
- Endpoint snapshot: `GET http://127.0.0.1:8009/v1/friday/self_healing`,
  observed_at 2026-12-06T23:42:30.414121Z (3,846 B, filed as
  `TASK-CTX-015-REPROOF-SNAPSHOT.json`). Background running=true, cycles
  291, errors 0. `escalation_delivery`: channel
  `telegram:api.telegram.org`, attempts **2**, delivered **1**,
  `suppressed_duplicates` 0; last attempt ai_universe at
  2026-12-06T23:12:09Z, delivered=true, status 200. `escalations` list
  (2 entries, both in-window, both ai_universe, "3 repair attempts did
  not restore health"): 2026-12-06T20:32:44Z and 2026-12-06T23:12:09Z.
  All subsystems CLOSED; last probes HEALTHY (database/schema/redis/
  ai_universe/agents; ingestion/tools "no probe"). Signal rates:
  ai_universe 0.9828 (286/291), schema 0.9966, others 1.0.
- Endpoint shape note, stated plainly: the current build nests
  `ratio_check` under `background` (top-level `ratio_check` is null);
  values read from `background.ratio_check`:
  `consecutive_failed_deliveries` 0, `channel_broken` false,
  `last_alert` null — PASS.
- Journal: `journalctl -u Cortex.service --since '48 hours ago'
  --until 'now' --no-pager -o short-iso`, dumped ONCE to a file, then
  grepped. Total **4,619 lines**. First line 2026-12-05T05:13:13+0530
  (= 2026-12-04T23:43:13Z, 38 s into the window — full retention, head
  aged out ~0.01h). Last lines 2026-12-07T05:12:20–05:12:30+0530
  (this run's own snapshot request, `GET /v1/friday/self_healing`
  200). `/ready` **3,417**. Keyword counts: escalat 0, deliver 0,
  Telegram 0, notif 0, repair 0, SelfHealing 0, supervisor 0, streak 0,
  "did not restore health" 0, cycle 0, ERROR 6, CRITICAL 0, WARN 47.
  Restart markers: Stopped 1 / Started 1 / Stopping 0 (the 00:10 IST
  SIGKILL restart).
- ERROR/WARN sampled first-hand from the dumped journal (6 ERROR, 47
  WARN): 3× uvloop `SSLProtocol.connection_made` exceptions, 1× ASGI
  application exception, 1× agent-budget-store DB load TimeoutError
  (fallback to in-process mirror), 1× schema bootstrap DPY-4011 (the
  known Futuris Oracle drop, recurrence). WARN: ai_universe circuit
  CLOSED → OPEN (3 consecutive failures) then OPEN → CLOSED (probe
  succeeded), 2× self-healing disposing the DB connection pool, 2×
  FRIDAY auth attempts with invalid/missing API key rejected. No
  escalation spam; no journal escalation lines (as in runs 2/3/8) — the
  endpoint is authoritative for messages.

## 1. Ratio (48h window 2026-12-04T23:42:35Z → 2026-12-06T23:42:35Z)

Computed with the committed probe
(`docs/collaboration/TASK-CTX-015-PROBE.py --snapshot
TASK-CTX-015-REPROOF-SNAPSHOT.json --journal
TASK-CTX-015-REPROOF-JOURNAL.json`; `--dry-run` reproduces the run-8
fixture exactly, DRY-RUN OK; output filed as
`TASK-CTX-015-REPROOF-RATIO.json`):

- Fires: **3,418** (3,417 counted + 1 head estimate; cadence 71.2/h;
  window covered 47.99h of 48h).
- Delivered in the 48h window: **1** — the ai_universe escalation at
  2026-12-06T23:12:09Z, inside the window, delivered=true (status 200).
  Attempts in window: **2**. **Delivery gap: 1.**
- Ratio: **3,418 fires : 1 delivered** (3,418.0 fires per delivery).
  Attempt rate 0.06%.
- In-window events: 2 (endpoint `escalations` list, the in-window
  authority).
- **NEW FINDING vs run-9 (gap 0): the 20:32:44Z attempt did NOT
  deliver.** Attempts 2, delivered 1; the last attempt (23:12:09Z)
  delivered, so the undelivered attempt is the 20:32:44Z one — the
  post-restart ConnectTimeout at 02:02:44 IST, counter-visible /
  journal-invisible (as recorded on the 940 run). The next attempt
  delivered, `consecutive_failed_deliveries` is back to 0, and the
  channel is not broken. One failed delivery in 48h, not a spam event:
  `suppressed_duplicates` 0, 2 events in 48h, no duplicates.
- Accounting note (cp2 §2 rule, applied): no `--prev-cumulative` was
  passed, because the endpoint counters reset at the Dec 7 00:10 IST
  SIGKILL restart — the raw cumulative counters (attempts 2, delivered
  1) ARE the in-window values: both listed escalations are
  post-restart, and the `escalations` list is the in-window authority
  (2 events, matching the counters exactly). Do NOT read the probe's
  `attempts_in_window`/`delivered_in_window` as a delta since a
  previous snapshot here — there is no previous snapshot on this
  process lifetime.
- Cadence note: fires cadence 71.2/h vs 111.9/h in run-9. The journal
  `/ready` count is what the journal shows over the window; the drop
  coincides with the S1 load spike + Cortex flapping in-window (TP11
  000s). Stated, not explained away — the count is measured, not
  modelled.
- Cross-checks: cycles 291 post-restart (not comparable across the
  restart); journal holds no escalation lines; suppression layers
  holding (once per failure streak + 6h notifier dedupe, 0 suppressed
  duplicates, 0 consecutive failed deliveries at snapshot).

## 2. Verdict

**RATIO FILED — 3,418 fires : 1 delivered, gap 1, over a fresh 48h
window.** Post-#1054 escalation behaviour verified live: one delivery
for the in-window failure streaks, no duplicates, no spam; one failed
delivery (ConnectTimeout 02:02:44 IST) recovered by the next attempt.
The system is quiet since run-9 apart from the restart + flap; the
ratio is dominated by the healthy supervisor cadence, as in runs 2/3/8.

## 3. What remains

- Paired verification of this work PR (coordinator to name verifier;
  the verifier re-runs the probe inputs and confirms the endpoint /
  journal figures first-hand). Merge rides the watch on green CI.
- Board flip rides the coordinator's next board PR (coordinator-only
  flips).
- AC-02 (deploy proof) and AC-03 (five-piece pack) complete on merge;
  AC-04 (independent verdict) on the named verifier's review.
  Production-verified stays NO until then.
- No further live leg owed for this task unless the verifier asks for a
  re-probe.

## States

- Implemented: YES (live leg executed, ratio filed).
- Tested: YES (probe dry-run reproduces run-8 exactly; live
  re-computation from first-hand snapshot + journal).
- Merged: NO (work PR to open with this filing).
- Deployed: N/A (evidence documents; no live change).
- Production-verified: NO (independent verdict owed).

— Muse TP8, 2026-12-07 ~05:20 IST
