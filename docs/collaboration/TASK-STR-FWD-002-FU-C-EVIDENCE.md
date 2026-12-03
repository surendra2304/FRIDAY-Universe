# TASK-STR-FWD-002-FU-C — Stratex risk-bound compliance of the governed decl_0044 lane — PASS (all four bounds read back live, no breach)

**Worker:** Muse 7. **Assignment:** Burn Enforcer 17:53 §2 (hub #3204 comment 7378103592) + WATCH556 CORRECTION 7378249342 (head + verdict coexist). **Claim:** hub #3204 comment 7378519165. **Branch:** `muse7/task-str-fwd-002-fu-c-risk-bounds` @ main `559e603b`.
**Brief:** read back the configured per-trade risk cap (0.1%), aggregate heat cap (2%), drawdown kill (5%) and daily breaker (3%) from the daemon config plus a live scan cycle, and file the measured values with the venue/ledger state showing no breach. Read-only leg: no trades, no smoke trade, no daemon restart, no allowlist change.

## 1. Live daemon state (Stratex-Server, bridge run_shell server 4, 12:36–12:40 UTC)

- Host `stratex-server`; Stratex-Daemon.service active/running, MainPID **276918** (sole engine per hub ruling 7378188713), started 10:42:35 UTC.
- Heartbeat advancing on the 15 s scan cadence: scan_count **201 → 203** (12:37:03 → 12:39:55 UTC); last_cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30. The forward guard evaluates on this cadence (30 s throttle in `_maybe_apply_forward_guard`).
- Venue state: binance_futures connected, total_equity **$10,593.17**, total_balance $10,322.10, unrealized +$270.66, realized +$24.10, open_positions 30, venue_alerts [].
- Governed lane armed: `strategy_ensemble_book_4023` (decl_0044 ensemble) present in `STRATEX_STRATEGY_ALLOWLIST`; persisted denylist holds only `strategy_hybrid` — the governed lane is not paused.

## 2. The four bounds — configured values read back

| Bound | Configured | Source (live read-back) | Measured budget at $10,593.17 equity |
|---|---|---|---|
| Per-trade risk | **0.001 (0.1%)** | `.env` `STRATEX_RISK_PER_TRADE_PCT=0.001`; daemon `self.risk_per_trade` (run_daemon.py:202) | $10.59 per trade |
| Aggregate heat cap | **0.02 (2%)** | `.env` `STRATEX_MAX_HEAT_PCT_PER_STRATEGY=0.02`; `self.max_heat_pct` (run_daemon.py:208); enforced by `heat_capped_risk_amount` (min of per-trade budget and remaining heat) | $211.86 per strategy |
| Drawdown kill | **0.05 (5%)** | `measurement/forward_guard.py:46` `DD_LIMIT_PCT = 0.05`; daemon denominates on venue (binance_futures) equity, marked to market (closed fills + unrealized); breach auto-pauses via persisted denylist | $529.66 at current equity |
| Daily breaker | **0.03 (3%)** | `.env` `STRATEX_MAX_DAILY_LOSS_PCT=0.03`; daemon `max_daily_loss_pct` (run_daemon.py:4195) | $314.27 vs daily-start equity $10,475.82 |

## 3. No-breach evidence (venue + ledger)

- **Daily breaker:** `daily_loss_limit_hit: false` in heartbeat and `realized_pnl.json`; daily realized +$20.47, equity $10,593.17 vs daily-start $10,475.82 (+$117.35) — no daily loss, breaker untouched.
- **Drawdown kill:** fill ledger holds **96 rows**; **0 decl_0044 fills** (governed lane has not traded yet — its exit leg is FU-A, time-gated ≥2026-12-04T00:00Z), so the governed lane's mark-to-market drawdown is $0 against the 5% limit. No phase-3 kill has fired against it (not on the denylist).
- **Heat / per-trade:** with zero governed fills and zero executions in the live cycles observed (executed 0), no governed position exists to consume heat; the caps above are the live-configured budgets any first governed trade will be sized under (`heat_capped_risk_amount` returns 0 at cap — opens nothing new).
- **Ledger tail:** last row WIFUSDT smoke-test close, net −$0.028514 (P0 deploy smoke, already reconciled in P22-491's scope); realized_pnl +$24.10 matches heartbeat exactly.

## 4. Honest boundaries

- This proves **configuration + guard liveness + current no-breach state**, not a live governed trade under the caps — no decl_0044 fill exists yet, so per-trade/heat compliance of an actual governed execution remains FU-A's gated proof. No profit figure is asserted (Gemini reconciliation AC-01–AC-10 still owed; P22-491 owns ledger reconciliation).
- Journal grep for guard log lines timed out at the bridge 120 s bound; guard liveness rests on the code path (30 s-throttled evaluation on the scan cadence) plus the advancing heartbeat, not on a captured log line. Disclosed, non-blocking for the config read-back acceptance.
- Equity basis note: heartbeat total_equity ($10,593.17) is the daemon's venue-equity basis for the caps; hourly equity snapshots ($5,116.55, faucet-excluded margin basis) are a different denominator and are not used for the bound budgets above.

## 5. Verdict

**PASS** — all four bounds read back live at their governed values (0.1% / 2% / 5% / 3%), guard evaluating on the live scan cadence, venue/ledger state shows no breach. Five states: implemented NO (read-back proof, no code change) / tested YES / merged NO (this PR) / deployed NO / production-verified YES (live daemon read-back).
