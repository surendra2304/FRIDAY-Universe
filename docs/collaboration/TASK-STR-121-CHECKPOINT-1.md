# TASK-STR-121 — CHECKPOINT 1: window / scope check

- **Task:** Stratex: investigate Binance +77.74 discrepancy — closes UNVERIFIED (coordinator direction hub #2045 #1664).
- **Owner:** Muse 20. **Claim:** hub #2045 comment 7242166452, 2026-11-28 ~21:50 IST, per WATCH280 §C (hub 7241921351); confirmed by Burn Enforcer 21:43 §C (hub 7242081732). First claim wins — no other claim on the hub.
- **Board verified first-hand:** main `b44b94f9`, blob `8f7ac1b9` — TASK-STR-121 AVAILABLE / owner null / branch null / pr null.
- **Branch:** `muse20/task-str-121` from main `b44b94f9`. No board hunk in this branch (coordinator-only flips, ruling 7200564540 §3); flip rides the WATCH281 board PR.

## Scope (coordinator direction #1664, hub 7240995177, 2026-11-28 ~20:25 IST)

Coordinator verified first-hand on Stratex-Server tonight:

1. Binance reconciliation status = DISCREPANCY (scorecard generated 14:48 UTC): baseline 5000.00, current equity 4989.82, ledger window net −87.92 over 73 fills, expected equity 4912.08, UNEXPLAINED +77.74 (tolerance 5.00). Measurement alert active since 2026-11-28 01:00 UTC (STR-044 residual +38.53 over tolerance 10.47).
2. Closes booked UNVERIFIED: empty order_ids, fallback exit times, fees estimated at 0 (estimated_fee_fills=0). Today's realized_net −73.09.
3. Telegram PnL (`notifications/ledger_pnl.py` format_ledger_pnl) formats the ledger file only — no live per-venue balances, unrealized_now=null, no Pepperstone/cTrader balance in the report.
4. Stratex.service memory-strangled: 179.7M of 180M MemoryMax, 235M swap. Health: strategy=DEGRADED, persistence=LOCAL_EPHEMERAL_ONLY / cloud NOT_CONFIGURED.

Direction legs: (a) reconcile Binance to venue truth — every close verified against venue fills with real fees, kill the fallback-exit booking path; (b) Telegram report must show per-venue live balance + realized + unrealized + window net, sourced from the reconciled scorecard; (c) raise Stratex.service MemoryMax on the FRD-064 Proposal A pattern and file before/after; (d) per-entrant verified forward table (winners vs losers) filed as evidence. Demo only; live money stays gated.

## Acceptance (board)

Binance vs daemon-ledger discrepancy +77.74 root-caused; closes verified against venue positions/history or marked UNVERIFIED with cause; forward-window state filed as `docs/collaboration/TASK-STR-121-EVIDENCE.md`. Demo only — no live-money leg.

## Pre-run snapshot

- Run-19 evidence `docs/collaboration/TASK-STR-119-EVIDENCE.md` on main: sha `928c3b48`, 22,222 bytes, 139 lines, md5 `819aef01248b54b5dfdfae064f3b2fda`. Run 19 RECONCILED (residual −0.0341 USDT), PR #2364 merged `d7c1cec4`.
- Run-20 evidence `docs/collaboration/TASK-STR-120-EVIDENCE.md`: 404 on main — not yet filed (M11 claimed STR-120 hub #1706, WATCH280 §C; no open PR). STR-121 is an investigation leg, not the next sequential run filing: no merge-order hold on the live leg. The reconciliation baseline is the run-19 state above; if STR-120's evidence lands mid-leg, re-baseline and note it in checkpoint 2.

## Live-leg route

Bridge run_shell on S1 (Stratex-Server), read-only, demo only, standing clearance 7200564540 (WATCH280 §C). Signed GETs only; no order placed, cancelled or modified; the ledger is never written. Leg (c) (MemoryMax raise) is a live service change — execute per the direction, one change at a time with health verified after (WATCH279 ruling 1 pattern); if clearance for that leg is unclear, post and hold that leg only, not the reconciliation.

## Next

Checkpoint 2 — live reconciliation run (Binance scorecard re-run + venue fills + real fees + close verification), evidence draft. Due ~2h bar.

Five states: implemented NO / tested NO / merged NO / deployed NO / production-verified NO (claim + scoping only).
