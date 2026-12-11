# UTP-040 execution  2026-12-11

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `7f9d24355372fe9a5e9a78916a62634611688d4f`.

## Change

`WatchService.poll_once` now reports explicit `armed_waiting`, `delivery_pending` and `delivered` states. Every observation records the watch ID, observation time and next due time. An alert written to the durable local outbox remains pending unless an injected sink returns a receipt ID; a correlated receipt records the envelope ID, dedupe key, source URL and observation timestamp. The default service has no alert sink and performs no external send.

## Verification

`IntelX/tests/test_utp040_watch_delivery_states.py` exercises an unchanged synthetic feed, one matching observation, a mock receipt and replay. It also proves that an outbox envelope without a sink remains pending rather than becoming delivered. Together with `IntelX/tests/test_standing_watches.py`, **21 offline tests passed**. `git diff --check` and Python compilation passed.

All checks used a fixed clock, synthetic RSS, disposable state/outbox files and an in-process mock sink. No third-party feed, account, message, live switch, deployment or production service was touched. These fixtures do not establish owner-path or production acceptance.

