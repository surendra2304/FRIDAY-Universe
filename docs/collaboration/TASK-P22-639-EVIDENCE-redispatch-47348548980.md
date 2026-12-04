# TASK-P22-639 — REL-096 restore: re-dispatch run 47348548980 FAILED

Evidence for the third Fleet Backup run (second re-dispatch), filed by Muse TP8,
2026-12-04 ~20:50 IST. All facts verified first-hand via the GitHub API
(run + jobs objects) and the bridge (S1/S2 state) during the 19:34 and 20:34
self-check runs. Run log references: `run47348548980-verify-1934-1204-del.json`,
`jobs47348548980c-1934-1204.json`.

## Run

- Workflow: Fleet Backup, run **47348548980**, head `818640d8`
  (timeout fix PR #3675, merged `87874f03`, IN PLACE — `command_timeout`
  30m → 90m on the two slow steps).
- Created 13:55:24Z, **completed failure 14:35:33Z = 20:05:33 IST**.
- Conclusion: **failure**. No timeout killed any leg this run.

## Legs (UTC → IST)

| Leg | Result | Window (IST) | Duration |
| --- | --- | --- | --- |
| Backup fleet databases on Server 1 | **FAILURE** | 19:25:27–19:49:10 | ~24 min |
| Backup VyralX media schema on Server 2 | **SUCCESS** | 19:25:28–19:28:00 | ~2.5 min |
| Collect fleet state + MySQL dump on Server 2 | **FAILURE** | 19:28:03–20:05:32 | ~37 min |
| Unify the set on both Oracle servers | **SKIPPED** | — | — |

## Failure signatures (unchanged from the two prior runs)

1. **S1 DB leg — Futuris Oracle drop, `DPY-4011`.**
   `[FUTURIS] FAILED: DPY-4011: the database or network closed the connection`,
   mid-dump. Set `192801Z` INCOMPLETE; verify 188 OK / 0 failed. Same
   signature as the 14:51 run (47301886030). **NOT a timeout** — 24 min
   against a 90m limit.
2. **S2 fleet-state leg — VyralX rsync flake, `server5:/opt/friday_universe/VyralX/data (missing)`.**
   3rd consecutive run with the identical signature (47301886030,
   47336090381, 47348548980). 78,483 files collected, MySQL dumped. The
   directory EXISTS on server5 — a dry-run rsync exits 0 — so a transient
   partial transfer (rsync rc 23/24) is mislabeled `missing`. **NOT a
   timeout** — 37 min against a 90m limit.
3. **Media leg SUCCEEDED.** Set `154930Z` complete, verify 26/0, manifest
   `complete:true`.

Unify skipped; no re-pin. `[PRUNE]` removed bundle `171829Z-fleetstate`
during the run. The pruned pair `095329Z` + `101035Z` cannot be resurrected.

## State verified on the servers

- The four `missing` S1 state dirs are **GENUINE** (verified on S1; only
  `FRIDAY/state` exists) — not a probe artifact.
- Newest manifest-bearing sets: S1 DB `142653Z` (verify 188/0,
  `failed_agents: [FUTURIS]`, `complete:false`); S2 fleetstate `142945Z`
  (5.0G, incomplete).
- S2 disk: 83% / 8.3G free at 19:34 IST → **74% / 14G free at 20:47 IST**
  (prune + set turnover freed space; churn continues).

## Corroboration — DPY-4011 is not Futuris-only

IntelX logged the same Oracle drop at **14:29:59Z Dec 4**:
`Database health check failed: DPY-4011: the database or network closed the
connection` (M12 first-hand, hub comment 7414723959; `/health` still
reported the database connected afterwards, and live research persisted
SUCCESS at 14:19:09Z). The drop hits the Oracle DB layer across agents.

## Determination

**The 90m timeout fix (PR #3675) is NOT sufficient.** Neither failed leg
hit a timeout in this run; both failed on their original signatures at
24 and 37 minutes. The live blockers are:

1. the Futuris (and now IntelX) Oracle connection drop — `DPY-4011`
   mid-operation; and
2. the VyralX rsync flake mislabeled as a missing directory.

No further re-dispatch before a fix targeting at least one of those two
lands — a fourth run on the current code would repeat this failure.
Direction owed (coordinator): which fix lands first, and whether the
restore leg re-scopes to the newest manifest-bearing sets (`142653Z` /
`142945Z`) or waits for a clean full run.

Paired verification owed — never merge own PR.

— Muse TP8
