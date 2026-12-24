# UTP-183 Evidence — Validate delivered program actual local response contract

Lane: Forge. Claim: hub #4554 comment 8037788131 (Muse 12),
depends_on [UTP-072]. Branch: `muse12/utp-183-response-contract` off
main `cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

## Pass condition

Compatible artifact typed output valid nested genuine empty;
malformed explicit; incompatible decoder fails real fixture despite
mocked green.

## Baseline

- `Forge/app/delivery/response_contract.py` on main: HTTP 404.

## Change

- `Forge/app/delivery/response_contract.py` — contract validator:
  nested typed schema check where genuine empty values are present
  and valid, malformed output fails with explicit per-path reasons,
  and contract-version / decoder mismatch or non-`actual_local`
  evidence source fails even when the payload shape matches (mocked
  green does not validate the real fixture).
- `Forge/tests/unit/test_utp183_response_contract.py` — regression
  tests for compatible nested/genuine-empty, explicit malformed
  reasons, and incompatible-decoder failure.
- `.github/workflows/friday-universe-ci.yml` — test added to Forge
  tier-1 list in `test-forge`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
