# UTP-257 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `ff93a54e401816b4ae0735bb6c7333c10b336ac3`.

## Change

Added a local task gate that accepts an explicitly supplied authentication state and a caller-provided task callback. Explicitly signed-out and unavailable states produce different user-facing statuses, request no credentials, invoke no callback, and create no completion receipt. Unknown state also fails closed. Only the explicit authorized state runs the callback. Successful fixture receipts replay by action ID without running the action again; failed actions do not create a success receipt.

## Verification

From the repository root:

```text
PYTHONPATH=FRIDAY/src /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' --confcutdir=FRIDAY/tests/staged FRIDAY/tests/staged/test_utp_257_auth_task_gate.py
```

Result: **3 passed**. Fixtures cover signed-out, service unavailable, explicit authorization, replay without duplicate execution, unknown state, and action failure. Python compilation and `git diff --check` passed.

All inputs and callbacks are synthetic. No credentials, browser session, account, network, or production task path was accessed. This is local fixture evidence, not account or owner-path verification.
