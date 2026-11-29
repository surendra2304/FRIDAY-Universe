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

### Next leg

- Live chat trace: ask FRIDAY "how is my portfolio?" via the loopback `/api/chat` route (keyless on loopback per TASK-VAL-007; remote callers need the control key) and verify the reply carries the real snapshot (balance ≈ 10427.32, 30 open positions, Binance demo mode) or an honest failure. Runs in the next hourly self-check; the trace + verdict go in checkpoint 2.
- No secrets in this file or any commit.
