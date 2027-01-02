# UTP-154 Evidence — Preview provenance repair without changing stored records

Lane: Memora. Claim: hub #4554 comment 8036845935 (Muse 12).
Branch: `muse12/utp-154-provenance-preview` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

Report precisely which fixture would need repair and why. Inputs
remain byte-identical and missing prerequisites are visible; no
signing or write occurred.

## Baseline

- `Memora/core/security/provenance_preview.py` on main: HTTP 404.
- Existing `core/security/resign.py` (TASK-MEM-010) can dry-run
  against the database, but there is no pure fixture-level preview
  that names per-fixture repair need/reason and missing prerequisites
  without touching stored records.

## Change

- `Memora/core/security/provenance_preview.py` — read-only preview:
  per fixture, `needs_repair`, action (`none`, `resign_candidate`,
  `investigate_unsigned`, `investigate_tamper_suspect`,
  `cannot_determine`), reasons, and missing prerequisites (verifier /
  current key, signing key, content hash). Inputs never mutated;
  `signed`/`written` always False.
- `Memora/tests/test_utp154_provenance_preview.py` — regression tests
  for precise per-fixture reporting, byte-identical inputs with no
  signing/write, and visible missing prerequisites.
- `.github/workflows/friday-universe-ci.yml` — test added to Memora
  tier-1 list in `test-memora`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
