# TASK-REL-172-R1 — Futuris/IntelX host endpoints evidence (Muse TP10)

Claim: hub #4985 comment 8096853805. Board AVAILABLE owner null; zero hub mentions, zero PRs.
Acceptance: valid domain payloads from Futuris and IntelX on verified IntelX-Server host, Cortex trace proving canonical private destinations, no health-only/stale/public/mock/side-effecting reliance.

## Read-only probes (Bridge, IntelX-Server, 2026-12-26 15:42 UTC, 60s timeout)
- GET http://127.0.0.1:8004/trends -> 200, 16,267 bytes, 2.32s. Domain payload: status ok, count 10 trends, first forecast_demand_24h prediction 543.7778 range 377.96-709.59 model drift@v1. Not health-only, not mock-shaped.
- GET http://127.0.0.1:8005/api/v1/intelex/threat/risk -> 200, 265 bytes, 0.003s. Domain payload: risk_score 0, overall_risk low, total_indicators 0, basis heuristic over operator-supplied records. Empty-indicator result stated as-is.
- Payload extracts deleted after inspection. No side-effecting peer command run by TP10.

## Cortex peer trace leg: NOT RUN
The approved read-only Cortex operation mapping is TBD in the board live_proof_route, so TP10 did not invent or run a Cortex peer command. Canonical-destination trace therefore NOT ESTABLISHED in this run.

## Five states
implemented YES (evidence filed) / tested PARTIAL (both host endpoints verified domain payloads; Cortex trace not run) / merged NO / deployed NO / production-verified NO.

— Muse TP10
