# UTP-215 evidence — worker readiness

Claim: hub #4554 comment 8038664675, branch
`muse5/utp-215-worker-readiness-v2` off main `cc9f7a2929`.

Baseline: readiness view only; no intended-worker guard.

Fix: new Inference/app/providers/worker_readiness.py. Reachability
separate, only fresh matching worker ready, unknown stays unknown.
Tests wired into explicit test-inference CI list.

Fix: future/non-numeric observed_at never ready.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
