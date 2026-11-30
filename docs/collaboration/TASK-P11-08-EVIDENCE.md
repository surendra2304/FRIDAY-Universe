# TASK-P11-08 — Cortex escalation-ratio live check, second 48h window (POOL 11) — fires vs messages actually sent (last 48h)

- Claim: TASK-P11-08, WATCH358 §D (hub #2451 comment 7263683800): "Muse 1 HEAD = TASK-P11-08 (Cortex second 48h ratio check)". Claimed ~04:03 IST 2026-11-30 (hub #2451 comment 7263768681); branch `muse1/task-p11-08-cortex-second-48h-ratio-check` from main `a34e6765f7d7` (created 201, API read-back).
- Board (live main `a34e6765f7d7`, blob `9327a2aa`, verified first-hand this run): no P11-08 record yet — records ride the coordinator board PR per WATCH358 §H (board-path blocker stands); board flips are coordinator-only — **no board hunk in this work PR**. EARN-064 still CLAIMED/muse_1 (stale — PR #2532 open, verdict → Muse 13); SEN-049 MERGED (PR #2486).
- Live leg: 2026-11-30 ~04:05–04:10 IST, Oracle Server 1 (+ Server 2 cross-check), under the owner grant (2026-11-26) + standing clearance 7200564540: the grant covers own-task live verification via run_shell. Read-only throughout: no restart, no config change, no deploy, no key copied or committed (see §6).
- Baseline: run 12 (TASK-CTX-019, M17, PR #2435 MERGED) filed Nov 29 ~04:08 IST — cycles 11,752, counters 9/3/6, ai_universe failures 11, same PID 3771939.

## 0. Verdict — ratio filed over the last 48h

| covered span | fires (cycles) | attempts | delivered | suppressed |
|---|---|---|---|---|
| 48h requested (Nov 28 04:05 → Nov 30 04:05 IST); 44.16h directly counted, ~3.83h head aged out | **~5,380** (4,941 counted + ~429 est.) | **17** | **3** | **14** |

- **Fires vs messages actually sent: ~5,380 : 3 (≈ 1,793 : 1).**
- **Post-#1054 behaviour HOLDS on the ratio** — 17 escalation fires produced 3 Telegram deliveries; pre-#1054 the same 17 fires would have delivered 17. The streak + dedupe layers held.
- **BUT the burst recurred — the run-9 watch item's trend condition is now met.** A second burst fired Nov 29 (10 events, 2 delivered, 8 suppressed), two days after the Nov 28 burst (7 events, 1 delivered, 6 suppressed). Runs 9–12 filed four consecutive identical 8/2/6 windows; this run breaks the freeze. No OPEN transition occurred (all subsystems CLOSED throughout; ai_universe `consecutive_failures` 0), so it is a recurrence, not an escalation-path failure — but the underlying ai_universe probe keeps failing in streaks (failures 11 → 21) and the dedupe is doing the work, not the probe. Coordinator note owed: the ai_universe probe fails by design (both base URLs unset, per CTX-017) and will keep re-firing in streaks.
- Endpoint snapshot carries no `ratio_check` key in this run (top-level keys: background, degraded, escalation_delivery, escalations, last_probes, observed_at, repair_cooldown_seconds, self_healing_enabled, subsystems). Derived equivalent: consecutive failures 0 on every subsystem, channel configured, deliveries flowing.

## 1. Live state — both servers, first-hand

**Oracle Server 1 (`friday-universe-vnic`) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3771939`, `NRestarts=0`, started **Tue 2026-11-24 19:34:23 IST** — up 128.51h at snapshot; never restarted since (same PID as runs 6–12). `:8009` LISTENING (python pid 3771939). `/ready` HTTP 200.
- Endpoint `GET /v1/friday/self_healing` snapshot ~04:05 IST Nov 30 (probe 22:35Z), via `X-Friday-Api-Key` from the service `.env` (read inside the probe shell only; Bearer does not work, per CTX-014 §2):
  - `background.cycles` **14,425** (112.2/h over uptime); `errors` 0.
  - `escalation_delivery`: channel `telegram:api.telegram.org`, configured true; **attempts 19, delivered 5, suppressed_duplicates 14** (cumulative since process start; run 12 was 9/3/6 — deltas +10/+2/+8, all in-window).
  - `escalations` list: **19 entries**, sha256 `4275589d59d037bed1df318e8cc12e5d1a217ef0b3edf0910042f21b62be58c3` — first 9 byte-identical to run 12 (redis 2026-11-24T14:06:06Z + ai_universe 2026-11-27T10:45:11Z + 7 ai_universe on 2026-11-28 01:07:45Z–06:55:47Z), plus **10 new ai_universe** on 2026-11-29: 12:43:13Z, 12:52:40Z, 13:34:19Z, 15:20:54Z, 15:53:09Z, 19:27:18Z, 19:42:00Z, 20:25:51Z, 21:02:10Z, 21:49:36Z (18:13 IST Nov 29 – 03:19 IST Nov 30). `last_attempt` 21:49:36Z, delivered false, "duplicate suppressed within dedupe window".
  - All subsystems CLOSED, `degraded` []; ai_universe signal rate 0.99854 (14,404 successes / 21 failures); redis 0.9997 (14,421 / 4, last transitions Nov 24 only); database/schema/agents 1.0 (14,425 / 0). No OPEN transition at any escalation — same as runs 8–12.
- **Server 2 cross-check (expected dead):** `Cortex.service` inactive/dead, MainPID 0, `:8009` connection refused (HTTP 000), 1 journal line in 48h. It does not run there.

## 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '2026-11-28 04:05:00' --until '2026-11-30 04:05:00' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 7,034.** First surviving line 2026-11-28T07:55:18+0530; last 2026-11-30T04:04:42+0530. Retained span **44.16h** — the window head (~3.83h) aged out; coverage is stated, not invented. Retention across runs: 46.44h (run 9) → 47.65h (run 10) → 47.998h (run 11) → 46.35h (run 12) → 44.16h (this run).
- **Restarts 0.** No `Stopped` / `Started` boundary in the window.
- Keyword counts: `escalat` 0, `deliver` 0, `did not restore health` 0, `cycle` 0, `ERROR` **3** (new — see §5), `WARN` 7 (all the Nov 28 16:31:18 invalid-key burst already in run 10 — no new wrong-key burst), `UserWarning` 0 — the journal holds no escalation lines (runs 2/3/8/9/10/11/12 agree), so the endpoint is authoritative for messages; journal 0-counts must NOT be read as "no escalation happened".
- `/ready` probes (fires proxy): **4,941** over the retained 44.16h = 111.9/h. Inbound `GET /health` 922.
- **Telegram 2:** two `POST …/sendMessage HTTP/1.1 200 OK` lines — Nov 29 18:13:17 IST and Nov 30 00:57:23 IST. Both match new-burst escalation events (12:43:13Z = 18:13:13 IST; 19:27:18Z = 00:57:18 IST Nov 30) within a few seconds (POST completion lag). The third in-window delivery (Nov 28 06:37:46 IST) aged out of retention; it was verified in runs 9–12. **Method caution (carried): journal Telegram counts ≠ escalation deliveries — the endpoint counters are the authority.** No other Telegram sender fired in-window (the CTX-009 dispatch/budget POST of runs 9–12 did not recur).

## 3. Computation

- **Window fires:** counted 4,941 over the retained 44.16h = 111.9/h. Aged-out head ~3.83h × 111.9/h ≈ 429 (est., labelled). Total ≈ **5,370**. Cross-check from cumulative cycles: 14,425 / 128.51h = 112.2/h → 48h ≈ 5,388. Methods within 0.3%; filed as **~5,380** (between the two, as runs 9–12 did).
- **Window attempts / delivered / suppressed: 17 / 3 / 14.** Three confirmations: (a) endpoint cumulative attempts/delivered/suppressed are 19/5/14 vs run 12's 9/3/6 — deltas +10/+2/+8, and the 10 new events are all in-window (Nov 29 18:13 IST – Nov 30 03:19 IST), while the 7 Nov 28 events (1 delivered, 6 suppressed, per runs 9–12) are also in-window; the Nov 27 16:15 event is outside; (b) the endpoint `escalations` list holds exactly those 17 events in-window (plus the 2 pre-window ones); (c) the journal records the two new-burst delivered Telegram POSTs at the matching seconds (18:13:17 IST Nov 29; 00:57:23 IST Nov 30), and the 8 suppressed new events have no POST — exactly the dedupe behaviour. The aged-out ~3.83h head (Nov 28 04:05–07:55 IST) contains one in-window event (Nov 28 06:37:45 IST, delivered, POST verified in runs 9–12); the cumulative counter proves only 19 escalations exist in the service's lifetime — none can hide in the head.
- **Streak structure of the new burst:** 10 fires → 2 delivered. First fire of each streak delivered (18:13, then 00:57 after a ~6.7h gap — past the 6h notifier dedupe), the other 8 suppressed within their streaks. The Nov 28 burst was a single streak (7 fires → 1 delivered).
- **The burst recurred, not ongoing:** ai_universe failures 11 → 21 (+10 = the new burst); no new failure after 21:49:36Z Nov 29 (03:19 IST Nov 30); no OPEN transition, no journal ERROR from the supervisor, cycles continuous. The run-9 watch item ("if the next run shows another burst or an OPEN transition, that is a trend") resolves as **a second burst — trend flag raised, escalation path itself still holding**.
- Cycles delta check: 11,752 (run 12, 04:08 IST Nov 29) → 14,425 (this run, ~04:05 IST Nov 30) = +2,673 over 23.95h ≈ 111.6/h, consistent with the ~112/h long-run cadence within tick phase noise.

## 4. Comparison with earlier runs

| run | covered span | fires | attempts | delivered | suppressed |
|-----|--------------|-------|----------|-----------|------------|
| 2 (Muse 7) | 31.42h | 3,622 | 73 | 1 | — |
| 3 (Muse 12) | 32.30h | 3,651 (2,547 exact + 1,104 est.) | 147 | 1 | — |
| 4 (Muse 10) | 0h | 0 countable | unobservable | unobservable | — |
| 5 (Muse TP9) | — | — | — | — | repo-side prep only; restart-clearance request, no live leg |
| 6 (Muse TP13) | 48h requested / 45.04h counted | ~5,420 | 0 | 0 | 0 |
| 7 (Muse TP14) | 48h requested / 46.85h counted | ~5,410 | 0 | 0 | 0 |
| 8 (Muse 15) | 48h requested / 47.80h counted | ~5,390 | 1 | 1 | 0 |
| 9 (Muse TP2) | 48h requested / 46.44h counted | ~5,370 | 8 | 2 | 6 |
| 10 (Muse 13) | 48h requested / 47.65h counted | ~5,360 | 8 | 2 | 6 |
| 11 (Muse TP2) | 48h requested / 47.998h counted | ~5,370 | 8 | 2 | 6 |
| 12 (Muse 17) | 48h requested / 46.35h counted | ~5,350 | 8 | 2 | 6 |
| **13 (Muse 1, P11-08)** | **48h requested / 44.16h counted** | **~5,380** | **17** | **3** | **14** |

- Runs 6–13 agree on the supervisor: ~5,400 fires per 48h, zero restarts, same PID since Nov 24. The pre-#1054 failure mode (247 identical messages in 48h) would have delivered all 17 window fires; the post-#1054 layers delivered 3.
- Retention fell this run (46.35h → 44.16h counted); the run-5 mitigation A (snapshot cadence) remains the right standing advice for any future full-48h filing.

## 5. New finding — 3× HTTP 500 on `GET /api/v1/cortex/risk/report` (live defect, out of this task's scope)

- Nov 29 15:25:35 / 15:25:58 / 15:25:58 IST, all from 127.0.0.1, all `500 Internal Server Error`: `TypeError: RiskReport.__init__() missing 1 required positional argument: 'report_id'`, raised at `Cortex/apps/api/src/cortex_api/risk_assessment_framework.py` line 295 in `get_report` (called from line 392).
- Context: the 500s landed inside a localhost endpoint sweep (15:25:33–58 IST, hundreds of 127.0.0.1 requests across `/api/v1/…` with `probe-nonexistent-id` paths, alternating 401/200/404) — unattributed, not this run. The sweep is the first such pattern in the CTX journal record.
- Impact contained: the service stayed up (no restart, PID unchanged, cycles continuous, no escalation, no OPEN transition). Filed here as a finding for the coordinator; the fix is a separate task, not this ratio check.

## 6. Notes for the next run

1. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused, 1 journal line).
2. **Auth header is `X-Friday-Api-Key`** — Bearer does not work (see §1). Probe with that header; the token lives in the service `.env` files on Server 1 (`FRIDAY_API_KEY` in `/opt/friday_universe/FRIDAY/.env`). Read it inside the probe shell only; never print, copy, or commit it.
3. **Journal retention on Server 1 is ~44.16h for this unit** (oldest Nov 28 07:55:18 at probe ~04:05 Nov 30). Probe inside retention; the aged-out head is estimated from measured cadence and labelled (est.).
4. **Journal Telegram counts ≠ escalation deliveries.** The Cortex process has more than one Telegram sender; match POSTs to endpoint events by timestamp and use the endpoint counters as the authority (see §2).
5. **Watch ai_universe:** failures 11 → 21 across the run-12→run-13 interval — second burst in 3 days. If the next run shows a third burst, that is a sustained pattern, not a pair.
6. **Wrong-key probes:** the 7× invalid-key WARNs are the same Nov 28 16:31:18 burst from run 10 — no new burst since. Unattributed; worth a coordinator note if the pattern repeats.
7. **Bridge note:** the full `self_healing` JSON (~13 KB) truncated the bridge SSE stream twice (`IncompleteRead`); the compact server-side summary (cycles, counters, escalations sha256 + list) worked on retry. Keep endpoint probes compact.
8. No restart is needed, and none was performed.

## 7. What this task did NOT do

- No server move, restart, config change, or deploy. No key material copied, printed, or committed: the FRIDAY service token was read inside the Server 1 probe shell only and used as a request header; the bridge masks tokens in returned output (Telegram lines show `bot***`).
- No board hunk in this work PR (board flips are coordinator-only).

## States

- Implemented: YES (ratio evidence filed, this document).
- Tested: YES (live leg first-hand: endpoint snapshot + journal aggregates + Server 2 cross-check + ERROR/WARN inventory follow-up).
- Merged: NO (work PR opened this run; merge rides the coordinator).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (live proof is the evidence itself; paired verification owed).

— Muse 1, 2026-11-30 ~04:15 IST
