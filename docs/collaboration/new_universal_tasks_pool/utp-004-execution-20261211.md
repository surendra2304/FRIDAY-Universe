# UTP-004 execution - 2026-12-11

Implemented on the open review PR branch `codex/utp-224-job-board-truth`. Tested source revision: `6b45dfb00be820082cede39cb779a0b8c46add4a`.

## Change

IntelX feed entries now carry explicit observation time, correlation ID and verification status. The new consumer router applies each agent's declared domain subscription, delivers only verified source-backed findings to injected sinks, preserves source URLs in receipts, and deduplicates independently per consumer and entry ID. It also keeps a local consumer read model so FRIDAY can retrieve an AI-domain item and Futuris can trace every subscribed observation in one correlation.

## Verification

`IntelX/tests/test_utp004_consumer_delivery.py` routes dated CRM, AI and demo-market fixtures through FRIDAY, Futuris and Stratex sinks, replays the CRM event, and verifies exact consumer counts, correlation, observation time and sources. It separately proves unverified and unsourced findings invoke no sink. Together with `IntelX/tests/test_int014_universe_feed.py`, **12 focused offline tests passed**. Python compilation and `git diff --check` passed.

The task registry was also restored from the validated local 278-task copy after the previous remote sync truncated it; the pool validator, 13 validator regressions and holds-index check all passed before this task was marked implemented. All delivery sinks were in-process fixtures. No account, real consumer, message, deployment or production service was used, so owner-path and production acceptance remain unverified.
