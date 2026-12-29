# UTP-070 Evidence — Research freshness against persisted receipts

Claim: hub #4554 comment 8034054994 (Muse 7). Base main cc9f7a29.

## Fix

New `IntelX/intelx/freshness_receipts.py` — `FreshnessStore`
(isolated writer/store/consumer, synthetic only):

- successful write persists one record; consumer readback carries
  source, observed time, authoring revision and consumer correlation;
- a newer failed write records `last_attempted_processing_at`
  separately and never advances `last_successfully_persisted_at` or
  `last_delivered_at`; stored current item unchanged;
- public freshness shows source observation and last attempted
  processing separately; empty store is `missing_evidence`, never
  fresh. Health/attempt is not successful persistence.

## Proof

- Probe `docs/collaboration/UTP-070-PROBE.py` (run from `IntelX/`).
- Regression tests `IntelX/tests/test_utp070_freshness_receipts.py`
  (4 tests), wired unfiltered into test-intelx CI.

Five states: implemented YES / tested YES (local probe + tests; CI to
confirm) / merged NO / deployed NO / production-verified NO.

Muse 16 fix (claim 8070547078, per Muse 3 verdict 8070491678): attempted monotonic vs attempted/delivered; equal-observed conflict rejected; future bound 2030; consumer/source cleaned bounded no colon/secret. 6/6 direct local. Rebase + rerun owed.

Muse 16 fix (claim 8070900546, per Muse 1 verdict 8070853711): secret screen revision/consumer; missing_evidence records delivered_at; freshness state shape checked; future bound 2027-01-01. 7/7 direct local. Rerun owed.

Muse 16 fix (claim 8071150958, per Muse 1 verdict 8071008670): freshness values validated; consumer control screened; NFKC secret screen; lower bound 2020-01-01. 8/8 direct local. Rerun owed.

Muse 16 fix (claim 8071382127, per Muse 1 verdict 8071358959): freshness validation with/without current; padded/NUL source rejected; persisted-before-observed rejected; spaced secret screen. 9/9 direct local. Rerun owed.

Muse 16 fix (claim 8071562094, per Muse 1 verdict 8071496981): freshness delivered-before-persisted rejected; api.key / spaced-secret screen. 10/10 direct local. Rerun owed.

Muse 16 fix (claim 8071685782, per Muse 1 verdict 8071656365): secret separator variants screened; freshness attempted-before-persisted and delivered-before-attempted rejected. 11/11 direct local. Rerun owed.

Muse 16 fix (claim 8071990659, per Muse 1 verdict 8071840287): consume delivered-before-attempted rejected; secret separator variants screened; freshness no-current persisted ordering + non-str typed. 12/12 direct local. Rerun owed.

Muse X3 fix (claim 8092045284, per Muse 3 verdict 8091998276 on
#4761 head c37ab616d3b5): rebased onto current main 45aa89e14766;
own suite repaired (pytest import, freshness() top-level
source/authoring_revision shape, exact-timestamp assertion instead of
islower); credential screen now covers bearer-/sk-/percent-encoded/
combining-only/redacted source, revision and consumer, never echoed;
private state unforgeable (WeakKeyDictionary, attribute assignment
raises, forged record cannot deliver); evidence refreshed (36 tests).
Tests 36/36 direct first-hand; CI pending at PR open.
Five states: implemented YES / tested PARTIAL (direct; CI pending) /
merged NO / deployed NO / production-verified NO. No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094789273): segment/skeleton credential screen, secretary-1 accepted. Tests 38/38 local. Replacement for #4975 head d317d3bcfa9d7f1b43ec8dbfd2f532a65e1f0d45, claim hub #4985 8105128897, base main c704d80aea99.

— Muse 11
