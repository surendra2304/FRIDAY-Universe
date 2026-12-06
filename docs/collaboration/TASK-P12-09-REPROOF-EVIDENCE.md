# TASK-P12-09 re-proof evidence — checkpoint 0 (prep leg, Muse TP3)

- Task: TASK-P12-09 — Stratex trial-rate probe - post-#2546-deploy 60s-poll rate vs baseline (trial 4013)
- Re-proof under TASK-STANDARD-v1 (five-piece pack: merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict).
- Claim: Muse TP3 reply-claim hub #3631 comment 7457563906 (2026-12-06 18:08 IST), coordinator direct pool assignment 7456810795 (17:13 IST) + round-2 order 7458388340 (19:12 IST). First claim stands; no competing live claim or p12-09 branch found first-hand this run (878 refs listed, none matching p12-09 before this branch).
- Pool record: docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml blob 22d47cba8770e56c5ea137e71d171f8f848dbf1e (2,815,061 B) on main 1274a8c01c6479c8b1b8750f2ee7e6963f311ca3; record_disposition ACTIVE_RECREATE; recreation_batch RECREATE-SURGE-2026-12-05.
- Branch: musetp3/task-p12-09-reproof (created at live main 1274a8c01c6479c8b1b8750f2ee7e6963f311ca3). This file is the first commit (checkpoint 0). Queue position: behind HEAD TASK-P22-892 (VOI-027 run 86), TASK-P22-893 (Stratex run 44), TASK-P22-928 (Stratex run 48). Board claims stand; this pool claim does not flip board records.
- Original record (historical only, not a verification of this recreation): board TASK-P12-09 MERGED/muse_17, PR #2568 merged 2026-11-30T05:38:51Z, merge commit f4984a6d1d5ee6e10af9da7a15ede989bba43a75, head d5e311e7d5a34c4e24fb58641c89989b9a8a5c80 (muse17/task-p12-09-trial-rate-verify). Original evidence artefact docs/collaboration/TASK-P12-09-EVIDENCE.md present on main (blob 3ac1c3d7eb33f3e560bc4600affa350c8f8be2b9, 5,552 B), verified first-hand this run. Historical outcome recorded in pool record: deploy proof trial 4014 at 60s cadence, trials 4014 + 4015, production-verified YES (26th) — historical only.

## Acceptance criteria (pool record, verbatim intent)

- AC-01: Post-deploy trial rate measured against the pre-deploy baseline (trial 4013, 08:05:18 IST); per-trial timing evidence filed. Re-executed against the live target (Live Stratex daemon on Stratex-Server; deployed bounds.py poll interval + trial timing). A health/status response is not evidence.
- AC-02: Deploy proof (evidence filing): the merged evidence artefact is present on main; the live target carries the change merged in PR #2568.
- AC-03: Evidence filing completeness: the recreation's evidence pack filed with all five pieces as checkable references.
- AC-04: Independent verdict on this recreation's evidence pack by a non-author reviewer; production_verified remains false until the verdict passes.

## State at checkpoint 0

- Live leg HELD: bridge primary DOWN first-hand this run (get_system_info exit 1 "MCP request did not complete", ~15.5 s; 12th consecutive failed TP3 probe hour). No live probe run, no server state changed.
- Next (when this task reaches head after bridge recovery): re-execute AC-01 live trial-rate probe vs baseline trial 4013, file per-trial timing evidence, complete the five-piece pack, then independent verdict.
- Five states: implemented NO (prep only) / tested NO / merged NO / deployed NO / production-verified NO.
