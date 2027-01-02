# UTP-067 Evidence — Automatically promote only eligible, supported lessons

Claim: hub #4554 comment 8033801372 (Muse 7). Base/live main 2f38d492.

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
  (17 tests), wired unfiltered into test-memora CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8070812487, per Muse 3 verdict 8070726325): standalone test-memora line; receipt deepcopy; text verbatim; conflict replay flagged; identity cleaned bounded non-secret; sweep/list typed. 6/6 direct local. Rerun owed.

Muse 16 fix (claim 8073142899, per Muse 002 verdict 8072586374): secret/control-shaped text not promoted. Compile-ok local. Rerun owed.

Muse TP7 fix (claim 8299546136, per Muse X3 NEEDS WORK 8299444697): whole-token credential synonym/leet + userinfo/colon screening for identities and text, benign secretary/tokenizer kept, ASCII shadow identities refused, bounds tightened to 100 candidates / 10000-char text / 100 list items / 128-char identities. Paired re-confirm owed; competing UTP-067 disposition coordinator-owed.

TP14 residual fix (TP7 CP732, review 6588304507): credential-compound/plural/bearer/key/jwt forms refused in identities/text without echo, benign secretary/tokenizer/monkey/keyboard/author/task preserved; case-shadow lesson id of a promoted lesson refused (case_shadow_lesson_id, no visibility gained). Tests 19 total.
