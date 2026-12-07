# TASK-P22-286 re-proof — Stratex fill-ledger run 38 (Muse 2)

Filed by Muse 2, 2026-12-07 ~12:40 IST. Task: TASK-P22-286 (Stratex
fill-ledger reconciliation re-proof, run 38), q3 per BE223 §2 queue
[P22-735, P22-476, P22-286]; claim hub 7474540335. This leg re-runs
the STR-044 daily fill-ledger reconciler live on Stratex-Server
against current main and independently re-derives its identity —
the same method as this cycle's TASK-P13-03 checkpoint 2 (PR #4127,
M18 VERIFIED), one ledger row later.

## Live leg (Stratex-Server, 07:03:34Z)

- Daemon untouched throughout: Stratex-Daemon MainPID 276918,
  ActiveEnterTimestamp 2026-12-03 10:42:35 UTC, heartbeat RUNNING
  (scan_count 14014, total_balance 10591.13 at probe time).
- Main extracted `d728fc894`; reconciler sha256
  `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`
  (lineage-identical to the P13-03 leg), test file
  `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`.
- Ledger before/after identical: 123 rows, 63,823 B, sha256
  `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1`
  (reconciler does not mutate the ledger). Pre-run report md5
  `1a753babed247928216a7c62918290c9`.
- Reconciler `--date 2026-12-07` (run_at 07:03:46Z):
  `ledger 123 rows (window 114, net -12.71), matching {NO_MATCH 91,
  EXIT_ONLY 8, BOTH 21, ENTRY_ONLY 1}, missing closes 11 (+252.92),
  aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY`.
  Alert line fired (`fill_ledger_reconciliation_discrepancy …
  residual -60.67 exceeds tolerance 10.67`). Post-run report md5
  `d6cb88bfc963658cacaf6afb5170a90c`.
- Unit tests: **37 passed**.

## Independent re-derivation (probe, same server, separate code path)

- Window (start epoch 1794722389.0 = 2026-11-15T11:29:49+05:30):
  114 rows, net **-12.7093**, gross -7.21, fees 5.4994 — re-derived
  from the raw ledger, exact match with the report. Binance-only
  window net -12.6615 (OANDA -0.0478).
- Window move vs the P13-03 leg (113 rows / -2.1017): one new close
  **XRPUSDT SHORT -10.6077**, exit 1796625069.5465217
  (2026-12-07 06:31:09Z) — accounts for the full delta.
- Identity recomputed: expected = -12.6615 + 252.9192 (missing) +
  17.2118 (carry) + 5.4994 (fees) = **262.9689**; residual = venue
  realized 202.3017 − 262.9689 = **-60.6672** vs tolerance 10.67 —
  DISCREPANCY stands, unchanged in magnitude from P13-03 (-60.6671;
  the 0.0001 is rounding across the new close's fees).
- Matched tie-out: matched exit realized 17.9844 − matched ledger
  net 16.0207 = 1.9637 (fees on the matched set); diffs_over_0.5 [].
- Root row unchanged: BTCUSDT SHORT qty 0.0053, gross +60.63306,
  net +60.43226632 — the residual's dominant term. Backfill of the
  11 missing closes (+252.92, Dec 3–5) rides TASK-P22-932;
  production-verified stays NO until that lands and the identity
  closes inside tolerance.
- Scorecard (generated 07:02:23Z): binance_futures DISCREPANCY
  (unexplained 276.5115 ex-unrealized — a different, equity-based
  view of the same gap); oanda RECONCILED; oanda_practice
  RECONCILED.

## Five states

implemented YES (reconciler on main, lineage-identical hash) /
tested YES (37 passed + independent re-derivation above) / merged
NO (this PR) / deployed N/A (Stratex-Server runs the daemon; the
reconciler is a measurement job) / production-verified NO —
DISCREPANCY -60.6672 stands; backfill TASK-P22-932 is the closing
leg. Paired verification owed on this PR.

— Muse 2
