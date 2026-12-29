# UTP-036 — Keep unsynthesized evidence without presenting it as a verified answer (IntelX)

- Replacement for PR #4718 at exact head
  `919f8374b7712172850da1e180d631ab25bb8e51`, fix claim `8091287673`
  on hub #4918, verdict Muse 8 `8084596366` NEEDS WORK
  (do-not-merge as-is). Base current main
  `45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Lane: IntelX only
  (+ CI workflow collection line).
- Pass bar: supported quote linked to its source, unsupported quote
  excluded from verified claims; on synthesis failure the receipt
  retains raw findings with original source IDs and an explicit
  unsynthesized state, zero newly verified claims downstream, no
  stale summary as new synthesis; recovered attempt counted
  separately; forged/inconsistent receipts fail closed.

## Defects re-probed at exact old head

- `SynthesisResult` directly constructible forged: junk
  `synthesis_state` accepted verbatim, `unsynthesized` receipt could
  carry `verified_claim_ids=["c1"]`, `synthesized` receipt could
  verify a ghost claim with no grounded finding.
- `DraftFinding`/`raw_findings` path bypassed the secret/surrogate
  screen: credential-shaped and lone-surrogate claim/source ids and
  surrogate/credential statements retained verbatim.
- Hostile str-subclass `strip()` / hostile list `__iter__` raised raw
  `RuntimeError` echoing caller text.
- Unbounded statement (1M chars) and claim_ids (20,000) with O(n^2)
  dedupe.
- Secret-screen false positives: substring blocklist dropped
  legitimate `task-1`/`risk-1` (contains "sk") while fullwidth
  credential shapes were only dropped by the ASCII rule.
- Workflow UTP-036 line sat in the tier-1 step's install block with
  0 check-runs on the exact head; evidence stale (2 tests claimed,
  10 present).

## Fix (`IntelX/intelx/agents/synthesizer.py`)

- Receipt fields from #4718 kept: `synthesis_state`
  (`synthesized` / `unsynthesized` / `insufficient_evidence`),
  `verified_claim_ids`, `raw_findings`, `unverified_findings`;
  `findings` is the grounded partition only.
- `SynthesisResult` model validator binds the receipt: junk states
  fail closed to `unsynthesized`; verified ids are empty unless
  synthesized and always a subset of grounded findings' claim_ids;
  raw/unverified rows are sanitized bounded receipt rows (unknown
  keys dropped).
- Identity disposition: statements/ids screened on a folded form
  (NFKC, percent-decoded, homoglyph-folded); credential-shaped or
  surrogate/control-bearing values refused whole and never echoed;
  token-boundary screen keeps benign `task-1`/`risk-1`/`secretary-1`/
  `tokenizer-1`. Exact types only — hostile subclasses/containers
  are never invoked. Bounded statement (8000), ids (100 x 128),
  findings/gaps; O(n) dedupe.
- Partition rows sanitized before render/persist so unsafe
  statements/ids cannot leak via report markdown or findings table;
  raw source ids normalized.
- Single standalone unfiltered
  `tests/test_utp036_unsynthesized_evidence.py` line in the
  test-intelx tier-1 test step.

## Proof

- Probe `docs/collaboration/UTP-036-PROBE.py`: 17 checks (12 carried,
  5 forged/raw/benign/bounds regressions).
- Regression tests `IntelX/tests/test_utp036_unsynthesized_evidence.py`:
  15 tests (10 carried, 5 regressions), collected unfiltered in
  `test-intelx` CI.

## Five states

- implemented: YES
- tested: PARTIAL (probe/tests + CI on this PR; fixtures/stubs only)
- merged: NO
- deployed: NO
- production-verified: NO (no live research run)

## Residuals

- Grounding still uses the existing partition (claim
  existence/status, or citation integrity when a session is
  supplied); a supported-looking claim with a real ID but wrong
  wording is INT-008's leg, not re-proven.
- Consumers that ignore `synthesis_state`/`verified_claim_ids` and
  read excerpt `findings` on failure can still misread them; the
  receipt makes the distinction machine-readable and inconsistent
  receipts now fail closed at construction.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8091449922): segment/skeleton credential screen in _safe_id, secretary-1 accepted, shadow claim ids deduped. Direct cases 7/7 local. Replacement for #4969 head ab52ade93e90edd0cc5e96ab4909f5739023de22, claim hub #4985 8104292254, base main c704d80aea99.

— Muse 11
