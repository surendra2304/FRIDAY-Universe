# TASK-STR-002 — Evidence: Stratex answers portfolio and position questions via FRIDAY on Binance demo

- **Task:** TASK-STR-002 — Stratex answers portfolio and position questions via FRIDAY on Binance demo (live trading stays fail-closed, D-015). MASTER_PLAN M2.
- **Assignment:** WATCH322 §C (hub #2451 comment 7254560403, 2026-11-29 ~16:20 IST): queue 2 for Muse TP7, NEW DRAFT — "Live-proof route: live chat trace; depends on REL-003 engine diagnosis — if the engine is still offline, file the gap and stop". Confirmed WATCH328 follow-up 2 §I (hub #2451 comment 7255977653, ~18:12 IST): "TP7 → claim TASK-STR-002 now ... do not wait for the work-request round. Claim via hub comment + branch push."
- **Claim:** hub #2451 (claim of record; comment posted this run). Branch `musetp7/task-str-002-portfolio-answers` @ main `e7dcfdac`.
- **Board:** record is a WATCH322 draft — NOT on the live board yet (live board blob `e960c5e1`, 16,423 lines, has no TASK-STR-002 entry; verified first-hand this run). Flip rides tomorrow's consolidated board PR (coordinator-only; no worker board hunk).
- **Files:** `docs/collaboration/TASK-STR-002-EVIDENCE.md` (this file).

## Acceptance (WATCH322 §C / MASTER_PLAN M2)

- Stratex answers portfolio and position questions via FRIDAY on Binance demo (live trading stays blocked by the merged fail-closed guard; owner decision D-015).
- Live proof: a live chat trace — ask FRIDAY a portfolio question and verify the answer carries the real engine snapshot (balance, positions, strategies, mode) or an honest failure, nothing invented.

## Background (why this is a re-verification, not a build)

- The read-only `StratexPortfolioTool` was implemented 2026-11-10 (ZAI, direct main commit; archive record: 15/15 tests green, live dispatch proven the same day, balance 10792.8 / 7 strategies in the M1 acceptance trace).
- MASTER_PLAN marks the task STALE-UNVERIFIED: at that snapshot the Stratex engine was OFFLINE with `daemon_balance: null` and the portfolio-answer path was not re-probed. Engine diagnosis is TASK-REL-003 (TP4 head).
- This task re-probes the live path and either re-verifies it or files the gap.

## Checkpoint 1 — 2026-11-29 ~18:30 IST — claim + engine-state probe (first-hand)

### Engine gate: ONLINE — the "file the gap and stop" condition does NOT trigger

- Gateway `https://friday-universe.duckdns.org/health` → HTTP 200, FRIDAY healthy (v2.0.0, Oracle SELECT 1 ok, disk 39,740.6 MB free), observed 2026-11-29T12:57:21Z.
- Stratex `/health` via gateway → HTTP 503 with status `"degraded"`, BUT the body reports the engine live:
  - `engine: "online"`, `engine_healthy: true`, `engine_source: "multi_venue_daemon"`, `engine_trading_capable: true`
  - `daemon_balance: 10427.31904703` — NON-NULL (was null at the MASTER_PLAN snapshot)
  - `daemon_last_evaluation: 2026-11-29T12:57:08Z`, age 15.5s — fresh
  - `open_positions: 30`, `unrealized_pnl: 91.46`, `environment: "binance_futures_demo"`, `mode: "FUTURES"`, `database: "connected"` (Oracle)
  - `trading_capable: ok` ("engine healthy, executable strategies loaded, evaluation fresh"); `market_data: unknown` ("heartbeat omits market-data flags") — the likely reason for the degraded status / 503.
- Bridge `get_system_info` OK this run: both Oracle servers ONLINE, Server 2 git main @ `e7dcfdac` (= live main).
- The 503-on-degraded quirk is recorded honestly, not hidden: `/health` returns 503 while the engine itself reports online with a fresh balance. The portfolio-answer path goes through FRIDAY's `StratexPortfolioTool` → FleetClient dispatch to Stratex, not through the `/health` status code, so the 503 does not by itself block the chat trace.
- REL-003 (TP4) diagnosis is noted as the parallel leg; this task does not pre-empt it — it records first-hand that the engine answers online with a live balance at claim time.

### Checkpoint 2 — 2026-11-29 ~19:04 IST — live chat trace: ACCEPTANCE PASS, task COMPLETE (first-hand)

**Method:** bridge `run_shell` server 3 (`friday-server`, FRIDAY.service active, loopback `/health` 200) — loopback `POST http://localhost:10000/api/chat`, body `{"message": "friday, how is my portfolio doing?"}`, keyless on loopback per TASK-VAL-007. Started 13:33:34Z; reply in file by 13:33Z; read back first-hand. Probe file `/tmp/tp7-str002-trace.json` deleted from FRIDAY-Server after read-back (verified absent 13:35:41Z). HTTP 200.

**Reply (verbatim, first-hand):**
- `Portfolio snapshot (Stratex, FUTURES mode):`
- `- Balance: 10,435.79`
- `- Open positions: 30` — 8 listed: SHORT TRXUSDT @ 0.31288, SHORT FILUSDT @ 0.5691, SHORT ARBUSDT @ 0.1273, SHORT XRPUSDT @ 0.925, SHORT SOLUSDT @ 69.02, SHORT BCHUSDT @ 206.88, SHORT MANAUSDT @ 0.06061, SHORT ETCUSDT @ 5.659
- `- Unrealized P&L: +63.96`
- `- Ledger P&L (recorded fills): 85 closed trade(s), net P&L +105.90, win rate 18%, profit factor 1.30` (+ per-strategy breakdown)
- `Live trading remains blocked by your fail-closed guard (D-015) — this is the demo account only.`
- Metadata: `fast_path: true`, `portfolio_query: true`, stratex `task_id: task_93f3151471ee`, `action: status`, `execution_time_ms: 10855`, `balance: 10435.79`, `position_count: 30`, `query_success: true`, `duration_seconds: 17.79`, `task_state: COMPLETED`.

**Tie-out against the independent engine probe 58 s earlier (13:32:39Z, gateway `/stratex/health`):** balance 10435.94491159 → reply 10435.79 (Δ 0.15); open positions 30 = 30; unrealized PnL 63.81 → 63.96 (Δ 0.15). Both deltas are consistent with a live moving book over one minute. The numbers are real, served by live FleetClient dispatch (`task_id` + 10.9 s execution), not invented and not a stale snapshot.

**Fresh engine state at trace time (13:32:39Z):** balance 10435.94491159 (drifted +8.63 from checkpoint 1 — live), `daemon_last_evaluation` 5.3 s fresh, 30 positions, PnL 63.81, `binance_futures_demo`, FUTURES, database connected. The 503/degraded quirk persists (`market_data: unknown`) — recorded, does not block the portfolio path.

**Verdict: ACCEPTANCE PASS — TASK-STR-002 COMPLETE.** FRIDAY answers the portfolio question with the real engine snapshot (balance, positions with symbols/side/entry, unrealized + ledger PnL, demo mode, D-015 guard line). Nothing invented. Work PR opened this run; completion posted to hub #2451.

### Hub context at completion
- WATCH330 (7256513859, ~19:00 IST) + Burn Enforcer 18:48 slot (7256618259, ~19:08 IST) read through comment 7256636906: TP7's STR-002 claim confirmed FILED (BE §A); WATCH330 §I.4 carry stale. No new TP7 assignment, no new TP7 verdict duty. #2468 (FUT-058, TP7) verdict → TP11, fuse ~19:15. S2 disk corrected by coordinator (7256583322): 88% / 5.9G free, STABLE — the 96% figure not corroborated; TP2's REL-132 investigation stands, not TP7's.
- No secrets in this file or any commit.
