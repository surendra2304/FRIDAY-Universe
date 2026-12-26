# UTP-009 execution — 2026-12-12

Verified on review branch `codex/utp-224-job-board-truth`. Test revision: `88807e48d5fd09778b08134d3b25bf9458a24c82`.

## Change

Added tenant-scoped Cortex endpoints that record and read back local lead follow-up notes. Matching is normalized but exact, ambiguous names return a structured clarification requirement before any write, and a stable request ID makes replay idempotent. Each stored fixture follow-up explicitly reports `delivery_status: not_sent`.

FRIDAY now exposes this path through its fleet client and a sensitive built-in tool. The tool reports `message_sent: false`, reads back the persisted record before claiming success, and returns an honest no-change result for missing input, ambiguity, or service failure.

## Verification

From `Cortex/`, the task-specific regression passed: **5 passed**. It covers the two-tenant success path, exact readback, unrelated-tenant emptiness, replay without duplication, cross-tenant denial, ambiguous-name no-write behavior, and missing-input no change. Python compilation and `git diff --check` also passed.

Two existing adjacent modules could not be collected by this host because they import Python 3.11's `datetime.UTC` while the available dependency-complete environment is Python 3.10. That environment limitation is not counted as task evidence; the task-specific regression exercises the actual Cortex API, FRIDAY fleet client, and FRIDAY tool together.

All leads, tenants, notes, authentication headers, and persistence were disposable offline fixtures. No real CRM account was contacted, no email, call, text, notification, or other message was sent, and no owner device or personal data was accessed. This evidence does not establish owner-path or production acceptance.
