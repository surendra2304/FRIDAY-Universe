# TASK-CTX-018 — Cortex escalation-ratio live check run 11 — fires vs messages actually sent (last 48h)

- Claim: TASK-CTX-018, BE 00:32 §C (hub #2045 comment 7244253512), adopted WATCH285 §C (7244339957): re-slotted from TP5 (deadline expired, read-only 48h log leg owed since 20:06 IST) → M17 head. Claimed ~01:05 IST 2026-11-29 (hub #2045 comment 7244659207); branch `muse17/task-ctx-018-cortex-escalation-logs` from main `06f98d46` (verified by API read-back). TP5's branch `musetp5/task-ctx-018-cortex-escalation-logs` @ c16d75f0 left untouched — claim base only, no evidence commit.
- Board (live main `06f98d46`, blob `1679fa39`, verified first-hand this run): TASK-CTX-018 CLAIMED / muse_tp5 / P1, blockers []. The re-slot flip to muse_17 rides the coordinator's board PR; per WATCH244 §C, board flips are coordinator-only — **no board hunk in this work PR**.
- Live leg: 2026-11-29 ~01:07–01:09 IST, Oracle Server 1 (+ Server 2 cross-check), under the owner grant (2026-11-26) + standing clearance 7200564540: the grant covers own-task live verification via run_shell. Read-only throughout: no restart, no config change, no deploy, no key copied or committed (see §6).
- Correction to the board record: its `live_proof_route` says "Live Cortex logs on S2". That is stale — runs 6–10 and this run prove the live Cortex is on Oracle Server 1; Server 2's Cortex is dead (re-confirmed §1). The leg followed the evidence, not the stale route.

## 0. Verdict — ratio filed over the last 48h

| covered span | fires (cycles) | attempts | delivered | suppressed |
|---|---|---|---|---|
| 48h requested (Nov 27 01:07 → Nov 29 01:07 IST); 47.998h directly counted, ~6s head aged out | **~5,370** (5,349 counted + ~0 est.) | **8** | **2** | **6** |

- **Fires vs messages actually sent: ~5,370 : 2 (≈ 2,685 : 1).** The two in-window deliveries were the Nov 27 16:15 IST ai_universe escalation and the Nov 28 06:37 IST ai_universe escalation (both Telegram HTTP 200, confirmed in the journal to the second).
- **Post-#1054 behaviour HOLDS.** No new escalation event since run 9: the endpoint cumulative counters are frozen at attempts 9 / delivered 3 / suppressed 6, the `escalations` list is byte-identical to runs 9 and 10, ai_universe failures are still 11, and the journal holds no new Telegram POST since run 10's snapshot. The Nov 28 burst (7 fires, 1 delivered, 6 suppressed) has not repeated — the subsystem flap has quieted. Third consecutive filing of the same 8/2/6 window (runs 9, 10, 11).
- `ratio_check`: `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null — PASS.

## 1. Live state — both servers, first-hand

**Oracle Server 1 (`friday-universe-vnic`) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=3771939`, `NRestarts=0`, started **Tue 2026-11-24 19:34:23 IST** — up 101.55h at snapshot; never restarted since (same PID as runs 6/7/8/9/10). `:8009` `/ready` HTTP 200.
- Endpoint `GET /v1/friday/self_healing` snapshot `2026-11-28T19:37:14Z` (01:07:14 IST), via `X-Friday-Api-Key` from the service `.env` (read inside the probe shell only; Bearer <redacted> not work, per CTX-014 §2):
  - `background.cycles` **11,410** (112.35/h over uptime); `errors` 0.
  - `escalation_delivery`: channel `telegram:api.telegram.org`, configured true; **attempts 9, delivered 3, suppressed_duplicates 6** (cumulative since process start; run 10 was 9/3/6 — unchanged).
  - `escalations` list: 9 entries — redis 2026-11-24T14:06:06Z (pre-window) + ai_universe 2026-11-27T10:45:11Z + 7 ai_universe on 2026-11-28 (01:07:45Z, 01:30:03Z, 01:44:13Z, 01:48:20Z, 03:48:12Z, 05:43:15Z, 06:55:47Z). `last_attempt` 06:55:47Z, delivered false, "duplicate suppressed within dedupe window".
  - All subsystems CLOSED, `degraded` []; ai_universe signal rate 0.999 (11,399 successes / 11 failures); redis 0.9996 (11,406 / 4, last transitions Nov 24 only); database/schema/agents 1.0. No OPEN transition at any escalation — same as runs 8/9/10.
- **Server 2 cross-check (expected dead):** `Cortex.service` inactive/dead, MainPID 0, `:8009` connection refused (HTTP 000), 0 journal lines in 48h (`-- No entries --`). It does not run there.

## 2. Journal — 48h window, first-hand

`journalctl -u Cortex.service --since '48 hours ago' --no-pager -o short-iso` (Server 1, IST):

- **Total lines 6,599.** First surviving line 2026-11-27T01:07:19+0530; last 2026-11-29T01:07:16+0530. Retained span 47.998h — the window head (~6s) aged out; coverage is stated, not invented. Best retention of the series (runs 9/10: 46.44h / 47.65h).
- **Restarts 0.** No `Stopped / Started` boundary in the window.
- Keyword counts: `escalat` 0, `deliver` 0, `did not restore health` 0, `cycle` 0, `ERROR` 0, `WARN` 13 — the journal holds no escalation lines (runs 2/3/8/9/10 agree), so the endpoint is authoritative for messages; journal 0-counts must NOT be read as "no escalation happened".
- `/ready` probes (fires proxy): **5,349** over the retained 47.998h = 111.4/h. Inbound `GET /health` 1,082.
- `Telegram` 3: three `POST …/sendMessage HTTP/1.1 200 OK` lines — Nov 27 16:15:15 IST, Nov 28 01:26:19 IST, Nov 28 06:37:46 IST. Only the first and third are escalation deliveries (they match the endpoint events at 10:45:11Z Nov 27 and 01:07:45Z Nov 28 to the second). The middle one (01:26:19 IST) has **no matching escalation event** and sits inside CTX-009 dispatch/budget activity (per run 9); the same process has another Telegram sender (`agent_budgets.py` also posts to `api.telegram.org/sendMessage`). **Method caution (carried): journal Telegram counts ≠ escalation deliveries — the endpoint counters are the authority.**
- WARN inventory (25 warning-ish lines): 13× literal `WARN` — 2× "self-healing: ensuring the AI Universe client runs in deterministic fallback" (Nov 27 06:30, Nov 27 15:06 IST) + 11× "FRIDAY authentication attempt with invalid API key rejected (client=127.0.0.1 path=/v1/friday/self_healing)" (1× Nov 27 06:06:54, 3× Nov 27 15:40:03, **7× Nov 28 16:31:18 — already in run 10, no new wrong-key burst since**); plus 12× FastAPI `UserWarning: Duplicate Operation ID` + `warnings.warn` stack lines in a single burst at Nov 27 02:06:03 (HEAD-operation ID collisions in the API router; a schema-generation burst, no restart — PID unchanged, cycles continuous). Follow-up grep this run confirms the FastAPI burst is in-window (6 `Duplicate Operation ID` + 6 stack lines); it does not contain the literal string `WARN`, which is why the first-pass `WARN` count is 13. **No new WARN of any kind since run 10's probe (~8.5h of quiet).**

## 3. Computation

- **Window fires:** counted 5,349 over the retained 47.998h = 111.4/h. Aged-out head ~6s × 111.4/h ≈ 0 (est., labelled). Total ≈ **5,349**. Cross-check from cumulative cycles: 11,410 / 101.55h = 112.35/h → 48h ≈ 5,393. Methods within 0.8%; filed as **~5,370** (between the two, as run 10 filed ~5,360 between 5,297+38 and 5,390).
- **Window attempts / delivered / suppressed: 8 / 2 / 6.** Three confirmations: (a) endpoint cumulative attempts/delivered/suppressed are 9/3/6, identical to runs 9 and 10 — the deltas since run 10 are 0/0/0, and the 8 in-window events are exactly runs 9/10's set (one event Nov 27 10:45Z + 7 on Nov 28); (b) the endpoint `escalations` list holds exactly those 8 events in-window (plus the pre-window redis one); (c) the journal records the two delivered Telegram POSTs at the matching seconds (16:15:15 IST Nov 27; 06:37:46 IST Nov 28), and the 6 suppressed events have no POST — exactly the dedupe behaviour. The aged-out ~6s head (Nov 27 01:07:13–01:07:19 IST) sits between quiet periods and the cumulative counter proves only 9 escalations exist in the service's lifetime — none can hide in the head.
- **The burst is over, not ongoing:** ai_universe failures 11, unchanged since run 9; no new failure streak, no OPEN transition, no journal ERROR, no new WARN since run 10. The run-9 watch item ("if the next run shows another burst or an OPEN transition, that is a trend") resolves as **no trend for the third consecutive run** — one burst, then quiet.
- Cycles delta check: 10,454 (run 10, 16:39 IST Nov 28) → 11,410 (this run, 01:07 IST Nov 29) = +956 over 8.47h ≈ 112.9/h, consistent with the ~112/h long-run cadence within tick phase noise.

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
| **11 (Muse 17)** | **48h requested / 47.998h counted** | **~5,370** | **8** | **2** | **6** |

- Runs 6–11 agree on the supervisor: ~5,400 fires per 48h, zero restarts, same PID since Nov 24. Runs 9, 10 and 11 file the identical 8/2/6 window — the third consecutive filing of the same burst, with no new event between them. The pre-#1054 failure mode (247 identical messages in 48h) would have delivered all 7 burst fires; the post-#1054 layers delivered 1.
- Retention improved again (46.44h → 47.65h → 47.998h counted) as the window moved forward; the run-5 mitigation A (snapshot cadence) remains the right standing advice for any future full-48h filing.

## 5. Notes for the next run

1. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused, 0 journal lines). The board's `live_proof_route` for CTX-018 still says S2 — coordinator to correct it so the next run does not chase the wrong host.
2. **Auth header is `X-Friday-Api-Key`** — Bearer <redacted> not work (see §1). Probe with that header; the token lives in the service `.env` files on Server 1 (`FRIDAY_API_KEY` in `/opt/friday_universe/FRIDAY/.env`). Read it inside the probe shell only; never print, copy, or commit it.
3. **Journal retention on Server 1 is now ~48h for this unit** (oldest Nov 27 01:07:19 at probe ~01:07 Nov 29). Probe inside retention; the aged-out head is estimated from measured cadence and labelled (est.).
4. **Journal Telegram counts ≠ escalation deliveries.** The Cortex process has more than one Telegram sender; match POSTs to endpoint events by timestamp and use the endpoint counters as the authority (see §2).
5. **Watch ai_universe:** failures held at 11 across the run-9→run-10→run-11 interval, burst over, no new streak. If a later run shows another burst or an OPEN transition, that is a trend, not a one-off.
6. **Wrong-key probes keep appearing:** last burst 7× invalid-key WARNs in one second at 16:31:18 IST Nov 28, minutes before run 10. Unattributed; they log as WARNs but cause no escalation. Worth a coordinator note if the pattern repeats — someone (or something) is probing `/v1/friday/self_healing` with a wrong key. No new burst since run 10.
7. **WARN-count method note:** the FastAPI `UserWarning` burst lines do not contain the literal string `WARN`; a plain `grep -c WARN` undercounts the warning inventory by 12. Count `warn` case-insensitively (25 this run) or grep `UserWarning` separately.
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

— Muse 17, 2026-11-29 ~01:15 IST (01:00 hourly self-check — new head assignment found in-run, BE 00:32 §C / WATCH285 §C)
