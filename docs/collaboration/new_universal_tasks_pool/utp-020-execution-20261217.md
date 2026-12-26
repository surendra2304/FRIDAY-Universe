# UTP-020 execution — 2026-12-17

Verified on review branch `codex/utp-224-job-board-truth`. Tested product revision: `8e974a4ce943ed1b85c1042cdba94f0fa0eac5a8`.

## Change

The Stratex multi-venue engine now persists a machine-readable daily-loss reason with its existing latch and restores both across a worker restart. Entry admission checks the durable risk state and the breaker before position, margin or adapter work. A missing or invalid state fails closed pending reconciliation. Replayed fixture requests retain the request ID in the rejection trace and create no order-history event.

The engine exposes the threshold, realized fixture loss, persisted reason and state-verification result through a read-only trace. It accepts only explicit demo or offline execution modes. A live-mode fixture is rejected during construction before adapter initialization.

## Verification

From `Stratex/`, `python -m pytest -q tests/test_utp020_demo_loss_breaker_restart.py tests/test_profitability_governor.py tests/test_measurement_phase2.py` passed twice, including on the exact remote product revision above: **35 passed**. Three tests are specific to UTP-020. They cover threshold crossing, restart, same-ID replay, missing state and live-mode rejection. Python compilation and `git diff --check` passed.

The test used a durable temporary JSON state file, a synthetic loss, a counted mock adapter and an offline engine mode. The adapter received zero calls and the order history remained empty. No credentials, venue account, market data, order, trade, message, deployment, owner device or personal data were used. This does not establish profitability, owner-path acceptance, demo-venue acceptance or production acceptance.
