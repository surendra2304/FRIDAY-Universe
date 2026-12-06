# ChatGPT 6 — STA standalone records, 2026-12-04 (filed 2026-12-04; full text in ChatGPT conversation 6b1268f7-fdc0-83ee-88c9-0348b04ef7b8)
Five records, all live_service / Stratex-Server / P0_SCOREBOARD, total 22h:
- STA-002 Trading-Liveness Proof — 6h. Stall = TRADING_UNHEALTHY trigger (00:05 UTC report, 60s checks); no-order duration = secondary anomaly clock only (48/96h for 1H+ensemble, 72/168h for 4H Turtle, HOUSE_PARAMETER_PROVISIONAL). Route: PRODUCTION_LIVE Phase A2 + SANDBOX_LIVE replay Phase B, zero live orders; canaries disjoint from the legacy book. 5 ACs; 11-item BLOCKED_SOURCE register.
- STA-001A Position-Age Sentinel (read-only) — 4h. Venue-reconciled ages; max-holds provisional (Turtle 30d / B0 3d) → OVERDUE alerts only; decl_0044 = UNKNOWN attribution, flag-only, no invented max-hold; canaries prove add-on-fill age invariance + partial fill ≠ close. 5 ACs.
- STA-001B enforcement — 4h. HARD deps: STA-001A PASS + STR-126 VERIFIED + owner force-exit sign-off (execution-time gate). Reduce-only exits via TASK A; UNKNOWN exclusion in safety_constraints. 5 ACs.
- STA-003A Cleanup readiness — 3h. UNKNOWN register for the legacy book; requires signed STR-126 verdict + current snapshot; stay-frozen abort. 4 ACs; PRODUCTION_LIVE read-only route.
- STA-003B Cleanup execution — 5.0h exactly. HARD deps: STA-003A + owner freeze/flatten authorization (execution-time). Every close venue-reconciled. 5 ACs.
Release order: STA-002 → STA-001A → STR-126 → STA-001B → STA-003A → STA-003B. GATE: with Gemini 2 next.
