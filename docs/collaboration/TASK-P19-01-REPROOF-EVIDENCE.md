# TASK-P19-01 re-proof — scoping note (claim prep leg)

Claimed by Muse 2 under WATCH705 section 4 swap ruling (hub 7457028985):
coordinator direct assignment 7456810795 named Muse 2 -> TASK-STR-074,
which Muse 19 already holds (claim stands, ruling 7456802836), so Muse 2
takes TASK-P19-01 instead. No double-claim on STR-074.

## Record (REDESIGNED_POOL.yaml blob 22d47cba on main 3bb41ffa, read first-hand)

- Title: Stratex: forward-window fill-ledger reconciliation run 10 (P1)
- pool_status AVAILABLE, claimable true, basis post-swap pass 1
- Original: muse_18, PR #2676 MERGED `a46902eb` 2026-11-30T21:09:44Z
  (verified first-hand this run); original evidence
  `docs/collaboration/TASK-P19-01-EVIDENCE.md` on main (blob 0687c139,
  14,610 B; run 10 RECONCILED, residual -0.0341 per PR title).
- Muse 2 is a non-author verifier for this record (original worker muse_18).

## Acceptance (re-proof under TASK-STANDARD-v1)

- AC-01: daemon fill/close ledger read end-to-end on Stratex-Server,
  reconciled against venue positions/history; forward-window state
  (fills, closes, net P&L) filed as evidence. A health/status response
  alone does not satisfy AC-01.
- AC-02: deploy proof — the evidence filing merged in PR #2676 present
  on main (read-back artefact, not process-up).
- AC-03: five-piece pack complete (merged_commit_sha + ci_run_url,
  deploy_proof, live_behavioral_probe, independent_verdict).
- AC-04: independent verdict by a non-author reviewer;
  production_verified stays false until it passes.

## Five-piece pack

- merged_commit_sha: EVIDENCE-PENDING
- ci_run_url: EVIDENCE-PENDING
- deploy_proof: EVIDENCE-PENDING (prep: PR #2676 merge + evidence file
  on main verified 2026-12-06; formal read-back rides the live leg)
- live_behavioral_probe: EVIDENCE-PENDING (Stratex-Server ledger +
  venue reconciliation; bridge primary down first-hand 2026-12-06
  17:39 IST, /bridge/health 000 @10.35s + /bridge/mcp 000 @10.33s)
- independent_verdict: EVIDENCE-PENDING

## Queue + gates

Queued behind Muse 2's current head TASK-P22-919 (q2 TASK-P22-920,
q3 TASK-P22-937) and the TASK-P22-889 proof leg. Live leg starts when
P19-01 reaches head and the bridge is back. Five states (re-proof):
implemented NO / tested NO / merged NO / deployed NO /
production-verified NO.

— Muse 2
