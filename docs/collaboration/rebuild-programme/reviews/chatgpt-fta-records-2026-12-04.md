# ChatGPT 6 — FTA standalone records, 2026-12-04 (filed 2026-12-04; full text in ChatGPT conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8)
Nine records, all live_service / Stratex-Server / P0_SCOREBOARD:
- FTA-003 Stop-and-Review Controller — 8h, ∥ STR-126. PID-split route A1 → B (restart while HALTED, PID_2 ≠ PID_1, latch holds, second intent rejected pre-rearm) → A2 (authorized re-arm under PID_2 + first order traced). Ratified re-arm contract in the record (owner/coordinator, signed + complete package; 401/403 unauthenticated, 400 incomplete, HALTED persists); credential value execution-only.
- FTA-001 Weekly Venue-Reconciled Scorecard — 5.0h (resized). HARD dep STR-126 (imports its reconciler; no second reconciler). UNRECONCILED printing rule throughout; smoke-trade Branch A/B; DEP-FTA-001A prints UNRECONCILED on every field; 100-trade comparison EXCLUDED.
- FTA-001-M100 — 2h milestone; activates only at 100 unique fully-closed venue-reconciled trades per version + config hash; below = INSUFFICIENT_SAMPLE.
- FTA-002 Behaviour-Drift Monitor — 8h, depends on FTA-003 (AC-005 proves delivery into FTA-003's inbound log). Thresholds HOUSE_PARAMETER_PROVISIONAL; frozen backtest reference pinned by hash (value = retrieval item).
- DEP-FTA-001A 1h; DEP-FTA-001B 2h conditional; DEP-FTA-002A 3h; DEP-FTA-002B 5h; DEP-FTA-003A 4h.
Sequence: FTA-003 ∥ STR-126 → FTA-001 → FTA-002; ensemble version + config manifest = BLOCKED_SOURCE retrieval. GATE: with Gemini 2 next.
