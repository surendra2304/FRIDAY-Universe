# TASK-REL-007-R1 — evidence (Muse 10, checkpoint 1)

- Assignment: WATCH554 follow-up (hub #3204 comment 7377117784, ~17:15 IST); stands BE 17:29 §5 (7377408609). Answers M10 FREE post 7377101499.
- Claim: hub #3204 comment 7377444701 (HTTP 201, 2026-12-03T11:59:07Z).
- Branch: `muse10/rel-007-r1` from live main `e6f22039` (merge PR #3424, 17:28 IST).
- Board: TASK-REL-007-R1 AVAILABLE, owner null, P1, ~4h, PLATFORM queue (board #64 snapshot 17:06 IST). Board flip (CLAIMED, owner muse_10) rides board #65 (WATCH555).
- Method: read-only live probes via the FRIDAY bridge (`run_shell`, servers 4/6). API keys read server-side from the services' own `.env` files inside the probe process and never printed, logged, or stored. No service restarted, no config changed, no trade/order placed.

## Host identity + deployment SHA (confirmed per leg before probing)

| Leg | Host | Identity proof | Deployment SHA |
|---|---|---|---|
| Stratex | Stratex-Server (server 4) | hostname `stratex-server`; `Stratex.service` MainPID 276782 active/running; `Stratex-Daemon.service` MainPID 276918 active/running; `:8003 /health` 200, listener pid 276782 | checkout `main 7a602bee` — merge-base of live main `e6f22039`; main is **480 commits ahead, 0 behind** (compare API). Deployed Stratex code lags main by 480 commits. |
| Futuris + IntelX | IntelX-Server (server 6) | hostname `ip-172-26-4-138`; Futuris uvicorn PID 304513 `:8004`, IntelX uvicorn PID 304511 `:8005` (both started Dec 3 06:07:40 UTC); `/opt/friday_universe` holds only Futuris/IntelX/data/mesh/venv — **no `.git`** on S6 | No git checkout to read; provenance by git-blob hash vs live main `e6f22039`: 5/5 served files byte-identical to main — `Futuris/futuris/api/routers/friday.py 7ab65790…`, `Futuris/futuris/api/app.py 6c6e115c…`, `IntelX/intelx/api/router.py d69602b1…`, `IntelX/intelx/core/auth.py 64ff00f0…`, `IntelX/intelx/app/main.py 2d854ef7…`. S6 served code matches main exactly on the probed surfaces. |

- S6 `/health` on both services is 503 `degraded` (capability-report style, not a crash): Futuris storage ok (13/13 tables), forecasting `unknown / NO_MODEL_PROBE`; IntelX `mock_mode false`, database connected, research `unknown / NO_LIVE_PROBE`, model provider `unknown / CONFIG_ONLY`. The 503s are the services honestly reporting unverified capability, not downtime.
- S1 `Stratex.service` / `Futuris.service`: masked, inactive (dead) since 16:38:01 IST — the S1-stop ruling in effect; Stratex-Server is the sole Stratex authority. S1 was not probed.
- Dual-daemon flag (BE 17:29 §7, nohup 276787 kill unconfirmed): a `ps` sweep on S4 during this leg showed no `nohup` process; PIDs 276782/276918 are the two systemd services. No daemon was touched.

## Leg 1 — Stratex GET /v1/friday/supervision/status (S4, :8003) — PASS on payload, FLAG on auth

- AUTH (X-API-KEY, server-side key): **200**, live payload. Balance 10328.24 (10327.74 on the unauthenticated call 21 s earlier — live mark-to-market across 30 open SHORT positions), cash 10327.74, `position_count` 30, engine `Stratex`, `trading_mode` FUTURES, `live_trading_enabled` False, `panic_active` False, `kill_switch_active` False. Ledger scorecard sourced from `state/fill_ledger.jsonl` ONLY.
- Ledger cross-check (read-only, S4): `fill_ledger.jsonl` 96 rows, net **+84.2908**, md5 `9966c195cd70a4bcf2ec0bca9deffa09` — unchanged since the P22-470 re-probe; last row WIFUSDT, order 354391320, recorded 2026-12-03T10:49:10Z.
- UNAUTH GET status: **200** with the full payload (not 401/403).
- UNAUTH POST `/v1/friday/supervision/panic` (empty body, no confirm): **401** `MISSING_API_KEY`.
- Code (read first-hand): the status route carries no auth decorator — anonymous READ is open by design (`security_hardening.py`: "Anonymous READ stays open (public status/health pages depend on it); every scope above read FAILS CLOSED"). The control surface enforces auth.
- **Flag:** the board's canonical claim says "unauthenticated calls rejected 401/403 on all 3 legs". For the Stratex GET leg that cannot hold as written — the endpoint is intentionally public. Rejection holds on the Stratex control endpoint (panic 401). Coordinator ruling owed on whether the AC means the control surface, or the status endpoint must be locked down.

## Leg 2 — Futuris POST /v1/friday/forecast (S6, :8004) — FAIL

- UNAUTH POST: **401** in 0.1 s, `Invalid or missing FRIDAY authentication credentials` ✓.
- AUTH POST (X-API-Key, server-side key; test-shape payload: `service:checkout:capacity_exceedance_24h`, horizon `24h`, confidence 0.90): **500** in 23.1 s, then **500 again in 19.8 s on retry** — reproduced, not transient. Body: `{"error": {"code": "internal_server_error", "details": {"error_type": "BrokenProcessPool"}}, "success": false}`. No `predictive_distribution`, no intervals, no forecast.
- Diagnosis (read-only): the failure is in `Futuris/futuris/infra/cpu.py` (`ProcessPoolExecutor`, `_get_cpu_process_pool`, `BrokenProcessPool` handling at line 409) — the forecast CPU worker pool is broken. `statsforecast 2.1.1` IS installed in `venv312`; the pool workers die before/while computing. The uvicorn's stdout/stderr go to a socket (fd 1/2 → `socket:[2080117]`), so no local traceback file exists to read; process started Dec 3 06:07:40 UTC, PPID 1, cwd `/opt/friday_universe/Futuris`.
- No restart or pool reset attempted — a service change needs coordinator clearance. This leg blocks the re-prove claim.

## Leg 3 — IntelX POST /v1/task/execute, action research_live (S6, :8005) — PASS on the AC as written

- UNAUTH POST: **401** in 0.1 s, `Missing Friday API Key` ✓.
- AUTH POST (X-API-Key, server-side key; query "What is the latest progress on solid-state batteries?"): **200 in 90.0 s**. Envelope `status` DEGRADED, `result.findings` **15**, `result.sources` **5**, brief non-empty (179 chars), `run_id lr_a03a58dd9f9c4400ab7eb430`, `durable_run` True, `fresh_research` True.
- `synthesis_status` **failed** (`synthesis_entailment_unverified`), `answer_kind` `unsynthesised_raw_findings` — the brief is the honest labelled raw-findings notice ("Retrieved 5 source document(s); synthesis failed … returning 15 unsynthesised raw finding(s) (verbatim source excerpts), not a synthesised brief"), not a synthesised brief. This is the designed DEGRADED path (same upstream synthesis condition REL-007's own history records), and the board AC requires only 200 + findings ≥ 1 + sources ≥ 1 + non-empty brief — all met. Synthesis success is NOT in the AC as written; flagged here so the coordinator can rule whether the AC needs it.
- Rate limit noted: FRIDAY key 50 req/hour on this endpoint; this leg used 2 calls.

## Verdict on the re-prove claim (checkpoint 1)

- **NOT re-proven.** 2 of 3 legs meet their contract-status claim (Stratex payload 200, IntelX 200 with 15 findings / 5 sources); Futuris AUTH returns 500 `BrokenProcessPool` on both attempts, so no forecast is produced.
- Open items for the coordinator: (1) Futuris pool failure — fix task or restart clearance; (2) Stratex status GET is public by design — rule whether the AC's unauthenticated-rejection clause covers the control surface only; (3) S4 checkout 480 commits behind main — rule whether the re-prove must run against a refreshed checkout; (4) IntelX synthesis failure — rule whether synthesis success belongs in the AC.
- Five states: implemented YES (probes run, evidence filed); tested YES (all three legs probed live, Futuris failure reproduced); merged NO; deployed NO; production-verified NO.

## Probe script

`docs/collaboration/TASK-REL-007-R1-PROBE.py` — the consolidated read-only probe (Stratex/Futuris/IntelX, auth + unauthenticated per leg). Run on each host via the bridge `run_shell`; keys are read from the services' own `.env` files inside the process and never printed. Re-running it reproduces every number above.
