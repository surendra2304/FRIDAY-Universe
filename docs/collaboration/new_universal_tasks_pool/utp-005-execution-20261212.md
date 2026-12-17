# UTP-005 execution - 2026-12-12

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `b954afbc8d4ff85869c2b4e44b8132210e765333`.

## Change

The Futuris market forecast response now names its target, horizon, forecast unit and measured observation provenance explicitly. Synthetic-labelled or otherwise unavailable OHLCV cannot enter the numeric forecast path: the API returns a structured 503 abstention whose prediction and probability are null, records why the observation was rejected, and exits before the Stratex dispatch adapter is called. The dashboard now projects the same API target, horizon, unit, source, observation time and sample count instead of claiming an unverified downstream dispatch.

## Verification

`Futuris/tests/test_utp005_measured_market_abstention.py` covers a measured 201-bar fixture and a same-sized synthetic-labelled fixture. Together with the existing market hardening regression, **3 focused Python checks passed**. The dashboard projection and its API types passed direct offline TypeScript checking and execution with Deno, including an assertion that the rendered status contains no dispatch claim. Python compilation and `git diff --check` passed.

The Vitest dependency tree was not downloaded because the offline npm cache lacked one package; no network installation was attempted. The checked-in Vitest regression covers the same dashboard projection for environments with the existing UI dependencies installed. All inputs were local fixtures. No market account, real venue, trade, message, deployment or production service was used, so owner-path and production acceptance remain unverified.
