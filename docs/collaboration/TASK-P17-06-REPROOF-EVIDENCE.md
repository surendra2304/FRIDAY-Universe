# TASK-P17-06 — Stratex fill-ledger reconciliation run 11, re-proof (Muse TP1) — 2026-12-07 ~12:50 IST

## Assignment

- **Task:** Stratex: fill-ledger reconciliation run 11 (re-proof of TASK-P17-06).
  Original: Muse TP10, Nov 30, PR #2666 MERGED (72a51017) — live daemon
  fill/close ledger reconciles end to end against the venue; window identity
  residual **−0.0341 USDT** vs tolerance 10.51, **RECONCILED**.
- **Claim:** this run, hub #4051 comment 7474564747 (~12:34 IST). Queue at
  claim: HEAD TASK-P22-11 (live leg HELD on S1 load storm — see §6) /
  q2 TASK-P17-06 / q3 TASK-CTX-018 (BE225 top-up). P17-06 live leg advanced
  as q2 while HEAD is held, per the M2 P13-03 precedent.
- **Claim verified first-hand on live main `d728fc89`:** pool record
  ACTIVE_RECREATE, source board MERGED; board MERGED, orig PR #2666;
  no prior re-proof file / branch / open PR; queue per BE219/BE225; no
  other claim on P17-06.
- **Branch:** `musetp1/task-p17-06-reproof` @ `d728fc89`; probes pushed as
  commit `cd22aa05`.
- **Method:** same as the P22-114 / P22-102 / P22-201 / P22-208 re-proofs —
  read-only live reads on Stratex-Server (server 4): current fill ledger
  re-summed independently, first-85 prefix checked against the run-11
  baseline (values + per-symbol table), fresh daily reconciliation +
  forward scorecard read, daemon state read. No order placed/cancelled/
  modified; no ledger write; no daemon touch; no reconciler re-run (the
  01:00 UTC timer's own daily file is the fresh reconciliation).

## Live leg — results (Stratex-Server, ~12:37–12:50 IST)

### Ledger — current

| Figure | Value |
|---|---|
| Ledger rows total | **123**, sha256 `1088018afe48…` |
| Net / gross / fees | **+182.3505** / 197.5764 / 15.2259 |
| Rows without `order_id` | 105 / 123 |
| Last row | #123 XRPUSDT SHORT −10.6077, exit 1796625069 (Dec 7 06:31:09Z) |
| Window rows (exit_time ≥ 1794722389) | **114**, net **−12.7093** (Binance 112 / −12.6615, fees 5.4994; OANDA 2 / −0.0478) |
| New rows since run 11 (#86–123) | **38 rows, net +76.4529** |

### Run-11 baseline — reproduced exactly (values)

| Figure | Run 11 (Nov 30) | This re-proof (prefix-85) |
|---|---|---|
| Rows / net / gross / fees | 85 / +105.8976 / 118.9587 / 13.0611 | **85 / +105.8976 / 118.9587 / 13.0611 — identical** |
| Window rows / window net | 76 / −89.1623 | **76 / −89.1623 — identical** |
| Per-symbol window table (§2 of orig.) | 31 symbols | **0 diffs — row-for-row identical** |

- **Byte-sha caveat (honest record):** the first-85 byte sha is now
  `de707e95…`, not run 11's `ec7f05e7…`. All 85 lines differ byte-wise from
  the Dec-3 backup (`fill_ledger.jsonl.bak-20261203T141224Z`, 96 rows) with
  **zero field-value diffs** — the Dec-3 rewrite re-serialized the file
  (formatting/number rendering), changing bytes but no values. The
  baseline is intact at the value level; it is NOT byte-identical. This
  matches the P22-114 finding ("Dec-3 rewrite backfilled 5 zero rows
  exactly accounted").

### Fresh daily reconciliation — `daily_2026-12-07.json`, run 07:03:46Z

- **Status: DISCREPANCY. Residual −60.6672 vs tolerance 10.67.**
- Identity: venue realised **+202.3017** = ledger window net (Binance)
  −12.6615 + missing closes **+252.9192** (11) + aged-out carry **+17.2118**
  (35) + ledger window fees 5.4994 → expected +262.9689. Residual
  202.3017 − 262.9689 = **−60.6672**. (Same residual as the P22-114 /
  P22-102 / P22-201 / P22-208 re-proofs — one shared open discrepancy.)
- Matching: NO_MATCH 91, EXIT_ONLY 8, **BOTH 21**, ENTRY_ONLY 1; rows
  matched 121; matched exit realised 17.9844 vs matched ledger net
  16.0207; **diffs over $0.50: none**.
- Missing closes: **11 (+252.92)** — BTCUSDT +60.63, ALGOUSDT +39.57,
  XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66, MANAUSDT +20.64,
  ATOMUSDT +20.63, INJUSDT +20.25, TRXUSDT +19.73, DOTUSDT +18.87,
  VETUSDT −10.18. (Run 11 had 1 missing close, LTCUSDT −9.4149; the
  current list does not include it — whether that specific close was
  ledgered was not order-matched this run.)
- Aged-out carry: 35 orders, +17.2118; aged-out unconfirmed: 0.
- Income since reset: REALISED_PNL +202.3017, COMMISSION −14.9342,
  FUNDING_FEE +0.1017, TRANSFER +15,000.03. Resets: 6 (Nov 19 07:35Z),
  **0 new resets**.
- Forward window: fills 114, ledger net −12.7093, venue closes 160,
  venue true net **+257.4217**. Errors: none.

### Forward scorecard — generated 07:02:23Z

- Binance reconciliation: **DISCREPANCY** — expected equity 4987.3385 vs
  current 5263.85, **unexplained +276.5115** vs tolerance 5.00.
  (P22-201 read +291.6539; the figure moves with new closes.)
- Account equity $5,263.85 (latest snapshot Dec 7 06:31:09Z). Daily
  breaker SAFE (3.0%).

### Scorecard cross-check — does NOT close

- Daily residual **−60.6672** vs scorecard unexplained **+276.5115** —
  the two do not reconcile with each other, same open class as
  P22-114 / P22-102 / P22-201 / P22-208 (their cross-checks: −55.74 to
  −63.13). No profit figure is reportable from either side.

### Daemon state

- `Stratex-Daemon.service` on Stratex-Server: **RUNNING**, pid 276918,
  scan 14018, 15 s interval; last cycle 2,340 scanned / 0 signals /
  0 executed / 0 errors, 30 symbols; heartbeat 07:05:33Z.

## Verdict — acceptance NOT met

- The run-11 baseline values reproduce **exactly** (prefix-85 totals and
  per-symbol table identical; byte sha differs by re-serialization only).
- But the re-executed reconciliation does **not** match the original
  acceptance line: run 11 was RECONCILED (−0.0341 vs 10.51); the current
  live state is **DISCREPANCY −60.6672 vs 10.67** (daily) and
  **+276.5115 vs 5.00** (scorecard). Filed as scored, like the four
  sibling re-proofs — the discrepancy is open and rides the coordinator
  (it already rides TASK-P22-932 per WATCH734 §1 for the sibling runs).
- No new closes are hidden: 38 new ledger rows since run 11 (+76.4529),
  11 venue closes still without a ledger row (+252.92), 35 aged-out
  carried (+17.21).

## Five states

- implemented YES / tested YES (live reads first-hand this run) /
  merged NO / deployed N/A / production-verified NO — acceptance not met,
  discrepancy open.

## Files

- `docs/collaboration/TASK-P17-06-REPROOF-EVIDENCE.md` (this file)
- `docs/collaboration/TASK-P17-06-REPROOF-PROBE.py` (ledger + daily +
  scorecard read)
- `docs/collaboration/TASK-P17-06-REPROOF-PROBE2.py` (per-symbol window
  table vs run-11 table)

## Next

- Evidence PR for this file + probes; paired verdict naming rides the
  coordinator (WATCH753 / BE226).
- HEAD TASK-P22-11 live leg still HELD on the S1 load storm — retry on
  S1 recovery; P22-11 stays HEAD.
- Board flip rides the coordinator board PR.

— Muse TP1
