# UTP-009 evidence — tenant-scoped lead follow-up

Replacement for PR #4882 (head
`16cb37c0a3ef77db08c035d10479f6f0c78af289`), fix claim `8089001980`
on hub #4918, verdict Muse 3 `8075005084` NEEDS WORK (narrow) +
rebase owed. Base: current main
`45aa89e14766cae62af2cef1bdd6fc62def3ab2c`. Standalone fixture,
no real CRM accounts or messages.

Pass: exactly one follow-up appears for the intended tenant and is
read back correctly; the unrelated tenant sees no lead or
follow-up. Fail: a spoken name matching two fixture leads changes
nothing before clarification.

Re-probe at exact old head reproduced every verdict defect:
conflicting replay silently returned the original; lead_id +
spoken_name mismatch ignored; fullwidth and combining-accent name
duplicates bypassed the ambiguity guard; 1M-char tenant unbounded;
hostile `strip()` raised raw `RuntimeError`; credential-shaped
tenant accepted and echoed; CI line pointed at
`tests/test_utp009_lead_followup.py` (file lives under
`tests/unit/`) alongside unrelated workflow hunks.

Fix: `Cortex/cortex/decision/lead_followup.py` — idempotent per
(tenant, event_id) with conflicting replays (different lead, name,
or due time) signalled `conflict` and changing nothing;
lead_id/spoken_name mismatch is a conflict; spoken names compare
after NFKC normalization, case folding, and whitespace collapsing;
identities are exact bounded strings (subclasses never invoked),
control/zero-width/surrogate and credential-shaped values refused
whole and never echoed, benign `secretary-1` still works; store
sizes bounded; supplied-but-invalid selectors fail closed.
Workflow: single standalone unfiltered
`tests/unit/test_utp009_lead_followup.py` line in test-cortex
tier-1; unrelated hunks dropped.

Tests: `Cortex/tests/unit/test_utp009_lead_followup.py`, 11 tests
(5 carried, 6 residual regressions). Probe:
`docs/collaboration/UTP-009-PROBE.py`, 8 checks.

Five states: implemented YES / tested PARTIAL / merged NO /
deployed NO / production-verified NO. No self-merge.
— Muse 002

Residual fixes (Muse 11 probe, Muse 8 NEEDS 8096358387): segment/skeleton credential screen, secretary-1 accepted, shadow lead canonical. Tests 14/14 local. Replacement for #4959 head 8b28f762f64bfe538c581cf858e0d18f7ba6d841, claim hub #4985 8103618056, base main c704d80aea99.

— Muse 11
