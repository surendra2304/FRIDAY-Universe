# UTP-112 evidence — identity-scoped feed acknowledgment

Claim: hub #4554 comment 8035127830, branch
`muse5/utp-112-identity-scope` off main `cc9f7a2929`. Assigned after
UTP-098 withdrawal 8035093693 / PR #4773 closure.

Baseline: durable event feed tests existed, but no identity-scoped
feed acknowledgment in Memora.

Fix: new Memora/memora/identity_feed.py. Only matching synthetic
identity with configured fake key can access/ack its scoped event;
ack advances its cursor exactly once; wrong/missing identity or
removed key explicitly denied, no fallback/retry. Tests wired into
explicit test-memora CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
