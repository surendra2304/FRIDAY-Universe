# FRIDAY Universe: live acceptance gate

Owner directive, 2026-12-10: a task is complete only when the real workflow works in daily use and its relevant realistic extreme conditions have been verified. Writing code, health pings, simulated peer responses, and a successful component test never count as completion. Autonomy means an allowed trigger starts the job without a reminder, an actual outcome is independently read back, and a bounded interruption recovers without duplicate effects or another prompt.

Before counting a task, link its exact review/deployment revision, the real owner-path receipt, the isolated real-service adverse-scenario receipt, and the observed result. Evidence must identify the trigger, timestamps and latency where relevant, resulting state/artifact, and duplicate/side-effect checks. Mark missing proof as unverified or blocked, not complete. Test only ordinary safe workflows on live services. Reproduce restarts, outages, retry storms, and overload with representative real services and disposable inputs off production. Use separately authorized rollouts; no real account orders, no unintended external publication or messaging. Stratex always stays demo-only. Do not treat fixture peers or a missing Oracle backend as a staging pass.

Use [the existing per-lane scenarios](staged-qualification.md) and work in parallel where independent. In addition to their specific success criteria, these are the first owner-visible proofs to capture:

| Lane | What to observe |
| --- | --- |
| FRIDAY | A consented mixed Telugu/English request is heard, understood, answered aloud, and survives interrupt/reconnect; the user does not have to reassign the specialist task. |
| Inference | One normal owner-gateway request returns real model output and route evidence; isolated delay, fallback and quota denial are bounded. |
| Memora | A scoped item is actually recalled after reconnect; isolated access revocation and restart do not resurrect it. |
| IntelX | A permitted watch begins and yields one source-backed result without another prompt; replay and missed acknowledgment do not duplicate delivery. |
| Futuris | A permitted scheduler run uses dated real observations and returns a traceable advisory forecast; a missing source is not a quiet window. |
| Forge | A harmless known-input build produces an artifact that its intended consumer can open and verify; interrupted builds resume or fail closed. |
| Sentinel | A harmless allowed decision is linked to the exact approval and one result; restarting cannot repeat an action or bypass consent. |
| Cortex | A designated disposable lead gets the correct scoped recommendation or draft, with one trace after replay and no real contact. |
| VyralX | An owned input produces a playable captioned candidate with a receipt; failed renders do not replace a good result or upload anything. |
| Stratex | Demo-only receipts reconcile across a delayed or repeated demo fill; live/unset venue modes remain blocked and no orders are placed by this check. |

## Live read-only baseline, around 08:24 UTC on 2026-12-10

- FRIDAY tool catalog returned HTTP 200. This verifies discovery only, not dispatch or autonomous execution.
- Inference model catalog returned HTTP 401 to the unauthenticated probe. Its gate behaved as expected; an authenticated owner workflow has not been exercised.
- Futuris reported degraded forecasting (`SYNTHETIC_SOURCE_DISABLED`), with its live storage/schema inspection succeeding. Forecasting targets that lack a dedicated verified source remain unavailable; do not enable synthetic inputs to conceal the blocker.
- No owner-path completion is credited by these probes. The current cloud workspace has no container runtime for an isolated Oracle instance, and the repo's dummy-Oracle staging recipe skips several DB-dependent agents. Build narrower real-service proofs where possible; owner-server acceptance requires a representative isolated target and reviewed rollout.
