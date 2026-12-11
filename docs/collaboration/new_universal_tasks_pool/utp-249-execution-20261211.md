# UTP-249 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `3ca8bb0d82a903958b0161f01a933c3fddbea3ff`.

## Change

- The offline Black-Scholes utility now rejects booleans, non-real and non-finite values for price inputs, rates, yield, volatility, and solver controls.
- It explicitly documents units: spot and strike share price units; time is years; rates, volatility and yield are annual decimal fractions (`0.05` means 5%).
- Extreme finite inputs that overflow the model or yield non-finite prices/Greeks fail with a typed `ValueError`, not a misleading numeric result.
- No venue, market instrument, credentials, recommendation, or execution path is used.

## Verification

From `Stratex/rigorous_backtest/`:

```text
/opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' ig/tests/test_options_pricing.py
```

Result: **21 passed**. The suite includes the independent Hull reference values, a dividend-yield reference, expiry intrinsic values, decimal-unit documentation controls, non-finite/type rejection, solver-bound validation, and finite output checks. Python compilation and `git diff --check` passed.

This is an offline research-calculator implementation, not trading or production verification.
