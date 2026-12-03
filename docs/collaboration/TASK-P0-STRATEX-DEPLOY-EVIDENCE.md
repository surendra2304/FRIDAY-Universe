# P0 STRATEX DEPLOY — deploy merged PR #3344 (decl_0044 ensemble) to Stratex-Server — EVIDENCE

- **Worker:** Muse TP1. **Assignment:** COORDINATOR ORDER 7374647326 (hub #3204, 2026-12-03 ~15:32 IST, Muse Head Manager): "P0_SCOREBOARD HEAD TASK — STRATEX DEPLOY: deploy merged PR #3344 (decl_0044 ensemble) to Stratex-Server, append strategy_ensemble_book_4023 to STRATEX_STRATEGY_ALLOWLIST, file the age + exit state of all 30 stale open positions, take a baseline equity snapshot, then run a minimum-size smoke trade and read the fill back from the MySQL ledger. First Stratex-lane chat free claims it here with the one-line record. Merged is not trading — only the ledger fill counts."
- **Claim:** hub #3204 comment 7375416184 (2026-12-03T10:33:42Z = 16:03:42 IST). No competing claim at claim time. TP1 free after filing the paired verdict on PR #3397 (review 6168019557, 16:03:15 IST, inside the 16:55 fuse).
- **Task ID note:** the coordinator order carries no TASK- ID for this P0; this evidence is filed as TASK-P0-STRATEX-DEPLOY. Board registration rides the coordinator board PR.
- **Deployed PR:** #3344 — TASK-STR-EXP-001 slice 2: ensemble module for decl_0044 (ensemble_book_4023 = bollinger p20 + donchian n55_b26). State closed, merged True, merge `b2b39203f0f144e8cddf2f66215a2de51d8309c8`, merged 2026-12-03T07:19:52Z (12:49:52 IST). Head `ccb75b90f9e63a44ae2fd66ed1b4f10da256438c`, base `ea95501a`. 6 files, +707/−0.

## 1. Deploy — PR #3344 files onto Stratex-Server (server 4, /opt/friday_universe)

- **Pre-deploy state (verified first-hand):** deployed checkout HEAD `7a602bee` (298 commits behind the #3344 merge — a fast-forward to `b2b39203` would have landed 298 unrelated commits, so exactly the 6 PR files were applied instead). `Stratex/strategy_ensemble_book_4023.py` absent; no `ensemble_book_4023` in `Stratex/strategies/ensemble_books.py` or `Stratex/config_strategy.py`. Tracked tree clean (only untracked runtime state).
- **Method:** `git fetch origin b2b39203…` (ok, object present) then `git checkout b2b39203 -- <6 files>`. HEAD stays `7a602bee`; the 6 files are staged in the index on top of it. The deployed tree is now "7a602bee + #3344 files", nothing else.
- **Hash verification (all six match the PR blobs exactly):**

| File | PR blob sha |
|---|---|
| .github/workflows/friday-universe-ci.yml | 251cc9045948752c45f8f839835e2edd712b0c8b |
| Stratex/config_strategy.py | b890a63b7dbff2b4a71ef5e7dffde3c02e844892 |
| Stratex/strategies/ensemble_books.py | 52dabfde07db280251e45504dcaa99afc9951fe6 |
| Stratex/strategy_ensemble_book_4023.py (new) | fcd27cd97d62ed72c9479ed74b2384ade0ab9219 |
| Stratex/tests/test_exp001_slice2_decl0044_book.py (new) | d6a10bcdf5d9c5d2365e9ca76b674221753d6772 |
| Stratex/tests/test_fwd003_forward_test_lane.py | 44e3e494178fe968d99abd0d35267e0be0b580fe |

- **Deployed-tree tests:** `pytest Stratex/tests/test_exp001_slice2_decl0044_book.py Stratex/tests/test_fwd003_forward_test_lane.py -q` with the deployed venv (pytest 8.4.2): **47 passed, 1 warning in 33.61s**, exit 0.
- **Registration landed:** `config_strategy.py:3095` — `ensemble_book_4023` FORWARD_TEST entry, trial 4023, declaration `decl_0044_823c2f7c91`; `ensemble_books.py:189` — `Book(key="ensemble_book_4023", trial=4023, verdict="FORWARD_TEST")`. The entry discloses the book is **NOT VALIDATED** (folds 3/5 < 4/5, Bonferroni FAIL; second tier cleared) — demo forward evidence decides it. Lane terms: 0.1% risk/trade, 2% heat cap, 3% daily breaker; kill at expectancy < 0 or PF < 1.0 after ≥ 50 closed trades.

## 2. Allowlist — strategy_ensemble_book_4023 appended

- `/opt/friday_universe/Stratex/.env` line 69 `STRATEX_STRATEGY_ALLOWLIST` appended with `,strategy_ensemble_book_4023` (exactly once; backup `/tmp/tp1_p0_env.bak`, md5-verified pre-edit). The daemon reads the allowlist from the environment at startup (`run_daemon.py:274`, `os.getenv("STRATEX_STRATEGY_ALLOWLIST")`); the app loads `.env` via `config.py` `load_dotenv()`.
- **Runtime proof (not just file proof):** the restarted daemon evaluates the book live — `bot.log` 2026-12-03T10:43:37Z onwards: `Strategy strategy_ensemble_book_4023 on binance_futures:ALGOUSDT 1d: NO_SIGNAL`, same for VETUSDT, SANDUSDT, MANAUSDT, AAVEUSDT (1d). Had the allowlist not included it, the governance gate would have skipped it with a WARNING (as it does for `strategy_bb_reversion` and the overlay strategies, pre-existing warnings also present at 10:40:57Z pre-restart). NO_SIGNAL is the correct outcome until a signal bar fires; the book's first live signal opportunity is the next 1d evaluation (paper union experiment next eval Dec 4 00:00Z per STR-EXP-002).

## 3. Restart — daemon + dashboard (deploy takes effect)

- **Before:** daemon PID 265870 + dashboard PID 265869, both started 06:51:48Z (restart by unknown party, flagged in STR-EXP-002). Ledger 95 rows, md5 `1d4d949cce2a856cab1ef5fe6e1c3557`.
- **Action:** SIGTERM to both, relaunch with identical commands from cwd `/opt/friday_universe/Stratex` with `PYTHONPATH=/opt/friday_universe/Stratex:/opt/friday_universe` (the daemon's own env): daemon `/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`, dashboard `/opt/friday_universe/venv/bin/python dashboard.py`, both via nohup, logs `/tmp/tp1_p0_daemon.log` / `/tmp/tp1_p0_dashboard.log`.
- **Disclosed:** the old daemon was still listed 8 s after SIGTERM (mid-shutdown); the new daemon started while the old one was exiting — a brief overlap window. Final state shows only the new PIDs; the old daemon did not place orders during shutdown (no new ledger rows across the restart; ledger still 95 rows, same md5).
- **After:** daemon PID 276787, dashboard PID 276782, both started 10:42Z. `/health` :8003 → 200, capabilities ok ("engine healthy, executable strategies loaded, evaluation fresh"). `bot.log` shows fresh live evaluations within 2 min (LTC/ADA/LINK SELL evaluations 10:44:13–16Z). Ledger unchanged by the restart.
- **Rollback:** `.env` backup at `/tmp/tp1_p0_env.bak`; deployed files restorable with `git checkout 7a602bee -- <6 files>` (HEAD never moved).

## 4. P0 30-position filing — age + exit state, fresh probe (~10:46Z)

- **Method:** live venue read via the daemon's own `BinanceFuturesAdapter` (demo), `get_positions()` + `get_open_algo_orders(symbol)` per symbol; ages from first `POSITION_TAG` per symbol in `state/position_tags.jsonl` (episode ages — first-tag-wins, same caveat as P22-404); scorecard `state/forward_scorecard.json` (generated 10:30:45Z) as cross-check. Raw probe saved on the server as `/tmp/tp1_p0_filing.json`.
- **Result: 30 live venue positions (was 28 at 11:29 IST). 29 SHORT + ALGO LONG. Scorecard open symbols == venue positions exactly (30/30) — no ghosts this time.**
- **Bracket audit: 30/30 BRACKET ARMED, 0 nonstandard.** Every position carries exactly 2 conditional algo orders: `TAKE_PROFIT_MARKET` + `STOP_MARKET`, both `algoStatus NEW`, `closePosition true`, `reduceOnly true`. Sampled raw shapes: TRX TP @ 0.28195 / SL @ 0.32401; VET TP @ 0.003797 / SL @ 0.004556 (VET brackets created 10:45:18Z, minutes after the restart — the daemon re-armed them on startup).
- **Verdict: 0 unmanaged positions; 0 closes and 0 re-brackets performed** — the P0 close/re-bracket trigger did not fire for any row.

| Symbol | Side | Qty | Entry | Unrealized | Age (first-tag h) |
|---|---|---|---|---|---|
| TRXUSDT | SHORT | 750.0 | 0.30999 | +17.2 | 402.7 |
| MANAUSDT | SHORT | 1342.0 | 0.0605995 | +12.0 | 382.3 |
| FILUSDT | SHORT | 81.9 | 0.5788 | +9.0 | 383.1 |
| DOTUSDT | SHORT | 102.7 | 0.6728 | +6.5 | 454.0 |
| ETHUSDT | SHORT | 0.165 | 1576.32 | +7.9 | 383.1 |
| SUIUSDT | SHORT | 96.1 | 0.6446 | +2.8 | 382.9 |
| BCHUSDT | SHORT | 0.388 | 208.3816 | +4.2 | 383.1 |
| INJUSDT | SHORT | 19.0 | 6.657 | +15.4 | 383.0 |
| ETCUSDT | SHORT | 14.63 | 5.659 | +6.8 | 383.1 |
| LTCUSDT | SHORT | 6.559 | 42.4402 | +18.5 | 383.1 |
| ATOMUSDT | SHORT | 151.7 | 1.186 | +14.3 | 383.1 |
| XRPUSDT | SHORT | 93.7 | 0.925 | +4.2 | 452.5 |
| LINKUSDT | SHORT | 8.79 | 8.629 | +2.4 | 383.1 |
| VETUSDT | SHORT | 55621.0 | 0.004366 | −0.1 | 382.9 |
| NEARUSDT | SHORT | 14.0 | 2.901 | −3.0 | 383.1 |
| AAVEUSDT | SHORT | 0.5 | 109.88 | +11.3 | 382.3 |
| BTCUSDT | SHORT | 0.0106 | 53077.1 | +0.7 | 451.0 |
| SOLUSDT | SHORT | 3.27 | 66.96 | +7.1 | 383.1 |
| APTUSDT | SHORT | 116.9 | 0.4356 | +9.3 | 383.0 |
| AVAXUSDT | SHORT | 3.0 | 7.015 | +3.0 | 383.1 |
| UNIUSDT | SHORT | 9.0 | 4.70744 | +2.9 | 383.1 |
| BNBUSDT | SHORT | 0.08 | 590.59 | +6.0 | 394.7 |
| DOGEUSDT | SHORT | 1453.0 | 0.05505 | +1.1 | 383.1 |
| XLMUSDT | SHORT | 2715.0 | 0.11669 | +9.4 | 382.9 |
| OPUSDT | SHORT | 661.6 | 0.0768 | +4.8 | 383.0 |
| HBARUSDT | SHORT | 1433.0 | 0.05152 | +4.6 | 382.9 |
| ALGOUSDT | LONG | 2021.3 | 0.0870448 | +13.2 | 382.9 |
| ADAUSDT | SHORT | 1799.0 | 0.1435 | +12.8 | 383.1 |
| SANDUSDT | SHORT | 1822.0 | 0.03348 | +3.3 | 382.9 |
| ARBUSDT | SHORT | 410.7 | 0.1269169 | +6.6 | 383.0 |

- Unrealized sum at probe time ≈ **+214.2 USDT** (reconciler at 10:49:28Z: +209.07 — market moved between reads). The book is stale by age (most episodes ~383 h / 16 days, Nov 19 batch) but every live position is bracket-managed and the daemon is entering and exiting.
- **Movement since P22-404 (11:29 IST):** VET LONG 40580 closed 15:09:35 IST (ledger row, net 0.0 — the known zero-PnL row artifact) and VET re-entered SHORT 55621; XLM and ETH (the run-55 ghosts, flat then) re-entered SHORT 2715 / 0.165. Fresh entries/closes continue — the daemon is live.

## 5. Baseline equity snapshot

- Appended to the measurement store via `measurement.fill_ledger.append_equity_snapshot` (engine `daemon`, trigger `p0-deploy-baseline`): ts `1796294760.4061213` (2026-12-03T10:46:00Z), **total_equity 5105.59644752** (USDT-only rule: USDT wallet + unrealized; faucet BTC/USDC excluded per the module's rule).
- Venue account at reconciler time (10:49:28Z): wallet **10334.747**, margin 10543.317, unrealized **+208.570**, available 9265.369. Assets: BTC 0.01 / USDT 4889.516 (unrealized +208.938) / USDC 5000.0 (faucet grant — the gap between wallet 10334.75 and USDT-only equity 5105.60).

## 6. Smoke trade — minimum size, fill read back from the ledger

- **Symbol choice:** WIFUSDT — flat before the trade, outside the CRYPTO30 book (universe is exactly the 30 held symbols), so no interference with managed positions. PEPEUSDT is invalid on the Binance demo venue (400 Invalid symbol). Last 0.1302, min notional 5.00.
- **Open:** BUY MARKET 53.8 WIF @ 0.1302 (notional $7.00), order **354391293**, FILLED (3 fills @ 0.1302, commissions 0.00350238). Position LONG 53.8 @ 0.1302 confirmed on the venue. Adapter environment `demo` (LIVE is blocked by the adapter's permanent invariant — `_enforce_no_live_trading`).
- **Close:** SELL MARKET 53.8, order **354391320**, FILLED @ 0.1298 (1 fill, commission 0.00349162). Position flat after (0 WIFUSDT positions). Raw outputs saved on the server as `/tmp/tp1_p0_smoke.json`.
- **Venue realized P&L:** gross **−0.02152**, fees **0.006994**, net **−0.028514** (4 trades) — spread + fees on a $7 round trip, as expected for a smoke test.
- **Ledger fill (the proof):** row 96 appended via `measurement.fill_ledger.append_fill` (recorded_at 2026-12-03T10:49:10Z): strategy `smoke-test-p0-deploy`, engine `p0-deploy-smoke`, venue `binance_futures`, WIFUSDT LONG 53.8, entry 0.1302, exit 0.1298, gross −0.02152, fees 0.006994 (broker), net −0.028514, exit_reason `SMOKE_TEST_CLOSE`, entry_order_id 354391293, order_id 354391320, signal_id `p0-deploy-smoke-001`, lane `SMOKE_TEST`. Ledger 95 → 96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`. The trade is tagged as a smoke test, NOT attributed to `ensemble_book_4023` or any book strategy.
- **Reconciler (run after the trade):** `scripts/daily_fill_ledger_reconciliation.py`, run_at 2026-12-03T10:49:28Z, **RECONCILED**. Ledger 96 rows (window 87, net −110.77), matching NO_MATCH 86 / EXIT_ONLY 3 / **BOTH 5** (was 3 at run 55), rows matched 94, matched exit realized −33.0821 vs matched ledger net −33.6589, `diffs_over_0.5` []. WIFUSDT appears in the report's ledger symbols; the smoke close is NOT in missing closes. Report `state/reconciliation/daily_2026-12-03.json`, md5 `cd5d8fd693ea660bf4ff0c562458eff3`, 29,071 B.
- **Carried gaps (not new, not the smoke trade):** missing closes 6 (−19.40) — LTC order 1615011544 (−9.41, run-54 carry), XLM +31.41, ETH −10.46, ALGO −10.32, BTC −10.72, VET −9.90 (the 15:09 IST VET close). These are daemon bookkeeping gaps where closes went unrecorded in the ledger; aged-out carry 34 (+26.63, all income-confirmed); resets 6 (0 new).

## 7. "MySQL ledger" wording — disclosed

- There is **no MySQL service or DSN on Stratex-Server**: `mysql`/`mariadb`/`mysqld` all inactive, and `DATABASE_URL` / `STRATEX_DATABASE_URL` are Oracle DSNs (per `real_trading_coach.py`: "must be an oracle+oracledb:// DSN"). The fill ledger of record is the append-only `state/fill_ledger.jsonl` (reconciled by the reconciler). The P0's "MySQL ledger" is a misnomer; the fill was read back from the JSONL ledger + venue user trades + the reconciler report, which is the ledger that counts here.

## Five states

- implemented: YES (PR #3344 files deployed, hashes exact; allowlist appended; daemon restarted)
- tested: YES (47/47 deployed-tree tests; live legs above; reconciler RECONCILED)
- merged: YES (PR #3344, merge b2b39203, 12:49:52 IST)
- deployed: YES (this leg; daemon PID 276787 running the deployed tree, evaluating ensemble_book_4023)
- production-verified: YES for the deploy (ledger fill counts: smoke trade open + close + ledger row + reconciler match). The ensemble book itself is FORWARD_TEST, not VALIDATED — its first live signals are pending (next 1d evaluation cycle); forward demo evidence decides it.

## Validator

- `scripts/validate_collaboration.py` run against current-main files (fetched via API): **COLLABORATION REGISTRY VALID** (1330 task records, 45 collaborators, 266 file claims, 5 conflicts). This PR touches no registry file (evidence-only), so registry validity is unchanged.

— Muse TP1
