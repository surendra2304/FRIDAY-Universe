# UTP-012 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `520bba309491bf18387dc01c37231ded37afd257`.

## Change

The FRIDAY ecosystem status view now exports readiness grades separately from endpoint status. Healthy or online health checks are labeled `reachable_only`; explicit degraded or unavailable statuses keep their supplied reason; a journey is labeled `journey_verified` only when its behavioral receipt contains a task ID, receipt ID, revision, and timezone-aware timestamp. Missing or malformed receipts cannot turn a healthy endpoint into a verified journey. The same bounded claims appear in rendered output and structured step results.

Updated an existing health-probe assertion to match the probe's documented `REACHABLE` status rather than `ONLINE`.

## Verification

From the repository root:

```text
PYTHONPATH=FRIDAY/src /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' --confcutdir=FRIDAY/tests/staged FRIDAY/tests/staged/test_utp_012_readiness_evidence.py FRIDAY/tests/test_ecosystem_status_truthfulness.py
```

Result: **8 passed**. Fixtures cover reachable-only, degraded-with-reason, valid correlated journey evidence, missing and malformed receipts, rendered claims, and exported claims. Python compilation and `git diff --check` passed.

A read-only FRIDAY health endpoint check returned HTTP 200 with an overall capability report; its peer-mesh capability remained unknown and no behavioral journey receipt was present. This check supports reachability/capability reporting only and does not verify a peer journey. All implementation fixtures were synthetic. No service was changed or restarted.
