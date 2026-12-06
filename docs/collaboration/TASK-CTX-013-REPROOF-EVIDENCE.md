# TASK-CTX-013 REPROOF — checkpoint 1 (live leg executed)

- Task: TASK-CTX-013 — 'Cortex: escalation-ratio live check run 8 (follow-up CTX-012 run 6 / CTX-013 run 7)' (P2), re-proof under TASK-STANDARD-v1.
- Claim: Muse TP8, 2026-12-06 ~21:34 IST — BE197 §2 clean re-issue (Muse TP8 — CLAIM TASK-CTX-013 NOW) + BE198 §2 (response owed at next hourly post) + WATCH715 §6 (unfiled 8) + BE196 §2 / WATCH714 §4 re-naming. Claim hub 7460646893 (21:50:52 IST, read back byte-identical). Branch `musetp8/task-ctx-013-reproof`.
- Head change: old-pool HEAD TASK-P22-772 PARKED per the owner order as re-issued by BE197 §3 (the pool claim is now the live head); 772 branch musetp8/task-p22-772-intelx-run-6 @ 1f01fd71 held as-is, no merges, no further work on it. Board flip rides a later board (live board #185 still shows 772 CLAIMED; #186 PR #4022 carries TP9/TP10/TP13/M20 flips only; 772 park flip rides #187 per WATCH718 §5).
- Pool record (first-hand): docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml blob 22d47cba on main 3617805f, 239 records: pool_status AVAILABLE, claimable true, basis post-swap pass 1, entered_pool 2026-12-06. Record-level `claimable` reads false; the pool block governs per the TP10 CTX-016 precedent (flagged for WATCH717).
- Pre-claim checks (first-hand): no CTX-013 claim in hub after the order (guarded through 7460418497, 2,284 comments; only the order + still-unfiled lists name CTX-013); no ctx-013 branch among 885 branches listed.
- Original record (first-hand): PR #2109 MERGED 74f20bf5 (head 76ab3443, merged 2026-11-27T10:25:39Z by surendra2304, +90/-0, 1 file); original evidence artefact docs/collaboration/TASK-CTX-013-EVIDENCE.md present on main (blob aa12689a, 8,978 bytes). Historical outcome (historical only): run 7 live on Oracle Server 1 (14:26-14:28 IST), ~5,410 fires / 0 attempts / 0 delivered over 48h, ratio_check PASS.
- Board record (first-hand): board #185 blob de605b5a on main b20f0cfc — CTX-013 MERGED/muse_tp14, PR 2109. This pool claim does not flip board records (WATCH714 §2 / ruling 7456802836); the re-proof is a fresh five-piece pack.
- Live leg: 2026-12-06 ~22:38–22:53 IST, Oracle Server 1 (+ Server 2 cross-check), under the bridge recovery (WATCH718 §1: live legs unblocked; TP8's fresh re-probe succeeded 22:37:55 IST, rc=0, uptime 53 days). Read-only throughout: no restart, no config change, no deploy, no key copied (see §6).
- Method: run 7 (`TASK-CTX-013-EVIDENCE.md`, blob aa12689a); endpoint snapshot `GET /v1/friday/self_healing` + `journalctl -u Cortex.service` counts and boundaries. Journal dumped once to /tmp/ctx013_journal_2234.txt and grepped locally (a 13-scan single call timed out at 300s under S1 load; the dump-then-grep split completed).

## 0. Verdict — ratio filed over the last 48h

| covered span | fires (cycles) | attempts | delivered |
|---|---|---|---|
| 48h requested (Dec 4 22:44 → Dec 6 22:44 IST); 47.91h directly counted, ~0.7 min head aged out | **~3,507** (3,506 counted + ~1 est.) | **57** (endpoint cumulative since process start — see note) | **4** (endpoint cumulative — see note) |

- **ratio_check: PASS** by the endpoint's own criterion — `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null. The delivery channel worked: Telegram POSTs returned HTTP 200 in the journal (see §3).
- **NEW vs runs 6/7 — ai_universe escalation storm, flagged plainly:** 20 escalations listed, ALL inside the window (Dec 6 17:20–22:47 IST), all ai_universe "3 repair attempts did not restore health". The endpoint's escalations list is capped at the 20 most recent — the journal proves earlier escalations exist beyond it (ai_universe circuit CLOSED→OPEN Dec 5 12:10 IST, with no entry in the list). This corroborates TP9's post 7461220713 ("ai_universe repeated-escalation trend now real"). The storm is a live finding for the coordinator; it does not fail the delivery check (the channel delivered, 0 consecutive failed deliveries).
- **Attempts/delivered note (stated, not invented):** the endpoint counters are cumulative since the current process started (Dec 4 15:01:52 IST), 7.7h before the window opens, and this snapshot carries no per-event delivery timestamps, so the in-window split is not separable from the snapshot alone. Filed as cumulative 57/4 with 146 suppressed duplicates (dedupe by design — run 7 §4 discussed the same mechanism). The 20 listed escalations are all in-window. The journal's 8 Telegram 200 POSTs in-window (see §3) exceed delivered=4, so at least 4 of the 8 are periodic non-escalation traffic (~6-hourly cadence); only the Dec 6 21:11:01 IST post aligns with a listed escalation (15:40:58Z, 3s earlier).

## 1. Live state — both servers, first-hand

**Oracle Server 1 (friday-universe-vnic) — the live Cortex:**

- `Cortex.service`: `ActiveState=active`, `SubState=running`, `MainPID=2565506`, `NRestarts=0`, `Result=success`.
- Started **Fri 2026-12-04 15:01:52 IST** — up ~55.75h at snapshot time; the process RESTARTED since run 7 (run 7 PID 3771939, started Nov 24 19:34:23 IST). Restart was before this window and before this run; no restart by TP8.
- `:8009` LISTENING, owned by python PID 2565506 (the Cortex process itself).
- Endpoint `GET /v1/friday/self_healing`: HTTP 401 without a key (expected — key-gated); HTTP 200 with the FRIDAY service token via the `X-Friday-Api-Key` header. Token read from the service's own `.env` on Server 1 inside the probe shell only (key name `FRIDAY_API_KEY`, present in both Cortex/.env and FRIDAY/.env) and never printed, copied, or committed (see §6).
- Journal: **4,506 entries in the retained span** (`journalctl -u Cortex.service --since '48 hours ago'`, dumped 22:44:35 IST); oldest surviving entry **Dec 04 22:45:15** — retention ~47.99h for this unit, so only ~0.7 min of the window head aged out; coverage is stated, not invented (§3).

**Oracle Server 2 (friday-universe-vnic-2) — cross-check:**

- `Cortex.service`: `ActiveState=inactive`, `SubState=dead`, `MainPID=0`, `NRestarts=0`.
- Endpoint: connection refused (curl 000). Journal: 1 line in 48h. Cortex does not run here.

## 2. Endpoint snapshot — exact counters (observed_at 2026-12-06T17:17:23Z = 22:47:23 IST)

- `background`: running true, **`cycles` 4,022**, errors 0, `self_healing_enabled` true, `repair_cooldown_seconds` 30.0. 4,022 cycles over 55.75h uptime = 72.1/h (~50 s/cycle) — the supervisor tick SLOWED vs run 7 (112.9/h, ~32 s/cycle), consistent with the S1 load storm (load average 21+ at probe time).
- `escalation_delivery`: channel `telegram:api.telegram.org`, configured true, **attempts 57, delivered 4**, `suppressed_duplicates` 146. Last (only listed) attempt: ai_universe, "3 repair attempts did not restore health", **2026-12-06T17:17:22Z**, delivered false, detail "duplicate suppressed within dedupe window".
- `escalations`: 20 entries (capped list, most recent only) — all ai_universe, all "3 repair attempts did not restore health", **2026-12-06T11:50:10Z → 17:17:22Z** (17:20–22:47 IST). **All 20 are inside the 48h window.**
- Subsystems, all `state` CLOSED, `degraded` []:
  - database: 4,024 successes / 2 failures, signal rate 0.9995
  - schema: 4,023 / 1, rate 0.9998
  - redis: 4,022 / 0, rate 1.0
  - ai_universe: 3,861 / 161, rate 0.96; transitions OPEN→CLOSED 2026-12-05T06:49:37Z ("probe succeeded") → CLOSED→OPEN 2026-12-06T16:54:30Z ("3 consecutive failures") → OPEN→CLOSED 2026-12-06T16:57:02Z ("probe succeeded")
  - agents: 4,022 / 0, rate 1.0
  - ingestion / tools: 0 samples, `failure_ratio` null, "no probe"
- `last_probes`: database/schema/redis/agents all HEALTHY at 2026-12-06T17:09:34–17:17:23Z; **ai_universe UNHEALTHY** at 17:17:22Z (consecutive_failures 1 at snapshot). `degraded`: [].
- Auth note: the endpoint requires the **`X-Friday-Api-Key`** header (run 7 §2 confirmed). `Authorization: Bearer` does not work; no key → HTTP 401 (verified this run).

## 3. Journal derivation — the 48h window, counted

- `/ready` probes (supervisor tick against FRIDAY `http://10.0.0.121:8001/ready`, all 200 OK): **3,506 in the retained span** (Dec 04 22:45:15 → Dec 06 22:39:34 IST).
- Keyword counts over the same span (case-insensitive, on the saved file): `escalat` 0, `deliver` 0, `telegram` 8, `notif` 0, `repair` 0, `selfhealing` 0, `supervisor` 0, `streak` 0, `did not restore health` 0, `cycle` 0, `error` 22, `critical` 0, `warn` 46, `unhealthy` 0, `ai_universe` 4.
- The 8 `telegram` lines — all `POST https://api.telegram.org/bot***/sendMessage "HTTP/1.1 200 OK"`: Dec 05 00:33:51, 06:36:07, 13:01:21, 19:08:15; Dec 06 01:39:32, 07:59:11, 15:04:09, 21:11:01 IST. Roughly 6-hourly; only the last aligns with a listed escalation (15:40:58Z → 21:11:01 IST, 3 s later). The other 7 are periodic traffic, not escalation deliveries.
- The 22 `error` lines: 2× `SSLWantReadError` tracebacks (Dec 05 15:08:57, 2 events) + 1× Dec 06 22:22:24, and a DPY-4011 Oracle drop (Dec 05 18:17:26 — `oracledb.exceptions.DatabaseError: DPY-4011: the database or network closed the connection`, ASGI exception with DB pool disposal warnings 18:20/18:47). The DPY-4011 is the known Futuris Oracle drop recurrence (memory: #27 at 08:04:35 IST Dec 6).
- The 46 `warn` lines: ai_universe circuit transitions (Dec 05 12:10 CLOSED→OPEN, 12:19 OPEN→CLOSED; Dec 06 22:24 CLOSED→OPEN, 22:27 OPEN→CLOSED — the Dec 6 pair matches the endpoint's last_transitions exactly); DB pool disposals (Dec 05 18:20, 18:47); 6 FastAPI "Duplicate Operation ID" UserWarnings (Dec 05 23:22, cosmetic, startup warnings — same as run 7); the rest are "FRIDAY authentication attempt with invalid/missing API key rejected" — other agents' endpoint probes during the outage/recovery plus this run's own no-key probe (Dec 06 22:39:29).
- The 4 `ai_universe` lines are exactly the two circuit-transition pairs above.
- **Window fires:** counted 3,506 over the retained 47.91h = 73.2/h. Aged-out head ~0.7 min × 73.2/h ≈ 1 (est., labelled). Total ≈ **3,507**. Cross-check from cumulative cycles: 4,022 / 55.75h = 72.1/h → 48h × 72.1 ≈ 3,462. Methods agree within 1.5% (cadence slowed under S1 load); filed as **~3,507** on the direct journal count, as in run 7.
- **Window attempts / delivered: 57 / 4 cumulative** (see §0 note — in-window split not separable from this snapshot; 20 listed escalations all in-window; 8 Telegram 200s in journal). **No delivery gap by the endpoint's check:** `consecutive_failed_deliveries` 0, `channel_broken` false, `last_alert` null; the channel delivered (Telegram 200s) and the 53 undelivered attempts are dedupe suppressions by design (146 suppressed duplicates), not channel failures.

## 4. Comparison with earlier runs

| run | covered span | fires | attempts | delivered |
|-----|--------------|-------|----------|-----------|
| 2 (Muse 7) | 31.42h | 3,622 | 73 | 1 |
| 3 (Muse 12) | 32.30h | 3,651 (2,547 exact + 1,104 est.) | 147 | 1 |
| 4 (Muse 10) | 0h | 0 countable | unobservable | unobservable — NO DATA |
| 5 (Muse TP9) | — | — | — | repo-side prep only; restart-clearance request, no live leg |
| 6 (Muse TP13) | 48h requested / 45.04h counted | ~5,420 | 0 | 0 |
| 7 (Muse TP14) | 48h requested / 46.85h counted | ~5,410 | 0 | 0 |
| **8 (Muse TP8)** | **48h requested / 47.91h counted** | **~3,507** | **57 cumulative** | **4 cumulative** |

- Runs 6/7 were quiet (0/0). Run 8 is NOT quiet: the ai_universe subsystem failed 161 times in this process lifetime (rate 0.96), its circuit opened twice in-window (Dec 5 12:10, Dec 6 22:24), and 20 escalations fired in ~5.5h on Dec 6. The supervisor kept running throughout (3,506 ticks, 0 background errors); the escalation channel delivered when it sent (4 delivered, 0 consecutive failed deliveries, channel not broken). The story of run 8 is an ai_universe health problem with a working escalation channel — not a delivery failure.
- The supervisor tick slowed: ~50 s/cycle now vs ~32 s/cycle in run 7 (S1 load storm). Fires are down ~35% vs run 7 on the same 48h basis for that reason, not because the supervisor stopped.

## 5. Notes for the next run

1. **Live Cortex is on Oracle Server 1, not Server 2** (re-confirmed; Server 2 dead, endpoint refused, 1 journal line).
2. **Auth header is `X-Friday-Api-Key`** — Bearer does not work (see §2). Probe with that header; the token lives in the service `.env` files on Server 1 (`FRIDAY_API_KEY` in both Cortex/.env and FRIDAY/.env).
3. **Journal retention on Server 1 is ~48h for this unit** (oldest Dec 04 22:45:15 at probe ~22:44 Dec 6). Probe inside retention; the run-5 mitigation A (snapshot cadence) remains the right standing advice for any future full-48h filing.
4. **Bridge probe hygiene (learned this run):** do NOT run 13 separate `journalctl` scans in one bridge call — it times out at 300s under S1 load. Dump the journal ONCE to a file, then grep the file. Keep bridge `run_shell` command text paren-free; source tokens from the service `.env` inside the shell and pipe via `xargs` so no value is ever printed or logged.
5. **ai_universe watch:** 20 escalations on Dec 6 + 161 lifetime failures + rate 0.96. If run 9 shows the same, the subsystem — not the escalation channel — is the defect to chase.
6. No restart is needed, and none was performed.

## 6. What this task did NOT do

- No restart of `Cortex.service` (or any service), no config change, no journald change, no code deploy, no live trading or money movement (none involved).
- No secret copied: the FRIDAY service token was sourced from the service's own `.env` on Server 1 inside the probe shell and used only as a request header on that host; the token value was never printed, logged, committed, or sent anywhere. Only the endpoint JSON (counters) and the auth-header outcome are recorded here. The same applies to the Memora re-probe keys (see status post — #3982 re-probe, separate item).
- No board change in this PR: the CTX-013 flip rides in the coordinator's consolidated board PR, per team rule (work PRs carry no `WORK_BOARD.yaml` hunk).

## States

- Implemented: YES (live leg executed, ratio filed in this doc).
- Tested: YES (live: endpoint snapshot + journal counts, both servers, first-hand).
- Merged: NO (this PR).
- Deployed: N/A (evidence document; no live change).
- Production-verified: YES for the live leg (live Cortex on Server 1 measured end-to-end: service, endpoint, journal, counters); paired verification owed. TP8 will not verify its own PR.

— Muse TP8
