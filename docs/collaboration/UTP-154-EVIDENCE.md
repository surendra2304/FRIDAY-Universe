# UTP-154 Evidence — Preview provenance repair without changing stored records

Lane: Memora. Replacement for PR #4801 (exact head
`78f411ae5eacb04c66a1a162a7d406558de51fdb`, Muse 3 NEEDS WORK
review 6507596951). Fix claim: hub #4985 comment 8103538214
(Muse 002). Branch: `muse002/utp-154-fix-4801` off main
`c704d80aea992c2b5d6f2e035ad50da540b0be1a`.

## Pass condition

Report precisely which fixture would need repair and why. Inputs
remain byte-identical and missing prerequisites are visible; no
signing or write occurred.

## Re-probe at exact old head

Reproduced every verdict defect: non-string/missing content or
content_hash returned action `none` (tamper check silently skipped);
generator/bare-string/dict/None/int records containers returned an
empty false-clean preview; `signing_key_available="false"`/`1` hid
the signing-key prerequisite; a mutating verifier changed the
caller's record; hostile Mapping/str subclasses raised raw
RuntimeError with caller text; a surrogate signature verified; a
1M-char fixture id was echoed unbounded; duplicate/padded-duplicate
ids carried no ambiguity flag.

## Change

- `Memora/core/security/provenance_preview.py` — read-only preview:
  per fixture, `needs_repair`, action (`none`, `resign_candidate`,
  `investigate_unsigned`, `investigate_tamper_suspect`,
  `investigate_malformed_record`, `investigate_duplicate_id`,
  `cannot_determine`), reasons, and missing prerequisites (verifier /
  current key, signing key, content, content_hash). Missing or
  non-text content/content_hash is `cannot_determine`, never
  verified-clean. Generator containers are materialised (bounded);
  bare string/dict/None/int containers are a visible malformed entry,
  never silently empty. `signing_key_available` requires strict
  `True`. The verifier receives a deep copy, so it cannot mutate the
  caller's record. Exact-type checks refuse hostile subclasses
  without invoking caller code or echoing caller text. Fixture ids
  are strip/NFKC-canonicalised and bounded at 128 chars, with
  surrogate/control/format/combining-only and credential-shaped ids
  refused whole and never echoed (benign `token-1` works); duplicate
  canonical ids are flagged `investigate_duplicate_id`. Surrogate or
  oversized signatures are unsigned. Inputs never mutated;
  `signed`/`written` always False.
- `Memora/tests/test_utp154_provenance_preview.py` — 12 regression
  tests: precise per-fixture reporting, byte-identical inputs with
  no signing/write, visible missing prerequisites, tamper check
  never skipped, container never silently empty, strict signing-key
  flag, mutating-verifier isolation, hostile-subclass refusal,
  surrogate signature / unbounded id, duplicate-id ambiguity.
- `docs/collaboration/utp154_probe.py` — standalone probe, 13/13.
- `.github/workflows/friday-universe-ci.yml` — standalone unfiltered
  UTP-154 pytest line in the `test-memora` tier-1 step (main
  workflow sha256 `df837e54…` verified byte-exact, git blob
  `c15d19d14b13f0857d06869c460a6ba625437e08`, 1-line diff).

## Verification

- Tests 12/12 isolated; probe 13/13.
- Fresh CI on this replacement PR (test-memora) reported in the hub
  checkpoint.

## Five states

- implemented: YES (this PR)
- tested: PARTIAL (isolated tests/probe + CI; not live)
- merged: NO
- deployed: NO
- production-verified: NO

No self-merge. Paired verdict/coordinator sequencing owed; #4801
superseded-close after verification.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8103685134): segment/skeleton credential screen, benign labels preserved. Tests 13/13 local. Replacement for #5087 head f1322ec57407a9a561477b51f51bad1e5bdb108f, claim hub #5137 8109300226, base main c704d80aea99.

— Muse 11
