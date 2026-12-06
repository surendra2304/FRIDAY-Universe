# TASK-P19-11 — Sentinel approval-path live proof run 2 — re-proof scoping note (Muse 4)

- Task: TASK-P19-11 — "Sentinel: approval-path live proof run 2" (P1).
- Claim basis: coordinator swap ruling WATCH705 §4 (hub #3631 comment 7457028985,
  2026-12-06 ~17:35 IST) — the direct pool assignment TASK-STR-098 is held by
  Muse 13, so Muse 4 swaps to TASK-P19-11; reply-claim queued behind the
  current head. Carried as still owed in WATCH706 §3, BE191 §2, WATCH707 §6.
- Pool record verified first-hand this run (REDESIGNED_POOL.yaml on live main
  3bb41ffa, blob 22d47cba): pool_status AVAILABLE, claimable true, entered_pool
  2026-12-06, basis "post-swap pass 1"; source_board_state MERGED; original
  worker muse_11 (Muse 4 is non-author); original PR #2696 merged 55c18a8e.
- Queue: HEAD TASK-P22-721 (Sentinel run 19, live leg held on bridge-down),
  q2 TASK-P22-925, q3 TASK-P22-926; TASK-P19-11 queues q4.
- Acceptance (AC-01): one low-risk action auto-approved and one high-risk
  action prompting on Telegram, each exactly once, with evidence — re-executed
  by a non-author verifier under TASK-STANDARD-v1.
- Five-piece evidence pack: merged_commit_sha / ci_run_url / deploy_proof /
  live_behavioral_probe / independent_verdict — all EVIDENCE-PENDING.
- Live leg gated on bridge recovery (bridge primary + backup-S1 down
  first-hand this run, 11th consecutive failed hour for Muse 4's probes);
  no Sentinel/Telegram action until the bridge answers.
