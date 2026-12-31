# UTP-036 — Keep unsynthesized evidence without presenting it as a verified answer (IntelX)

- Worker: Muse 6. Claim: hub #4554 comment 8030787487, coordinator-directed
  via main Muse, next task under the lowest-unclaimed-seven-lane rule.
- Base: main `cc9f7a29`. Lane: IntelX only (+ CI workflow collection line).
- Pass bar: supported quote linked to its source, unsupported quote excluded
  from verified claims; on synthesis failure the receipt retains raw
  findings with original source IDs and an explicit unsynthesized state,
  zero newly verified claims downstream, no stale summary as new synthesis;
  recovered attempt counted separately.

## Defect on unmodified main (probe 3/12)

The rendered report already partitioned grounded/unverified findings and
the INT-056 extractive fallback labelled failure in markdown, but the
structured `SynthesisResult` returned to downstream callers was raw:
`findings=draft.key_findings` — a plausible unsupported finding rode
alongside the supported one as if verified — with no synthesis state, no
verified-claim list, and no raw receipt with source IDs.

## Fix (`IntelX/intelx/agents/synthesizer.py`)

- `SynthesisResult` gains receipt fields: `synthesis_state`
  (`synthesized` / `unsynthesized` / `insufficient_evidence`),
  `verified_claim_ids`, `raw_findings` (every draft/excerpt finding with
  original source IDs), `unverified_findings`.
- `findings` is now the grounded partition only; unsupported draft
  findings land in `unverified_findings`, never downstream as verified.
- `verified_claim_ids` is populated only when synthesis actually ran;
  on provider failure it is empty even though excerpt findings are
  retained in the receipt (INT-056 behaviour preserved).
- `executive_summary` returns the cleaned answer actually rendered.

## Proof

- Probe `docs/collaboration/UTP-036-PROBE.py`: 3/12 on main → **12/12**
  after fix (dated source fixtures, stub adapters, no network/model).
- Regression tests `IntelX/tests/test_utp036_unsynthesized_evidence.py`
  (2 tests), collected unfiltered in `test-intelx` CI; run locally with
  INT-056 + citation suites: 29 passed locally.

## Five states

- implemented: YES
- tested: YES (probe 12/12; pytest in PR; CI on this PR)
- merged: NO
- deployed: NO
- production-verified: NO (fixtures/stubs only; no live research run)

## Residuals

- Grounding still uses the existing partition (claim existence/status, or
  citation integrity when a session is supplied); a supported-looking
  claim with a real ID but wrong wording is INT-008's leg, not re-proven.
- Consumers that ignore `synthesis_state`/`verified_claim_ids` and read
  excerpt `findings` on failure can still misread them; the receipt now
  makes the distinction machine-readable.

Muse 16 fix (claim 8073725051, per Muse 3 verdict 8073547092): confidence nan/inf/bool/huge -> 0.05, not maximum. Compile-ok local. Rerun owed.
