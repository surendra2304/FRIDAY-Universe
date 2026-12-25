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
