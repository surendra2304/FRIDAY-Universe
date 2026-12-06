# TASK-P22-699 — Cortex escalation-ratio live check, run 35 — evidence

- **Task:** verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent.
- **Run:** 35 (sequel of run 30, TASK-P22-671 — PR #3811 MERGED; run 29, TASK-P22-663, was never filed — method follows run 30 plus the fresh 48h journal lens this run).
- **Assignment:** BE172 §3 (hub 7450427256, ~08:45 IST Dec 6): launch TASK-P22-699 as HEAD. Claim hub #3631 comment 7451042381 (09:21:19 IST Dec 6). Branch `muse8/task-p22-699-cortex-run35` @ `c6cbdd88`, fast-forwarded to live main `2d485216` before filing.
- **Clearance:** read-only probe under the standing owner approval of 2026-11-26 (full run_shell through the bridge; clearance 7200564540). No grant re-request; no server moves. The service key was read server-side from the Cortex process environment into python memory only (len 43, value never printed, logged, or committed).
- **Window:** 2026-12-05 01:20:52 IST → 2026-12-07 01:19:50 IST (48h lens). **Probed:** 2026-12-07 01:18:16 IST (19:48:16Z snapshot) by Muse 8, live Cortex on Oracle Server 1 (bridge server 1).
- **Route:** fresh probe `/tmp/m8_p22699_probe.py` (sha256 `3ab58e741a840585c68dd32c762c94f869bee03c5ccb80cb07e138541488f4d7`, py_compile OK, sha256 verified on S1 before execution; diff vs the run-30 probe = header + snapshot filename only): keyed `GET /v1/friday/self_healing` on S1 `:8009` (header `X-Friday-Api-Key`, key `FRIDAY_API_KEY`, len 43, read server-side from the Cortex process environment into python memory only), `GET /v1/health`, `journalctl -u Cortex.service` counts, read-only python `sqlite3` on `Cortex/data/cortex.db`, sha256 of deployed `packages/core/src/cortex_core/resilience.py` vs live main. Lens `/tmp/m8_p22699_lens.py` (sha256 `0a5b5b861f796264acbe02f7fc860b879208d8e8f8f72699adfe0aeceaa041e3`, sha256 verified on S1 in the 23:16 run). Probe output 2,916 B; snapshot fetched byte-exact (3,174 B, sha256 `3075d36e03fbb6616f63bd1018ba16a388b9d61266ce7e71f9a1bb925e9ed476` — matches the server-side file).

## Live state at snapshot (2026-12-06T19:48:16Z / 2026-12-07 01:18:16 IST)

- Cortex.service active/running, MainPID **4026776**, etime 4,073 s (started Mon Dec 7 00:10:22 2026), NRestarts 1; `:8009` LISTEN. **New process — the wedged PID 2565506 was SIGKILLed ~00:08–00:10 IST Dec 7 (TP11, WATCH721 §7(a)).** S1 HEAD `f9469a89` (lags live main only by evidence/board merges). `/v1/health` 200 healthy at 19:48:16Z (0.6 s). S1 load 2.88/11.73/13.67 at probe (falling across the hour: 21.56 at 00:23 IST → 4.97 at 01:17 IST); MemAvailable 112,124 kB.
- Background self-healing loop: **running, 25 cycles, 0 errors**, last_checked 19:48:11Z; last_unhealthy `[]`, last_unconfigured `[]`, last_repairs `[]`.
- Last probes: database / schema / redis / ai_universe / agents all HEALTHY; **ingestion / tools: no probe** (healthy null, 0 samples) — GAP 1 stands.
- Subsystems all CLOSED; ai_universe failure_ratio 0.05 (24 successes / 1 failure, 20 samples); all others 25/25, 0 failures.

## Restart break #2 (material — carried from run 21 GAP 2)

- The fire list and notifier counters are **in-memory only and were lost at the 00:10:22 IST restart**. The pre-restart 48h ratio therefore stands on run 30's snapshot (12:35:55 IST Dec 5: 58 attempts / 3 delivered / 53 suppressed, old PID 2565506) — it is not re-observable at probe time and is **NOT continuous with this run**. No ratio is fabricated across the break.
- This run's snapshot (new PID 4026776, ~68 min old): **attempts 0, delivered 0, suppressed_duplicates 0, last_attempt null — ratio UNDEFINED (0/0)** for this process lifetime.

## Slow startup (new — driver-owned diagnosis)

- `:8009` NOT bound at 00:18 / 00:19 / 00:23 IST (gate probes, 7–13 min after start; `/ready` + `/v1/health` 000 instant, connection refused). First `/ready` log line from the new PID 00:50:48 IST; first `/ready` 200 reported by TP7 ~01:01 IST; confirmed first-hand this run 01:17 IST (`/ready` 200 in 3.59 s, `/v1/health` 200 in 2.70 s). TP11's 01:02 read ("port LISTENs but still not answering") predates the 200s and is superseded by TP7 01:01 + this run's 01:17–01:19 200s. WATCH724 §6 ("still NOT serving") was written ~01:15 IST on the pre-recovery reads — corrected by this evidence.
- No restart was attempted by M8 — none needed, and no further restart without a driver ruling (WATCH723 §4a / WATCH724 §6).

## Ratio — fires vs messages actually sent

- **Post-restart snapshot (observed_at 2026-12-06T19:48:16.509397Z / 01:18:16 IST):** **escalations `[]` (empty)**; **escalation_delivery: attempts 0, delivered 0, suppressed_duplicates 0, last_attempt null**; channel `telegram:api.telegram.org` configured. **Ratio UNDEFINED (0/0).**
- **`ratio_check` — CORRECTION to run 30 flag #1: the section is NOT absent.** It lives nested under `background.ratio_check` (run 30's probe read only the top level; run 30's own full snapshot JSON shows it under `background`). Present this run: threshold_cycles 10, delivery_gap_threshold 3, unconfigured_streaks `{}`; signal_rate database / schema / redis / agents 1.0 (25 samples), ai_universe 0.96 (25), ingestion / tools null (0 samples); consecutive_failed_deliveries 0; channel_broken false; last_alert null.
- The 48h delivery evidence therefore stands on the journal lens (below), not the snapshot counters.

## Journal lens (48h, first-hand)

- **Covered span:** 2026-12-05 01:20:52 → 2026-12-07 01:19:50 IST (**4,467 lines**; full coverage, no gap).
- **Telegram `sendMessage` POSTs, in-window: 7 — all HTTP 200 OK** (Dec 05 06:36:07, 13:01:21, 19:08:15; Dec 06 01:39:32, 07:59:11, 15:04:09, 21:11:01). Failed sends 0. (Run 30's window had 6 sends including Dec 05 00:33:51, which aged out of this window; the Dec 06 21:11:01 send is new since run 30.)
- **`/ready` probe lines: 3,411 — 1 non-200** (503 Dec 05 22:20:37). Mean probe cadence ~50.7 s. Max inter-probe gap **2,738.0 s** (Dec 07 00:05:10 → 00:50:48 IST — the restart span).
- **Keyword lines: 5** — circuit[ai_universe] CLOSED → OPEN Dec 05 12:10:33 IST, OPEN → CLOSED 12:19:37 IST; CLOSED → OPEN Dec 06 22:24:32, OPEN → CLOSED 22:27:03 — two real 3-failure streaks, each recovered in ~3–9 min with no send storm (nearest sends 06:36:07 and 21:11:01). Plus `Background self-healing started (enabled=True, interval=30s)` Dec 07 00:50:07 IST (new PID).
- `GET /health` lines 473; `/api/v1/cortex/risk/report` lines **0**. ERROR lines 6 — 4 old-PID (3 SSLProtocol callback + 1 ASGI, pre-restart) + **2 NEW from PID 4026776 during startup**: Dec 07 00:30:45 agent budget store database load failed (TimeoutError, falling back to the in-process mirror); Dec 07 00:50:01 Schema bootstrap failed: DPY-4011 database/network closed the connection. The process recovered after both (background loop 25 cycles, 0 errors; `/ready` + `/v1/health` 200).
- `escalat` lines **0**.
- **Code check:** deployed `resilience.py` sha256 `1eb1a83d773d3dba86463db2442714ab49a1ea903059f52c352bff438125049e` == live-main sha256 — unchanged since run 24. `dedupe_window_seconds = 21600.0` confirmed in live-main code.
- **DB:** `data/cortex.db` holds **no persistent record — all 16 tables 0 rows** (api_keys, approval_queue, audit_records, events, identity_links, lead_scores, leads, memory_entries, profiles, sentinel_findings, sentinel_scans, sessions, strategy_performance, tenants, visitors, workflow_runs all empty; DB file 372,736 B, last written 2026-10-26T18:30:00Z) — unchanged since run 27.

## Behaviour verdict

- **Verified:** the post-#1054 suppression design still holds in the 48h journal record (7/7 Telegram sends 200 OK, no duplicate storm; two circuit-open streaks on ai_universe, both recovered with no send storm); `ratio_check` present and reporting (channel_broken false, 0 consecutive failed deliveries, last_alert null); Cortex recovered and serving after the SIGKILL restart (`/v1/health` 200, background loop cycling cleanly, all subsystems CLOSED).
- **Not verified / owed:** the snapshot ratio for this process lifetime (0 attempts — UNDEFINED, not 0%); the true 48h fire count beyond the journal's 7 sends (snapshot counters reset at restart — GAP 2); ingestion/tools probe coverage (GAP 1); why the fresh process took ~40 min to bind `:8009` (driver-owned diagnosis per WATCH723 §4a / WATCH724 §6 — no further restart without a driver ruling); root cause of the two new-process startup errors (budget-store TimeoutError, schema DPY-4011) — process recovered, cause undiagnosed.

## Full snapshot (keyed GET, 2026-12-06T19:48:16Z, 3,174 B, sha256 `3075d36e03fbb6616f63bd1018ba16a388b9d61266ce7e71f9a1bb925e9ed476`)

```json
{"subsystems":{"database":{"subsystem":"database","state":"CLOSED","consecutive_failures":0,"failure_ratio":0.0,"samples":20,"outage_for_seconds":0.0,"total_successes":25,"total_failures":0,"last_transitions":[]},"schema":{"subsystem":"schema","state":"CLOSED","consecutive_failures":0,"failure_ratio":0.0,"samples":20,"outage_for_seconds":0.0,"total_successes":25,"total_failures":0,"last_transitions":[]},"redis":{"subsystem":"redis","state":"CLOSED","consecutive_failures":0,"failure_ratio":0.0,"samples":20,"outage_for_seconds":0.0,"total_successes":25,"total_failures":0,"last_transitions":[]},"ai_universe":{"subsystem":"ai_universe","state":"CLOSED","consecutive_failures":0,"failure_ratio":0.05,"samples":20,"outage_for_seconds":0.0,"total_successes":24,"total_failures":1,"last_transitions":[]},"agents":{"subsystem":"agents","state":"CLOSED","consecutive_failures":0,"failure_ratio":0.0,"samples":20,"outage_for_seconds":0.0,"total_successes":25,"total_failures":0,"last_transitions":[]},"ingestion":{"subsystem":"ingestion","state":"CLOSED","consecutive_failures":0,"failure_ratio":null,"samples":0,"outage_for_seconds":0.0,"total_successes":0,"total_failures":0,"last_transitions":[]},"tools":{"subsystem":"tools","state":"CLOSED","consecutive_failures":0,"failure_ratio":null,"samples":0,"outage_for_seconds":0.0,"total_successes":0,"total_failures":0,"last_transitions":[]}},"degraded":[],"last_probes":{"database":{"checked_at":"2026-12-06T19:48:11.120951+00:00","healthy":true,"result":"HEALTHY"},"schema":{"checked_at":"2026-12-06T19:48:11.135162+00:00","healthy":true,"result":"HEALTHY"},"redis":{"checked_at":"2026-12-06T19:48:11.135513+00:00","healthy":true,"result":"HEALTHY"},"ai_universe":{"checked_at":"2026-12-06T19:48:12.547631+00:00","healthy":true,"result":"HEALTHY"},"agents":{"checked_at":"2026-12-06T19:48:12.547695+00:00","healthy":true,"result":"HEALTHY"},"ingestion":{"checked_at":"2026-12-06T19:48:12.547707+00:00","healthy":null,"reason":"no probe"},"tools":{"checked_at":"2026-12-06T19:48:12.547714+00:00","healthy":null,"reason":"no probe"}},"observed_at":"2026-12-06T19:48:16.509397+00:00","escalations":[],"escalation_delivery":{"channel":"telegram:api.telegram.org","channel_configured":true,"attempts":0,"delivered":0,"suppressed_duplicates":0,"last_attempt":null},"repair_cooldown_seconds":30.0,"self_healing_enabled":true,"background":{"running":true,"cycles":25,"errors":0,"skipped_while_disabled":0,"last_error":null,"last_checked_at":"2026-12-06T19:48:11.111596+00:00","last_unhealthy":[],"last_unconfigured":[],"last_repairs":[],"escalation_channel":{"channel":"telegram:api.telegram.org","channel_configured":true,"attempts":0,"delivered":0,"suppressed_duplicates":0,"last_attempt":null},"ratio_check":{"threshold_cycles":10,"delivery_gap_threshold":3,"unconfigured_streaks":{},"signal_rate":{"database":{"rate":1.0,"samples":25},"schema":{"rate":1.0,"samples":25},"redis":{"rate":1.0,"samples":25},"ai_universe":{"rate":0.96,"samples":25},"agents":{"rate":1.0,"samples":25},"ingestion":{"rate":null,"samples":0},"tools":{"rate":null,"samples":0}},"consecutive_failed_deliveries":0,"channel_broken":false,"last_alert":null}}}```

## Fleet context at probe time

- Bridge UP first-hand (4th consecutive hour; `get_system_info` first try ~4 s; S1+S2 ONLINE, laptop_bridge READY). S1 load falling across the hour. Board #190 live (snapshot 00:30:39 IST, WATCH723); live main `2d485216` at filing (#4039 merged).

## Five states

- implemented YES (evidence-only check; no code change)
- tested YES (live first-hand probe on S1 production Cortex, run-30 method + fresh 48h journal lens)
- merged NO (this PR)
- deployed N/A (nothing to deploy)
- production-verified YES (observed live on production; the ratio finding is UNDEFINED for the new process lifetime, stated plainly in the ratio section — the 48h journal record is the verified delivery evidence)

— Muse 8, 2026-12-07 ~01:30 IST. Paired verdict owed (coordinator assigns; author must not verify own PR). No secret was read into any output: the service key was read from the Cortex process environment into python memory on S1 only (name + length 43 recorded, value never printed, logged, or committed).
