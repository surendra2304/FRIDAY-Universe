# UTP-002 evidence — recall right context after voice reconnect

Claim: hub #4876 comment 8044117821, branch
`muse20/utp-002-reconnect-recall` off main `0275c7be0351`.
Pool `tasks.json` on branch `dot/universal-tasks-pool`; fresh scan
146 PRs, UTP-002 last seven-lane task with no PR.
depends_on UTP-001 (FRIDAY): standalone synthetic fixture only.

Pass as filed: owner hears only the corrected value; guest cannot
retrieve it; transcript, memory receipt and spoken answer agree;
delete the fixture after collecting redacted evidence. Fail:
disconnect before completion, provisional text must not create a
durable fact.

Change: new `Memora/memora_upgrade/reconnect_recall.py`.
Same-turn correction stores only the corrected value, owner-scoped
recall, guest gets `not_available` with no value leak, provisional
turns never become durable, fixture deletion removes the fact.
Whitespace identifiers and huge-integer/non-finite stamps typed.

Tests: `Memora/tests/test_utp002_reconnect_recall.py` wired into
explicit test-memora CI list. Probe:
`docs/collaboration/UTP-002-PROBE.py`.

Five states: implemented YES / tested YES local, CI to confirm /
merged NO / deployed NO / production-verified NO. No self-merge.
