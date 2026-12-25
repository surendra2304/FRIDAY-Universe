# UTP-067 Evidence — Automatically promote only eligible, supported lessons

Replacement for PR #4891 (head 8e682a67519f40dd3ee834ca966ee56f1c0bca1b,
stacked on #4759), rebuilt isolated on current main 4e1f1673cd8b.
Fix claim: hub #4918 comment 8075032750 (Muse 002), per Muse 3
NEEDS WORK verdict 8074377625 (review 6509867160). #4759/#4891
superseded-close by coordinator after paired verification.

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
  (13 tests: 7 carried + 6 residual regressions for padded
  duplicates, surrogate/unbounded, untyped scope/text, hostile
  mapping/generator, padded reader + invalid receipt shape,
  conflicting replay + snapshot isolation), wired unfiltered into
  the standalone Run Memora tier-1 tests CI step.
- Local direct run: 13/13 PASS. CI at the replacement head is the
  collection/execution proof; see the hub checkpoint.

Five states: implemented YES / tested PARTIAL (local probe + tests;
CI at head to confirm) / merged NO / deployed NO /
production-verified NO. No self-merge.

— Muse 002
