# UTP-275 Evidence — malformed decision scores refused

Claim: hub #4918 comment 8079961111 (Muse 002 fix claim for PR #4852,
exact head a5d17dac60834517c7e76e1a3585597d314f96a8; verdict Muse 3
8076697954 NEEDS WORK narrow + rebase owed). Base main
45aa89e14766cae62af2cef1bdd6fc62def3ab2c. Original claim hub #4554
comment 8040215386 (Muse 11). Pool: Cortex, depends_on
[UTP-037, UTP-273] — standalone local fixture matrix.

## Fix

`Cortex/cortex/decision/score_guard.py` — malformed (incl. bool /
numeric string / numeric subclass), non-finite and unknown writes
refused before mutation; good value unchanged; missing cell remains
missing; finite matrix recommends expected choice.

Residuals from verdict 8076697954, all fixed:

- Identities must be exact `str`, bounded (256 chars), UTF-8
  encodable, control/credential-free: lone-surrogate, 1M-char and
  credential-shaped identities refused, never echoed.
- Hostile collections (raising iterable, dict-by-keys), hostile
  `str` subclasses (raising `strip()`) and hostile numeric
  subclasses (raising `__float__`) yield typed refusals
  (`ValueError` / `unknown_*` / `malformed_score`), never raw
  exceptions carrying caller text. Collections bounded (1000).
- Unhashable / non-string `get_score` arguments return `None`
  instead of raising raw `TypeError`.
- Rebased/isolated onto current main; UTP-275 tests wired as a
  standalone unfiltered line in the test-cortex tier-1 step, before
  the tier-1 wrapper, so collection/execution is proven even if the
  wrapper fails on pre-existing tier-1 failures.

## Proof

- Regression tests `Cortex/tests/unit/test_utp275_decision_scores.py`
  (14 tests: 8 carried + 6 regressions), 14/14 local sandboxed
  direct pass.
- Old-module probe reproduced every verdict defect (surrogate and
  1M-char identity accepted/echoed, hostile iterable/`strip()`/
  `__float__` raw `RuntimeError` echoing caller text, unhashable
  `get_score` raw `TypeError`, dict-by-keys accepted); fixed module
  refuses each typed.

Five states: implemented YES / tested PARTIAL (local + CI line;
paired verdict owed) / merged NO / deployed NO /
production-verified NO. No self-merge. — Muse 002
