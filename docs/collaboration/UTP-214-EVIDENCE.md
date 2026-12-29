# UTP-214 evidence — routing explanation

Claim: hub #4554 comment 8038535191, branch
`muse5/utp-214-routing-explanation` off main `cc9f7a2929`.

Baseline: scored candidates only; no deterministic explanation.

Fix: new Inference/app/providers/routing_explanation.py. Class/model/
version/evidence/reason per record, abstain, separate counts.
Tests wired into explicit test-inference CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
