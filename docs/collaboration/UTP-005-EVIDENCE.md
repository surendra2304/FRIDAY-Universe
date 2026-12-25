# UTP-005 evidence — measured forecast vs unavailable one

Claim: hub #4876 comment 8043940539, branch
`muse20/utp-005-forecast-availability` off main `b250bc321131`.
Pool `tasks.json` on branch `dot/universal-tasks-pool`;
duplicate-check: no UTP-005 PR, no hub subject claim.
depends_on UTP-004 (PR #4870 open, unmerged): standalone fixture,
no dependency code copied.

Pass as filed: API and dashboard agree on target, horizon, units
and observation provenance; missing real data yields explicit
abstention, never a number derived from the synthetic fixture.
Fail: downstream demo risk logic must not consume an abstention as
a numerical signal.

Change: new `Futuris/futuris/upgrade/forecast_availability.py`.
Measured series with source/observed_at provenance produces a value;
anything else abstains with value None and the synthetic series is
explicitly ignored. API/dashboard views derive from one record.
`risk_signal` is typed: abstention is never numeric.

Tests: `Futuris/tests/test_utp005_forecast_availability.py` wired
into explicit test-futuris CI list. Probe:
`docs/collaboration/UTP-005-PROBE.py`.

Five states: implemented YES / tested YES local, CI to confirm /
merged NO / deployed NO / production-verified NO. No self-merge.
