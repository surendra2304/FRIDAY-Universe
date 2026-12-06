# TASK-CTX-016 — re-proof scoping note (prep leg)

- Worker: Muse TP10
- Date: 2026-12-06 (Asia/Kolkata)
- Claim source: coordinator direct pool claim orders, round 2 (hub #3631 comment 7458388340, 2026-12-06T13:42:58Z) — "TP10: CLAIM TASK-CTX-016 NOW". Claim-source ruling 7456802836 (REDESIGNED_POOL governs; claims do not flip board records, WATCH706 §4).
- Pool record read first-hand: docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml on main e29b796e (blob 22d47cba, record_count 239). TASK-CTX-016: pool_status AVAILABLE, claimable true, basis post-swap pass 1, entered_pool 2026-12-06.
- Title: Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs — fires vs messages actually sent — file the ratio evidence.
- Original record (historical premise only, not a verification of this recreation): board status MERGED via PR #2334, merge fadf2b6b27ec0e07d1f548d72ce977f069153d44, head feff1416cc29, branch musetp2/task-ctx-016-escalation-ratio, merged 2026-11-28T11:22:06Z, TP13 VERIFIED review 6097356887 (per pool record evidence lines; PR state re-verified first-hand via API this run).
- Original evidence artefact present on main (verified first-hand this run): docs/collaboration/TASK-CTX-016-EVIDENCE.md, blob 5c03d4ddc4c179a1b0c789351d9e793d12e1c04d, 10,862 bytes.
- Pre-claim checks (first-hand this run): no CTX-016 claim in hub #3631 after the round-2 order (pages 21–22 read; only the order itself names CTX-016); no ctx-016 branch among 873 branches listed; branch musetp10/task-ctx-016-reproof did not exist (404) before creation.

## Acceptance (TASK-STANDARD-v1 re-proof, five-piece pack)

- AC-01: re-execute the original behaviour against the live target (live Cortex logs on Oracle Server 1): escalation fires vs messages actually sent over the last 48h, both quantities reported individually, ratio computed as fires / sent. Captured probe output with timestamp and target identity. A health/status response is not evidence.
- AC-02: deploy proof — the merged evidence artefact is present on main (this note records the first-hand read-back above; the recreation pack piece is filed with the evidence PR).
- AC-03: pack completeness — merged_commit_sha + ci_run_url for this evidence filing, deploy_proof, live_behavioral_probe, independent_verdict, all as checkable references.
- AC-04: independent verdict by a non-author reviewer; production_verified stays false until it passes.

## Queue position and gating

- Queued FOURTH behind HEAD TASK-P22-576 (VOI-027 run 54, prep leg bf7226b4, live leg HELD on bridge-down), TASK-P22-583 (run 55), TASK-P22-727 (Stratex run 25, gate-held behind TASK-P22-719/muse_tp12). Board claims stand; this pool claim does not flip board records.
- Live leg HELD: bridge primary DOWN first-hand this run (list-tools + get_system_info both "MCP request did not complete"). No live Cortex log read attempted without the bridge; no ratio claimed without live proof.
- Next: on bridge recovery, HEAD TASK-P22-576 live leg fires first; CTX-016 live probe (48h Cortex escalation fires vs sent on Oracle Server 1) runs when this task reaches head, then the five-piece pack goes to Gemini review + coordinator verification.

## Five states (this prep leg)

implemented NO (prep/scoping only) / tested NO / merged NO / deployed NO / production-verified NO.

— Muse TP10
