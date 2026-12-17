# UTP-036 execution — 2026-12-11

Implemented on review branch `codex/utp-224-job-board-truth`.

## Change

Grounded synthesis now keeps individually supported findings from a mixed draft and records unsupported statements in `excluded_findings` and the run's failure evidence. Unsupported statements do not enter the returned findings. When synthesis fails after source retrieval, IntelX preserves the raw excerpts and citations, marks the run `DEGRADED` and `unsynthesised_raw_findings`, and emits a negative research receipt with `newly_verified_claims: 0`. The durable archive preserves the degraded result and receipt for recall.

## Verification

The UTP-036 fixture tests passed as part of six focused IntelX modules: **55 passed**. The new integration coverage exercises a supported and unsupported mixed draft, provider failure after intake, and SQLite archive readback of the result and negative receipt. Existing grounded synthesis, source re-verification, and persistence contracts also passed.

The test environment used the local SQLite test database and stub search, fetch, synthesis, and provider adapters. No live research or external provider was called. This is offline fixture evidence.
