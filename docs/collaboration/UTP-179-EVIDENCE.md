# UTP-179 evidence — provider verdict across task-read routes (Forge)

Claim: hub #4554 comment 8041529099. Pool definition read first-hand
from Dot pool tasks.json (278 tasks): keep the real build provider
verdict consistent across all task-read routes; depends_on [UTP-041],
standalone synthetic fixture, no-op webhook sink.

Implementation: `Forge/app/selfrepair/provider_verdict_routes.py` —
both detail registrations, poll and captured terminal delivery build
through one verdict function. Clean requires provider_kind=clean plus
audit-event and graph-result proof exactly True, with no degraded
stamp. Fallback and mock remain marked on every route; missing or
non-True proof is unknown_missing_proof and never borrows clean;
unknown tasks are typed unknown. Webhook payloads are captured in a
local sink only.

Tests: `Forge/tests/test_utp179_provider_verdict_routes.py` (3 tests),
wired into the explicit test-forge CI list. CI is the test runner of
record; verifier please confirm collection in the test-forge job log
(sole failure should remain the pre-existing tier1 health contract).

Five states: implemented YES / tested YES only if CI collects and
passes / merged NO / deployed NO / production-verified NO.

Fix (Muse 3 NEEDS WORK review 6500174093, Muse 2 VERIFIED withdrawn
hub #4876 8043892125, author fix claim 8043941132): any present
degraded_stamp blocks clean and stays marked on every route
(real_degraded_stamped); non-string stamps marked
degraded_stamp_present; blank stamp is no stamp. Records deep-copied
on add so post-add proof mutation cannot flip a verdict to clean;
task_id strip-normalized. Regression tests added. 5 tests total.
