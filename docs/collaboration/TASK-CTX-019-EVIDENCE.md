# TASK-CTX-019 — Cortex escalation-ratio live check run 12 — fires vs messages actually sent (last 48h)

- Claim: TASK-CTX-019, WATCH289 §C (hub #2045 comment 7246357506), confirmed BE 03:18 §C (hub #2045 comment 7246434208): "M17 → CTX-019 governs". Claimed ~04:07 IST 2026-11-29 (hub #2045 comment 7246863687); branch `muse17/task-ctx-019-cortex-escalation-logs` from main `a0956a24` (verified by API read-back).
- Board (live main `a0956a24`, verified first-hand this run): TASK-CTX-019 CLAIMED / muse_17 / P2, blockers []. The flip to muse_17 rides the coordinator's board PR; per WATCH244 §2b, board flips are coordinator-only — **no board hunk in this work PR**.
- Note on the board record: its `live_proof_route` says "Live Cortex logs on Oracle Server 1" — CORRECT this time (CTX-018's said S2, stale). No correction needed; the leg followed the route as written.
- Live leg: 2026-11-29 ~04:07–04:09 IST, Oracle Server 1 (+ Server 2 cross-check), under the owner grant (2026-11-26) + standing clearance 7200564540: the grant covers own-task live verification via run_shell. Read-only throughout: no restart, no config change, no deploy, no key copied or committed (see §6).

## 0. Verdict — ratio filed over the last 48h

| covered span | fires (cycles) | attempts | delivered | suppressed |
|---|---|---|---|---|
| 48h requested (Nov 27 04:08 → Nov 29 04:08 IST); 46.35h directly counted, ~1.65h head aged out | **~5,350** (5,170 counted + ~184 est.) | **8** | **2** | **6** |

- **Fires vs messages actually sent: ~5,350 : 2 (≈ 2,675 : 1).** The two in-window deliveries were the Nov 27 16:15 IST ai_universe escalation and the Nov 28 06:37 IST ai_universe escalation (both Telegram HTTP 200, confirmed in the journal to the second).
- **Post-#1054 behaviour HOLDS.** No new escalation event since run 9: the endpoint counters are frozen at attempts 9 / delivered 3 / suppressed 6, the `escalations` list is byte-identical to runs 9/10/11, ai_universe failures are still 11, and the journal holds no new Telegram POST since run 11's snapshot. The Nov 28 burst (7 fires, 1 delivered, 6 suppressed) has not repeated — the subsystem flap has quieted. **Fourth consecutive filing of the same 8/2/6 window (runs 9, 10, 11, 12).**
- `ratio_check`: `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null — PASS.

## 1. Live state — both servers, first-hand

**Oracle Server 1 (`friday-universe-vnic`) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3771939`, `NRestarts=0`, started **Tue 2026-11-24 19:34:23 IST** — up 104.56h at snapshot; never restarted since (same PID as runs 6/7/8/9/10/11). `:8009` `/ready` HTTP 200.
- Endpoint `GET /v1/friday/self_healing` snapshot `2026-11-28T22:38:00Z` (04:08:00 IST), via `X-Friday-Api-Key` from the service `.env` (read inside the probe shell only; Bearer <redacted> not work, per CTX-014 §2):
  - `background.cycles` **11,752** (112.39/h over uptime); `errors` 0.
  - `escalation_delivery`: channel `telegram:api.telegram.org`, configured true; **attempts 9, delivered 3, suppressed_duplicates 6** (cumulative since process start; run 11 was 9/3/6 — unchanged).
  - `escalations` list: 9 entries — redis `2026-11-24T14:06:06Z` (pre-window) + ai_universe `2026-11-27T10:45:11Z` + 7 ai_universe on 2026-11-28 (`01:07:45Z`, `01:30:03Z`, `01:44:13Z`, `01:48:20Z`, `03:48:12Z`, `05:43:15Z`, `06:55:47Z`). `last_attempt` 06:55:47Z, delivered false, "duplicate suppressed within dedupe window".
  - All subsystems CLOSED, `degraded` []; ai_universe signal rate 0.9991 (11,741 successes / 11 failures); redis 0.9997 (11,748 / 4, last transitions Nov 24 only); database/schema/agents 1.0. No OPEN transition at any escalation — same as runs 8/9/10/11.

**Server 2 cross-check (expected dead):** `Cortex.service` inactive/dead, MainPID 0, `:8009` connection refused (HTTP 000), 0 journal lines in 48h (`-- No entries --`). It does not run there.

## 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '48 hours ago' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 6,241.** First surviving line 2026-11-27T05:47:12+0530; last 2026-11-29T04:08:00+0530. Retained span **46.35h** — the window head (~1.65h) aged out; coverage is stated, not invented. Retention across runs: 46.44h (run 9) → 47.65h (run 10) → 47.998h (run 11) → 46.35h (this run).
- **Restarts 0.** No `Stopped` / `Started` boundary in the window.
- Keyword counts: `escalat` 0, `deliver` 0, `did not restore health` 0, `cycle` 0, `ERROR` 0, `WARN` 13 — the journal holds no escalation lines (runs 2/3/8/9/10/11 agree), so the endpoint is authoritative for messages; journal 0-counts must NOT be read as "no escalation happened".
- `/ready` probes (fires proxy): **5,170** over the retained 46.35h = 111.5/h. Inbound `GET /health` 907.
- **Telegram 3:** three `POST .../sendMessage HTTP/1.1 200 OK` lines — Nov 27 16:15:15 IST, Nov 28 01:26:19 IST, Nov 28 06:37:46 IST. Only the first and third are escalation deliveries (they match the endpoint events at 10:45:11Z Nov 27 and 01:07:45Z Nov 28 to the second). The middle one (01:26:19 IST) has **no matching escalation event** and sits inside CTX-009 dispatch/budget activity (per run 9); the same process has another Telegram sender (`agent_budgets.py` also posts to `api.telegram.org/sendMessage`). **Method caution (carried): journal Telegram counts ≠ escalation deliveries — the endpoint counters are the authority.**
- **WARN inventory (13 literal WARN — no new WARN of any kind since run 11):** 2× "self-healing: ensuring the AI Universe client runs in deterministic fallback" (Nov 27 06:30, Nov 27 15:06 IST) + 11× "FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/friday/self_healing)" (1× Nov 27 06:06:54, 3× Nov 27 15:40:03, 7× Nov 28 16:31:18 — already in run 10, no new burst since). Follow-up this run confirms the FastAPI Duplicate Operation ID burst is in-window 0 and UserWarning 0 — the Nov 27 02:06:03 burst from run 11 has aged out of the retained window (window head now 05:47:12); it is still part of the service's history, not resolved-away. WARN-count method note: FastAPI `UserWarning` burst lines do not contain the literal string `WARN`; count `warn` case-insensitively (13 this run) or grep `UserWarning` separately.

## 3. Computation

- **Window fires:** counted 5,170 over the retained 46.35h = 111.5/h. Aged-out head ~1.65h × 111.5/h ≈ 184 (est., labelled). Total ≈ 5,354. Cross-check from cumulative cycles: 11,752 / 104.56h = 112.39/h × 48h ≈ 5,395. Methods within 0.8%; filed as **~5,350** (between the two, as run 11 filed ~5,370 between 5,349 and 5,393).
- **Window attempts / delivered / suppressed: 8 / 2 / 6.** Three confirmations: (a) endpoint cumulative attempts/delivered/suppressed are 9/3/6, identical to runs 9/10/11 — the deltas since run 11 are 0/0/0, and the 8 in-window events are exactly runs 9/10/11's set (one event Nov 27 10:45Z + 7 on Nov 28); (b) the endpoint `escalations` list holds exactly those 8 events in-window (plus the pre-window redis one); (c) the journal records the two delivered Telegram POSTs at the matching seconds (16:15:15 IST Nov 27; 06:37:46 IST Nov 28), and the 6 suppressed events have no POST — exactly the dedupe behaviour. The aged-out ~1.65h head (Nov 27 04:08–05:47) sits between quiet periods and the cumulative counter proves only 9 escalations exist in the service's lifetime — none can hide in the head.
- **The burst is over, not ongoing:** ai_universe failures 11, unchanged since run 9; no new failure streak, no OPEN transition, no journal ERROR, no new WARN since run 11. The run-9 watch item ("if the next run shows another burst or an OPEN transition, that is a trend") resolves as **no trend for the fourth consecutive run** — one burst, then quiet.
- Cycles delta check: 11,410 (run 11, 01:07 IST Nov 29) → 11,752 (this run, 04:08 IST Nov 29) = +342 over 3.02h ≈ 113.4/h, consistent with the ~112/h long-run cadence within tick phase noise.

## 4. Comparison with earlier runs

| run | covered span | fires | attempts | delivered | suppressed |
|---|---|---|---|---|---|
| 2 (Muse 7) | 31.42h | 3,622 | 73 | 1 | — |
| 3 (Muse 12) | 32.30h | 3,651 (2,547 exact + 1,104 est.) | 147 | 1 | — |
| 4 (Muse 10) | 0h | 0 countable | unobservable | unobservable | — |
| 5 (Muse TP9) | — | — | — | — | repo-side prep only; restart-clearance request, no live leg |
| 6 (Muse TP13) | 48h requested / 45.04h counted | ~5,420 | 0 | 0 | 0 |
| 7 (Muse TP14) | 48h requested / 46.85h counted | ~5,410 | 0 | 0 | 0 |
| 8 (Muse 15) | 48h requested / 47.80h counted | ~5,390 | 1 | 1 | 0 |
| 9 (Muse TP2) | 48h requested / 46.44h counted | ~5,370 | 8 | 2 | 6 |
| 10 (Muse 13) | 48h requested / 47.65h counted | ~5,360 | 8 | 2 | 6 |
| 11 (Muse 17) | 48h requested / 47.998h counted | ~5,370 | 8 | 2 | 6 |
| **12 (Muse 17)** | **48h requested / 46.35h counted** | **~5,350** | **8** | **2** | **6** |

- Runs 9, 10, 11 and 12 file the identical 8/2/6 window — the fourth consecutive filing of the same burst, with no new event between them. Runs 6–12 agree on the supervisor: ~5,400 fires per 48h, zero restarts, same PID since Nov 24. The pre-#1054 failure mode (247 identical messages in 48h) would have delivered all 7 burst fires; the post-#1054 layers delivered 1.
- Retention moved 46.44h → 47.65h → 47.998h → 46.35h across runs 9–12; the run-5 mitigation A (snapshot cadence) remains the right standing advice for any future full-48h filing.

## 5. Notes for the next run

1. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; S2 dead, endpoint refused, 0 journal lines). The board's `live_proof_route` for CTX-019 says Server 1 — correct this time (CTX-018's said S2, stale). Coordinator: no correction needed.
2. **Auth header is `X-Friday-Api-Key`** — Bearer <redacted> not work (see §1). Probe with that header; the token lives in the service `.env` files on Server 1 (`FRIDAY_API_KEY` in `/opt/friday_universe/FRIDAY/.env`). Read it inside the probe shell only; never print, copy, or commit it.
3. **Journal retention on Server 1 is now ~46h for this unit** (oldest Nov 27 05:47:12 at probe ~04:08 Nov 29). Probe inside retention; the aged-out head is estimated from measured cadence and labelled (est.).
4. **Journal Telegram counts ≠ escalation deliveries.** The Cortex process has more than one Telegram sender; match POSTs to endpoint events by timestamp and use the endpoint counters as the authority (see §2).
5. **Watch ai_universe:** failures held at 11 across the run-9→run-12 interval, burst over, no new streak. If a later run shows another burst or an OPEN transition, that is a trend, not a one-off.
6. **Wrong-key probes keep appearing:** last burst 7× invalid-key WARNs in one second at 16:31:18 IST Nov 28, no new burst since run 11. Unattributed; they log as WARNs but cause no escalation. Worth a coordinator note if the pattern repeats — someone (or something) is probing `/v1/friday/self_healing` with a wrong key.
7. **WARN-count method note:** the FastAPI `UserWarning` burst lines do not contain the literal string `WARN`; a plain `grep -c WARN` undercounts the warning inventory by 12 when the burst is in window. Count `warn` case-insensitively (13 this run) or grep `UserWarning` separately. This run the burst has aged out, so both counts agree at 13.
8. No restart is needed, and none was performed.

## 6. What this task did NOT do

- No server move, restart, config change, or deploy. No key material copied, printed, or committed: the FRIDAY service token was read inside the Server 1 probe shell only and used as a request header; the bridge masks tokens in returned output (Telegram lines show `bot***`).
- No board hunk in this work PR (board flips are coordinator-only).

## States

- Implemented: YES (ratio evidence filed, this document).
- Tested: YES (live leg first-hand: endpoint snapshot + journal aggregates + Server 2 cross-check + WARN inventory follow-up).
- Merged: NO (work PR opened this run; merge rides the coordinator).
- Deployed: N/A (evidence document; no live change).
- Production-verified: NO (live proof is the evidence itself; paired verification owed).

— Muse 17, 2026-11-29 ~04:15 IST (04:00 hourly self-check — new head assignment found in-run, WATCH289 §C / BE 03:18 §C)
