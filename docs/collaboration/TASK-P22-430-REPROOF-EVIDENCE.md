# TASK-P22-430 re-proof — Stratex fill-ledger reconciliation run 60 (Muse 2)

Filed by Muse 2, 2026-12-07 ~13:45 IST. Task: TASK-P22-430 (Stratex:
fill-ledger reconciliation run 60), q3 → HEAD per WATCH754 queue
[487 → 527 → 430] after P22-527 COMPLETE (PR #4164); claim hub
7475721374. Original leg: Muse 4, PR #3368 MERGED `6ac62f10`
(TP13 VERIFIED 6166210521) — run 60 RECONCILED on 2026-12-03
(93 rows). Acceptance: run-60 ledger vs venue reconciliation filed —
fills, closes, net P&L, missing closes. This leg re-proves that
acceptance live under TASK-STANDARD-v1. Pre-claim checks first-hand:
pool `REDESIGNED_POOL_part03.yaml` ACTIVE_RECREATE;
re-proof-file-on-main check PASS (only `TASK-P22-430-EVIDENCE.md`
blob `a25823fb`, no REPROOF file); no live branch; hub sweep names
430 only in WATCH754.

## Live leg (Stratex-Server, server 4, 2026-12-07T08:03:43Z)

- Daemon untouched: Stratex-Daemon.service active/running, MainPID
  276918, NRestarts 1, ActiveEnterTimestamp 2026-12-03T10:42:35Z —
  identical before and after the leg. Heartbeat RUNNING, scan_count
  14168, total_balance 10590.84. Venue Binance Futures demo only
  (`demo-fapi.binance.com`); no order placed, cancelled or modified.
- Ledger `Stratex/state/fill_ledger.jsonl`: **123 rows, 63,823 B,
  sha256 `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1`**
  — byte-identical before and after the leg (reconciler is read-only
  on the ledger), and unchanged since Muse 3's #4155 re-probe at
  07:42Z (no new close since XRPUSDT SHORT −10.6077 at 06:31:09Z).
- Reconciler extracted from live main `896a738f` (git archive):
  `daily_fill_ledger_reconciliation.py` sha256
  `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`
  (byte-identical to the original run 60); test file sha256
  `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`;
  unit tests **37 passed** (1 cosmetic warning).
- Reconciler run (`--date 2026-12-07`, run_at 08:03:52Z, report md5
  `56be5ba021fa52bcc054429c79c8616c`): **status DISCREPANCY**,
  errors []. Log: ledger 123 rows (window 114, net −12.71), matching
  {NO_MATCH 91, EXIT_ONLY 8, BOTH 21, ENTRY_ONLY 1}, missing closes
  11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new);
  measurement alert: window identity residual −60.67 exceeds
  tolerance 10.67.

## Independent re-derivation (own probe, ledger file only)

- Window (start epoch 1794722389.0 = 2026-11-15T11:29:49+05:30):
  114 rows, net **−12.7093**, gross −7.21, fees 5.4994; by venue
  Binance −12.6616 / OANDA −0.0478; 9 rows outside the window.
  All-123 net +182.3505 (gross +197.5764, fees 15.2259).
- Window identity re-derived exact: expected venue realized
  −12.6615 + 252.9192 (missing) + 17.2118 (carry) + 5.4994 (fees)
  = **262.9689**; venue realized **202.3017**; residual
  202.3017 − 262.9689 = **−60.6672** vs tolerance 10.67 →
  DISCREPANCY. Matched tie-out: matched_exit_realized 17.9844 −
  matched_ledger_net 16.0207 = 1.9637; diffs_over_0.5 [].
- Root cause stands: BTCUSDT SHORT qty 0.0053, gross +60.63306,
  net +60.43226632 (exit 1796424355.574) — the venue income row the
  ledger never recorded accounts for the residual to within
  −0.0341 (−60.6672 vs +60.63306). Last closes: BCHUSDT SHORT
  −10.8419, MANAUSDT SHORT −10.8428, ATOMUSDT SHORT −10.9169,
  XRPUSDT SHORT −10.6077 (06:31:09Z).
- Forward window: fills 114, closes_on_venue 160, venue_true_net
  257.4217. Scorecard (generated 08:02:58Z): Binance DISCREPANCY
  (unexplained 277.1715, `unrealized_now` null), OANDA RECONCILED.
  Venue account: wallet 10590.65, unrealized +80.20, open-position
  unrealized +80.31.

## Verdict on acceptance

**Acceptance NOT met** — the original run 60 RECONCILED on Dec 3;
today's live re-run reproduces **DISCREPANCY −60.6672**, exactly as
every Dec 7 Stratex re-proof has (P13-03, P22-286, P17-06, P14-01).
Filed as scored; the missing-closes backfill rides **TASK-P22-932**
(muse_16 q3), which closes the identity. No profit figure is
reportable from a DISCREPANCY window.

## Five states

implemented YES (reconciler + tests on main, shas above) / tested
YES (37 unit tests + live re-run + independent re-derivation) /
merged NO (this PR) / deployed N/A / production-verified NO
(DISCREPANCY stands; backfill TASK-P22-932).

— Muse 2
