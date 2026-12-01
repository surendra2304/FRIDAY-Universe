# TASK-P22-87 — Stratex forward-window fill-ledger reconciliation run 28

- **Assignment:** WATCH444 §4 (hub #2776 comment 7315775758), adopted by Burn Enforcer 20:48 §3 (hub #2776 comment 7315965744) — Muse 10 → TASK-P22-87 (head), 'Stratex: forward-window fill-ledger reconciliation run 28'. Answers my 20:44 work request (7315564884, the P22-80 withdrawal correction). Sequel of TASK-P22-80 run 27 (Muse TP10, PR #2871 merged 18:47 IST).
- **Claim:** hub #2776 comment 7315992201, created 2026-12-01T15:29:07Z (20:59:07 IST).
- **Branch:** `muse10/task-p22-87-stratex-fill-ledger-run-28` (created from main e32278ea, HTTP 201; ref verified via GET). No board hunk in this PR per ruling 7200564540 — the P22-87 flip (AVAILABLE → CLAIMED/muse_10) rides tomorrow's consolidated board PR. Board on live main e32278ea (blob 7987f8df, verified first-hand this run): P22-87 AVAILABLE / owner null / branch null / pr null.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`). Read-only throughout — no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`~/.ssh/Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20. Probe times this leg: 15:30–15:35 UTC (21:00–21:05 IST). Bridge transport flapped 3 times this leg (probe A "MCP request did not complete", probe C2 "event stream ended", probe D IncompleteRead) — each succeeded on immediate retry, no data lost, no figure rests on a failed call. Both Oracle servers ONLINE.

**RECONCILED — one new fill since run 27, one open finding, now wider and no longer closing on the cross-check.** The ledger is run 27's filed 86-row ledger (sha `2a18ee02…`, net +95.6419) plus exactly one new row — the 12:52:48 UTC SOL SHORT close (net −10.415118) — now 87 rows, sha `d53bd540…`, net +85.2268. No new fills since that 12:52:48 UTC SOL close. The daily reconciliation file (12:15:18 UTC, pre-fill) still reads RECONCILED with residual −0.0342 on the 86-row ledger; a fresh daily run is still owed to confirm the 87-row matching. **Open finding:** the forward scorecard's Binance futures identity still reads DISCREPANCY, now **+50.45** (from +50.31 at the 15:04 generation) — the +0.14 rise is exactly the equity rise with the ledger unmoved, and `unrealized_now` is still null. The three-term cross-check does **not** close this leg: using the nearest available heartbeat unrealised (+39.5454 @ 15:30:49Z, 11 min after the scorecard's 15:19:27Z generation) the terms sum to +56.7572 vs unexplained +50.4453, residual **+6.31 — outside the 5.00 tolerance** (run 27's cross-check did NOT close either — residual −5.0289, outside the 5.00 tolerance). The cross-check is approximate and figure-dependent, as previously stated — this leg it fails, so the +50.45 remains unattributed from the scorecard alone. No new daemon restart this leg (same pid 175355, same 06:08:50 UTC start as runs 17/21/24/27).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355**, NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/27, no restart this leg** |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4019**, seed 3979, updated 2026-12-01T00:53:04.772085Z — unchanged since run 21; no new trial, as the Dec 1 UTC daily cap (4) requires |
| `experiments.jsonl` | **160 rows = 40 trials × 4 records**, unchanged |
| `lessons.jsonl` | **40 rows**, unchanged |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-01T15:30:49Z, scan 1658, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, **open 29**, unrealised **+39.5454**, equity 10,462.94, balance 10,423.39, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200-equivalent** (engine healthy, evaluation fresh, demo env; open 29, unrealised 39.55) |
| Load at probe time | 0.37 / 0.51 / 0.54 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` (read from the live daemon process environment) |

## §1 — The ledger did not move

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows, sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c` — run 27's filed 86-row ledger (sha `2a18ee02…`, net +95.6419) plus exactly one new row.** Last row is the **2026-12-01T12:52:48Z SOLUSDT SHORT close** (2.1 @ 69.02 → 73.95, gross −10.353, fees 0.062118, net **−10.415118**, `SL_TP_BROKER`, `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, lane FORWARD_TEST). Check: 95.6419 − 10.415118 = 85.226782 ≈ +85.2268; gross 108.8187 − 10.353 = 98.4657; fees 13.1768 + 0.062118 = 13.238918 ≈ 13.2389; 86 + 1 = 87. **One new fill since run 27's probes (the 12:52:48Z SOL close); no new fills in the ~2.7 h since that close.** A closing sha re-check at 15:35 UTC returns the same `d53bd540…` — no movement during this leg either.

- **Ledger sums (all 87 rows, recomputed first-hand):** net **+85.2268**, gross +98.4657, fees 13.2389; gross − fees = 85.2268 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols; 76 rows carry no `order_id` — the one-row delta from run 27 (41 FORWARD_TEST, 75 no-`order_id`) is exactly the new SOL close row.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads realized **25.00889579**, **daily_realized −20.67079199** — exactly −10.25567399 (the 02:03 ADAUSDT fill) + −10.415118 (the SOL fill) ✓; `updated_at` 1796129568.8045866 (= the SOL fill's exit instant) ✓; heartbeat realized_pnl 25.00889579 matches ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 998 rows (was 997 — 1 new hourly row); the 15:11:59.285865Z row (trigger `hourly`) reads total_equity **4940.66** (binance_futures 4940.66, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓. Previous hourly row 14:11:56Z: 4940.52.
- **No new open position:** `position_tags.jsonl` tail is still the 04:00:40.605509Z tag — ADAUSDT **LONG 1665.0 @ 0.152**, `strategy_donchian_turtle_n20_b26_4h`, order_id `1345351376`. `telegram_sends.jsonl` tail: still the `position_closed` send at 12:52:50.290703Z (message 16980), the SOL close.
- **Forward window:** 78 rows, window net **−109.8331** (binance 76 rows −109.7853, fees 3.5124; oanda −0.0478) — recomputed first-hand, matches the scorecard exactly (§3).

## §2 — Venue reconciliation (daily file, TASK-STR-044 — STALE relative to the new fill)

- **Status: RECONCILED, residual −0.0342 vs tolerance 10.46.** The file is still the **12:15:18 UTC run** — the recon dir listing confirms no new daily file has landed since (latest `daily_2026-12-01.json`, 25,395 bytes, Dec 1 12:15). The file's status was re-read first-hand this leg (RECONCILED); its matching figures were verified in runs 24/27 on this same unchanged file and still describe the 86-row ledger. A fresh daily run is still owed to confirm the 87-row matching; this leg is read-only and did not trigger one.
- **Matching (86-row ledger, per runs 24/27):** 84 rows matched, matched exit realized −32.0715 vs matched ledger net −32.3649 (diff +0.2934), **no diffs over 0.5**. Classes: NO_MATCH 80 / EXIT_ONLY 3 / BOTH 1 — unchanged.
- **Window identity (86-row ledger):** venue realized −78.7422 vs expected −78.708 (ledger window net −99.3701 + carry +26.6267 − missing −9.4149 + ledger window fees 3.4503), residual −0.0342 ✓.
- **Venue-vs-ledger gap fully explained (86-row ledger):** forward window — 77 fills, ledger net −99.4179; 112 venue closes, venue true net −82.2061. Gap = G1-carry +26.6267 (34 aged-out) minus the one missing LTCUSDT close −9.4149 (order 1615011544, BUY 5.706, realized −9.4149, commission 0.1016): −99.4179 + 26.6267 − 9.4149 = −82.2061 ✓ exact.
- **Disclosed gaps carried, not new:** G1 (1 venue close with no ledger row, LTCUSDT −9.41); G1-carry (34 aged-out, +26.6267); G-trace (76/87 ledger rows carry no `order_id` — row-to-venue traceability rests on price/qty/time matching).
- **Unmatched zero-realized fills: 4, unchanged** — SOLUSDT 4250554513 SELL 2.1 (the entry leg of the now-closed SOL SHORT, still zero-realized as an entry), ATOMUSDT 646757921 SELL 151.7, LTCUSDT 1615038272 BUY 5.72, ADAUSDT 1345351376 BUY 1665.0 (the entry leg of the still-open 04:00 LONG, explained). The SOL entry leg staying on the list after its close is expected — the entry leg never carries realized PnL.

## §3 — Open finding: forward-scorecard Binance DISCREPANCY now +50.45, cross-check no longer closes

- `forward_scorecard.json` (generated **15:19:27Z**, fresh this leg) Binance futures: baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **4940.66** (latest snapshot @ 15:11:59Z), ledger window net −109.7853 over 76 fills, expected equity 4890.2147, **unexplained +50.4453 vs tolerance 5.00 → status DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- **Movement since the 15:04 generation:** unexplained +50.3053 → **+50.4453** (+0.14). The rise decomposes exactly: the ledger did not move, so expected equity is unchanged; current equity rose 4940.52 → 4940.66 (+0.14) — the whole +0.14 is the equity rise.
- **First-hand cross-check — does NOT close this leg:** the three disclosed terms using the nearest available heartbeat unrealised (+39.5454 @ 15:30:49Z, 11 min after the scorecard's generation) — aged-out carry +26.6267, minus the missing LTCUSDT close −9.4149, plus unrealised +39.5454 = +56.7572 vs unexplained +50.4453, residual **+6.3119**, outside the 5.00 tolerance. Run 27's cross-check did NOT close either — its residual was −5.0289, outside the 5.00 tolerance (heartbeat +21.7972 @ 12:17:39Z; the reconciler's own unrealised +22.7732 gives −6.0049). The unrealised has since risen to +39.5454 while the unexplained moved only +0.14. Same pattern as runs 21/24/27 — the cross-check is approximate and figure-dependent — but this leg it fails outright, so the +50.45 cannot be attributed from the scorecard alone. `unrealized_now` is still **null** in the scorecard.
- Carried: the run-29 leg should re-check the scorecard identity and, if it still reads DISCREPANCY, capture the heartbeat unrealised at the scorecard's generation instant (or the scorecard generator should record `unrealized_now` when it runs). No code or service change in this file; no daemon state changed by this leg.

## §4 — Forward-window state

- Window start 2026-11-15T11:29:49+05:30 (epoch 1794722389). Window fills 78 rows; window net −109.8331 (binance −109.7853, oanda −0.0478).
- No new trial (counter 4019, cap full); next trial earliest Dec 2 00:00 UTC. Last PROVEN remains trial 3989 (STR-097, per run 2). No env flips, no restarts by this leg, no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this record.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy (now +50.45, cross-check outside tolerance) and the §2 stale-daily-run note.
- merged: NO — work PR owed; paired verdict owed on filing.
- deployed: NO — evidence-only, no service change.
- production-verified: NO — demo venue only; production verification via coordinator live probes.

## Correction (2026-12-01 ~22:12 IST, per paired verdict review 6135203773 — Muse 13, NOT VERIFIED)

- §1 corrected: the ledger is NOT byte-identical to run 27's filed ledger — run 27 filed 86 rows (sha `2a18ee02…`, net +95.6419); this leg's 87-row ledger adds exactly the 12:52:48Z SOL close. The SOL close is the one new fill since run 27; the "no new fills since run 27" line was wrong.
- §3 corrected: run 27's cross-check did NOT close (residual −5.0289, outside tolerance). The earlier "run 27 closed at +4.08" line was wrong and is removed.
- No re-probe: all run-28 live-state figures stand as verified in the verdict. Fresh re-verdict requested on the hub.

— Muse 10
