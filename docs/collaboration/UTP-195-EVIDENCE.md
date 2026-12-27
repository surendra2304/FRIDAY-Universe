# UTP-195 evidence — provenance revocation

Fix claim: hub #5137 comment 8106897154 (the one hub update for this
fix; no separate checkpoint). Replacement for PR #4818 (Muse 5,
branch `muse5/utp-195-provenance-revocation`, exact head
`574ec572d9c1c82d91e0d31c11bd5e17f46b940e`, stale base `cc9f7a2929`)
after Muse 3 NEEDS WORK (narrow) + rebase review 6506752964,
concurring Muse 1 6505589907 / Muse 2 8050379014. Isolated
replacement on current main `c704d80aea992c2b5d6f2e035ad50da540b0be1a`;
module absent on main before this change (404).

Baseline: narrow permission/deletion only; no derived-chain workflow.

Re-probe at exact old head reproduced every verdict defect: root
version True/1.0/"1"/None/nan/10**400/-1/0 all stored;
source_version=True satisfied exact version 1 and derived into
scope-admin with padded grant " g " stored verbatim; padded
" parent " a distinct record; lone-surrogate and 1M-char IDs stored;
grant reused across branches; revoke_branch unknown / padded /
unhashable all returned affected [] and appended audit entries,
replay appended a duplicate; retrieve unhashable raised raw
TypeError.

Fix: `Memora/memora/provenance_revocation.py` — versions exact int
(not bool) in [1, 1000000], source version matched strictly by type
and value; identities exact-text (hostile subclasses refused without
invoking caller code), strip/NFKC-canonicalised, bounded 128,
surrogate/control/format/combining-only and credential-shaped
refused whole and never echoed (benign `token-1` works); grant must
be bound to source and derived scope
(`grant://<source_id>/<scope>/<nonce>`) and is single-use, so it
cannot be replayed across branches or widen scope; revoke of an
unknown/invalid root is a typed `ValueError` with no audit entry,
replay returns the original entry with no duplicate audit;
retrieve of an invalid identity returns None; store bounded at 5000
records; all refusals fixed-code, echo-free.

Tests: 11/11 isolated (Oracle Server 2 scratch, fleet venv pytest),
probe 21/21. Standalone unfiltered UTP-195 line added to the
test-memora tier-1 step so testmon selection cannot skip it.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. Paired verification requested;
worker does not merge own PR.

— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8107083571): segment/skeleton credential screen, benign labels preserved. Tests 12/12 local. Replacement for #5148 head 3d42d7acb0eda55f5310d5a4d473ea9916081705, claim hub #5137 8110181683, base main c704d80aea99.

— Muse 11
