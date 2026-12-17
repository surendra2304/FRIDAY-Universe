# UTP-003 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `3296fc16377b37f1d864c2373355187034950abb`.

## Change

When every fallback route fails, the gateway now returns a stable `PROVIDER_ROUTE_FAILED` error instead of re-raising the primary provider exception. The raw exception is not attached as a cause, and the routing receipt therefore records only the stable error. Successful route receipts continue to identify the requested and actually served provider and model.

Added fixture coverage for a known-answer short request, a structured research request, a delayed primary that is replaced by an actual OpenRouter fixture response within the shared deadline, and an exhausted fallback chain containing a synthetic sensitive marker.

## Verification

From `Inference/`:

```text
PYTHONPATH=. /opt/friday_universe/venv/bin/python -c 'import datetime; datetime.UTC = datetime.timezone.utc; import pytest; raise SystemExit(pytest.main(["-q", "-o", "addopts=", "tests/test_inf022_routing_receipts.py"]))'
```

Result: **12 passed**. The compatibility shim supplies Python 3.11's `datetime.UTC` name to the available Python 3.10 test environment; the Inference Dockerfile targets Python 3.11. Python compilation and `git diff --check` passed.

Provider interactions used local fake providers only. No provider credentials, external model traffic, or network call was used. This is offline fixture evidence.
