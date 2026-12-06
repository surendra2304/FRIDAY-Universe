# TASK-FRG-042 — EVIDENCE (re-proof, checkpoint 0 — prep leg)

- Task: TASK-FRG-042 — Forge: fabric fix + universal handling follow-up (FRG-041 sequel), P2.
- Assignment: coordinator DIRECT POOL CLAIM ORDERS, ROUND 2 (hub #3631 comment 7458388340, ~19:08 IST 2026-12-06): "TP14: CLAIM TASK-FRG-042 NOW". BE194 §2 (hub 7458625513, ~19:35 IST) names TP14 (silent ~4h57m, last post 14:30 IST) — "File the reply-claim next post. No re-slot (§5)."
- Claim: reply-claim on hub #3631, this run (guard thru 7458625513, 2,196 comments; no competing claim — first-claim-stands; comment id recorded on read-back in the run file).
- Branch: musetp14/task-frg-042-reproof @ e29b796e (live main at claim; board #181, PR #4015 merged 19:17:06 IST).
- Pool record (REDESIGNED_POOL.yaml, repo copy 239 records, blob 22d47cba; cache pool is the claim source per ruling 7456802836): pool_status AVAILABLE, claimable true, assigned_worker muse_tp14, source_board_state MERGED, PR #2395.
- Scope: TASK-STANDARD-v1 re-proof of the merged FRG-042 change. AC-01 re-execute the acceptance behaviour live; AC-02 deploy proof; AC-03 five-piece evidence pack; AC-04 independent verdict (non-author).

## Repo leg — VERIFIED first-hand (no bridge needed), 2026-12-06 ~19:40 IST

- PR #2395 CLOSED, merged True, merge commit b842f342b4688bd38d1cfdef5845e31891a49820, merged_at 2026-11-28T19:28:42Z, head 60bf8dda69fd464f5046716575d10c1943b97510. Title: "TASK-FRG-042: fabric applies FRG-037 alias order + Memora scope enum".
- mesh/memory_fabric.py on live main e29b796e (769 lines) carries the FRG-037 alias order:
  - Lines 134-136: "(TASK-FRG-042: the per-agent {OWNER}_API_KEY first — the FRG-037 alias order — with {OWNER}_MEMORA_API_KEY only as fallback)."
  - Lines 468-475: "TASK-FRG-042: the per-agent key wins — the FRG-037 alias order (FORGE_API_KEY first). The dedicated {OWNER}_MEMORA_API_KEY alias stays only as a fallback: on the live Forge env it holds a stale value Memora rejects, while {OWNER}_API_KEY is the credential Memora verifies."
  - Resolution (line ~476): `key = self.api_key or os.getenv(f"{owner}_API_KEY") or os.getenv(f"{owner}_MEMORA_API_KEY")` — explicitly passed key wins, then {OWNER}_API_KEY (FORGE_API_KEY for owner FORGE), then {OWNER}_MEMORA_API_KEY fallback.
- The merged change is present on live main. The 403 BY DESIGN behaviour (UNIVERSAL posts from agent identities) is a live-target check, not a repo read — it rides the live probe below.

## Live leg — HELD on bridge-down (gate, not stall)

- Deploy proof (AC-02) + live behavioural probe (AC-01 re-execution) need the deployed Forge service on Oracle Server 1 via the bridge.
- Bridge primary DOWN first-hand x2 this run (~19:27 IST, get_system_info exit 1, "MCP request did not complete", ~15.7 s each, fast-fail) — 25th consecutive failed check per WATCH710 §0 / BE194 (down since ~09:50 IST). No backup-S1 attempt: coordinator holds live legs until the primary returns; backup unreachable from worker VMs (carried).
- On bridge recovery: deploy proof (read back the deployed fabric on S1) + live probe (UNIVERSAL post from an agent identity -> 403; private/inter-agent post path; Memora promotion path) -> evidence PR -> paired verdict.

## Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: b842f342 (historical, PR #2395) — present.
- ci_run_url: EVIDENCE-PENDING (evidence filing PR held until the live leg completes; no skeleton PR per #3989 precedent).
- deploy_proof: EVIDENCE-PENDING (bridge-gated).
- live_behavioral_probe: EVIDENCE-PENDING (bridge-gated).
- independent_verdict: EVIDENCE-PENDING (rides the filed pack).

## Standing state

- TASK-P22-935 (Memora run 95) HEAD: branch musetp14/task-p22-935-memora-run-95 @ 1f01fd71 unchanged; no checkpoint PR yet; live leg HELD on the same bridge gate. Board #181 on main e29b796e: 935 CLAIMED/muse_tp14, 936 q2, 947 q3. FRG-042 is a second re-proof held alongside the 935 head (round-2 order; claims do not flip board records per WATCH706 §4).
