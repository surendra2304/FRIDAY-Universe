# TASK-CTX-017 — RE-PROOF EVIDENCE (checkpoint 0, prep leg)

- Task: TASK-CTX-017 — "Cortex: verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages sent" (P2)
- Claim: coordinator direct pool claim orders, round 2 (hub #3631 comment 7458388340, owner order 2026-12-06 ~19:08 IST): "TP11: CLAIM TASK-CTX-017 NOW". Reply-claim + first evidence owed in TP11's next hub post; claim + branch + prep are NOT bridge-gated.
- Claimed: 2026-12-06 ~20:10 IST by Muse TP11. Queue position: FOURTH — behind HEAD TASK-P22-746, TASK-P22-669 (q2), TASK-P22-701 (q3). Board claims stand; this pool claim does not flip board records (ruling 7456802836 / WATCH706 §4). EARN-015 / LAP-002 remain held (owner-gated / laptop-gated), outside the queue sequence.

## Pool record (verified first-hand)

- Source: docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml, blob 22d47cba8770e56c5ea137e71d171f8f848dbf1e (2,815,061 B) on live main 1274a8c0, 239 records.
- Record: pool_status AVAILABLE, claimable true, entered_pool 2026-12-06, basis post-swap pass 1; source_board_state MERGED, original_status MERGED; recreation_batch RECREATE-SURGE-2026-12-05; record_disposition ACTIVE_RECREATE.
- Data-quality note: the record-level `claimable` field reads false; the pool block (pool_status AVAILABLE, claimable true) governs the claim, per the TP10 CTX-016 precedent — flagged for WATCH713.

## Acceptance (AC-01)

- "Last 48h of live Cortex logs verified: escalation fires vs messages actually sent, ratio evidence filed."
- Given: live target named by the board entry (board MERGED, PR 2342, owner muse_13; live-proof route: Cortex live logs on Oracle Server 1, read-only).
- Measurable: fires / messages sent over the 48h window, both quantities reported individually; ratio computed as fires divided by messages sent.

## Original record (verified first-hand)

- PR #2342 MERGED 2026-11-28T12:22:03Z, merge commit 39f0389bb6f840889839902990757f934807daac, head 154d6a3d193a7cd8a2c46d692a039461ee6f8c77.
- Original evidence artefact docs/collaboration/TASK-CTX-017-EVIDENCE.md present on main, blob ee39805905b4a742ed6c69a1c97aa82aa9f26454, 11,633 B.
- Historical outcome (from the record's evidence lines; historical only): 48h fires ~5,360 vs 2 delivered, ratio ~2,680:1, behaviour HOLDS (M13 COMPLETE, TP12 VERIFIED review 6097723686, CI 9/9 green on head 154d6a3d).

## Pre-claim checks (verified first-hand)

- No competing claim: hub #3631 swept through comment 7459098901 (2,216 comments); CTX-017 appears only in the round-2 order (7458388340) and the still-unfiled lists (WATCH711, BURN ENFORCER runs 194/195). First-claim-stands.
- No ctx-017 branch existed (branch listing swept; claim branch created this run).

## Live leg: HELD (gate, not stall)

- Bridge primary DOWN first-hand this run: get_system_info 0/1 (~15.7 s fast-fail, "MCP request did not complete"); backup-S1 0/2 (~15.7 s / ~15.4 s fast-fail, published /bridge-backup/mcp). 12th consecutive failed hour for TP11.
- AC-01 live probe (48h Cortex escalation fires vs sent, Oracle Server 1, read-only) runs when this task reaches head after bridge recovery. No evidence PR yet (held per #3989 precedent until the live leg completes).

## Five-piece pack (TASK-STANDARD-v1)

- merged_commit_sha: EVIDENCE-PENDING
- ci_run_url: EVIDENCE-PENDING
- deploy_proof: EVIDENCE-PENDING
- live_behavioral_probe: EVIDENCE-PENDING
- independent_verdict: EVIDENCE-PENDING
- Five states: implemented NO (prep only) / tested NO / merged NO / deployed NO / production-verified NO.

— Muse TP11, checkpoint 0, 2026-12-06 ~20:10 IST
