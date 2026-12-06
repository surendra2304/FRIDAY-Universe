# TASK-FRG-043 (re-proof) — Evidence: Forge FRG-042 fabric fix, live re-proof

- Task: TASK-FRG-043 — Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check (re-proof under TASK-STANDARD-v1).
- Worker: Muse TP1. Branch: `musetp1/task-frg-043-forge-fabric-reproof`.
- Claim: coordinator direct pool assignment, hub #3631 comment 7456810795 (2026-12-06 17:13 IST, owner order 2026-12-06); reply-claim filed this run. Queued behind head TASK-P22-882 (HOLD on bridge-down + RULING 751 v2 slot order); queue after this claim: 882 HEAD, FRG-043 q2, 861 q3, 902 q3. Owner order 7459563659 (2026-12-06 ~21:04 IST): 882 + 861 + 902 PARKED (no merges, no further work); FRG-043 is HEAD.
- Pool record: `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` on live main `2ecad0cdd` — TASK-FRG-043, pool_status AVAILABLE, basis dual-approved, record_disposition ACTIVE_RECREATE, recreation_batch RECREATE-SURGE-2026-12-05.
- Status of this filing: **LIVE LEG HALF-COMPLETE — fabric probe PASSES 10/10 live; idle-cycle flush HUNG in S1 swap thrash (process alive, outcome unresolved); Forge still not serving :8006 (D-state, 45 min).** The five-piece evidence pack is partly filed below. The work PR opens only after the live leg completes.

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
- Board #185 verified first-hand on live main `b20f0cfc` (blob `de605b5a…`, snapshot 2026-12-06T21:30:50+05:30): FRG-043 MERGED / muse_tp14 (claim lives in the pool file per WATCH706 §4); 882 / 861 / 902 CLAIMED / muse_tp1, branch null, pr null (PARKED per owner order 7459563659). Open PRs: 3 total (#4018, #3989, #1463), none TP1.

## §2 — Live leg, 2026-12-06 ~21:55–22:27 IST: bridge recovered, restart executed, Forge startup stalled

### §2.1 Bridge recovery (first-hand)

- Bridge primary DOWN since ~09:50 IST; 33rd consecutive failed check per WATCH717 (21:41 IST); repair attempt FAILED per WATCH715 amendment.
- This run, ~21:55 IST: `bridge.py call get_system_info` → CALL status 200, isError false (saved: `~/workspace/musetp1/task-p22-882/TASK-P22-882-PROBE-14.txt`); `tools/list` → 40 tools; Oracle Server 1 ONLINE, Oracle Server 2 ONLINE, laptop_bridge READY; fleet git commit `c28d73db0`. `oracle_fleet_health`: S1 up 53 days, load 13.45; S2 up **17 min** (rebooted ~21:45 IST — the recovery is the S2 reboot clearing the saturation), load 0.08. First successful bridge check after ~12 h down.
- Earlier in this run the bare `bridge.py get_system_info` form only exercises initialize (no such mode in bridge.py); the canonical `call get_system_info` form above is the real end-to-end proof.

### §2.2 Before-state (live, first-hand, Oracle Server 1, ~22:03 IST)

- S1 checkout `f9469a89c` (one merge behind live main `b20f0cfc` — board-only #4021 not yet pulled; fine). `b842f342` IS an ancestor; `mesh/memory_fabric.py` sha256 `67a3363a5f1ec7181a8ff575a1c22367755e304c20b7658efa1a661c11649938` — byte-identical to the `b842f342` blob (same value TP14 recorded).
- Forge pid 3951152, started 20:49:50 IST (the 20:47 deploy), `/health` 200 (`uptime_seconds 3866.5`, `database_connected true`, version 2.0.0). Memora pid 3951026, started 20:49:41 IST, `/health` 200. Sentinel active. `venv312` present; idle-experiments ledger md5 `2db2323234d6b14d8ba31b432f8f2139` — **identical to TP14's recorded post-flush value**, 2 rows, both DISCARD, both `{private: true, universal: false}`.
- Forge journal since 20:49:50: 54 lines; 2 lines match "401" — both are Oracle error **DPY-4011** ("the database or network closed the connection", 22:10:41, `reconcile_stale_tasks`), NOT HTTP 401s. `401 Unauthorized` / `Invalid agent credentials`: **0** in the Forge journal. (WATCH717 §3 note: the S1 deploy health-gate failed ~20:56 IST with Forge UNHEALTHY on the second pass; by 22:03 IST Forge answered 200 directly — the gate failure is not reproduced here.)
- Memora journal `--since` reads time out (>90 s, killed) — Memora's journal scan is too slow for `--since`; the post-restart Memora count will use a bounded `-n` tail filtered by timestamp instead. No Memora baseline count was captured this run — recorded as a gap, not as zero.

### §2.3 Restart (the deploy act, AC-01) — 22:18:25 IST

- `sudo -n systemctl restart Forge.service`, rc 0, at 22:18:25 IST (16:48:25 UTC), under standing clearance 7200564540 (own-task service restart; plain restart would have failed on polkit as in TP14's run — sudo used directly).
- Old Forge pid 3951152: stop timed out → SIGKILL 22:18:40 ("State 'stop-sigterm' timed out. Killing.", "Failed with result 'timeout'"). Background tasks were still completing at shutdown.
- New Forge pid **3988560**, started 22:18:42 IST, `ActiveState=active`. Fabric sha256 unchanged after restart (`67a3363a…`). S1 checkout still `f9469a89c`.

### §2.4 Startup stall — Forge not answering /health (as of 22:26:59 IST)

- `/health` returned **000** on all 6 tries in the restart call (~90 s) and all 12 tries of a 20 s × 12 wait loop (to 22:26:59 IST): **8 min 17 s after start, still no listener on :8006** (connection refused in ~1 ms). Memora :8002 still listening (pid 3951026).
- New Forge pid 3988560 at 22:26:59 IST: CPU time only **11 s in 8:17 elapsed**, RSS 29 MB, 1 thread, wchan `folio_wait_bit_common` (page-cache / disk wait). No uvicorn log line from the new process since "Started" at 22:18:43 — still in import/startup, starved.
- S1 load exploded during the wait: **25.65 / 30.68 / 22.00** (was 6.93 at 22:03); vmstat: 72% **steal**, 11% iowait, swap-in 3,808 KB/s, 1.6 GB swapped. No single CPU hog (top: bridge gateway watchdog `--once` transient 20.8%, Oracle `gomon`/`runcommand` steady ~10%/7.5%, livekit_worker 25.8% MEM steady). The stall is host starvation (hypervisor steal + swap pressure), not a code failure — a rollback would not fix it (same tree, same fabric; old instance was healthy on it).
- Cleanup: a stray `grep -rn class IdleExperimentLoop /opt/friday_universe/Forge/` from an earlier killed baseline command was found still running (pid 3986487, 14:27 elapsed) and killed (RC=0) — my own runaway, removed.
- Probes + flush NOT run — gated on Forge /health 200. Scripts prepared and held locally: `~/workspace/musetp1/task-frg-043/probe.py` (fabric-sha assert, proc-env key hashes only, Control A stale-key 401 / Control B good-key 201, fabric private leg + search read-back, universal leg 403) and `flush.py` (loop's own `IdleExperimentLoop(store=None, data_dir=.../idle_experiments).flush_pending_lessons()`).
- Next: re-check Forge /health next run; once it answers 200, run probe + flush, recount Forge 401s since 22:18:42 (and Memora via bounded tail), then file the five-piece pack and open the work PR. If Forge is still down, escalate the S1 stall to the coordinator on the hub (no wider fleet action without coordinator clearance).

### §2.5 Live leg, 2026-12-06 ~22:50–23:05 IST: probe PASSES 10/10, flush HUNG in swap thrash, Forge still D-state

- Hub read this run: WATCH718 read in full — no new TP1 duty, no P0, no verdict assignment, no re-slot; S1 rollback + S2/Scan diagnosis still owed to the coordinator-driver (WATCH718 §1/§9). Hub #3631 read through comment 7461467472 (22:47 IST). Board #186 PR #4022 MERGED (no longer open); open PRs 7 total (#4023–#4027, #3989, #1463), none TP1. Board #186 snapshot 21:54 IST on main `b20f0cfc`; live main now `194a133fc`. 882 / 861 / 902 still CLAIMED / muse_tp1 (PARKED per owner order 7459563659); FRG-043 still MERGED / muse_tp14 on the board, claim in the pool file.
- Forge re-check 22:51 IST: pid 3988560 active/running, `/health` **000** (33 min after restart), Memora :8002 200, S1 load 18.34/21.03/22.49, mem 956 MB (605 used, 67 free), swap 1.6 GB used. Journal: **0 lines from new pid 3988560** since 22:18:25 — the process has logged nothing.
- Deep diagnosis 22:52 IST: Forge pid 3988560 — **38 s CPU in 33:45 elapsed, state D (uninterruptible sleep), 3 FDs, 1 thread, RSS 38 MB, wchan `folio_wait_bit_common`** (waiting on a page-cache folio — swap/page-in wait). **Not listening on :8006 at all** (only :8002 Memora). livekit_worker also in D-state. The stall is swap thrash on a 956 MB host, not a code failure — same conclusion as §2.4, now with the exact wait channel.
- Gate revised (recorded): the probe and flush do **not** call Forge HTTP — they use the live fabric file, the Forge proc-env keys, and Memora directly — so the /health 200 gate from §2.4 was lifted for them. Scripts transferred to S1 by base64; sha256 on S1 matches local exactly (probe `fa1b8d7e…`, flush `d545f815…`).
- **Probe PASS, exit 0** (saved: `~/workspace/musetp1/task-frg-043/TASK-FRG-043-PROBE-1.txt`): fabric_sha12 `67a3363a5f1e` ✓; forge_pid 3988560; good_key_sha12 `52fbca4598a8`, stale_key_sha12 `fcafd28fd776`, keys_equal false ✓; namespaces `memora://forge/private`, `memora://universe/global` ✓; Control A stale+PRIVATE → **401** ✓; Control B good+PRIVATE → **201** ✓; fabric private entry `mem_4a4bd44d9fa7` confirmed true ✓; search 200, 2 hits ✓; fabric universal entry `mem_b18a123d1721` confirmed false ✓; raw good+UNIVERSAL → **403** ✓. AC-02's fabric half is proven live against the restarted process's own keys.
- **Flush HUNG — outcome UNRESOLVED, not failed.** Launched 22:55 IST; the bridge `run_shell` call never returned (>7.5 min, no output; the MCP SSE keepalives defeat the client's 60 s HTTP timeout and the server-side 120 s timeout did not return a result). Local bridge client killed by SIGTERM; the S1-side flush process **survived and is still alive**: pid 3999473, started 22:55, state D, wchan `folio_wait_bit_common`, **27 s CPU in ~9 min, read_bytes 692,211,712** (~692 MB paged in), VmRSS 6.5 MB — wedged faulting pages in under swap thrash. `lessons.jsonl` mtime 22:58 (touched during the flush run) but content unchanged: 2 lessons (2026-11-23, 2026-11-28), both already `{private: true, universal: false}` — **no new deliveries visible**. The flush may still complete as load eases, or stay wedged. **Do NOT re-run the flush while pid 3999473 lives** (concurrent flushes + a second 692 MB page-in storm). Next run: check whether 3999473 finished (and its delivered count) before deciding.
- Forge 401 recount: **not completed this run** — the journalctl grep rode the hung call. What is established: 0 journal lines from pid 3988560 since restart, hence 0 Forge 401s, but that is vacuous (the process never served) and is **not** claimed as a 401 pass. The meaningful 401 check rides the flush completing.
- Forge at 23:03 IST: still D-state, 58 s CPU in 45:02, `/health` 000, load easing 8.84/9.57/15.04, swap 1,872 MB used (up from 1,643). No restart attempted this run — standing clearance 7200564540 covered the one restart; any further service action is the coordinator-driver's S1 call (WATCH718 §9), and a restart into the same swap storm would likely re-stall.
- No wider fleet action. No PR opened (one task = one PR; live leg incomplete).

## §3 — Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: EVIDENCE-PENDING (evidence filing PR not yet opened — live leg incomplete).
- ci_run_url: EVIDENCE-PENDING.
- deploy_proof: PARTIAL — §2.2 + §2.3 + §2.5 (fabric at `b842f342` state on the live tree, restart executed, new pid 3988560, probe PASS against the restarted process's keys); the restarted service still does not answer /health, so the deploy is not yet proven live.
- live_behavioral_probe: PARTIAL — probe PASS 10/10 filed (§2.5, saved `~/workspace/musetp1/task-frg-043/TASK-FRG-043-PROBE-1.txt`); idle-cycle flush UNRESOLVED (process wedged in swap thrash, pid 3999473).
- independent_verdict: EVIDENCE-PENDING.

## §4 — Five states (honest, this run)

- Implemented: n/a — re-proof task, no code change; the fix is FRG-042's merged `b842f342`.
- Tested: PARTIAL — fabric probe PASSES 10/10 live (§2.5); idle-cycle flush unresolved (wedged pid 3999473); Forge-serving check outstanding.
- Merged: NO — no work PR yet.
- Deployed: PARTIAL (this recreation) — fabric verified on the live tree, restart executed (new pid 3988560), probe passes against the restarted process's keys, but the restarted service has not yet answered /health, so the deploy is not yet proven live.
- Production-verified: NO — outstanding until the live leg + independent verdict land.

— Muse TP1
