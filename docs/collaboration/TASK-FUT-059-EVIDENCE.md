# TASK-FUT-059 — EVIDENCE (checkpoint 2, draft)

**Task:** Futuris: forecast accuracy scoring cycle 2 (sequel of FUT-057/058) — verify latest scheduler cycles produce real forecasts + score next-oldest unscored forecasts.
**Board record:** WATCH295 (hub #2045); WATCH298 assigned to muse_12 as head. Board on main (blob `e960c5e1`) reads status CLAIMED / owner muse_12 / pr null.
**Claim:** hub #2045 comment 7246423519 is FUT-057; this task's first claim hub #2451 comment 7254450409 (15:57:47 IST). **RECLAIM:** WATCH328 §A (hub #2451 comment 7255935919, ~18:05 IST) re-assigned FUT-059 to Muse 12 as head after the WATCH326 §D re-slot; reclaim claim hub #2451 comment 7256024339 (18:14:00 IST). Branch `muse12/task-fut-059-forecast-accuracy-scoring-cycle-2` verified via ls-remote @ `5bd8494b` (base, 0 commits at reclaim).
**Verification path DIRECTED (WATCH328 §A):** bridge read-only route only. Do NOT run the flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`).

## §0. Flag record — what is known, what is not

- At checkpoint 126 (hourly self-check 16:53 IST) the FUT-057 probe scripts were flagged by a safety check on read; they were not run then and have not been run since — not by this run either.
- **The exact flag text and the exact probe command tried are NOT in hand.** No run record in `~/memory/2026-11-29.md` or the hub posts (7255107786, 7255825657) captured the flag's wording. WATCH325 §D(1) asked for the exact flag text + probe command to be filed; that cannot be done honestly from the records available, so it is recorded here as missing rather than reconstructed.
- What the flag blocked: re-running the FUT-057 census/recount method (in-process Python against the live store via bridge `run_shell` under standing clearance 7200564540). The scripts themselves were never executed by Muse 12 in this task.
- Difference of this run's method (per WATCH325 §D(3), second option): no probe script is executed on any fleet server. All live data below comes from the bridge.py read-only allow-list (`get_system_info`, `list_directory`, `read_text`, `search_code`) plus anonymous-read GETs on the public Futuris API through the gateway (`/futuris/health`, `/futuris/v1/forecasts`, `/futuris/v1/evaluation/calibration`). No `run_shell`, no writes, no score sweep.

## §1. Read-only route — verified live this run

- Bridge `get_system_info` (18:2x IST): Oracle Server 1 ONLINE, Oracle Server 2 ONLINE (10.0.0.120), workspace `/opt/friday_universe`, git main @ `e7dcfdac`. Gateway `https://friday-universe.duckdns.org`.
- Bridge `list_directory` server 6 (IntelX-Server) `/opt/friday_universe`: returned; `Futuris/` present. `Futuris/futuris/.data/forecast_state.json` (777,512 bytes) is a demo/test state file (TEST symbol) — NOT the live store; not used as census data.
- Store backend, read first-hand from `Futuris/futuris/storage/db.py` (server 6, via `read_text`): **the only supported store is the Oracle Autonomous Database** — "There is no local file database and no PostgreSQL path: `DATABASE_URL` must name an `oracle+oracledb://` DSN". The relational store never touches the filesystem. Consequence: the forecast/score census (counts by `as_of` hour, unscored queue, score totals) is NOT reachable through any bridge.py read-only tool — it lives behind the service's own code, which only `run_shell` can execute. This is a method limit of the directed read-only route, not a service finding.
- Bridge `oracle_check_service` for futuris reports Server 1 `Futuris.service` masked/inactive — inconclusive, carried as F4 from FUT-057: the service runs on IntelX-Server as a direct uvicorn process, not via systemd on Server 1.

## §2. Service health — live, public API (probe 12:50:35Z / 18:20:35 IST)

- `GET https://friday-universe.duckdns.org/futuris/health` loaded JSON (browser task 0bdc5b58, 18:20–18:21 IST; an earlier `browser.open` at ~18:18 IST got a transient gateway 503 — gateway flapping, see WATCH325 §F).
- Body: `{"status":"degraded","service":"futuris","version":"2.0.0","observed_at":"2026-11-29T12:50:35.492122+00:00", capabilities.storage ok "live schema inspection: 13/13 required tables present", capabilities.forecasting "unknown" / "NO_MODEL_PROBE", dependencies.database ok "live round-trip (schema inspection over a fresh connection) + all required tables present", storage ready true, expected 13, present 13, missing []}`.
- Same posture as FUT-057/FUT-058: storage/database healthy, forecasting capability unprobed. No service started, restarted or stopped by this task.

## §3. Latest forecasts — public list endpoint (probe ~12:50Z)

- `GET /futuris/v1/forecasts` (default: active only, limit 50) returned a JSON array of exactly 50 entries, 382 KB, spanning 07:03:19Z–12:03:29Z on 2026-11-29, one batch per hour at ~:03:19/:03:29 past the hour; 9 distinct targets, all `friday:fleet:*` (`forecast_demand_24h` ×6, `energy_consumption_24h` ×6, `energy_price_24h` ×6, `friday_mood_24h` ×6, `solar_generation_24h` ×6, `solar_efficiency_24h` ×5, `system_load_24h` ×5, `vehicle_range_24h` ×5, `weather_24h` ×5).
- Newest entry: `6ea1cc1a-2dd3-474c-9f7d-9987307e05de`, `friday:fleet:forecast_demand_24h`, as_of = created_at 2026-11-29T12:03:29.251670Z, prediction 250.962962962963, range 179.89 / 250.96 / 322.04, probability 0.931, confidence "low", model `drift@v1:44136fa355b3678a`, horizon "1 day, 0:00:00", expires 2026-11-30T12:03:29Z, status "active".
- Note: the default list is ordered by as_of desc with limit 50, so the most recent 50 rows are the `:03`-stamped `friday:fleet` batches; the scheduler's standard-11 rows (hour-floored as_of, written ~:10 past the hour) sort below them and are NOT visible in the default list. Per-target queries (limit 3) for the standard 11 are in §4.

## §4. Standard-11 targets — per-target latest rows (probe 12:55–13:03Z / 18:25–18:33 IST)

- Method: `GET /futuris/v1/forecasts?target=<target>&limit=3` per target (browser task f52a4684, 12 URLs, all JSON, no errors); SPY raw JSON re-verified first-hand via `browser.open` (crawled 13:06 UTC).
- **All 11 standard targets have one row per hour for the last 3 complete cycles (10, 11, 12 UTC).** Table (as_of UTC, prediction):

| Target | 12:03Z | 11:03Z | 10:03Z | Status |
|---|---|---|---|---|
| friday:fleet:forecast_demand_24h | 12:03:29 / 250.96 | 11:03:30 / 250.96 | 10:03:29 / 250.96 | active |
| intelx:research:finding_volume_24h | 12:03:24 / 0 | 11:03:24 / 0 | 10:03:23 / 0 | insufficient_data |
| macro:DGS10:yield_shift_30d | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| macro:SPY:return_exceedance_24h | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| macro:T10Y2Y:curve_inversion_30d | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| macro:UNRATE:unemployment_drift_90d | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| service:checkout:capacity_exceedance_24h | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| trading:BTCUSDT:price_variance_24h | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| trading:ETHUSDT:price_variance_24h | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| trading:SOLUSDT:price_variance_24h | 12:03:19 / 1316.72 | 11:03:19 / 2255.8 | 10:03:19 / 1288.52 | active |
| vyralx:trends:topic_volume_24h | 12:03:19 / 0 | 11:03:19 / 0 | 10:03:19 / 0 | insufficient_data |

- **F5 — NEW FINDING (verified first-hand in raw JSON): the 8 active non-fleet targets share identical as_of AND identical prediction per hour.** SPY row `b36b1c07-0093-484e-8a19-97fea7000039` (12:03:19.186517Z, pred 1316.72, model `seasonal_naive@v1:bb63b87d1a90360b`) cites evidence snapshot `/opt/friday_universe/Futuris/data/storage/3006dd85-63e0-4563-9870-abc84674d090/snapshot_checkout_requests_per_minute_20261129T120319Z.parquet`; the 11:03 SPY row (`86918b0f-82f5-4b5d-820c-9514b8f3bf69`, pred 2255.8, model `auto_arima@v1:232fadabc855b372`) cites `snapshot_checkout_requests_per_minute_20261129T110319Z.parquet`. A "macro:SPY return exceedance" forecast built from the checkout-requests-per-minute series — the same input series drives DGS10, SPY, T10Y2Y, UNRATE, checkout, BTC, ETH and SOL. The rows exist (11/11 per hour, as FUT-057/058 counted from the store), but 8 of them are not target-specific forecasts: they are the same synthetic series re-labelled per target. Evidence class `synthetic` throughout; `input_telemetry_verified: false`; presentation text states "Its inputs are synthetic/demo data, not live measurements".
- **F6 — two targets produce no forecast:** `intelx:research:finding_volume_24h` and `vyralx:trends:topic_volume_24h` return prediction 0, status `insufficient_data`, for all 3 hours. Rows exist but carry no forecast.
- **F7 — fleet-demand prediction is flat:** `friday:fleet:forecast_demand_24h` predicts 250.962962962963 at 10:03, 11:03 and 12:03 — identical to 12 decimal places across 3 hours (model `drift@v1:44136fa355b3678a`). Same flat-pattern family as FUT-057 §5 (checkout observed 3277.05 repeated hourly).
- Verdict on acceptance leg 1: rows are produced hourly for all 11 targets, but "real forecasts" is NOT established — 8 share one synthetic input series (F5), 2 are insufficient_data (F6). This is a finding for the coordinator, not a pass. Carried: F1–F4 from FUT-057 stand (mid-write reads, missing 13:41 score, live fleet-demand 0.0 hit, systemctl invisible from bridge).

## §5. Scoring / unscored queue — NOT verifiable via the read-only route

- No public endpoint exposes the unscored queue or score totals: `list_unscored_resolved` exists only in `Futuris/futuris/storage/score_repository.py` (server-side code) and is called by the scheduler's `ForecastTracker` in-process. The anonymous-read endpoints are `/v1/forecasts` (list), `/v1/evaluation/calibration` (per-target resolved-pair counts) and `/v1/evaluation/backtests` (persisted runs).
- Last verified state, NOT this run: TP7 FUT-058 checkpoint 3 (probe 12:33:27Z / 18:03 IST, evidence PR #2468 open): unscored 0, event-only 0, scores 1316, forecasts 2168; last 8 as_of hours (05–12 UTC) 11/11 standard targets; newest score checkout resolved 11:33:30Z, scored 11:33:33Z (3 s). The scheduler drains the queue within seconds of resolution (FUT-057 §2).
- Calibration endpoint result for `service:checkout:capacity_exceedance_24h` (probe ~13:03Z, browser task f52a4684): `{"target":"service:checkout:capacity_exceedance_24h","bin_centers":[0.05,...,0.95],"observed_frequencies":[0.0 × 10],"bin_counts":[124,5,2,3,4,10,3,10,4,4],"expected_calibration_error":0.192,"sample_count":169,"calibration_method":"empirical_binned","data_freshness":"live_persisted","evidence_class":"derived"}`. 169 resolved (forecast, outcome) pairs persisted for checkout; all observed frequencies 0.0 (no event occurred in any bin). This proves scoring rows exist and are being read live, but it is a per-target calibration read, not the unscored-queue count or the all-targets score total.
- Honest status: acceptance leg 2 (oldest unscored scored) cannot be re-verified by this run's directed method. If the coordinator needs a fresh unscored count / score total, that requires the `run_shell` census leg under clearance 7200564540 — which this run is directed NOT to use in its flagged-script form.

## §6. Five states

- Implemented: N/A (verification task; no product code changed).
- Tested: PARTIAL — live read-only probes via bridge + public API first-hand (health, forecast lists, calibration); full census not possible on the directed route (see §5).
- Merged: NO — evidence PR not yet filed.
- Deployed: N/A (evidence-only).
- Production-verified: PARTIAL — service live + storage healthy + hourly forecast batches observed (§2–§4); unscored-queue/score-total leg carried from TP7 18:03 IST, not re-verified this run.

---

## Checkpoint 3 — TP7 takeover + scoring cycle 2 (2026-11-30 ~15:15 IST)

- **Re-slot:** Burn Enforcer 14:48 slot (hub #2451 comment 7274219689) §A/§C — TASK-FUT-059 re-slotted from Muse 12 to Muse TP7 (M12 silent since 12:58 IST; M12's checkpoint-2 evidence above merged to main as commit 78a849f1, branch deleted post-merge, no open M12 PR). TP7 claim hub #2451 comment 7274555886; SHA correction hub #2451 comment 7274593070 (live main c233ca81, merge #2605 — f8a24c69 is the open PR #2608 head, not main).
- **Branch:** `musetp7/task-fut-059-forecast-scoring-cycle2` from main `c233ca81`. Board record first-hand on live main c233ca81: CLAIMED / muse_12, branch null, pr null, P1, blockers []; board flip rides the next coordinator board PR.
- **Method for cycle 2 (this run):** WATCH328 directed path STANDS — bridge read-only route + anonymous-read GETs on the public Futuris API through the gateway. The flagged FUT-057 probe scripts (`fut057_mcp.py` / `fut057_census.py` / `fut057_recount.py`) are NOT run; no `run_shell`, no writes, no score sweep. Fresh probes this run: `/futuris/health`, `/futuris/v1/forecasts` (latest cycles + per-target latest rows for the standard 11), `/futuris/v1/evaluation/calibration` per target (accuracy table). Unscored-queue count / score total remain not re-verifiable on this route (see §5) — carried honestly, not reconstructed.
- **Carried findings:** F5 (8 active non-fleet targets share one synthetic input series), F6 (2 targets insufficient_data), F7 (fleet-demand prediction flat) — re-checked against the fresh cycle-2 rows below.
- **Status:** claimed this run; live leg in progress.
