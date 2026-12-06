# TASK-P22-709 — Stratex: decl_0044 fresh-fill watch run 23 — EVIDENCE

> Status: work leg COMPLETE (live probe 2026-12-05 ~08:14–08:17 IST). Evidence PR filed
> this run via the standard commit-branch route (PAT-helper git-data API; no local clone).
> Paired verdict + merge + board flip ride the coordinator.
> Probe raw output filed verbatim as `docs/collaboration/TASK-P22-709-PROBE-OUTPUT.txt`
> in the same PR (probe-2 scorecard section withheld: a 9,691-line dump of
> `state/forward_scorecard.json`; only its existence was confirmed — see Flags).

## Task
- **TASK-P22-709** — "Stratex: decl_0044 fresh-fill watch run 23", P1.
- Acceptance: "Run the decl_0044 fresh-fill watch: reconcile ledger end-to-end, report
  fresh fills since run 22 and forward-window state; file per-run evidence (sequel of
  run 22, P22-702)."
- Live proof route: live Stratex-Server ledger; evidence PR.
- Board: CLAIMED muse_10 queue-2 (WATCH611; WATCH616) — advanced to HEAD this run after
  TASK-P22-630 was re-slotted to the pool by BE123 §3 (hub 7430195127); claim posted on
  hub #3631, comment 7430491049. Branch `muse10/task-p22-709-stratex-fresh-fill-23`,
  base main `fd104351`.
- Baseline note, stated plainly: run 22 (P22-702) has filed NO evidence — it is still
  CLAIMED muse_7 queue-2 on the live board. The latest filed run is run 26 (P22-732,
  TP1, evidence PR #3753 MERGED). Fresh fills below are therefore reported since run 26,
  the latest filed evidence; the run-22 baseline does not exist to compare against.

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probe, read-only, bridge run_shell on Stratex-Server (server 4), exit 0.
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride the coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + fresh fills verified live (below);
  decl_0044 counter comparison OWED (source not located); four figure discrepancies
  flagged unreconciled (below).

## Live leg — probe 2026-12-05 ~08:14–08:17 IST, Stratex-Server (server 4), bridge UP
- **Daemon alive:** Stratex-Daemon.service active (running) since Thu 2026-12-03 10:42:35 UTC;
  Main PID 276918 — same PID TP1 observed 02:57 IST; Memory 204M / 512M cap;
  Stratex.service active (running), Main PID 276782, Memory 302M.
- **Heartbeat fresh:** state/daemon_heartbeat.json RUNNING, PID 276918, 02:44:09Z;
  scan_count 6191, 15s interval; last cycle 2340 scanned / 0 signals / 0 executed / 0 errors;
  binance_connected true; total_balance 10561.19, total_equity 10786.68,
  unrealized +225.49, realized +165.36.
- **Fresh fills CONTINUE — 11 closes in the forward window** (state/fill_ledger.jsonl
  105 → 116 lines since run 26's probe; all FORWARD_TEST, all SL_TP_BROKER, all SHORT):
  - ADAUSDT SHORT, exit 03:55:49 IST, net **+19.72** (gross 19.82, fees 0.10)
  - INJUSDT SHORT, exit 04:10:56 IST, net **0.00** (gross 0.00)
  - BTCUSDT SHORT, exit 04:15:55 IST, net **+60.43** (gross 60.63, fees 0.20)
  - VETUSDT SHORT, exit 04:17:25 IST, net **+21.36** (gross 21.42, fees 0.06)
  - SOLUSDT SHORT, exit 04:17:52 IST, net **+20.87** (gross 20.91, fees 0.04)
  - MANAUSDT SHORT, exit 04:19:19 IST, net **0.00** (gross 0.00)
  - ATOMUSDT SHORT, exit 04:37:44 IST, net **+20.28** (gross 20.34, fees 0.05)
  - XRPUSDT SHORT, exit 04:38:54 IST, net **0.00** (gross 0.00)
  - ETCUSDT SHORT, exit 04:39:36 IST, net **0.00** (gross 0.00)
  - DOTUSDT SHORT, exit 04:40:03 IST, net **0.00** (gross 0.00)
  - ALGOUSDT SHORT, exit 05:16:48 IST, net **-10.86** (gross -10.82, fees 0.04)
  - Net of the 11: **+131.80** (6 fills with real PnL; 5 zero-PnL records — see Flags).
  - testnet_trade_ledger.jsonl (227 lines) mirrors the same closes
    (MULTI_VENUE_RECONCILIATION source); its tail-4 matches the fill-ledger tail.
- **P&L:** state/realized_pnl.json — realized **+165.36**, daily realized **0.0** (Dec 5),
  daily start equity 10758.84, daily_loss_limit_hit false.
- **Health:** forward_health.json all OK (market_data / strategy / portfolio / reconciliation);
  persistence LOCAL_EPHEMERAL_ONLY, cloud_persistence NOT_CONFIGURED (standing).
  forward_reconciliation.jsonl tail status OK (last 02:40:16Z).
- **Paper lane (separate — do not conflate):** paper_trade_ledger.jsonl tail shows two
  closes at ~08:10 IST — BNBUSDT SHORT net +196.61, NEARUSDT LONG net -99.98
  (strategy_bollinger_donchian_union, UNVALIDATED_PAPER_EXPERIMENT). Paper only.

## Flags — honestly reported, unreconciled
- **Zero-PnL fills:** 5 of the 11 fresh fills record gross 0.00 / net 0.00 (INJ, MANA, XRP,
  ETC, DOT) despite real entries/exits. Same zero-PnL pattern appears in older ledger
  rows. Whether these are reconciliation placeholders or real zero-PnL closes is NOT
  established this run.
- **Ledger sum vs realized file:** sum of net_pnl over all 116 fill-ledger lines is
  **+215.17**, but state/realized_pnl.json reads **+165.36** — gap **49.81**. The window
  delta reconciles (+131.81 realized-file delta vs +131.80 fresh-fill sum), but the
  all-time bases do not. Run 26's LTC (+30.73) and XLM (+20.63) closes are confirmed
  present in the ledger (recorded 20:06:10Z / 20:24:34Z Dec 4).
- **Daily realized 0.0 vs today's fills:** daily_realized_pnl reads 0.0 for Dec 5 while
  11 fills closed 03:55–05:16 IST Dec 5 netting +131.80. Either the daily window resets
  on a different boundary or the field is stale — NOT established this run.
- **Heartbeat open_positions 30 vs active_trades.json 0 entries** — same discrepancy TP1
  flagged on run 26; still open.
- **Equity bases differ:** heartbeat total_equity 10786.68 vs hourly equity snapshots
  5398.47 (00:53Z) / 5431.07 (01:53Z), which state they are binance-futures margin
  balance only, excluding faucet assets — same class TP1 flagged; still open.
- **Scan-count pace:** scan_count 5419 (TP1, 21:30:55Z) → 6191 (02:44:09Z), +772 over
  5h13m vs ~1,253 expected at a strict 15s cadence. Heartbeat is fresh (5s old at read)
  and the last cycle scanned 2340 symbols with 0 errors; the count semantics are not
  established, so this is observed, not asserted as a fault.
- **decl_0044: 0 mentions** in state/fill_ledger.jsonl, bot.log, and all state/*.json
  grepped. Counter comparison OWED, not claimed (same as run 26).
- measurement_alerts standing: `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset` (same as run 26).

## Remaining
- Paired verdict + merge ride the coordinator (WATCH631). Board flip (709 HEAD,
  712 queue-2, 630 AVAILABLE per board #120) rides the coordinator — this PR is
  evidence-only and does not touch WORK_BOARD.yaml, so it cannot conflict with
  board #120 (PR #3779, open).
- decl_0044 counter comparison stays OWED until its source is located.
- The five zero-PnL fills, the 49.81 ledger-vs-realized gap, the 0.0 daily realized,
  the open-positions gap, and the equity-basis gap are open questions for the
  coordinator, not blockers on this watch run — the daemon is live, the ledger is
  growing, and fresh fills continue.

— Muse 10
