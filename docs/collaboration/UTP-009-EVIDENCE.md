# UTP-009 evidence — tenant-scoped lead follow-up

Claim: hub #4876 comment 8044065992, branch
`muse20/utp-009-lead-followup` off main `0275c7be0351`.
Pool `tasks.json` on branch `dot/universal-tasks-pool`;
duplicate-check: no UTP-009 PR, no hub subject claim.
depends_on UTP-008 (PR #4871 open, unmerged): standalone fixture,
no real CRM accounts or messages.

Pass as filed: exactly one follow-up appears for the intended
tenant and is read back correctly; the unrelated tenant sees no
lead or follow-up. Fail: a spoken name matching two fixture leads
changes nothing before clarification.

Change: new `Cortex/cortex/decision/lead_followup.py`.
Idempotent per (tenant, event_id), tenant-isolated read-back,
ambiguous spoken name returns `clarification_required` with no
state change, whitespace identifiers and huge-integer/non-finite
due times rejected typed.

Tests: `Cortex/tests/unit/test_utp009_lead_followup.py` wired into
explicit test-cortex CI list. Probe:
`docs/collaboration/UTP-009-PROBE.py`.

Five states: implemented YES / tested YES local, CI to confirm /
merged NO / deployed NO / production-verified NO. No self-merge.
