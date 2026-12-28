# UTP-221 evidence — lab vs delivery

Claim: hub #4554 comment 8039042525, branch
`muse5/utp-221-lab-delivery` off main `cc9f7a2929`.

Baseline: pinned evidence only; no separation guard.

Fix: new Forge/app/verification/lab_delivery.py. Status independent,
one correlated receipt, unpermitted none, unverified explicit.
Tests wired into explicit test-forge CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
