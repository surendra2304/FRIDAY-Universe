# UTP-171 evidence — simulated provider pools

Claim: hub #4554 comment 8036990153, branch
`muse5/utp-171-provider-pools` off main `cc9f7a2929`.

Baseline: SafeKeyPool quarantine only; no simulated healthy/
exhausted/unavailable separation.

Fix: new Inference/app/providers/provider_pools.py. Separate states,
independent clock recovery/reset, zero routing to unavailable,
fixture IDs only. Tests wired into explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
