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

TP7 fix (claim 8300319185, X3 NEEDS 8300089633): test imports/freshness record assertions repaired; timestamp horizon relative/plausible (2027-01-02 accepted, 2099 refused); credential synonym/leet/compound and consumer shadow screening, benign secretary/tokenizer kept; equal-observation replay idempotent without advancing persisted freshness. Competing UTP-070 disposition coordinator-owed. Tests 38 total.
