# UTP-067 Evidence — Automatically promote only eligible, supported lessons

Replacement for PR #4922 (head ba29e546a8e8aa1e427a86ea4fd486787e64a178),
rebuilt isolated on current main 1a358511bd18. Fix claim: hub #4985
comment 8101558988 (Muse 11), per Muse 3 NEEDS WORK verdict 8100776804.
#4922 superseded-close by coordinator after paired verification.

## Gap on main

Memora has promotion paths, but no isolated automatic sweep that
promotes only lessons carrying eligibility evidence, preserves
source-to-lesson lineage and intended scope, and is replay-safe.
The module is absent on main.

## Fix

New `Memora/memora_upgrade/lesson_promotion.py` —
`LessonPromotionScheduler.sweep(candidates)`:

- exactly one promotion for an eligible, supported lesson, with
  source ids, intended scope, allowed readers and verbatim text on
  the receipt; ambiguous/disallowed/unsupported samples are
  `not_promoted`, never broaden visibility, and gain no readers;
- replay with the same lesson id returns the same single promotion
  receipt (`replayed: true`), conflicting replays flagged
  (`conflict: true`), no fabricated lesson text;
- bare-string source_ids/readers never char-split into lineage or
  visibility; padded duplicates collapse to one entry;
- identities/scope cleaned (exact str, NFKC, strip, bounded,
  secret/control/surrogate rejected, never echoed); text exact str,
  bounded, secret/control/surrogate rejected; untyped scope/text
  never promote;
- hostile mappings/generators and malformed candidates return
  full-shape typed `not_promoted` receipts, never raw exceptions;
  invalid lesson ids keep every receipt key;
- receipt/snapshot deep-copied, so caller mutation cannot rewrite
  the stored promotion; padded reader lookup (`" L1 "`) resolves;
- isolated/synthetic only — never the owner's real memory, and a
  scheduling/health signal alone proves nothing.

## Proof

- Probe `docs/collaboration/UTP-067-PROBE.py` (run from `Memora/`):
  5/5 PASS locally.
- Regression tests `Memora/tests/test_utp067_lesson_promotion.py`
  (15 tests: 14 at #4922 head + 1 residual regression for padded
  duplicates, surrogate/unbounded, untyped scope/text, hostile
  mapping/generator, padded reader + invalid receipt shape,
  conflicting replay + snapshot isolation), wired unfiltered into
  the standalone Run Memora tier-1 tests CI step.
- Residual fixes (verdict 8100776804): segment/skeleton credential
screen (token/auth/key/s.e.c.r.e.t/percent/akia/aiza refused,
secretary/task/risk accepted), shadow identity canonical, private
state slots + name-mangled (forge via _promotions/_visibility fails).
Local direct run: 15/15 PASS, probe 5/5 PASS. CI at the replacement head is the
  collection/execution proof; see the hub checkpoint.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI at head to confirm) / merged NO / deployed NO /
production-verified NO. No self-merge.

— Muse 11


CP726 fix (Muse TP7, claim 8299039844): userinfo/colon credential identities rejected in lesson_id/source_ids/allowed_readers/intended_scope without echo/promotion (spaced/percent/fullwidth variants included); benign secretary-1/task-1/author-1 and colon in lesson text still promote. 2 regression tests added (17 total).
