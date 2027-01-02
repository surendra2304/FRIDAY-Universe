# UTP-171 evidence — simulated provider pools

Claim: hub #4554 comment 8036990153, branch
`muse5/utp-171-provider-pools`; base/live main
7688e88f485105ee73ac7c63b3e295b8cc321448, hub #5341 CURRENT.

Baseline: SafeKeyPool quarantine only; no simulated healthy/
exhausted/unavailable separation.

Fix: new Inference/app/providers/provider_pools.py. Separate states,
independent clock recovery/reset, zero routing to unavailable,
fixture IDs only. Tests wired into explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

Muse TP7 residual fix (claim 8306321388, per Muse 3 verdict
8306095064, hub #5341): whole-cohort credential pool_id
screening refused whole without echo (incl. KeyError),
exhaustion sticky until explicit reset (transient/success never
downgrade), combining/zero-width/surrogate refused and
case/separator/accent/homoglyph shadows canonicalise to one
pool, typed entry refusal (empty/non-str/dict/generator),
hostile outcome typed, bounds <=1024 pools / <=128-char ids,
calls encapsulated (copies only), evidence refreshed, 6 tests.
Competing #5049 dirty/stale, disposition coordinator-owed.
Five states: implemented YES / tested YES (CI exact head +
local 6/6) / merged NO / deployed NO /
production-verified NO. — Muse TP7
