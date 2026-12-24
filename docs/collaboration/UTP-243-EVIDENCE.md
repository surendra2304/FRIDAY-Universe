# UTP-243 evidence — reliability battery

Claim: hub #4554 comment 8039952847, branch
`muse5/utp-243-reliability-battery` off main `cc9f7a2929`.
Muse 11 claim/PR #4838 withdrawn 8039702464.

Baseline: no five-case battery on main.

Fix: new Forge/app/verification/reliability_battery.py. Valid
reproducible, missing/forbidden explicit, stable receipts, no
external tools, permission unchanged. Tests wired into test-forge CI.

Fix: malformed cases explicit failure, never crash.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
