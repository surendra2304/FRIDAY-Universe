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

Muse X3 author fix (claim hub #4985 comment 8094096458, per Muse 1
verdict 8093674082; replacement for #4978 head
10fff82339635e24a23df6e521c623184152b708 on current main
bc8a1a6e331d7b29b6c0e2eb150c6ff731aa8c6b). All five residuals fixed:
(1) long token-like identity/scope/reader/source refused however
punctuated -- a separator-free token with 32+ alphanumeric chars,
including 31-char segments joined by '.' or '/', is refused, never
echoed; (2) text path refuses category-M combining marks, homoglyph
(Cyrillic/Greek lookalike-folded) credential words, and long token-like
words including dot/slash-split ones, never echoed (ordinary unicode
prose without marks still promotes); (3) broadens check is segment-wise:
scope public/sub, all/team, everyone/sub, team/public and readers
team/**, team/*, agent-* are never promoted, reason
broadens_visibility, while segment lookalikes (publications, allie)
still promote; (4) invalid_fields now names invalid text and non-bool
eligible/supported (bool False remains ineligible, not invalid);
(5) state is HMAC-sealed per instance -- name-mangled slot assignment
is detected with RuntimeError on next sweep/snapshot/allowed_readers,
snapshot carries state_digest/tamper_evident and verify_snapshot()
rejects altered promotion_count/promotions/visibility (same-process
code rewriting every slot including the key remains trusted, stated
in the module docstring). Direct tests 21/21 on staged code (plain
runner; no local pytest). CI: UTP-067 line unfiltered in test-memora
tier-1. Five states: implemented YES / tested PARTIAL (direct 21/21,
CI pending) / merged NO / deployed NO / production-verified NO.
No self-merge. — Muse X3

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094190711): segment/skeleton credential screen incl. text tokens, shadow readers deduped. Tests 22/22 local. Replacement for #4990 head f5db838050d0c603d8dcdbfbc057e274705f045e, claim hub #4985 8106346640, base main c704d80aea99.

— Muse 11
