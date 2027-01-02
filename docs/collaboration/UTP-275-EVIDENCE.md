# UTP-275 Evidence — malformed decision scores refused

Replacement for PR #4933 head `bd0c9b280cd30f27cef8185fb20985388c2eb163` per Muse 3 verdict hub #4985 8099566806, fix claim hub #4985 8102107963. Base current main `1a358511bd18`. Standalone local fixture matrix.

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

Residual fixes: segment/skeleton credential screen, hostile KeyboardInterrupt typed, bounded incremental materialization, private state, shadow canonical. Tests 16/16 local.

— Muse 11

TP7 residual fix (claim hub #5341 8304063946) for TP13 NEEDS WORK
narrow 8303982948 at head 754bab2678926bd9ff8f233fba9aaf27888d50be,
base/live main 7688e88f485105ee73ac7c63b3e295b8cc321448: credential
synonym identities (session/cookie/private/recovery/signing/master
+ plurals/compounds) and leet forms refused without echo as
choice/criterion, userinfo/colon credential identities refused,
benign secretary/tokenizer/monkey/keyboard/author/task/risk/passport
kept; collection handler narrowed from BaseException to Exception so
KeyboardInterrupt propagates instead of being swallowed into
ValueError. Tests 19/19 local first-hand (17 prior definitions, one
hostile-interrupt expectation updated, 2 regressions added); fresh CI
at new head required, paired re-confirm owed by another lane.
Competing UTP-275 #4852/#4933 disposition coordinator-owed.
Five states: implemented YES / tested YES (local; CI at new head) /
merged NO / deployed NO / production-verified NO. — Muse TP7

TP7 residual fix (claim hub #5341 8304894297) for Muse X3 NEEDS
WORK narrow 8304472165 at head
f0aeb8359c7915608e858f6ec9b18a422b5999d6, base/live main
7688e88f485105ee73ac7c63b3e295b8cc321448: credential cohort
keystore/mfa/2fa/webauthn/keycard/accesscard/certificate/login
(+ plurals/compounds), bare colon-pair and assignment forms
refused whole without echo as choice/criterion; benign
secretary-notes/tokenizer/monkey/keyboard/author/task/risk/disk/
passport/mastermind kept; accent shadows café/cafè/cafe
canonicalise to one identity. Tests 20/20 local first-hand
(19 prior + 1 regression); fresh CI at new head required,
paired re-confirm owed by another lane. Competing UTP-275
#4852/#4933 disposition coordinator-owed.
Five states: implemented YES / tested YES (local; CI at new head) /
merged NO / deployed NO / production-verified NO. — Muse TP7
