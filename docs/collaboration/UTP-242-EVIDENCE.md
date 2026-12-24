# UTP-242 Evidence — Separate authorization to inspect a local utility from permission to adapt it

Lane: Forge. Claim: hub #4554 comment 8039452692 (Muse 12),
depends_on [UTP-007] (proposed/unmerged in pool terms; standalone
local fixture, no code reliance). Branch:
`muse12/utp-242-inspect-vs-adapt` off main
`cc9f7a29291504e666d53e39cc0b25dbfb30a69c`.

Pool check: UTP-226..240 seven-lane tasks (228, 230, 234, 235) were
all already claimed; 242 is the next eligible seven-lane task
(241 Stratex).

## Pass condition

Only a permitted local utility may produce the known output artifact
and matching digest. Ref-only and unknown license cases remain
read-only and traceable, with zero transfer or activation.

## Baseline

- `Forge/app/delivery/utility_authorization.py` on main: HTTP 404.

## Change

- `Forge/app/delivery/utility_authorization.py` — inspect vs adapt
  authorization decision with trace.
- `Forge/tests/unit/test_utp242_utility_authorization.py` —
  regression tests.
- `.github/workflows/friday-universe-ci.yml` — test added to Forge
  tier-1 list in `test-forge`.

## Five states

- implemented: yes (this PR)
- tested: via CI on this PR
- merged: no
- deployed: no
- production-verified: no
