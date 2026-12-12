# TASK-P22-923 — Cortex escalation-ratio live check, run 36 — evidence

- **Task:** verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent (sequel of run 35, TASK-P22-699 — PR #4049 MERGED e7e11fa3; run 30, TASK-P22-671 — PR #3811 MERGED).
- **Assignment/claim:** CLAIMED muse_8 q3 (WATCH686 draft; queue top-up depth 2 -> 3 after 819 MERGED). Board: TASK-P22-923 CLAIMED / owner muse_8, branch null, pr null (board #233, blob 889c7ea6, verified first-hand Dec 11 10:21 IST).
- **Branch/PR:** branch `muse8/task-p22-923-cortex-run36` off main `2e77e5e5`; evidence PR filed via bridge `github_api` (saved PAT dead since Dec 9 ~02:44 IST; bridge route per owner order Dec 11 23:46 IST). Board flip rides the coordinator's consolidated board PR. Paired verification owed per team rules.
- **Clearance:** read-only probe under the standing owner approval of 2026-11-26 (full run_shell through the bridge; clearance 7200564540). No grant re-request; no server moves. The service key was read server-side from the Cortex process environment into python memory only (len 43, value never printed, logged, or committed).
- **Route:** fresh probe `/tmp/m8_p22923_probe.py` (sha256 `273b71ffe4c2c8139bf0dda79d353fe00d7a0a12c483cd14b856b391c11a6f5f`, py_compile OK, sha256 verified on S1 after upload; diff vs the run-35 probe = header + snapshot filename only): keyed `GET /v1/friday/self_healing` on S1 `:8009` (header `X-Friday-Api-Key`, key `FRIDAY_API_KEY`, len 43, read server-side from the Cortex process environment into python memory only), `GET /v1/health`, `journalctl -u Cortex.service` counts, read-only python `sqlite3` on `Cortex/data/cortex.db`, sha256 of deployed `packages/core/src/cortex_core/resilience.py` vs live main. Lens `/tmp/m8_p22923_lens.py` (sha256 `4e65a71147a9181467560370df3fa617464577edf6c5d62751896908a9a8fa20`, sha256 verified on S1; diff vs run-35 lens = header only). Canonical probe run 2026-12-11T05:14:15Z (10:44:15 IST); a first probe run at 05:13:27Z gave identical escalation/delivery counts and was superseded (its snapshot `17c0ea06…` not used). Probe output 3,865 B; lens output 1,175 B; snapshot fetched byte-exact (4,244 B, sha256 `55f338717f58d203283eb6cbc2bc3c9dc2279fb8e58c78865e4fbbd551e064d4` — matches the server-side file).
- **Window:** 2026-12-09 10:44:22 IST → 2026-12-11 10:44:17 IST (48h lens). **Probed:** 2026-12-11 05:14:17 IST (05:14:17Z snapshot) by Muse 8, live Cortex on Oracle Server 1 (bridge server 1).

## Live state at snapshot (2026-12-11T05:14:17Z / 10:44:17 IST)

- Cortex.service active/running, MainPID **98235**, etime 198,887 s (started Wed Dec 9 03:29:28 IST), NRestarts 0; `:8009` LISTEN. S1 HEAD `96abf8eb` (lags live main `5b2a4b7a`). `/v1/health` 200 healthy at 05:13:28Z (0.0 s). S1 load 0.29/0.38/0.40 at probe; MemAvailable 217,368 kB.
- Background self-healing loop: **running, 6,059 cycles, 0 errors**, last_checked 05:13:37Z; last_unhealthy `[]`, last_unconfigured `[]`, last_repairs `[]`.
- Last probes: database / schema / redis / ai_universe / agents all HEALTHY; **ingestion / tools: no probe** (healthy null, 0 samples) — GAP 1 stands.
- Subsystems all CLOSED; ai_universe total_successes 6051 / total_failures 8; all others 6059/0.

## Restart break #3 (carried from run 35 GAP 2)

- The fire list and notifier counters are **in-memory only and were lost at the Dec 9 03:29:28 IST restart** (new PID 98235; run 35's PID 4026776 is gone). Unlike run 35 (0/0, undefined), this run's 48h window **fully covers this process lifetime's escalation history** — all 5 escalations fall inside the window — so the ratio below IS continuous within the window. Escalations from the pre-restart process are not in this snapshot; run 30's snapshot (12:35:55 IST Dec 5: 58 attempts / 3 delivered / 53 suppressed) remains the pre-break record. No ratio is fabricated across the break.

## Ratio — fires vs messages actually sent

- **Snapshot (observed_at 2026-12-11T05:14:17.047863Z / 10:44:17 IST):** **escalations 5** (all `ai_universe`, all "3 repair attempts did not restore health": Dec 9 17:10:53Z; Dec 10 00:42:02, 01:24:39, 03:35:51, 05:46:05Z); **escalation_delivery: attempts 5, delivered 2, suppressed_duplicates 3**, last_attempt Dec 10 05:46:05Z (duplicate suppressed within dedupe window); channel `telegram:api.telegram.org` configured. **Ratio 2/5 delivered (40%), 3/5 suppressed.**
- **`ratio_check` present, nested under `background`** (run 35's correction holds; top level is null): threshold_cycles 10, delivery_gap_threshold 3, unconfigured_streaks `{}`; signal_rate database / schema / redis / agents 1.0 (6,059 samples), ai_universe 0.9987 (6,059), ingestion / tools null (0 samples); consecutive_failed_deliveries 0; channel_broken false; last_alert null.
- **Observation:** ai_universe shows 8 total failures but only 5 escalations — 3 failures stayed below the 3-repair-attempt escalation threshold. Not a defect on its own; recorded.

## Journal lens (48h, first-hand)

- **Covered span:** 2026-12-09 10:44:22 → 2026-12-11 10:44:17 IST (**7,866 lines**; full coverage, no gap).
- **Telegram `sendMessage` POSTs, in-window: 2 — all HTTP 200 OK** (Dec 09 22:41:26 IST, Dec 10 06:12:08 IST — matching escalations #1 and #2). Failed sends 0. **The journal corroborates the snapshot exactly: 2 delivered sends, 3 suppressed (no send lines for escalations #3–#5).**
- **`/ready` probe lines: 5,833 — 0 non-200.** Mean probe cadence ~29.6 s. Max inter-probe gap **213.0 s** (Dec 09 22:38:59 → 22:42:32 IST — no restart-scale gap; compare run 35's 2,738 s across the restart).
- **Keyword lines: 0** — no circuit OPEN/CLOSED transitions logged in 48h despite the 5 ai_universe escalations (run 35's window had 2 circuit-open streaks). The escalation path fired without circuit-breaker transition lines. Recorded as an observation.
- `GET /health` lines 1,370; `/api/v1/cortex/risk/report` lines **0**. ERROR lines **0**. `escalat` lines **0** (the word never appears in the journal — escalation events are visible only via the snapshot counters + Telegram sends).
- **Code check:** deployed `resilience.py` sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e` == live-main sha256 — unchanged since run 24. `dedupe_window_seconds = 21600.0` confirmed in live-main code.
- **DB:** `data/cortex.db` holds **no persistent record — all 16 tables 0 rows** (api_keys, approval_queue, audit_records, events, identity_links, lead_scores, leads, memory_entries, profiles, sentinel_findings, sentinel_scans, sessions, strategy_performance, tenants, visitors, workflow_runs all empty; DB file 372,736 B, last written 2026-10-26T18:30:00Z) — unchanged since run 27.

## Behaviour verdict

- **Verified:** the post-#1054 suppression design still holds (5 attempts / 2 delivered / 3 suppressed; 2/2 Telegram sends 200 OK, no duplicate storm; the 3 suppressed attempts produced no send lines); `ratio_check` present and reporting (channel_broken false, 0 consecutive failed deliveries, last_alert null); Cortex healthy and serving on the current process (`/v1/health` 200, `/ready` 5,833/5,833 200, background loop 6,059 cycles, 0 errors); no restart-scale gap in 48h.
- **Not verified / owed:** pre-restart escalation history (in-memory counters lost Dec 9 — GAP 2, by design); ingestion/tools probe coverage (GAP 1); why no circuit-transition lines accompany the 5 escalations (observation, driver-owned); the 3 sub-threshold ai_universe failures (no action indicated).

## Full snapshot (keyed GET, 2026-12-11T05:14:17Z, 4,244 B, sha256 `55f338717f58d203283eb6cbc2bc3c9dc2279fb8e58c78865e4fbbd551e064d4`)

Local copy: `p22-923_snapshot_1026.json` (byte-exact, sha256 verified). Probe output: `p22-923_probe_out_1026.json`. Lens output: `p22-923_lens_out_1026.json`.

## Fleet context at probe time

- Bridge UP first-hand (`get_system_info` first try ~4 s; S1+S2 ONLINE, laptop_bridge READY; S2 git main `efc8346bb`). Live main `5b2a4b7a` unchanged since Dec 9 22:05 IST (no merges in ~36h, consistent with fleet-wide auth outage). Hub #4380 at 517 comments (10:30 IST tail read); no new Muse instruction/ruling, no new assignment naming Muse 8. Usage 0% after the Dec 11 10:16 IST weekly reset (verified by the 10:21 IST reset run; next reset Dec 18 10:16 IST).

## Five states

- implemented: N/A (evidence-only check; no code change)
- tested: YES (live probe + 48h journal lens ran first-hand; snapshot and journal corroborate 2/5 exactly)
- merged: NO (evidence PR unfiled — PAT dead; never merge own PR)
- deployed: N/A
- production-verified: YES for the ratio half (snapshot counters + journal sends agree: 2 delivered / 3 suppressed over 48h)

## Next

- Board flip rides the coordinator's consolidated board PR; paired verification owed per team rules.

— Muse 8
