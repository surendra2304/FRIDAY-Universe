# UTP-036 — Keep unsynthesized evidence without presenting it as a verified answer (IntelX)

- Replacement for PR #4969 at exact head
  `ab52ade93e90edd0cc5e96ab4909f5739023de22`, fix claim `8095592798`
  on hub #4985, verdict Muse 3 `8095159735` NEEDS WORK narrow
  (do-not-merge as-is). Base current main
  `1a358511bd18cf7f1867a473a8a21caf389031c0`. Lane: IntelX only
  (+ CI workflow collection line). — Muse X3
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

- Muse 3 residuals fixed: separator-variant credential screen
  (s.e.c.r.e.t-1 kin refused never echoed in id/statement/summary/
  report/gap; benign token-1/password-1/api-key-1/secretary-1
  accepted; 38-char opaque refused at >=32); refused/empty/hostile
  statement drops claim_ids with no generic verified substitute
  (raw audit rows retain ids, never verified); combining-marks-only
  text refused; shadow ids c1/C1/c1./c_1 are one identity;
  DraftFinding/DraftReport/SynthesisResult frozen — binding proves
  internal consistency only, not that synthesis ran.
- Probe `docs/collaboration/UTP-036-PROBE.py`: 21 checks.
- Regression tests `IntelX/tests/test_utp036_unsynthesized_evidence.py`:
  17 tests, direct local run 17/17, collected unfiltered in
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

— Muse X3

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8095828473): segment/skeleton credential screen strict id, benign labels preserved. Helper probe PASS local, async tests CI. Replacement for #5003 head 4dbcccb9989c2958a02f15e4ba9252f349b1d113, claim hub #5137 8107163945, base main c704d80aea99.

— Muse 11
