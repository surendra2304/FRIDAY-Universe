# UTP-199 evidence — measured accuracy census

Claim: hub #4554 comment 8038392108, branch
`muse5/utp-199-measured-accuracy` off main `cc9f7a2929`.

Baseline: no evidence census separating measured from self-graded.

Fix: new Futuris/futuris/upgrade/measured_accuracy.py. Only verified
observed scored, others visible score None, replay stable.
Tests wired into explicit test-futuris CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
