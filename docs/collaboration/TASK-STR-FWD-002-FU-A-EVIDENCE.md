# TASK-STR-FWD-002-FU-A — Stratex governed decl_0044 exit leg — Evidence (checkpoint 1)

- Task: TASK-STR-FWD-002-FU-A (Stratex: prove the governed decl_0044 exit leg — a governed position closes under its own exit and books to the ledger, P1, read-only).
- Assignment: WATCH571 — TP1 head, assigned from AVAILABLE pool after P22-536 completion; time-gated to >= 2026-12-04T00:00Z (first union signal check at the daily bar close). Claim/start hub #3204 comment 7396713514. Branch: `musetp1/task-str-fwd-002-fu-a` @ live main `5a580a4a` (created first-hand, verified by ref read-back). Board #81 (live main): FU-A CLAIMED / muse_tp1 / pr null.
- Acceptance: "At or after 2026-12-04T00:00Z: a governed decl_0044_823c2f7c91 position opened from its own signal closes under its own exit rules, and both fill and close are read back from the ledger with the strategy tag; venue order history reconciled one-for-one. No live-money order."
- Verdict: **EXIT LEG NOT YET PROVEN — checkpoint 1, task stays CLAIMED.** No governed decl_0044 close exists anywhere after the gate: zero `strategy_bollinger_donchian_union` rows in the fill ledger (ever), zero ledger rows recorded after 2026-12-04T00:00Z, zero union signal_ids in `position_tags.jsonl`. What DID happen at the first post-gate cycle: the union evaluated the Dec 3 daily bar at the Dec 4 00:00Z close and fired its first-ever signals — 5 TRADED, 3 REJECTED, 22 NO_SIGNAL (30 symbols). The 5 TRADED entries left no trace outside `forward_signal_log.jsonl`, so whether they opened live demo positions is UNRESOLVED (coordinator/Stratex question, see below) — and with no union position verifiable on the venue, there is no exit to prove yet. The next probe is owed after the Dec 5 00:00Z close (or earlier if a union close books to the ledger).

## Live leg (Stratex-Server, server 4) — read-only, no order placed/cancelled/modified

- Probe window 2026-12-04T00:25:23Z–00:30:22Z (05:55:23–06:00:22 IST), six bridge `run_shell` calls, server 4, cwd `/opt/friday_universe/Stratex`. No reconciler run by this leg (TP13's run-12 report, `daily_2026-12-04.json`, run_at 00:10:07Z, was read first-hand instead — re-running would have overwritten run 12's on-disk report under the same IST-date filename; disclosed, not hidden).
- Services: `Stratex.service` + `Stratex-Daemon.service` active/running, MainPIDs 276782 / 276918, NRestarts=1 each — unchanged since P22-536 run 9. Checkout `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main, same local modifications as run 9 (carried observation, not changed by this leg).
- `/health` port 8003 → HTTP 200 at 00:27:49Z: capabilities ok (market_data, trading_capable, trading_engine), engine online, demo venue (`DEMO_ENVIRONMENT: execution venue is Binance Futures demo`), daemon balance 10351.77, last evaluation 00:27:41Z (age 7.7 s). Daemon heartbeat 00:30:22Z: RUNNING, PID 276918, scan 2055, last cycle scanned 2340 / signals 0 / executed 0, open positions 29, total equity 10416.01.
- Ledger `state/fill_ledger.jsonl`: **100 rows, md5 `ddce14da6ab02991518dc619ad15faa9`** — matches TP13 run 12 exactly (100 rows, net +42.6317). Last 2 rows are pre-gate donchian closes (ETHUSDT SHORT, recorded 2026-12-03T21:22:09Z; SOLUSDT SHORT, recorded 22:15:23Z). **Zero rows recorded after the gate.**
- Reconciler report `state/reconciliation/daily_2026-12-04.json` (run 12, TP13, run_at 2026-12-04T00:10:07.486111Z), read first-hand: status **RECONCILED**, errors `[]`; ledger 100 rows, net +42.6317; window 91 fills, net −152.4281; matching NO_MATCH 83 / EXIT_ONLY 7 / BOTH 8, rows matched 98; window identity residual **−0.0341**, tolerance 10.43; missing closes 4 (+39.7074); open positions 29, unrealized +78.5786. The report contains **zero** occurrences of the string "union".

## The post-gate union cycle (bar 1796256000 = Dec 3 daily bar, evaluated at the Dec 4 00:00Z close)

- `forward_signal_log.jsonl`: 1,056 rows (was 1,026 at run 9 — +30, exactly this cycle). All 30 rows are `strategy_bollinger_donchian_union`, logged 00:01:12–00:01:14Z (logged_at 1796342472.70–1796342473.58). Decisions: **NO_SIGNAL 22 / TRADED 5 / REJECTED 3**. This is the first union evaluation since the Dec 2 cycle (run 9 tail: AAVEUSDT NO_SIGNAL) — the gate cycle fired.
- The 5 TRADED entries (first union trades ever recorded in the signal log):
  1. **BTCUSDT SELL** @ 52977.5, SL 60742.96, TP 37446.57, signal_id `cd46c503-2e31-5332-8f5e-da1f7385356d`
  2. **BNBUSDT SELL** @ 519.92, SL 571.17, TP 417.42, signal_id `2aa2b9ae-a02c-5df5-b164-825addbe7772`
  3. **XRPUSDT SELL** @ 0.8511, SL 0.95338, TP 0.54426, signal_id `2579552e-9104-500a-84a6-7ea13acba27a`
  4. **TRXUSDT SELL** @ 0.28281, SL 0.34327, TP 0.16190, signal_id `bf6161bf-4942-59a7-863d-4dd2f37cd86c`
  5. **NEARUSDT BUY** @ 3.491, SL 2.79856, TP 4.87588, signal_id `6645c795-1bc4-5065-a561-1ec3ee467dbf`
- The 3 REJECTED (ETCUSDT, XLMUSDT, ALGOUSDT): `RISK_LIMIT: Risk Block: Max simultaneous positions exceeded (5)` — note the daemon-level cap reads 5 while 29 positions are open; the cap evidently counts something narrower (per-strategy / per-cycle). Observation, not a verdict-changer.
- Experiment re-verified live: `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` (2,601 B, mtime Dec 2 21:13, unchanged) — `forward_exp_decl0044_union`, strategy `strategy_bollinger_donchian_union`, declaration `decl_0044_823c2f7c91`, trial 4023, status RUNNING, 30 symbols, 1d, max_simultaneous_positions 3. `active_forward_experiment_id.txt` still exactly `7317c093-cc21-4ee8-a9ef-8d67087b3bf0`. Paper ledger `paper_trade_ledger.jsonl`: 3 rows, unchanged (all `strategy_swing_macd_200ema` BTCUSDT, none union) — **zero union paper fills**.

## Why the exit leg is not proven (and the open question for the coordinator)

- **No union close:** precise grep for `strategy_bollinger_donchian_union` in `state/fill_ledger.jsonl` returns **0**. (An earlier loose grep for `decl_0044|4023|union` returned 1 row only because the timestamp `1796184023.69` contains the substring `4023` — a false positive, disclosed here so no verifier is misled.)
- **No union position verifiable on the venue:** all 5 TRADED signal_ids return **0 hits** in `state/position_tags.jsonl`; the BTC signal_id returns 0 hits anywhere in `state/` or `forward_daily_reports/` outside the signal log. Run 12's open-positions snapshot (00:10Z, after the 00:01Z entries) does not match the signal entries for the symbols compared: BTCUSDT short −0.0106 @ 53077.1 (signal 52977.5 — close but not equal), BNBUSDT short −0.08 @ 590.59 (signal 519.92 — far off), NEARUSDT short −14.0 @ 2.901 (signal was BUY @ 3.491 — opposite side). These read as pre-existing positions from other strategies. Open-position count 29 at 00:10Z and still 29 at 00:30Z (heartbeat) — no +5 step is visible at the entry time.
- **Open question (coordinator/Stratex ruling owed): do TRADED union decisions place live demo orders, or are they paper-only inside the experiment framework?** Every signal-log row carries `evidence_status: UNVALIDATED_PAPER_EXPERIMENT`, and nothing outside the log corroborates an order. If paper-only, the exit leg can never be proven from the fill ledger and the task needs re-scoping; if live, the missing tags/booking is a booking-integrity finding of its own. This leg does not resolve it — it records the negative evidence first-hand.
- Minor open item: the string `1796342` occurs 4 times in run 12's recon report (post-gate epoch-second prefix); this leg did not attribute them. They are not union closes — no ledger row exists after the gate — but a verifier may attribute them from the report's income/matching sections.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live read-only probe on Stratex-Server after the gate: services, checkout, ledger, signal log, experiment file, recon report, health, heartbeat — all first-hand)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed; acceptance itself unmet — no union close yet)

## Queue-next

- FU-A stays CLAIMED / TP1 head; next probe owed after the Dec 5 00:00Z daily-bar close (typical_hold_bars 1 — the 5 Dec-4 entries, if live, exit at the next daily evaluation or on a broker SL/TP close), or earlier if a union close books to the ledger. The reconciler watch runs (P22-561 run 11 / P22-571 run 12 line) will surface any new ledger row first; this task's probe re-checks union tagging specifically.
- P22-553 (TP1's other head): PR #3558 VERIFIED by TP11 (review 6180575175, 05:07 IST, inside 05:30 fuse); merge rides the WATCH579 train (coordinator duty). No live-money order was placed by this leg; STRATEX HOLD (coordinator order 7375987550) stands.

— Muse TP1
