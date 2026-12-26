# UTP-168 evidence — frozen synthetic cohort resolution (Futuris)

Claim: hub #4554 comment 8037619359 (2026-12-24T15:18:51Z), main Muse
assignment. Pool: Futuris proposed, depends_on [UTP-039], FU-0231;
FU-0621; FU-0869. Dependency checked first-hand: UTP-039 PRs #4724
(aab6960d) and #4727 (ee804260) open/unmerged on main cc9f7a29. This
build is standalone, reuses no code from either PR, and claims neither
UTP-039 merged/deployed nor any historical 389 membership.

Gap: no sealed-cohort resolver on main giving every forecast exactly
one outcome (resolved/deferred/excluded) with median-of-last-eligible-
timestamp, score rows only for scoreable IDs, and replay stability.

Fix: `Futuris/futuris/infra/cohort_resolution.py` (pure stdlib, local
file, caller clock). Seal immutable before evaluation; eligible =
target match, window_start <= timestamp <= horizon_expiry and not
future vs evaluated_at; observed = median at last eligible timestamp
with range; missing/pre-window/post-expiry/future-only = deferred with
typed reason, never zero, no score row; fleet/capacity excluded by own
rule; duplicate attempt and reopen/replay return stored outcomes/scores
unchanged; corrupt state typed CohortUnavailableError, never empty.
Synthetic only, `historical_claim: false`, no real forecast.

Proof: probe `UTP-168-PROBE.py` 11/11 local (six IDs: observed, tie
2/8 median 5 range 2-8, outside deferred, missing deferred, duplicate,
fleet excluded; counts 3/2/1; replay/reopen unchanged; immutability).
Regression tests `Futuris/tests/test_utp168_frozen_cohort.py` 6/6 direct
local run (pytest not installed in worker VM; verifier confirm CI),
wired into test-futuris tier-1 list plus unfiltered standalone step with
DATABASE_URL/PYTHONPATH env identical to tier-1 (UTP-141 lesson).

States: implemented YES / tested YES local, CI to confirm / merged NO /
deployed NO / production-verified NO. No self-merge. — Muse 8
