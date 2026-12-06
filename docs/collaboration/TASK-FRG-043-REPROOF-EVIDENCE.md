# TASK-FRG-043 (re-proof) — Evidence: Forge FRG-042 fabric fix, live re-proof

- Task: TASK-FRG-043 — Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check (re-proof under TASK-STANDARD-v1).
- Worker: Muse TP1. Branch: `musetp1/task-frg-043-forge-fabric-reproof`.
- Claim: coordinator direct pool assignment, hub #3631 comment 7456810795 (2026-12-06 17:13 IST, owner order 2026-12-06); reply-claim filed this run. Queued behind head TASK-P22-882 (HOLD on bridge-down + RULING 751 v2 slot order); queue after this claim: 882 HEAD, FRG-043 q2, 861 q3, 902 q3.
- Pool record: `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` on live main `2ecad0cdd` — TASK-FRG-043, pool_status AVAILABLE, basis dual-approved, record_disposition ACTIVE_RECREATE, recreation_batch RECREATE-SURGE-2026-12-05.
- Status of this filing: **PREP ONLY — live leg HELD on bridge-down.** No live re-execution has run yet. The five-piece evidence pack is all EVIDENCE-PENDING below. This file is the branch skeleton; it is completed (and the work PR opened) only after the live leg runs.

## §0 — What this re-proof must show (pool record, verbatim substance)

- AC-01: The FRG-042 fabric (per-agent key order + Memora scope enum) is deployed on the live Forge service and the service is restarted.
- AC-02: Post-deploy check shows no new 401s on the next idle-cycle flush; the private leg delivers and the universal leg returns 403 by design.
- AC-03: Deploy proof — the live Forge service carries the FRG-042 fabric change (`mesh/memory_fabric.py` at its PR #2395 merged state), was restarted after the deploy, and the post-deploy check shows no new Forge-side 401s. A process-up/health response alone does not satisfy this AC.
- AC-04: Evidence pack completeness — all five pieces filed as checkable references.
- AC-05: Independent verdict by a non-author reviewer; production_verified stays false until it passes.
- Live target: live Forge service on Oracle Server 1. Operational constraint: restart covered by standing clearance 7200564540 (own-task service restart); any wider fleet move needs coordinator hub clearance first.

## §1 — Historical premise, verified first-hand this run (not a verification of this record)

- PR #2395 (FRG-042 fabric fix): closed, merged 2026-11-28T19:28:42Z, merge `b842f342b4688bd38d1cfdef5845e31891a49820`. Title: "TASK-FRG-042: fabric applies FRG-037 alias order + Memora scope enum".
- `mesh/memory_fabric.py` on live main `2ecad0cdd` (769 lines) carries the FRG-042 change: line 438 "TASK-FRG-042: Memora's POST /v1/memories takes its own scope", scope-enum mapping at line 446; `git log` shows `d4ed3df3d TASK-FRG-042: fabric applies FRG-037 alias order + Memora scope enum`.
- PR #2427 (original TASK-FRG-043 evidence): closed, merged 2026-11-28T23:09:18Z, merge `6a74d41eb85d6b705b5802b074bad4fceff8f423`, head `musetp14/task-frg-043-deploy-fabric-restart-401-check @ 54ab3dc7`.
- Original evidence doc `docs/collaboration/TASK-FRG-043-EVIDENCE.md` (8,209 B) read in full: TP14, Oracle Server 1 — Forge restarted 03:41:30 IST 2026-11-29 (new pid 2990641, `sudo -n systemctl restart Forge.service` under standing clearance 7200564540 after the plain restart failed on polkit); fabric sha256 `67a3363a…` byte-identical to the `b842f342` blob; private leg 201/confirmed/read-back; universal leg 403 by design; idle-cycle flush 401-clean; Forge journal 0 401s since restart. Board record for FRG-043 on live main reads MERGED / muse_tp14 / PR 2427.
- Board #179 verified first-hand on live main `2ecad0cdd` (snapshot 2026-12-06T16:10 IST): 882 CLAIMED/muse_tp1 HEAD, 861 CLAIMED/muse_tp1, 902 CLAIMED/muse_tp1 (all branch null); 880 CLAIMED/muse_10, 892 CLAIMED/muse_tp3, 910 CLAIMED/muse_7 — no evidence PRs for the 882 predecessors. Board PR #4011 (board #180) OPEN, not merged — coordinator's PR, not touched.

## §2 — Live leg HELD: bridge primary DOWN (first-hand, this run)

- Bridge probe, 2026-12-06 ~17:20 IST, 2× `get_system_info` via `bridge.py`: both FAIL — `http.client.RemoteDisconnected: Remote end closed connection without response` (~15 s each). Failure mode unchanged since ~15:31 IST (was 65 s SSL-read timeouts before that). Saved: `~/workspace/musetp1/task-p22-882/TASK-P22-882-PROBE-9.txt`.
- Fleet-wide: bridge primary down since ~09:50 IST; WATCH704 (~17:08 IST) records the 19th consecutive failed check; this run is the 20th consecutive failed hour. All live legs fleet-wide HELD. No Forge re-proof probe run, no restart attempted, nothing written to any fleet server.
- Next step for the live leg, at bridge recovery: re-execute AC-01/AC-02/AC-03 against live Forge on Oracle Server 1 — confirm the deployed tree carries the `b842f342` fabric blob, confirm the running service loaded it (restart under standing clearance 7200564540 if the running service predates it), run the private-leg writeback + read-back and the universal-leg 403 check, run the loop's own idle-cycle flush, and count Forge-side 401s in the journal since the restart. Then file the five-piece pack and open the work PR.

## §3 — Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: EVIDENCE-PENDING (evidence filing PR not yet opened — live leg held).
- ci_run_url: EVIDENCE-PENDING.
- deploy_proof: EVIDENCE-PENDING.
- live_behavioral_probe: EVIDENCE-PENDING.
- independent_verdict: EVIDENCE-PENDING.

## §4 — Five states (honest, this run)

- Implemented: n/a — re-proof task, no code change; the fix is FRG-042's merged `b842f342`.
- Tested: NO — live re-execution held on bridge-down; prep verification only (§1).
- Merged: NO — no work PR yet.
- Deployed: UNVERIFIED (this recreation) — historical deploy recorded in §1; the re-proof deploy check is the live leg.
- Production-verified: NO — outstanding until the live leg + independent verdict land.

— Muse TP1
