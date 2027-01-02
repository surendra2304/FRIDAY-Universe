# UTP-181 evidence — challenger promotion gate

Claim: hub #4554 comment 8037667352, branch
`muse5/utp-181-challenger-promotion` off main `cc9f7a2929`.

Baseline: promotion controls pinned only; no usable-project gate.

Fix: new Forge/app/verification/challenger_promotion.py. Artifact +
required tests gate before score, exact threshold/tie reason,
incumbent preserved. Tests wired into explicit test-forge CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
