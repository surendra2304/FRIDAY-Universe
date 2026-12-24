# UTP-065 — Respect the configured fit-cost cap while scoring forecasts (Futuris)

- Worker: Muse 6. Claim: hub #4554 comment 8033433426, coordinator-directed
  via main Muse (064 taken muse5). Base: main `cc9f7a29`.
  Lane: Futuris only (+ CI workflow collection line).
- Fixture: deterministic fit-cost meter, synthetic cap 10 units,
  jobs costing 4 / 6 / 1 plus replay. No paid resources.

## Gap on unmodified main

No fit-cost budget gate: nothing admitted/deferred work against a
configured cap, prevented replay double-counting, or withheld score
receipts for skipped work.

## Fix (`Futuris/futuris/services/fit_cost_cap.py`)

`FitCostBudget(cap_units).submit(job_id, cost_units, fit)`: admitted
within cap with traceable receipt; over-cap deferred_over_cap before
fitting, score_receipt None; replay duplicate, no double-count; cap
never silently increased; accuracy_claimed False.

## Proof

- Probe `docs/collaboration/UTP-065-PROBE.py`: **5/5**.
- Regression test `Futuris/tests/test_utp065_fit_cost_cap.py`,
  unfiltered in `test-futuris` CI; local run in PR.

## Five states

- implemented: YES
- tested: YES (probe 5/5; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (synthetic budget; no accuracy claim)

## Residuals

- Persisting budget/receipts and wiring into scheduler are follow-ups.
