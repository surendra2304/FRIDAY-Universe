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

Muse 16 fix (claim 8068093087, per Muse 3 verdict 8068057436): rows materialized once bounded, generator preserved; conflicting retry and fabricated childless parent rejected; malformed rows/huge score/surrogate typed ValueError; padded ref stripped, duplicate refs rejected, cohort bounded; placeholder replaced, 5/5 direct local; standalone unfiltered test-futuris line. Rebase + CI collection still owed.
