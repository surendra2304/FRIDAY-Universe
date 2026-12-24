# UTP-186 evidence — routing vs intent completion

Claim: hub #4554 comment 8037876108, branch
`muse5/utp-186-routing-intent` off main `cc9f7a2929`.

Baseline: no routing/intent separation on main.

Fix: new Inference/app/providers/routing_intent.py. Route receipt
separate, only valid intent success, timeout latency None, fallback
actual model. Tests wired into explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
