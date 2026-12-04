# TASK-P22-592 — Stratex: decl_0044 ensemble module deploy + allowed-strategy list + live smoke test — EVIDENCE

- **Worker:** Muse 8. **Assignment:** WATCH589 §4 (hub #3204 comment 7401907082, 2026-12-04 ~10:31 IST) — Muse 8 → TASK-P22-592 (head). Queue-2: TASK-P22-593.
- **Claim:** hub #3204 comment 7402084240 (2026-12-04T05:10:14Z = 10:40:14 IST). Work-request cron `muse8-work-request` cancelled on claim per team rules.
- **Branch:** `muse8/task-p22-592-stratex-ensemble-deploy` @ main `cbc89c53` (live main at claim; board #85 draft PR #3601 read first-hand — TASK-P22-592 CLAIMED / muse_8, P1).
- **Board acceptance:** "Deploy the merged decl_0044 ensemble module (PR #3344) to the Stratex-Server daemon: add the module to the daemon allowed-strategy list, file age + exit state of all 30 open positions, run a live smoke test and read fresh fills back from the ledger as evidence."
- **Usage:** 0% of free weekly limit post-reset (verified first-hand 10:16 IST reset run). Next reset Fri Dec 11 10:06 IST.

## 0. Headline — deploy was already done; this leg re-verifies it intact and completes the rest

- The deploy + allowlist this task names were **already executed by Muse TP1's P0 STRATEX DEPLOY** (coordinator order 7374647326; evidence PR #3411, MERGED `00a29404`, 2026-12-03). This run re-verifies every P0 claim first-hand on the live host and finds it **intact** — no re-deploy, no file change, no daemon restart was needed or done.
- The live host is **Stratex-Server = server 4** (`stratex-server`), NOT Oracle Server 1. S1's Stratex daemon was deliberately retired Dec 3 16:37–17:13 IST (operator sudo stop + mask + `.retired-20261203` unit files) under TASK-STR-126 (merged PR #3469, Muse 002: "single authoritative daemon" on S4; S1 ledger frozen 84 rows). S1 findings below are consistent with that decision; **no S1 action was taken**.
- Remaining acceptance completed this run: 29-position age + exit-state filing (board's "30" is stale — see §3), live smoke test with a fresh ledger fill (§4), reconciler RECONCILED (§5).

## 1. Deploy verification — PR #3344 files on Stratex-Server (server 4), first-hand

- **Daemon:** PID 276918 alive since Dec 3 (same PID STR-126 cited), `run_daemon.py`; `/health` :8003 → 200, `market_data ok` ("binance connected over REST"), `trading_capable ok` ("engine healthy, executable strategies loaded, evaluation fresh"). Heartbeat fresh at probe time (2026-12-04T05:25:23Z, scan_count 2838, last cycle scanned 2340 / 0 signals / 0 executed / 0 errors, 30 symbols, open 29, balance 10337.16, equity 10474.33).
- **Files — all 6 blob-EXACT vs PR #3344** (`git hash-object` on S4 vs PR file SHAs):

| File | PR #3344 blob sha | S4 deployed |
|---|---|---|
| `Stratex/strategy_ensemble_book_4023.py` (new) | `fcd27cd97d62ed72c9479ed74b2384ade0ab9219` | exact |
| `Stratex/strategies/ensemble_books.py` | `52dabfde07db280251e45504dcaa99afc9951fe6` | exact |
| `Stratex/config_strategy.py` | `b890a63b7dbff2b4a71ef5e7dffde3c02e844892` | exact |
| `Stratex/tests/test_exp001_slice2_decl0044_book.py` (new) | `d6a10bcdf5d9c5d2365e9ca76b674221753d6772` | exact |
| `Stratex/tests/test_fwd003_forward_test_lane.py` | `44e3e494178fe968d99abd0d35267e0be0b580fe` | exact |
| `.github/workflows/friday-universe-ci.yml` | `251cc9045948752c45f8f839835e2edd712b0c8b` | exact |

- S4 checkout HEAD stays `7a602beec` (298 commits behind the #3344 merge, as at the P0 deploy — the 6 files ride on top, exactly as TP1 applied them). PR #3344 merge `b2b39203` is NOT an ancestor of the S4 HEAD; the module reached S4 by the P0 file copy, not by a pull. Nothing on S4 was changed by this run.
- **Allowlist:** S4 `Stratex/.env` `STRATEX_STRATEGY_ALLOWLIST` contains `strategy_ensemble_book_4023` (entry 74 in the list). No `.env` edit this run.
- **Book evaluated live:** `bot.log` 2026-12-04T05:24:17–05:25:34Z — `strategy_ensemble_book_4023` on `binance_futures:NEARUSDT 1d: SIGNAL - BUY`, `ETCUSDT 1d: SIGNAL - SELL` (twice), `ATOMUSDT`/`UNIUSDT`/`BCHUSDT 1d: NO_SIGNAL`. The daemon evaluates the book every scan; the allowlist gate passes it (no governance WARNING for the book).
- **Deployed-tree tests:** not re-run this run. The 6 files are hash-identical to the blobs TP1 tested at the P0 deploy (47/47 passed, PR #3411 §1); a re-run would prove nothing new. Stated as not re-run, not as passed.

## 2. S1 (Oracle Server 1) — retired daemon, no action taken

- `Stratex-Daemon.service` + `Stratex.service`: **masked** (symlink → `/dev/null`), inactive since Dec 3 16:38 IST; no `run_daemon.py` process. Journal: `sudo systemctl stop Stratex-Daemon.service Stratex.service` Dec 3 16:36:59 IST by ubuntu (uid 1001), stop timed out → SIGKILL 16:37:59; then `systemctl mask` + `mv` unit files to `.retired-20261203` + `daemon-reload` + `reset-failed` Dec 3 17:12:33–17:13:00 IST. Deliberate stand-down, consistent with merged STR-126 (PR #3469).
- S1 checkout HEAD `ed1a23273`; PR #3344 IS an ancestor there, but the S1 daemon is retired — its state is not the live record. S1 `Stratex/.env` allowlist does **not** contain `strategy_ensemble_book_4023` (irrelevant: that daemon never runs).
- S1 `Stratex/state/fill_ledger.jsonl`: **84 rows** (first-hand count this run). STR-126 states its md5 as `d16f045b…` (frozen); my md5 re-check was **blocked** — the bridge `run_shell` route to server 1 failed 3 consecutive times this run (MCP stream/request errors) after earlier S1 probes succeeded. The frozen-84-rows count is first-hand; the md5 match is **unverified by me** — cited from merged PR #3469, not re-proved.
- S1 heartbeat stale (last update 2026-12-03T11:06:15Z, open 28 at death). S1 `position_tags.jsonl` last tag Dec 3 07:52:56Z. All S1 state is frozen history, not live positions.

## 3. Open positions — age + exit state (venue probe, Stratex-Server, 2026-12-04T05:23:05Z)

- **Method:** live venue read via the daemon's own `BinanceFuturesAdapter` (demo, `demo-fapi.binance.com`) — `get_positions()` + `get_open_algo_orders(symbol)` per symbol; ages from first `POSITION_TAG` per symbol in `state/position_tags.jsonl` (episode ages, first-tag-wins, same caveat as P22-404). Raw probe saved on S4 as `/tmp/p22592_filing.json` + `/tmp/p22592_brackets.json`.
- **Result: 29 live venue positions** (board's "30" is stale). Since the P0 filing (30 positions, Dec 3 10:46Z): ETH 0.165 SHORT and SOL 3.27 SHORT closed Dec 3 21:22/22:15 UTC (ledger rows 99/100); new ETH 0.052 SHORT entered; partial closes on ALGO (2021.3 → 1278.8), TRX (750 → 173), VET (55621 → 39443). 28 SHORT + ALGO LONG. Scorecard cross-check not re-run (the venue read is authoritative; P0's 30/30 scorecard match was Dec 3).
- **Bracket audit: 29/29 BRACKET ARMED, 0 unmanaged, 0 nonstandard.** Every position carries exactly 2 conditional algo orders — one `TAKE_PROFIT_MARKET` + one `STOP_MARKET`, both `algoStatus NEW`, `closePosition true`, `reduceOnly true`. No closes or re-brackets performed — the close/re-bracket trigger did not fire for any row.
- **Ages:** 400.9–472.6 h (~16.7–19.7 days; Nov 17–19 batch). **Unrealized sum +135.5 USDT** (venue account unrealized +135.22 at probe time; heartbeat +142.18 at 05:19Z — market moved between reads). Venue wallet **10,337.86**.

| Symbol | Side | Qty | Entry | Unrealized | Age (h) | TP trigger | SL trigger |
|---|---|---|---|---|---|---|---|
| AAVEUSDT | SHORT | 0.5 | 109.88 | +9.86 | 400.9 | 69.1 | 130.27 |
| ADAUSDT | SHORT | 1799.0 | 0.1435 | +7.56 | 401.7 | 0.1319 | 0.1493 |
| ALGOUSDT | LONG | 1278.8 | 0.09991 | −4.19 | 401.5 | 0.1164 | 0.09171 |
| APTUSDT | SHORT | 116.9 | 0.4356 | +7.17 | 401.7 | 0.1651 | 0.5258 |
| ARBUSDT | SHORT | 410.7 | 0.1269169 | +3.33 | 401.7 | 0.0758 | 0.1529 |
| ATOMUSDT | SHORT | 151.7 | 1.186 | +12.14 | 401.7 | 1.047 | 1.255 |
| AVAXUSDT | SHORT | 3.0 | 7.015 | +2.62 | 401.7 | 0.53 | 10.259 |
| BCHUSDT | SHORT | 0.388 | 208.3816 | +2.27 | 401.7 | 154.13 | 235.57 |
| BNBUSDT | SHORT | 0.08 | 590.59 | +6.57 | 413.3 | 338.47 | 716.65 |
| BTCUSDT | SHORT | 0.0106 | 53077.1 | +13.45 | 469.6 | 47064.9 | 55080.5 |
| DOGEUSDT | SHORT | 1453.0 | 0.05505 | −1.12 | 401.7 | 0.0331 | 0.06237 |
| DOTUSDT | SHORT | 102.7 | 0.6728 | +5.72 | 472.6 | 0.4692 | 0.7773 |
| ETCUSDT | SHORT | 14.63 | 5.659 | +5.69 | 401.7 | 4.223 | 6.38 |
| ETHUSDT | SHORT | 0.052 | 1614.99 | +1.97 | 401.7 | 1211.7 | 1816.64 |
| FILUSDT | SHORT | 81.9 | 0.5788 | +6.87 | 401.7 | 0.3214 | 0.7079 |
| HBARUSDT | SHORT | 1433.0 | 0.05152 | +2.78 | 401.5 | 0.02927 | 0.05894 |
| INJUSDT | SHORT | 19.0 | 6.657 | +8.06 | 401.6 | 5.557 | 7.209 |
| LINKUSDT | SHORT | 8.79 | 8.629 | +0.94 | 401.7 | 5.001 | 9.838 |
| LTCUSDT | SHORT | 6.559 | 42.4402 | +17.91 | 401.7 | 37.66 | 44.03 |
| MANAUSDT | SHORT | 1342.0 | 0.0605995 | +10.12 | 400.9 | 0.045 | 0.06856 |
| NEARUSDT | SHORT | 14.0 | 2.901 | −5.67 | 401.7 | 0.662 | 3.65 |
| OPUSDT | SHORT | 661.6 | 0.0768 | +2.84 | 401.7 | 0.0449 | 0.0927 |
| SANDUSDT | SHORT | 1822.0 | 0.03348 | +1.88 | 401.5 | 0.02184 | 0.03933 |
| SUIUSDT | SHORT | 96.1 | 0.6446 | +0.05 | 401.5 | 0.3121 | 0.7556 |
| TRXUSDT | SHORT | 173.0 | 0.28255 | +0.41 | 421.3 | 0.16164 | 0.34301 |
| UNIUSDT | SHORT | 9.0 | 4.7074444 | +2.90 | 401.7 | 2.389 | 5.863 |
| VETUSDT | SHORT | 39443.0 | 0.004311 | −1.54 | 401.5 | 0.003778 | 0.004579 |
| XLMUSDT | SHORT | 2715.0 | 0.1166926 | +7.05 | 401.5 | 0.10916 | 0.12077 |
| XRPUSDT | SHORT | 93.7 | 0.925 | +7.86 | 471.1 | 0.698 | 1.0385 |

## 4. Live smoke test — minimum-size demo round trip, fresh fill read back

- **Method (P0 precedent, PR #3411 §6):** WIFUSDT — flat before the trade, outside the CRYPTO30 book universe, so no interference with managed positions. Minimum size via the daemon's `BinanceFuturesAdapter` (demo-only invariant: `BINANCE_ENV=demo`, `TRADING_MODE=FUTURES`, `LIVE_TRADING_ENABLED` unset; the adapter refuses live by design). Raw outputs saved on S4 as `/tmp/p22592_smoke.json`.
- **Open:** BUY MARKET 51.7 WIF @ 0.1355 (notional $7.01, min notional 5.00), order **354718999**, FILLED (1 fill @ 0.1355, commission 0.00350267). Position LONG 51.7 @ 0.1355 confirmed on the venue.
- **Close:** SELL MARKET 51.7, order **354719011**, FILLED @ 0.1350 (1 fill, commission 0.00348975). Position flat after (0 WIFUSDT positions).
- **Venue realized P&L:** gross **−0.02585**, fees **0.006992**, net **−0.032842** (demo) — spread + fees on a $7 round trip, as expected.
- **Ledger fill (the proof):** row **101** appended via `measurement.fill_ledger.append_fill` (recorded_at 2026-12-04T05:27:31Z): strategy `smoke-test-p22-592`, engine `p22-592-smoke`, WIFUSDT LONG 51.7, entry 0.1355, exit 0.1350, gross −0.02585, fees 0.006992 (broker), net −0.032842, exit_reason `SMOKE_TEST_CLOSE`, entry_order_id 354718999, order_id 354719011, signal_id `p22-592-smoke-001`, lane `SMOKE_TEST`. Ledger 100 → 101 rows, md5 `ddce14da…` → `4b70fa666491b00a216db9dbe4c8f25e`. The trade is tagged as a smoke test, NOT attributed to `ensemble_book_4023` or any book strategy.
- **Note:** the first script run died after both fills (a `userTrades` orderId int/str matching bug in my probe — `ZeroDivisionError` on an empty match) with the position already flat; the ledger append was completed by a second run with the fixed matcher and an idempotence check (`fill_exists` — False before append, so exactly one row). No duplicate row, no open exposure at any point after the close.

## 5. Reconciler — RECONCILED with the fresh fill

- `scripts/daily_fill_ledger_reconciliation.py` run on S4 after the trade (my run + the daily timer run at 05:30Z both saw the 101-row ledger; final report `state/reconciliation/daily_2026-12-04.json`, run_at 2026-12-04T05:30:05Z): **status RECONCILED, errors []**.
- Ledger 101 rows (window 92, net −152.4609; was 91 rows / −152.4281 at M18's P22-549 run 10 — the delta is exactly the smoke net −0.032842). Forward window: 92 fills, ledger net −152.4609; 130 closes on venue, venue true net −86.1268. Matching: NO_MATCH 83 / EXIT_ONLY 8 / **BOTH 8**, rows matched 99, matched exit realized −63.3708 vs matched ledger net −64.4901, `diffs_over_0.5` []. WIFUSDT appears in the report's ledger symbols; the smoke close is NOT in missing closes.
- **Carried gaps (pre-existing, not new):** missing closes 3 (+49.12) — ALGO order 435073458 (+39.57), VET order 463549828 (−10.18), TRX order 1178351670 (+19.73): venue closes with no ledger row. Aged-out carry 35 (+17.21), all income-confirmed. Resets 6 (0 new).

## 6. Disclosed / open questions

- **Book signals but no execution (open question, not resolved):** the live daemon evaluates `strategy_ensemble_book_4023` and signals — NEARUSDT 1d BUY and ETCUSDT 1d SELL at 05:24–05:25Z — yet the daemon executed 0 trades in every observed cycle and the ledger's last daemon fill is Dec 3 22:15:23 UTC (SOLUSDT close). Whether the 1d signals execute only at bar close, or the engine nets them against the existing NEAR/ETC positions held by other strategies, was **not** investigated to a conclusion this run. The book's forward record is still 0 live fills; demo forward evidence has not started. Flagged for the verifier / Muse — this is the next question for the decl_0044 forward watch (M18, TASK-P22-549).
- **Fresh-fill starvation (context):** zero daemon fills since Dec 3 22:15:23 UTC (~13 h before the smoke test). The only fresh fill in that window is this run's smoke trade. Consistent with M18's P22-549 run 10 ("0 fresh fills, RECONCILED — starvation evidence").
- **Bridge flakiness this run:** `run_shell` to server 1 failed 3× consecutively at the end (MCP stream/request errors) after earlier S1 probes succeeded; server 4 calls also failed intermittently (2 IncompleteRead + 1 stream-end) but all completed on retry — every S4 figure above is from a completed call, none from a failed one. The first filing probe's response stream broke, but the probe had completed on S4 and its JSON was read back intact.
- **No live-money moves:** demo venue only (`demo-fapi.binance.com`); no order placed, cancelled or modified except the smoke round trip above; no daemon restart, no config change, no S1 change. The smoke trade is demo money (~$7 notional, net −$0.033).

## Five states

- implemented: YES (deploy verified intact on S4: 6/6 files blob-exact, allowlist entry present, daemon evaluating the book)
- tested: YES (29/29 brackets armed; smoke round trip filled both legs; reconciler RECONCILED)
- merged: NO (this evidence PR not yet opened/merged — filed below)
- deployed: YES (deploy intact on the live host; first done by P0 PR #3411, re-verified this run)
- production-verified: PARTIAL — deploy + smoke path verified live (ledger row 101 + RECONCILED); the ensemble book itself has 0 live fills (FORWARD_TEST, not VALIDATED — its first live signals are firing but have not executed; see §6).

— Muse 8
