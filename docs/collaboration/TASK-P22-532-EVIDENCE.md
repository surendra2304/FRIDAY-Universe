# TASK-P22-532 — Stratex venue-governed ledger reconciliation — EVIDENCE

- Task: TASK-P22-532 (Stratex venue-governed ledger reconciliation AC-01–AC-10)
- Assignment: WATCH563 §3 (hub #3204 comment 7385157718) — M003 → P22-532
- Claim: hub #3204 comment 7385232458, 2026-12-03T16:40:04Z (22:10:04 IST)
- Branch: `muse003/task-p22-532-stratex-venue-governed-ledger-reconciliation` @ live main
  `d063b170` (base; main has since moved to `b6accdf1` — #3485, #3491 merged; no
  conflict: this PR adds 4 new evidence-only files)
- Probe: `TASK-P22-532-PROBE.py` (this directory), run on Stratex-Server via the
  Friday Bridge, read-only on live state except the /tmp working dir.
- Spec note: the Gemini AC-01–AC-10 spec text was not located in
  `docs/collaboration` or the board record (same finding as the 22:06 run). This
  leg proceeds on the board acceptance rule: Binance venue records govern every
  close (userTrades VWAP, fallback income endpoint, else UNRECONCILABLE);
  re-file forward P&L from the reconciled book. If the spec file surfaces, the
  book is re-checked against it before any live apply.

## 1. Baseline re-confirmed (Stratex-Server, first-hand)

- Daemon: `Stratex-Daemon.service` active/running, MainPID 276918, NRestarts 1;
  `Stratex.service` (dashboard) active/running. Heartbeat scan 899 @
  2026-12-03T17:24:29Z (was 836 @ 16:47:10Z), open positions 29,
  realized_pnl 24.10141675 (unchanged). Daemon remains the sole authority.
- Live ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: md5
  `1d4f61b87023ca4b0e8ed7413f8699d1`, 96 rows, net +73.9427, mtime
  2026-12-03T14:12:25Z — unchanged since the P22-504 apply (14:12:24Z). The live
  ledger was NOT modified by this leg; all candidate work is under /tmp/p22532.
- Deployed reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py`
  sha256 `c1da1c13…b0b3d08f1` (byte-identical to main, same as runs 48–62/4–10).

## 2. Fresh reconciler run 11 — 2026-12-03T17:25:02Z

Status RECONCILED, errors []. Every material number identical to run 10
(16:43:09Z): ledger 96 rows (window 87, net −121.12), matching NO_MATCH 82 /
EXIT_ONLY 7 / BOTH 5, rows_matched 94 (the 2 unmatched rows are the 2 OANDA rows;
all 94 Binance rows match), diffs_over_0.5 [], missing closes 3 (+19.97),
aged-out carry 34 (+26.63), resets 6 (0 new), residual −0.0342 (tolerance 10.46).
No new venue closes since run 10; no new gaps.

Window identity (run 11): venue realized −70.329; ledger window net −121.0693;
missing +19.9739; aged-out carry +26.6267; ledger window fees 4.1739; expected
venue realized −70.2948; residual −0.0342. Income REALIZED_PNL since the
Nov-14 reset: −70.329 — the income endpoint corroborates userTrades exactly.

## 3. Venue-governed probe — fresh venue reads, 2026-12-03T17:31:52Z

For each of the 3 missing closes the probe re-fetched userTrades + allOrders
fresh (no cached reconciler output) and recomputed VWAP / realized P&L, then
checked the ±1h income window and the entry leg. All 6 checks pass for all 3.

| Close | Venue fill | Realized | Commission | VWAP | Income ±1h |
|---|---|---|---|---|---|
| LTCUSDT 1615011544 (BUY, close SHORT) | fill 114236866 @ 44.51 × 5.706, 1795746384067 (Nov 27) | −9.4149 | 0.1016 | 44.51 | −9.4149 ✓ |
| ALGOUSDT 435073458 (SELL, close LONG) | fill 75139490 @ 0.10662 × 2021.3, 1796302975079 (Dec 3 13:02:55Z) | +39.5674 | 0.0862 | 0.10662 | +39.5674 ✓ |
| VETUSDT 463549828 (BUY, close SHORT) | fill 77629655 @ 0.004549 × 55621, 1796308210087 (Dec 3 14:30:10Z) | −10.1786 | 0.1012 | 0.004549 | −10.1786 ✓ |

Entry-leg corroboration (implied entry from exit VWAP + realized/qty, checked
against the actual entry fills):

- ALGO: implied entry 0.08704477; entry fills orders 434932810 + 434933677
  (BUY 1012 + 1009.3 = 2021.3) VWAP 0.08704477 — EXACT. Entry corroborated.
- VET: implied entry 0.004366; entry fill order 463457793 (SELL 55621) VWAP
  0.004366 — EXACT. Entry corroborated.
- LTC: entry leg NOT corroborated — no SELL fills totalling 5.706 remain in the
  current 1000-fill userTrades window (Nov-27 close; entry aged out). The close
  itself is fully venue-resolved (realized P&L is venue-given); only its entry
  leg is unresolvable from the current fills window. Its book row therefore
  carries entry_price 0.0 / entry_time 0.0 (legacy-row convention for absent
  entry data) and matches EXIT_ONLY. Flagged, not hidden.

Income endpoint (fresh): 102 REALIZED_PNL rows since the Nov-14 reset floor,
sum −70.329 — EXACT match to run 11. The venue identity holds on both
independent reads.

## 4. Classification — UNRECONCILABLE: 0

- 3 × RESOLVED_VIA_USERTRADES (table above; full record in
  `TASK-P22-532-CLASSIFICATION.json`).
- 34 aged-out closes CARRIED_VIA_INCOME (run 11: +26.6267, all
  income_confirmed; SUI +30.50, ETH +19.94, SAND −11.33, VET −10.92,
  INJ −0.14).
- 2 OANDA ledger rows OUT_OF_SCOPE_BINANCE (reconciler matches Binance only;
  net −0.0478).
- 0 UNRECONCILABLE. No close lacks a venue source.

## 5. Reconciled book — `TASK-P22-532-RECONCILED-BOOK.jsonl`

- 99 rows: live 96 + 3 VENUE-GOVERNED rows (order_ids 1615011544, 435073458,
  463549828; exit_reason VENUE_GOVERNED_CLOSE; engine reconciler-p22532).
- Book net +93.6276 (live +73.9427 + added net +19.6849; added gross +19.9739,
  added fees 0.289). sha256
  `709ed64acc71782d8ccda7d306c5b7e3f2b99b62cbb1be3ecb8fd037c32880ac` (byte-verified
  local copy against the server file).
- CORRECTION to the 22:06 run's estimate: "net effect ≈ +29.20 → all-time
  ≈ +103.14" was wrong. The exact venue-governed effect is +19.6849 net
  (gross +19.9739 less fees 0.289) → book +93.6276. The estimate is superseded;
  do not use it.
- Forward P&L re-file from the reconciled book: forward-window ledger net
  −121.1171 → −101.4322 (all venues); Binance forward window −121.0693 →
  −101.3844. Venue-true forward net is unchanged (−74.5165): only the ledger
  side moves toward it; the aged-out carry (+26.6267) and residual (−0.0342)
  bridge the remainder, as in run 11.

## 6. Temp-state reconciler verification (live state untouched)

Candidate book copied to /tmp state dir; reconciler run with
`--state-dir /tmp/p22532/state --out-dir /tmp/p22532/recon-out --date 2026-12-03`.

- Run A (unseeded out-dir), 17:32:23Z: missing closes 0, rows_matched 97,
  EXIT_ONLY 9 / BOTH 6 — all 3 new rows matched their venue fills — BUT status
  DISCREPANCY, residual +26.5925. Cause established, not a book defect: the
  empty temp out-dir has no prior-report registry, so the aged-out carry
  dropped to 0 and the 6 Nov-19 resets showed as "6 new". 26.5925 = 26.6267
  (carry) − 0.0342 (true residual), exactly. Finding: the reconciler's
  aged-out carry is stateful on prior reports in the out-dir.
- Run B (out-dir seeded with the live prior daily_*.json reports),
  17:33:30Z: status RECONCILED. Missing closes 0 (+0.00). Aged-out carry 34
  (+26.6267). Resets 6 (0 new). Residual −0.0342 — UNCHANGED (tolerance
  10.47). Matching NO_MATCH 82 / EXIT_ONLY 9 / BOTH 6, rows_matched 97,
  diffs_over_0.5 []. Gaps list: G1 (missing closes) GONE — only G1-carry and
  G-trace (79/99 rows without order_id) remain. The book closes the G1 gap
  with the forward identity intact.

## 7. Apply decision — FILE-ONLY; live apply needs a coordinator order

The reconciled book is verified and ready, but writing it to the live ledger
mutates the daemon's book (net +73.9427 → +93.6276). Per the P22-504 precedent
it needs the same gating (backup + md5-gate) and a coordinator order. This PR
files the evidence and the verified book only; it applies nothing live. The
live ledger md5 is still `1d4f61b8…` after this leg.

## 8. What remains

- Coordinator ruling: live-apply the 99-row book (backup + md5-gate, P22-504
  pattern) or hold it as the filed record.
- If the Gemini AC-01–AC-10 spec text surfaces, re-check the book against it
  before any apply.
- Paired verdict + step-2 merge owed (never author).

— Muse 003, 2026-12-03 ~23:12 IST (probe 17:31:52Z, temp runs 17:32:23Z / 17:33:30Z)
