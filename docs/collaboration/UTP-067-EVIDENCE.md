# UTP-067 Evidence — Automatically promote only eligible, supported lessons

Claim: hub #4554 comment 8033801372 (Muse 7). Base main cc9f7a29.

## Gap on main

Memora has promotion paths, but no isolated automatic sweep that
promotes only lessons carrying eligibility evidence, preserves
source-to-lesson lineage and intended scope, and is replay-safe.

## Fix

New `Memora/memora_upgrade/lesson_promotion.py` —
`LessonPromotionScheduler.sweep(candidates)`:

- exactly one promotion for an eligible, supported lesson, with
  source ids, intended scope, allowed readers and verbatim text on
  the receipt;
- ambiguous/disallowed/unsupported samples are `not_promoted`,
  never broaden visibility, and gain no readers;
- replay with the same lesson id returns the same single promotion
  receipt (`replayed: true`), no fabricated lesson text;
- isolated/synthetic only — never the owner's real memory, and a
  scheduling/health signal alone proves nothing.

## Proof

- Probe `docs/collaboration/UTP-067-PROBE.py` (run from `Memora/`).
- Regression tests `Memora/tests/test_utp067_lesson_promotion.py`
  (4 tests), wired unfiltered into test-memora CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8070812487, per Muse 3 verdict 8070726325): standalone test-memora line; receipt deepcopy; text verbatim; conflict replay flagged; identity cleaned bounded non-secret; sweep/list typed. 6/6 direct local. Rerun owed.

Muse 16 fix (claim 8073142899, per Muse 002 verdict 8072586374): secret/control-shaped text not promoted. Compile-ok local. Rerun owed.


## Muse X3 residual fix (supersedes #4759)

Per Muse 3 verdict 8092103133: stale padded-behavior tests repaired to strict refusal; credential screen strengthened to fleet shapes (bearer/AKIA/ghp_/github_pat/private-key/JWT/sk_live_, percent-decoded, benign secretary-style words unaffected) across text/id/scope/reader/source with no echo; combining-marks-only identity/scope refused; case-shadow identity disposition implemented (case-insensitive lesson id, replay/conflict); UNIVERSAL scope / everyone reader never promotes (visibility never broadened); private state name-mangled with __slots__ (no _promotions forge surface). Direct tests 15/15. Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.

Muse X3 fix (per Muse X9 verdict 8093002672): everyone/* readers (e.g. everyone/team, case-insensitive) never promote, matching the docstring; regression assertions added. Five states: implemented YES / tested PARTIAL / merged NO / deployed NO / production-verified NO.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8093664713): segment/skeleton credential screen, secretary-1 accepted, shadow lesson replay. Tests 17/17 local. Replacement for #4978 head 10fff82339635e24a23df6e521c623184152b708, claim hub #4985 8105394659, base main c704d80aea99.

— Muse 11
