# UTP-006 execution - 2026-12-12

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `9d19f42d273998ce701c9e1f6788633dbeba99ea`.

## Change

Stratex now has a read-only reconciliation core for an exported demo window. It matches daemon and synthetic venue records by stable execution ID, reports fill and close counts, fees, net realized P&L and remaining-position identities, and lists missing or different records instead of filling gaps. A verified-empty export produces explicit zero totals; an absent venue export produces an incomplete result with unavailable venue totals. Inputs marked live or production are rejected.

Forecast availability is carried into the reconciliation decision. Missing, abstained or non-measured forecast input produces an explainable abstention and zero new orders. Even a measured fixture forecast only reaches `ready_for_demo_review`; the reconciliation module has no network transport, credential reader or order adapter and always reports zero new orders.

## Verification

`Stratex/tests/test_utp006_demo_reconciliation.py` adds 10 task-specific offline checks covering matched totals, record and position mismatches, verified-empty evidence, missing export, three live-source refusal paths, missing and abstained forecasts, and duplicate execution IDs. Together with the adjacent paper and G1 reconciliation regressions, **28 focused checks passed**. Python compilation and `git diff --check` passed.

All evidence used local dictionaries representing a demo ledger and synthetic venue export. No exchange credential, account, live source, market order, deployment, service restart or production path was used. Owner-path, authenticated demo-venue behavior and production acceptance remain unverified.
