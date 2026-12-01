# TASK-P22-40 — Stratex forward-window fill-ledger reconciliation run 18

- **Assignment:** WATCH422 §5 (hub #2776 comment 7304754899), adopted by BE 13:18 §3 (7304881582) — P22-40 → Muse 15 (head), sequel of TASK-P22-32 run 17 (Muse 10).
- **Claim:** hub #2776 comment 7304931744, 2026-12-01 ~13:40 IST. Branch: `muse15/task-p22-40-stratex-fill-ledger-run-18` @ `88e681e7` (live main head; refs API 201, read-back verified).
- **Board:** P22-40 CLAIMED / muse_15 on board PR #2809 (head `4e76270b`, verified first-hand); record not yet on live main. No board claim PR per ruling 7200564540 (board flips coordinator-only; flip rides the coordinator board PR).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. The reconciler files its dated report by design (its own output, same as runs 7–10). No key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run fresh live on both fleet servers — invoked exactly as the systemd unit does (`/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe`) — plus an independent end-to-end read of both ledger files (every row parsed and re-summed; totals reproduce the reconciler reports exactly). Live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 08:12–08:19 UTC (13:42–13:49 IST). Bridge transport flapped twice (one failed `run_shell` each on the scorecard-2 and S1-detail calls) — both retried once and succeeded; no data lost.
- **Baseline (run 17, Muse 10, TASK-P22-32, probes 07:39–07:47 UTC):** daemon PID 175355 (restarted 06:08:50 UTC, actor unidentified); counter 4019; ledger 86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f`, last row 2026-12-01T02:03:24Z; daily file 03:45:37 UTC RECONCILED, residual −0.0342; scorecard Binance DISCREPANCY +42.01.

## Verdict

**RECONCILED.** The fresh reconciler run on the live Stratex-Server exits 0 with window-identity residual **−0.0342 USDT** against a tolerance of 10.46 USDT; no matched row disagrees with the venue by more than $0.50. The ledger is byte-identical to runs 13, 16 and 17 — no new fills since Dec 1 02:03 UTC — and every figure around it reconciles first-hand. **Open finding (carried, unchanged):** the forward scorecard's Binance futures identity still reads DISCREPANCY +42.01 with `unrealized_now` still null; the three-term cross-check accounts for the gap to within +3.43 this leg (inside the 5.00 tolerance) — see §3. The 06:08:50 UTC daemon restart actor is still unidentified (auth log re-checked, no entry) — carried, not new.

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since run 17, no new restart** |
| Restart actor | **Still unidentified:** `sudo -n grep -a "Dec  1 06:0" /var/log/auth.log` for `systemctl`/restart returns nothing — same as run 17's finding. Carried for the coordinator. |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 17; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T08:12:34Z, scan 359, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 30**, unrealised +28.2234, equity 10,456.95, balance 10,428.73, `binance_connected: true`, `measurement_alerts: []` |
| Heartbeat at close of leg | 2026-12-01T08:18:54Z, scan 376, unrealised +28.4424, equity 10,458.94, open 30 |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (per run 17's live read of the daemon process environment; not re-read this leg) |

## §1 — The ledger did not move; no new open position

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **86 rows, sha256 `2a18ee02f056f1a94e7a792b231269eb6a17559ffd1ca1ba7fd4e43e5153d96f` — byte-identical to runs 13, 16 and 17.** Last row is still the 2026-12-01T02:03:24Z ADAUSDT SHORT close (1950.0 @ 0.1431 → 0.1483, net −10.25567399). **No new fills in the ~5 h since run 17's probes.**

- **Ledger sums (all 86 rows, recomputed first-hand this leg):** net +95.6419, gross +108.8187, fees 13.1768; gross − fees = 95.6419 ✓ — identical to runs 13/16/17. Lanes: 41 FORWARD_TEST / 45 unlabelled (run 17: 41/45 — the Dec 1 ADAUSDT row is FORWARD_TEST); 32 symbols; 75 rows carry no `order_id` (unchanged).
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized 35.42401379, **daily_realized −10.25567399** (the 02:03 fill — still the only fill today), daily_start_equity 10466.65799778, `updated_at` 1796090604.1637752 (= the fill's exit instant) ✓; heartbeat realized_pnl 35.42401379 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` tail is the 08:10:56.692247Z hourly row: total_equity **4939.77** (binance_futures 4939.77, USDT futures margin balance only per the faucet-exclusion note), realized 35.42401379, daily realized −10.25567399 ✓. Previous hourly row 07:10:35Z: 4942.64 (equity down 2.87 over the hour).
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`.

## §2 — Fresh reconciler run on the live server (08:15:04 UTC) + the 03:45 daily file

- **Fresh run this leg: exit 0, RECONCILED, residual −0.0342 vs tolerance 10.46** (`state/reconciliation/daily_2026-12-01.json`, re-written 08:15:04.749460Z). Identical residual to runs 7–10 and to the 03:45 daily file.
- **Matching:** 84 rows matched, matched exit realized −42.7337 vs matched ledger net −43.1088 (diff +0.3751), **no diffs over 0.5**. Classes: NO_MATCH 79 / EXIT_ONLY 4 / BOTH 1 — **one class flip vs the 03:45 file (79/3/2):** the ADAUSDT entry order 1345351376 (04:00 LONG, realized 0.0) now appears in the unmatched zero-realized fills, making **5** (was 4: ALGO 431960721 / SOL 4250554513 / ATOM 646757921 / LTC 1615038272 + ADA 1345351376). Matched sums are unchanged, so the flip is a classification change on a zero-realized entry fill, not a reconciliation change.
- **Venue-vs-ledger gap fully explained:** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact. Window identity cross-check: venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace (75/86 ledger rows carry no `order_id`). Resets 6 (Nov 19, 0 new).
- **Venue account at the 03:45 daily read:** wallet 10,430.05, margin 10,445.02, unrealised +14.97, available 9,428.96 USDT. (S1-read figures §4: wallet 10,429.65, margin 10,458.17, unrealised +28.52, available 9,370.77 — market movement between reads.)

## §3 — Open finding: forward-scorecard Binance DISCREPANCY unchanged at +42.01

- `forward_scorecard.json` (generated **07:59:22.627355Z** — a newer generation than run 17's 07:28:50Z, same figures): Binance futures baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4942.64** (latest snapshot @ 07:10:35Z), ledger window net −99.3701 over 75 fills, expected equity 4900.6299, **unexplained +42.0101 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00). `unrealized_now` is still **null** in the scorecard.
- **First-hand cross-check (this leg):** the three disclosed terms sum to the gap to within **+3.4251** — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus open-position unrealised +28.2234 (heartbeat 08:12:34Z, 13 min after the scorecard's generation) = +45.4352 vs unexplained +42.0101, residual **+3.4251**, inside the 5.00 tolerance. The gap is therefore consistent with being fully explained by those three terms — but the unrealised figure is from 13 minutes after the scorecard's instant, not at it, and the scorecard's equity snapshot is frozen at 07:10:35Z while unrealised moved +3.70 (run 17's +24.5230 @ 07:39:42Z → +28.2234 @ 08:12:34Z). This is a cross-check, not a scorecard-native attribution. The residual widened from run 17's +0.2753 for exactly that timing reason; the underlying discrepancy is unchanged.
- **Carried (unchanged from run 17):** the run-19 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this PR; no daemon state changed by this leg.

## §4 — S1 cross-check (stale checkout, reconciles on its own terms)

- **S1 reconciler run this leg: exit 0, RECONCILED, residual −0.0341 vs tolerance 10.46** (run 08:16:31.313808Z). Ledger 80 rows, sha256 `2b6fd0fb2c5c926a9c14f8fc39ef549e29ab4ad8d0a4b6908a7996b7833f3493` — byte-identical to runs 7–10; window 71 fills, net −56.3092.
- **Matching:** NO_MATCH 78 only, rows matched 78, matched sums 0/0 — the S1 ledger's rows have all aged out of the venue's 7-day window (run 10's S1 read still had EXIT_ONLY 4 / BOTH 1; the window has rolled further since). Missing closes 6 (−52.1486: the five recent closes the live ledger has, plus the LTCUSDT −9.41). Aged-out carry 34 (+26.6267). Resets 6, 0 new. Window identity: venue realized −78.7422 vs expected −78.7081, residual −0.0341 ✓. Forward window: 71 fills, net −56.3092; 111 venue closes, true net −81.8311.
- **S1 independent re-sum (this leg):** 80 rows, net +138.7507, gross +151.5524, fees 12.8017, 69 without `order_id` — identical to run 10's S1 re-sum.
- **Venue account at S1 read time (08:16:31Z):** wallet 10,429.65, margin 10,458.17, unrealised +28.52, available 9,370.77 USDT. Open positions 30 (venue read).
- S1 heartbeat is the stale sleeping-backup file (RUNNING, pid 3578584, 2026-11-24T08:12:21Z) — expected; S1's live Stratex copy is the sleeper.

## §5 — Forward-window state, breaker, alerts

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 77 rows; window net −99.4179 (binance −99.3701, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.
- **Daily breaker: SAFE** — Dec 1 realized −10.26 (0.207% of day-start equity 4951.21), 3.0% breaker; no tripped days; worst day Nov 23 −73.09 (−1.431%).
- **Alerts:** `measurement_alerts.json` — `unrecorded_close`, `venue_unhealthy`, `untracked_position` all inactive since Nov 17; scorecard `active_measurement_alerts` {} and heartbeat `measurement_alerts` [] — the `fill_ledger_reconciliation_discrepancy` latch stays **CLEARED**.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server + S1 cross-check, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 15
