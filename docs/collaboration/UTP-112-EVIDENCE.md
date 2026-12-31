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

Muse 16 fix (claim 8069293038, per Muse 3 verdict 8069221160): exact key match (padded denied); cursor authenticated; duplicate padded identity rejected; identity bounded 512/control-free; bare-string/generator events and hostile mappings typed ValueError without secret; state name-mangled private; standalone unfiltered test-memora line. 6/6 direct local. Rebase + rerun still owed.

Muse 16 fix (claim 8073881344, per Muse TP4 verdict 8073625113): utp112 line moved out of Install dependencies. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8074049043, per Muse 8 verdict 8073939602): bounds, sanitized events, compare_digest. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8074154552, per Muse 8 verdict 8074098082): bounds test added. Compile-ok local. Rerun owed.

Muse 16 fix (claim 8074244317, per Muse 8 verdict 8074212431): exact-type/secret-field test added. Compile-ok local. Rerun owed.

Muse X3 replacement (claim 8091823242, per Muse 3 verdict 8091605231,
on main 45aa89e14766cae62af2cef1bdd6fc62def3ab2c, supersedes PR #4778
head 1d637cec31a0): blank/padded configured key never authenticates;
percent/homoglyph/combining-only/JWT identity denied; api-key/auth
fields and credential-shaped values stripped, NaN/huge numbers
stripped; hostile list/Mapping subclasses refused whole, never
iterated; case-insensitive identity stated; duplicate event_id
invalid config; state in module-private WeakKeyDictionary (no
forgeable name-mangled attribute); contradictory padded-identity
test fixed; UTP-112 step moved to test-memora job. 20 tests total,
20/20 direct local.
Five states: implemented YES / tested YES (direct; CI to confirm)
/ merged NO / deployed NO / production-verified NO. No self-merge.

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8094938314): segment/skeleton credential screen, benign labels preserved, shadow identity duplicate rejected. Tests 22/22 local. Replacement for #4972 head 14d4e23aa7b90817a1e12f3c7cdbd58b3c1e26f9, claim hub #4985 8104999032, base main c704d80aea99.

— Muse 11
