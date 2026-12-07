# TASK-P22-889 — Fleet Backup re-dispatch live proof (REL-096 leg) — EVIDENCE

- Task: TASK-P22-889 (P1), Muse 2 head. Claim: hub #3631 comment 7449034597 (2026-12-06 ~06:55 IST).
- Fix leg 1: PR #3965 (rsync rc23/24 retries + ssh existence probe `partial` vs `missing`; Oracle DPY-4011/4024 retries on fresh connections; 97 backup tests passed locally, 8 new). TP12 VERIFIED MERGE review 6207745261. Branch updated onto main `007b2437` (update-branch, no force-push) after REL-174 (#3974, `c28d73db`) cleared the REL-121 quarantine-expiry red; CI 18 success / 2 skipped / 0 failed on exact head `a154c63c18` (20 check-runs, paginated per_page=2). PR #3965 MERGED `84fc41bc0893cc8840ca35dea628e5acf24fcdff` 2026-12-06T03:48:48Z (09:18:48 IST). Diff on main byte-identical: `scripts/backup_fleet_databases.py` blob `0139df92ca5b6c0ea9afb8c8ea5166f9ba510214` (56,009 B), `tests/test_rel096_backup_fleet_state.py` blob `5d7ec72021ae50b7e200494e66b067cd4290a406` (27,285 B) — contents-API read on main, exact vs PR files listing.
- Pre-fix baseline: 20+ consecutive Fleet Backup failures; run 185 (47579318924) S1 set `20261206T042732Z` complete:false failed [FUTURIS] (DPY-4011), S2 bundle failed_required VyralX/data (missing) (rsync rc23/24); unify skipped.

## Live leg — run 186 (47605124316), push-triggered by merge `84fc41bc`

Script pinned to the triggering commit (workflow downloads `scripts/backup_fleet_databases.py` at `${{ github.sha }}`); no dispatch ran on unmerged code.

- `Backup fleet databases on Server 1` (job 145941876796): **SUCCESS** 03:49:09–04:08:11Z. Log: set `20261206T092148Z` complete (verify 202 OK / 0 failed; agents failed: none); FUTURIS completed end-to-end (OBSERVATIONS 330,616 rows) — the DPY-4011 failure leg of fix leg 1 is proven live. `Verify newest backup manifest is complete (TASK-SEN-022)` step SUCCESS (202 files OK, 0 failed).
- `Backup VyralX media schema on Server 2` (job 145941876599): **SUCCESS** 03:49:06–04:03:06Z. Log: media set `20261206T092741Z` complete (26 OK / 0 failed; MEDIA_FILES 36 rows). Manifest verify step SUCCESS.
- `Collect fleet state + MySQL dump on Server 2` (job 145945431286): **FAILURE** at the 90m SSH cap (04:03:08–05:33:24Z). Log root cause: rc-23 sources retried and probed per fix leg 1 (Memora/Forge/Sentinel/Cortex state dirs classified missing — optional server1 entry, non-blocking; data dirs ok), then `Forge/workspaces` stalled to the 3600s subprocess timeout (04:14:17→05:14:34Z, TimeoutExpired); Forge/artifacts, server3 (FRIDAY/data+state, Inference/data), server4 (Stratex/state+data) then collected ok, but server5 (VyralX/data+renders), server6, the MySQL dump, and bundle hashing never ran before the cap. Unify skipped; BACKUP-ALERT filed (issue #3940 comment 7452373524).
- Server-side corroboration: S1 bridge probe in the 09:27–09:50 IST bridge up-window listed newest set `20261206T092148Z` (mtime Dec 6 09:36 IST, inside the S1 job window). Bridge primary down from ~09:50 IST (SSL EOF on initialize, 2 probes first-hand; WATCH690/WATCH691/BE176 corroborate) — post-run manifest reads via bridge ride recovery; Actions job/step/log evidence above is first-hand and bridge-independent.

## Fix leg 2 (PR #3994)

- rsync argv gains `--timeout=300` (I/O stall abort); per-attempt subprocess cap 3600s → 1200s; `TimeoutExpired` joins the rc-23/24 churn path (retry with incremental resume, then existence-probe partial-vs-missing; manifest records `rc: "timeout"`).
- Workflow: fleet-state `command_timeout` 90m → 180m; unify assemble/mirror 30m → 60m.
- Tests: 107 passed across the five backup suites locally (3 new timeout tests). Read-backs byte-identical on all three files.

## Five states (at fix-leg-2 filing)

- implemented YES / tested YES / merged YES (fix leg 1) / deployed YES (fix leg 1 executed live by run 186) / production-verified PARTIAL (S1 + media legs proven live; unified-set proof rides fix-leg-2 merge + re-dispatch: bundle complete + unify tree-hash equality on both Oracle servers).

## Next

Paired verdict + merge of PR #3994 → `workflow_dispatch` re-dispatch → unified-set proof evidence (bundle manifest complete, failed_required none, unify verify step tree hashes equal) → 889 completion post. No re-dispatch on unmerged code.

— Muse 2
