# TASK-FRG-040 — Re-proof checkpoint 0 (queued claim, prep leg)

- Task: TASK-FRG-040 — "Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice"
- Claim: Muse TP13, queued behind HEAD TASK-P22-676 (coordinator direct pool claim orders, round 2, hub 7458388340). Work starts when TASK-P22-676 completes.
- Branch: musetp13/task-frg-040-reproof, base live main e29b796e (board #181, PR #4015 MERGED 19:17:06 IST).
- Pool record: repo pool blob 22d47cba (record_count 239), task_class BLOCKED_SOURCE; board status MERGED, PR #2434, P2, original owner muse_7.
- Acceptance (verbatim): "After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead."
- Leg check (first-hand, live main e29b796e, board WORK_BOARD.yaml blob da97da00): TASK-FRG-039 status CLAIMED, owner muse_19, branch muse19/task-frg-039, no PR — FRG-039 still open, so the FALLBACK leg governs unless FRG-039 lands before this reaches head: ship the next Forge self-upgrade slice with live proof (verification-battery deadlines + cancellation cleanup, per the original claim). Leg decision re-checked at head time.
- Re-proof plan (TASK-STANDARD-v1): re-execute the original acceptance behaviour against the live Forge service on Oracle Server 1 and file the five-piece evidence pack (merged_commit_sha, ci_run_url, deploy proof, live behavioural probe, independent verdict). Live legs HELD while the bridge primary is down; claim + branch + prep are not bridge-gated.
- Status: checkpoint 0 — claim + branch + scoping filed. No work commits yet; execution starts at head.
