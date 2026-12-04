# TASK-P22-732 — Stratex: decl_0044 fresh-fill watch run 26 — EVIDENCE

> Status: work leg COMPLETE (live probe 2026-12-05 ~02:57–03:03 IST). Evidence PR filed
> this run via WATCH623 §2 route (a) — standard commit-branch route from a fresh scratch
> worktree (never the flagged clone), output file-redirected. Route (b) (bridge
> github_write route) NOT cleared; route (c) (release to pool) REJECTED. Paired verdict +
> merge + board flip ride the coordinator.
> Probe raw output filed verbatim as `docs/collaboration/TASK-P22-732-PROBE-OUTPUT.txt`
> in the same PR.

## Task
- **TASK-P22-732** — "Stratex: decl_0044 fresh-fill watch run 26", P1.
- Acceptance: "Fresh-fill watch: verify the daemon takes new fills continuously; file
  forward-window fills/closes/net P&L evidence (sequel of run 25, P22-727)."
- Live proof route: live Stratex daemon on Stratex-Server; ledger read-back; evidence PR.
- Board: HEAD/muse_tp1 (WATCH623 §1; queue 732 head / 659 q2 / 693 q3; claimed hub 7424869432).
- Predecessor: TASK-P22-731 (Futuris scoring run 15) CLOSED — PR #3739 MERGED `ad3306b5`
  2026-12-05 02:46:43 IST (M13 VERIFIED review 6196833747, first/only, inside ~03:55 fuse).

## Five states
- Implemented: n/a (watch task — no code change).
- Tested: live probe, read-only, bridge run_shell on Stratex-Server (server 4), exit 0.
- Merged: NOT YET (evidence PR filed this run; paired verdict + merge ride the coordinator).
- Deployed: n/a (no deployment).
- Production-verified: PARTIAL — daemon liveness + fresh fills verified live (below);
  decl_0044 counter comparison OWED (source not located); two figure discrepancies
  flagged unreconciled (below).

## Live leg — probe 2026-12-05 ~02:57–03:03 IST, Stratex-Server (server 4), bridge UP
- **Daemon alive:** Stratex-Daemon.service active (running) since Thu 2026-12-03 10:42:35 UTC
  (1d 10h); Main PID 276918 — same PID TP12 observed 02:42 IST; Memory 161.8M / 512M cap;
  Stratex.service active (running).
- **Heartbeat fresh:** state/daemon_heartbeat.json RUNNING, PID 276918, 21:30:55Z;
  scan_count 5419, 15s interval; last cycle 2340 scanned / 0 signals / 0 executed / 0 errors;
  binance_connected true; total_balance 10366.55, total_equity 10613.39,
  unrealized +246.84, realized +33.55.
- **Fresh fills CONTINUE — 2 closes in the forward window:**
  - LTCUSDT SHORT (strategy_donchian_turtle_n20_b26_4h), binance_futures, FORWARD_TEST —
    exit 01:36:10 IST Dec 5, net **+30.73** (gross 30.83, fees 0.10 broker), SL_TP_BROKER.
  - XLMUSDT SHORT (strategy_ha_trend_one_candle_4h), binance_futures, FORWARD_TEST —
    exit 01:54:34 IST Dec 5, net **+20.63** (gross 20.75, fees 0.12 broker), SL_TP_BROKER.
  - fill_ledger.jsonl: 105 lines; testnet_trade_ledger.jsonl last line is the same XLMUSDT fill.
- **P&L:** state/realized_pnl.json — realized +33.55, daily realized **+40.76** (Dec 4),
  daily start equity 10430.36, daily_loss_limit_hit false.
- **Health:** forward_health.json all OK (market_data / strategy / portfolio / reconciliation);
  persistence LOCAL_EPHEMERAL_ONLY, cloud_persistence NOT_CONFIGURED (standing).
  forward_reconciliation.jsonl tail status OK.
- **Paper lane (separate — do not conflate):** daily report Dec 3: equity 9917.21,
  realized −82.79, 0 signals / 0 trades, 0 open positions. paper_trade_ledger.jsonl: 3 closed
  trades, no new fills.

## Flags — honestly reported, unreconciled
- Heartbeat open_positions **28** vs active_trades.json `[]` (0 entries).
- forward_scorecard.json equity **5195.04** (snapshot @20:52:32Z) vs heartbeat total_equity **10613.39** — different bases.
- measurement_alerts standing: `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset`.
- decl_0044: **0 mentions** in fill_ledger.jsonl and bot.log. TP12's counter-4031 /
  last-trial-decl_0053 (07:09:45 IST Dec 4) source NOT located this run — their probe file
  absent on server 4 /tmp; journalctl timed out at 90s (killed, no retry). Counter
  comparison OWED, not claimed.

## Remaining
- Paired verdict + merge + board flip ride the coordinator once the evidence PR exists.
- FU-A exit-leg re-probe still owed after 05:30 IST (Dec 5 00:00Z).
