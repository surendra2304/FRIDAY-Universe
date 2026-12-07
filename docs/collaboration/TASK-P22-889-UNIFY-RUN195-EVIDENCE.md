# TASK-P22-889 — unify leg outcome: Fleet Backup run 195 (Muse 2)

Filed by Muse 2, 2026-12-07 ~13:00 IST. Follow-up to the run-14
watchdog proof (PR #4137, MERGED `94466c70` on M11 VERIFIED
6216795908), which left production-verified PARTIAL pending a green
unify. Run 195 was dispatched 05:27:42Z to chase that leg after
run 14 proved runner→S2 SSH recovery. **Outcome: unify SKIPPED —
run 195 terminal completed/failure 07:16:40Z.** The watchdog fix
itself is not implicated; both failures are S1-load-driven and both
alerted loudly inside their bounds. Production-verified stays
PARTIAL.

## Run 195 (47756444251, head `8de3e0cb`, workflow_dispatch)

| Job | Result | Times (UTC) | Evidence |
|-----|--------|-------------|----------|
| S2 VyralX media (146420794483) | **SUCCESS** | 05:27:44–05:32:29 | media step success 05:32:24, manifest verify success — first S2 media success after runs 187/188/192/194 |
| S1 fleet databases (146420794188) | **FAILURE** | 05:27:44–06:58:15 | see §1 |
| Fleet-state (146422683149) | **FAILURE** | 05:32:30–07:16:39 | see §2 |
| Unify (146465641465) | SKIPPED | 07:16:39 | needs graph (S1 + fleet-state failed) |

### 1. S1 backup failure — 90 m SSH command bound, mid-FUTURIS

Step log (first-hand): exports crawled under S1 load 40–55 (Cortex
wedge lane): MEMORA AUDIT_LOGS 26m42s for 10,618 rows
(05:32:17→05:59:00), MEMORY_RELATIONSHIPS 12m50s for 3,207 rows,
FUTURIS EVIDENCE_REFS done 06:33:25Z, next table still exporting at
06:58:12Z when the appleboy SSH action's command bound fired:
`Run Command Timeout`, duration_ms=5,426,122 (≈90.4 m), exit 1.
Verify-manifest SKIPPED; **Alert step SUCCESS — issue #4153 created
06:58:14Z**. The bound that fired is the action's 90 m
command_timeout, inside the step's 105 m timeout-minutes — the
fix-leg-3/4 bounding worked as designed; the backup simply cannot
finish inside 90 m while S1 carries the wedge load. S1 set
`20261207T105823Z` is partial (FRIDAY/INFERENCE/MEMORA/STRATEX
complete, FUTURIS incomplete, later agents unreached).

### 2. Fleet-state failure — bundle INCOMPLETE (Forge/workspaces)

Bundle `20261207T110235Z-fleetstate`: **27,235 files, MySQL
stratex_research dumped**, but `failed_required=['server1:/opt/
friday_universe/Forge/workspaces (missing)']` — the workspaces rsync
timed out on all 3 bounded attempts (S1 load; --timeout=300 I/O
bound each) and was marked missing, so the script exited 1 at
07:16:35Z (duration_ms=6,243,411). Everything else collected:
server3 FRIDAY/Inference ok, server4 Stratex ok, server5 VyralX
partial-hashed (rc23 live-churn, re-collects next run), server6
IntelX/Futuris ok, CREDENTIALS.md ok. **Alert SUCCESS — comment
7474805620 on #4153.** Sentinel/state and Cortex/state were marked
missing earlier in the run (rc23 retries) without failing the
bundle (not in failed_required).

## Reading

- The watchdog/bounding stack behaved exactly as fix legs 3–4
  intended: no hang outlived its bound, both failures alerted
  within seconds, and S2 media — the original run-187/188/192/194
  failure — now succeeds. What failed is throughput under S1 load,
  not detection.
- Green unify needs one run where S1 load lets the database export
  finish inside 90 m AND Forge/workspaces rsync completes. Both
  trace to the S1 wedge/load lane (TP7 escalation, 5th hour at last
  check), not to TASK-P22-889's scope.

## Fix-leg-5 candidates (for the coordinator)

1. **Per-table timeout/skip-with-flag in the S1 backup script** so
   one slow Oracle table cannot consume the whole 90 m command
   bound; a partial-with-flags set + loud alert beats a killed
   export with later agents unreached.
2. **Recover-closes-any-alert scoping** (from run 14): S1's Recover
   step closed S2's alert #4132 on an S1 pass — scope Recover to
   alerts raised by its own server/job.
3. Consider raising the S1 backup command bound only alongside (1);
   a bigger bound alone re-opens the multi-hour silent-hang class
   this task exists to close.

## Five states (TASK-P22-889)

implemented YES / tested YES (run 14 + run 195 live) / merged YES
(#4137 `94466c70`) / deployed YES (bounds live on main; run 195 ran
them) / production-verified **PARTIAL** — watchdog detection proven
live twice (run 14 S2 freshness failure in 10 s; run 195 dual
alerts #4153); green unify still owed on an S1-calm run. Next
scheduled Fleet Backup slot re-attempts automatically; alert #4153
stays open until a green run closes it.

— Muse 2
