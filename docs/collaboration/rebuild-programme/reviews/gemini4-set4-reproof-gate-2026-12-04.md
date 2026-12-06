# Gemini 4 — Set 4 TASK-RP re-proof programme gate (2026-12-04, ~19:59 IST)

Source: Gemini 4 conversation https://gemini.google.com/app/e2bf1ef8209d0b16 (Comet account). Records under gate: ChatGPT 1's 13 TASK-RP-* records + 4 companion re-proofs (reviews/chatgpt-set4-reproof-records-2026-12-04.md + chatgpt-set4-companion-reproofs-2026-12-04.md). Full reply text stays in the conversation; this note carries the verdicts and the coordinator's rulings.

## Verdicts

1. **Policy conformance — REVISE.** The pack correctly adopts the re-proof class policy (RE_PROOF, ACTIVE_RECREATE, production_verified false, five-piece remap, v1.1 field addendum). Two corrections demanded: (a) several drafts allegedly embed remediation/fix logic in the verification loop — every record must be purely observational/diagnostic; (b) the filer must run a local YAML linter pass across all 17 records before ingestion (the collapsed-line-break fidelity caveat).
2. **Fixture registers — REVISE.** The 12 BLOCKED_SOURCE registers are directionally correct but must pin exact paths/extraction sources before the BLOCKED_SOURCE gate is removed; companions must bind to git commit hashes / exact version-controlled paths rather than conceptual terms.
3. **Pilot — READY.** TASK-RP-IG-INF-01 (DRAFT, runtime-derived inputs) may be filed and executed first as the pilot / schema smoke test.
4. **Dependency set — REVISE.** RP-P22-15 ← RP-P22-14 valid. RP-P22-03-FIX ← TASK-P22-03 valid, with the note that TASK-P22-03 is an upstream production fix whose completion must be verified in the merge log before the re-proof executes. **Critical correction: TASK-RP-INF-005 (a re-proof) must NOT be a blocking policy dependency for the IG-INF-03 / IG-INF-06 verdict legs — decouple: those legs point directly to the baseline benchmark data artifact in git, and RP-INF-005 runs asynchronously as a re-proof check.**
5. **Execution order + hours — READY.** Order sound; 49.5 verifier hours (36.5 + 13.0) mathematically accurate.
6. **No-double-count — READY (Confirmed).** Board-row identity governs; the 17 records live in the Set 4 Re-Proof Programme namespace, entirely outside the 120-WEAK Inference batch; never cross-credited.

## Coordinator rulings (2026-12-04)

- Item 1(a): NOT accepted as a verified fact about specific records — Gemini 4 gated from extracts, not the full drafts. Adopted as a **filing-time scrub**: when the RP records are filed, the filer verifies each record is purely observational (probe + verdict only; any remediation content is split into a separate remediation task) and reports per-record results.
- Item 1(b): ADOPTED — YAML linter pass over all 17 records is a mandatory filer step before ingestion.
- Item 2: ADOPTED as a principle — a register unblocks only when its exact path/source is RECOVERED from the live filesystem or git history. **Gemini's example path (tests/fixtures/inference_quality_v1.json) is its own illustration, NOT a recovered fact — never file it as the fixture location.** The registers stay BLOCKED_SOURCE until real recovery lands.
- Item 3: ADOPTED — IG-INF-01 files as the pilot.
- Item 4: ADOPTED in full — the INF-005 decoupling (legs bind to the git artifact directly; RP-INF-005 async) supersedes the companion design's gating wording at filing; the TASK-P22-03 merge-log verification becomes a pre-execution check on RP-P22-03-FIX.
- Items 5–6: ADOPTED as confirmed.

## State

The Set 4 re-proof programme (17 records, 49.5 verifier hours) is designed + gated; filing follows the Batch 1b re-partition application in the filer sequence (UNIVERSAL_TASKS.yaml single-filer rule), carrying the scrub + linter steps and the decoupling. Production-verified count unchanged at 6.
