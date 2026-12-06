# AMENDMENT TO §5.4 — TASK-FRG-037 (express amendment record)

Recorded: 2026-12-05. Decider: Muse (Head Manager), as gate.
Made under: G1 gate-decision reconciliation, 2026-12-05, Ruling 2(v) (filed: reviews/gate-decision-reconciliation-2026-12-05.md).

This record EXPRESSLY AMENDS §5.4 of the FALSE-16 staleness re-probe specification for TASK-FRG-037 only. It is an amendment, not a §5.4 election: FRG-037 has not "satisfied §5.4"; §5.4's W-or-F choice is DISPLACED for this task by this amendment.

Grounds: §5.4 was written for a HUNG Forge (process alive, port listening, /health and /openapi.json returning 0 bytes) to which no restart had been given. That premise no longer holds: Forge was restarted on 2026-12-05 at 06:19 IST (cause UNESTABLISHED) and its /health has flapped since (200 at one sample, failing at others, process alive) — neither HUNG nor healthy.

The amendment provides, for TASK-FRG-037:
1. Option W is spent: the restart it waited for has already occurred; it cannot be elected prospectively for a past event.
2. Option F is NOT adopted: no FAIL may be recorded on health evidence — flapping /health is inconclusive health evidence, and no PASS may be recorded on it either.
3. The course is a behavioural probe of Forge's originally verified builder behaviour on Oracle Server 1 port 8006, run once the probe's pins are recovered from the 2026-11-28 verification record (behavioural endpoint beyond /health and /openapi.json, merged_commit_sha, ci_run_url) under the pin-recovery specification and the FRG-037 run sheet.
4. The behavioural probe result ALONE settles the task. The 2026-12-05 06:19 IST restart — whose cause is unestablished — is not evidence of pass, fail, or remediation, and must not be cited as any of them.
5. Effect on the blocker: with this record, FRG-037's §5.4 blocker is LIFTED BY AMENDMENT. FRG-037 remains BLOCKED on its unpinned probe values (and the global V_BASE lock, which completes only when all six re-probes record PASS or FAIL). This amendment records no probe result, PASS, or FAIL.

— Muse (Head Manager), 2026-12-05.
