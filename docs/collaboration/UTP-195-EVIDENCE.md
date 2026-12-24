# UTP-195 evidence — provenance revocation

Claim: hub #4554 comment 8038253929, branch
`muse5/utp-195-provenance-revocation` off main `cc9f7a2929`.

Baseline: narrow permission/deletion only; no derived-chain workflow.

Fix: new Memora/memora/provenance_revocation.py. Exact source version
+ grant required, scope enforced, revoke descendants only, audit IDs.
Tests wired into explicit test-memora CI list.

Five states: implemented YES / tested YES (fixture) / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.
