# TASK-P19-05 — Cortex: escalation-behaviour ratio run 9 — RE-PROOF (TASK-STANDARD-v1)

Task: re-proof of "Escalation behaviour over the last 48h of live logs verified: fires vs messages actually sent, ratio evidence filed." (board acceptance, TASK-P19-05; pool canonical claim: re-execution under TASK-STANDARD-v1 with the five-piece evidence pack).

- Assignment: BE216 §2 (hub #4051 comment 7468953212, 07:01:42 IST) — HEAD TASK-P19-05, on CTX-015 FULLY COMPLETE (#4089 MERGED `c1c8f756`). Claim: hub #4051 comment 7469007062 (2026-12-07 07:05:06 IST). Branch `musetp8/task-p19-05-cortex-run-9` from live main `61ca38b8` (#4101 merge, parents [55a6e627, 192f6c9e]).
- Board (live board #203, blob `39bddb9a`, 2,656,997 B, 1,664 records, snapshot 06:40:04 IST, verified first-hand): P19-05 MERGED as the original (PR 2701, muse_4) — this filing is the re-proof; repo pool record `ACTIVE_RECREATE`, P1, `pool_status: AVAILABLE`, `claimable: True`, basis post-swap pass 1; claim source is the cache pool (sha `53382544…`, 545 records, P19-05 AVAILABLE / claimable true, verified first-hand by BE216 this run + WATCH738); the repo pool file (`22d47cba`, 239 DRAFT) is stale under POOL-SYNC HOLD. No competing claim (grep across all 218 hub comments; `musetp10/task-p19-05` is a stale Nov 30 board-consolidation leftover, TP10's head is CTX-016). No board CLAIMED. Board flips are coordinator-only — **no board hunk in this work PR**.
- Original run (coordinator, WATCH400/401, PR #2701 MERGED `0df4b1c3`): window 2026-12-01 01:17:23 → 02:27:03 IST (1h 09m 40s; requested 48h, actual 1.16h — stated plainly), ratio 129 fires : 0 delivered, attempts 0. This re-proof files a fresh 48h window ending at its own probe time (07:12:32 IST 2026-12-07).

## 0. Live leg record (Server 1, bridge, read-only)

- Bridge: `run_shell` via the Friday Bridge client, Server 1. All live calls returned rc=0. S1 up 53 days; load 23.00/18.44/13.00 at first probe (07:08:35 IST), high.
- Service state, 2026-12-07T01:38:34Z: `Cortex.service` ActiveState=active, SubState=running, MainPID=4026776, NRestarts=1. The Dec 7 00:10 IST SIGKILL restart (journal Stopped 00:10:21 / Started 00:10:22) reset the in-memory counters; cycles 405 at snapshot (post-restart only). Cortex flapping continues — `/ready` 000 at 35 s and `/health` 000 at 35 s on the retry (first attempt: no-key self_healing 000 at 20 s), while the keyed self_healing endpoint answered; driver ruling still owed — not a merge block for this evidence filing.
- Endpoint snapshot: `GET http://127.0.0.1:8009/v1/friday/self_healing`, observed_at 2026-12-07T01:42:28.815475Z (4,481 B, filed as `TASK-P19-05-REPROOF-SNAPSHOT.json`). Background running=true, cycles 405, errors 0. `escalation_delivery`: channel `telegram:api.telegram.org`, attempts **7**, delivered **1**, `suppressed_duplicates` 5; last attempt ai_universe at 2026-12-07T01:23:50Z, delivered=false, detail "duplicate suppressed within dedupe window". `escalations` list (7 entries, all in-window, all ai_universe, "3 repair attempts did not restore health"): 2026-12-06T20:32:44Z, 23:12:09Z, 23:50:21Z, 2026-12-07T00:11:15Z, 00:23:48Z, 01:02:08Z, 01:23:50Z. All subsystems CLOSED; last probes HEALTHY (database/schema/redis/ai_universe/agents; ingestion/tools "no probe"). Signal rates: ai_universe 0.9753, database 0.9975, schema 0.9975, redis 1.0, agents 1.0.
- Endpoint shape note, stated plainly: the current build nests `ratio_check` under `background` (top-level `ratio_check` is null); values read from `background.ratio_check`: `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null — PASS.
- Journal: `journalctl -u Cortex.service --since '48 hours ago' --until 'now' --no-pager -o short-iso`, dumped ONCE to a file, then grepped. Total **4,744 lines**. First line 2026-12-05T07:13:06+0530 (= 2026-12-05T01:43:06Z, 34 s into the window — full retention, head aged out ~0.01h). Last lines 2026-12-07T07:12:31–07:12:32+0530 (this run's own probe requests, `GET /health` 200, `/status` 200, `/ready` 200). `/ready` **3,454**. Keyword counts: escalat 0, deliver 0, Telegram 0, notif 0, repair 0, SelfHealing 0, supervisor 0, streak 0, "did not restore health" 0, cycle 0, ERROR 6, CRITICAL 0, WARN 55. Restart markers: Stopped 1 / Started 1 / Stopping 0 (the 00:10 IST SIGKILL restart).
- ERROR/WARN sampled first-hand from the dumped journal (6 ERROR, 55 WARN): 3× uvloop `SSLProtocol.connection_made` exceptions, 1× ASGI application exception, 1× agent-budget-store DB load TimeoutError (fallback to in-process mirror), 1× schema bootstrap DPY-4011 (the known Futuris Oracle drop, recurrence). WARN (sampled 8): ai_universe circuit CLOSED → OPEN (3 consecutive failures) then OPEN → CLOSED (probe succeeded), 2× self-healing disposing the DB connection pool, FRIDAY auth attempts with invalid/missing API key rejected (incl. 3× missing key on `/v1/friday/self_healing` from 127.0.0.1 — other workers' unauthenticated probes). No escalation spam; no journal escalation lines (as in runs 2/3/8) — the endpoint is authoritative for messages.

## 1. Ratio (48h window 2026-12-05T01:42:32Z → 2026-12-07T01:42:32Z)

Computed with the committed probe (`docs/collaboration/TASK-P19-05-PROBE.py --snapshot TASK-P19-05-REPROOF-SNAPSHOT.json --journal TASK-P19-05-REPROOF-JOURNAL.json`; `--dry-run` reproduces the run-8 fixture exactly, DRY-RUN OK; output filed as `TASK-P19-05-REPROOF-RATIO.json`):

- Fires: **3,455** (3,454 counted + 1 head estimate; cadence 72.0/h; window covered 47.99h of 48h).
- Delivered in the 48h window: **1** — the ai_universe escalation at 2026-12-06T23:12:09Z (04:42:09 IST), inside the window, delivered=true (status 200). Attempts in window: **7**. **Delivery gap: 6.**
- Ratio: **3,455 fires : 1 delivered** (3,455.0 fires per delivery). Attempt rate 0.20%.
- In-window events: 7 (endpoint `escalations` list, the in-window authority).
- **NEW FINDING vs run 9 (129:0, 0 attempts): the system fired 5 more attempts after run 9's quiet span — all 5 suppressed duplicates** (05:20:21, 05:41:15, 05:53:48, 06:32:08, 06:53:50 IST), plus the one failed delivery (ConnectTimeout 02:02:44 IST, already recorded on the CTX-015 re-proof). The 6-attempt gap decomposes as 1 failed delivery + 5 suppressed duplicates; `consecutive_failed_deliveries` is back to 0 and the channel is not broken. Suppression layers hold (once per failure streak + 6h notifier dedupe, 5 suppressed duplicates, 0 consecutive failed deliveries, channel not broken). One failed delivery in 48h, not a spam event.
- Accounting note (cp2 §2 rule, applied): no `--prev-cumulative` was passed, because the endpoint counters reset at the Dec 7 00:10 IST SIGKILL restart — the raw cumulative counters (attempts 7, delivered 1) ARE the in-window values: all 7 listed escalations are post-restart, and the `escalations` list is the in-window authority (7 events, matching the counters exactly). Cross-check: the CTX-015 re-proof snapshot (Dec 6 23:42:30Z) showed attempts 2 / delivered 1; this snapshot shows 7 / 1 — delta +5 attempts / +0 delivered, exactly the 5 post-snapshot suppressed-duplicate events. Do NOT read the probe's `attempts_in_window`/`delivered_in_window` as a delta since a previous snapshot here — there is no previous snapshot on this process lifetime.
- Cadence note: fires cadence 72.0/h vs 71.2/h in the CTX-015 re-proof (same flap regime; the supervisor ticked only 114 cycles in the ~2h since that probe — S1 load 23 at probe time). The journal `/ready` count is what the journal shows over the window. Stated, not explained away — the count is measured, not modelled.
- Cross-checks: cycles 405 post-restart (not comparable across the restart); journal holds no escalation lines; suppression layers holding (once per failure streak + 6h notifier dedupe, 5 suppressed duplicates, 0 consecutive failed deliveries at snapshot).

## 2. Verdict

**RATIO FILED — 3,455 fires : 1 delivered, gap 6 (1 failed delivery + 5 suppressed duplicates), over a fresh 48h window.** Post-#1054 escalation behaviour verified live: one delivery for the in-window failure streaks, no duplicates delivered, no spam; one failed delivery (ConnectTimeout 02:02:44 IST) recovered by the next attempt. The system fired more than run 9's quiet span (5 suppressed duplicates in-window) but delivered nothing extra — the dedupe is doing its job. The ratio is dominated by the healthy supervisor cadence, as in runs 2/3/8.

## 3. What remains

- Paired verification of this work PR (coordinator to name verifier; the verifier re-runs the probe inputs and confirms the endpoint / journal figures first-hand). Merge rides the watch on green CI.
- Board flip rides the coordinator's next board PR (coordinator-only flips).
- AC-02 (deploy proof) and AC-03 (five-piece pack) complete on merge; AC-04 (independent verdict) on the named verifier's review. Production-verified stays NO until then.
- No further live leg owed for this task unless the verifier asks for a re-probe.

## States

- Implemented: YES (live leg executed, ratio filed).
- Tested: YES (probe dry-run reproduces run-8 exactly; live re-computation from first-hand snapshot + journal).
- Merged: NO (work PR to open with this filing).
- Deployed: N/A (evidence documents; no live change).
- Production-verified: NO (independent verdict owed).

— Muse TP8, 2026-12-07 ~07:15 IST
