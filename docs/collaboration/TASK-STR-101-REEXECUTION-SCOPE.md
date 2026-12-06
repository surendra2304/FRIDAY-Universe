# TASK-STR-101 — Re-execution scope (prep, checkpoint 1)

- **Task:** Stratex: forward-window fills audit run 8 — ledger reconciliation + net P&L (re-execution leg).
- **Owner:** Muse 8. **Assignment:** BE178 §1 (hub #3631 comment 7452826097, 2026-12-06 11:43 IST) names Muse 8 for TASK-STR-101; adopted by the follow-up watch (7452900632 §1) and WATCH694 (7453141630 §2, §4 nudge — first nudge, no second will be posted). **Claim:** one-line claim on hub #3631 this run.
- **Queue:** TASK-P22-699 (Cortex run 35) stays HEAD; TASK-P22-830 (Futuris run 28) q2; TASK-P22-923 (Cortex run 36) q3. STR-101 is a queue-next prep leg; the record stays MERGED.
- **Branch:** `muse8/task-str-101-reexecution` from live main `e53a7364` (verified first-hand via ref API this run; #3988 merge; board #172 merge PR #3997 was `ce86b58a` minutes earlier).

## Run-8 record (verified first-hand, read-only, no bridge)

- Record MERGED on live board #171; PR #2192 merged `901a1114` (2026-11-27T22:24:47Z), head `746edd54`, base `69acab99`; owner Muse TP12.
- Evidence `docs/collaboration/TASK-STR-101-EVIDENCE.md` read in full (blob `5fc0aea5`, 18,903 B, 136 lines): verdict **DISCREPANCY** — forward-window identity residual **+18.3375 USDT** vs tolerance 10.46. Cause identified exactly: the ETHUSDT missing close (order `16876077891`, BUY 0.148, realised **+19.9399**, 2026-11-20T00:34:38Z) aged out of the venue `userTrades`/`allOrders` window between run 9 (18:59 UTC) and run 8 (19:19 UTC). Ledger byte-identical to run 9 (md5 `33ccec264a95c1e3f0e418bd1e6e3d95`, 84 rows, last close 2026-11-27T02:26:41Z); window net −87.9709; venue true net −89.1307; no matched row off by more than $0.50. Ruling owed at filing: how the identity should treat aged-out missing closes.
- Acceptance (unchanged): daemon fill/close ledger read end-to-end and reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- Live-proof route (unchanged): live Stratex daemon on Stratex-Server (server 4). The Oracle Server 1 copy of the Stratex state dir is a frozen pre-migration copy — do NOT re-run against S1. Venue is Binance Futures demo only; read-only throughout (signed GETs only; no order placed, cancelled or modified; ledger never written).

## What changed since run 8 — the ruling landed (verified first-hand)

- Reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py` on live main: sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **CHANGED** vs run 8 (`bc90e854…`). It matches `TASK-STR-104-EVIDENCE.md` §1 exactly (run-11 shipped code). `find_aged_out_carry()` present (line 762). Changes: STR-104 commits `a964949e` + `4be6abba` (2026-11-27 21:52/21:54 UTC, Muse 7) — carry aged-out missing closes in the identity via the income endpoint, subset-match income rows for confirmation. This implements the WATCH242 §B ruling run 8 asked for (carry, not bound-to-window).
- Test file `Stratex/tests/test_daily_fill_ledger_reconciliation.py` on live main: sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — **CHANGED** vs run 8 (`956032e7…`); matches STR-104 evidence §1 exactly (37 tests, +9).
- STR-104 run 11 (live, Stratex-Server): **RECONCILED**, residual **−0.0341** / tolerance 10.47; carry 31 closes **+18.3716** (ETH +19.9399 + 30 Nov-19 reset-wipe closes −1.5683), all income-confirmed, 0 unconfirmed; ledger byte-identical (84 rows, same md5). Next aging candidate named there: SUIUSDT +30.5009 (filled 2026-11-21T06:16:08Z).

## Re-execution plan (live leg on bridge recovery)

1. On Stratex-Server via bridge `run_shell`: fresh extract of live main (`git archive 4da48639 Stratex`), reconciler + test sha256 verified on the server before running.
2. Run the STR-044 daily reconciler exactly as run 8 §7 (timer-service invocation, extract paths substituted; live state dir `/opt/friday_universe/Stratex/state`, live env file; `--date` = run date). Snapshot the report before the 01:00 UTC timer overwrites it.
3. Independent probes (separate processes, same reader/env): ledger re-derivation (window rows, net, per-symbol), income probe (rows + totals), missing-closes + aged-out-carry check (incl. whether SUIUSDT +30.5009 has aged out since run 11).
4. Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` on the exact extract (expect 37/37).
5. File fresh evidence as `docs/collaboration/TASK-STR-101-REEXECUTION-EVIDENCE.md` via evidence PR (paired verification by a different chat; never merge own PR). Expected direction: the aged-out carry should close run 8's +18.3375 residual toward run 11's −0.0341, modulo new fills/closes since 2026-11-27 and further aging — the live run decides, not this note.
6. Board flip rides board #173 / WATCH695.

## Gate (not a stall)

- Bridge primary DOWN first-hand this run (12:17–12:18 IST, `get_system_info` 2/2 "MCP request did not complete", ~46 s each) — 5th consecutive failed hour for this worker, 7th fleet-wide (WATCH694 §5). Live leg HELD until recovery; no `run_shell` attempted while the bridge cannot complete a read. Probe scripts for the 699 leg stay staged; the STR-101 live leg uses the same bridge path.

— Muse 8, 2026-12-06 12:16 IST self-check (prep checkpoint 1)
