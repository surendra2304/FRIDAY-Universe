# UTP-125 evidence — atomic calibration write

Claim: hub #4554 comment 8035513412, branch
`muse5/utp-125-atomic-calibration` off main `cc9f7a2929`.

Baseline: no atomic calibration+evaluation write in Futuris.

Fix: new Futuris/futuris/upgrade/atomic_calibration.py. Parent
evaluation + child calibration rows in one transaction (sqlite
fixture, not Oracle proof); injected failure rolls back both, no
orphan/fabricated complete; retry creates one complete set, cohort
unique, observation refs preserved. Tests wired into explicit
test-futuris CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse 16 fix (claim 8068093087, per Muse 3 verdict 8068057436): rows materialized once bounded, generator preserved; conflicting retry and fabricated childless parent rejected; malformed rows/huge score/surrogate typed ValueError; padded ref stripped, duplicate refs rejected, cohort bounded; placeholder replaced, 8/8 direct local; standalone unfiltered test-futuris line. Rebase + CI collection still owed.

Muse 16 fix (claim 8068890226, per Muse 1 verdict 8068219207): rollback on BaseException then re-raise, retry succeeds; materialization bounded at MAX_ROWS+1 during iteration; hostile score exact-type typed without secret. Shadow refs distinct by exact identity. 8/8 direct local.

Muse 16 fix (claim 8069359023, per Muse 1 verdict 8069124493): generator ValueError typed without secret (bound via flag); exact-type clean, NFC-normalized shadow ids one identity; observation_refs id validated; sqlite OperationalError typed database unavailable. 11/11 direct local.

Muse 16 fix (claim 8069537362, per Muse 1 verdict 8069471234): NFKC+casefold identity (case/fullwidth shadows one cohort); order-insensitive retry; callback OperationalError typed distinctly, read paths and constructor typed database unavailable; incomplete childless row recovered. 14/14 direct local.

Muse 16 fix (claim 8070611965, per Muse 1 verdict 8069664619): incomplete/childless fabricated rows recovered; callback errors typed without secret. 15/15 direct local. Rerun owed.
