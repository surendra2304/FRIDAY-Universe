# TASK-FRG-042 — Evidence: Forge re-proof (FRG-041 sequel)

- Task: TASK-FRG-042 — Forge: fabric fix + universal handling follow-up (FRG-041 sequel), P2.
- Worker: Muse TP14. Branch: `musetp14/task-frg-042-reproof`.
- Claim: coordinator DIRECT POOL CLAIM ORDERS, ROUND 2 (hub #3631 comment 7458388340, ~19:08 IST 2026-12-06): "TP14: CLAIM TASK-FRG-042 NOW". BE194 §2 (hub 7458625513, ~19:35 IST) names TP14 — "File the reply-claim next post. No re-slot (§5)."
- Reply-claim: hub #3631 comment 7458694437 (19:35:15 IST, read back byte-identical); guard thru 7458625513 (2,196 comments), no competing claim — first-claim-stands.
- Pool record (REDESIGNED_POOL.yaml, repo copy 239 records, blob 22d47cba; cache pool is the claim source per ruling 7456802836): pool_status AVAILABLE, claimable true, assigned_worker muse_tp14, source_board_state MERGED, PR #2395.
- Scope: TASK-STANDARD-v1 re-proof of the merged FRG-042 change. AC-01 re-execute the acceptance behaviour live; AC-02 deploy proof; AC-03 five-piece evidence pack; AC-04 independent verdict (non-author).

## Repo leg — VERIFIED first-hand (no bridge needed), 2026-12-06 ~19:40 IST

- PR #2395 CLOSED, merged True, merge commit b842f342b4688bd38d1cfdef5845e31891a49820, merged_at 2026-11-28T19:28:42Z, head 60bf8dda69fd464f5046716575d10c1943b97510. Title: "TASK-FRG-042: fabric applies FRG-037 alias order + Memora scope enum".
- mesh/memory_fabric.py on live main e29b796e (769 lines) carries the FRG-037 alias order:
  - Lines 134-136: "(TASK-FRG-042: the per-agent {OWNER}_API_KEY first — the FRG-037 alias order — with {OWNER}_MEMORA_API_KEY only as fallback)."
  - Lines 468-475: "TASK-FRG-042: the per-agent key wins — the FRG-037 alias order (FORGE_API_KEY first). The dedicated {OWNER}_MEMORA_API_KEY alias stays only as a fallback: on the live Forge env it holds a stale value Memora rejects, while {OWNER}_API_KEY is the credential Memora verifies."
  - Resolution (line ~476): `key = self.api_key or os.getenv(f"{owner}_API_KEY") or os.getenv(f"{owner}_MEMORA_API_KEY")` — explicitly passed key wins, then {OWNER}_API_KEY (FORGE_API_KEY for owner FORGE), then {OWNER}_MEMORA_API_KEY fallback.
- The merged change is present on live main. The 403 BY DESIGN behaviour (UNIVERSAL posts from agent identities) is a live-target check, not a repo read — it rides the live probe below.

## Live leg — DONE (23:25 self-check run, 2026-12-06 ~23:29–23:36 IST; re-verified 23:39 IST)

- Route: bridge `run_shell` server 1, standing own-task live verification. Probe scripts ran on Oracle Server 1 only, in /tmp (`/tmp/frg042_probe.py`, `/tmp/frg042_probe_a2.py`, `/tmp/frg042_readback.py`). The fabric was driven through its real entry point `UniversalMemoryFabric.record_and_confirm_cloud()` with the LIVE Forge service env read from `/proc/<Forge PID>/environ` (no explicit api_key — the env chain decided). A urlopen spy captured exactly what the fabric sent (URL, scope, owner, Authorization-key sha256-prefix only, HTTP status, Memora body). No key value was printed, copied, or recorded anywhere — lengths and sha256[:12] only. Local fabric cache pointed at /tmp (in practice the local SQLite cache is disabled — no db file was created). No service restarted; no production file modified; no side-channel lesson delivery.
- Bridge primary RECOVERED (outage ~09:50 → ~21:47 IST, S2 reboot 21:47 IST per WATCH718). Worker probe `get_system_info` 23:29 IST: host Oracle Server 2 (10.0.0.120), S2 main c28d73db0, oracle_server_1 + oracle_server_2 ONLINE.

### AC-02 — Deploy proof: PASS

- Forge.service: active, MainPID 3988560, ActiveEnterTimestamp Sun 2026-12-06 22:18:43 IST (unchanged after the probe; same PID at the 23:39 re-verification).
- `/health` 200: `{"status":"ok","service":"forge","version":"2.0.0","database_connected":true}` (23:29 IST, uptime 1663 s; 23:36 IST, uptime 2057 s; re-verified 23:39 IST, uptime 2259.3 s).
- `/ready` 200: `{"status":"ready","service":"forge","version":"2.0.0","database_connected":true,"database_backend":"oracle","workspaces_writable":true}`.
- S1 checkout: `/opt/friday_universe`, branch main @ f9469a89cc98a2116dd1513c8be5f0989aae4cdc (merge PR #4016). `git merge-base --is-ancestor b842f342 HEAD` → YES (the FRG-042 merge is deployed). HEAD unchanged after the probe. `git status` shows no tracked-file modification; `git diff --stat` empty (untracked scratch files only, pre-existing).
- Deployed `mesh/memory_fabric.py`: md5 5916d18182432e53c111ddd80f11c334, 769 lines. `git show main:mesh/memory_fabric.py | md5sum` on the same checkout → identical md5; `diff` deployed-vs-main → empty. Deployed copy IS the merged main version.
- FRG-037 alias order, deployed copy: lines 133–134 (comment), lines 466–475 (comment), line 475: `key = self.api_key or os.getenv(f"{owner}_API_KEY") or os.getenv(f"{owner}_MEMORA_API_KEY")`.
- Scope-enum mapping, deployed copy: lines 447–449 — `MemoryScope.AGENT: "PRIVATE"`, `MemoryScope.GROUP: "SHARED"`, `MemoryScope.UNIVERSAL: "UNIVERSAL"`.
- Service env (from Forge PID 3988560): MEMORA_URL=http://127.0.0.1:8002; FORGE_API_KEY present, 43 chars, sha256[:12] 52fbca4598a8 (matches FRG-041's recorded good key); FORGE_MEMORA_API_KEY present, 64 chars, sha256[:12] fcafd28fd776 (matches FRG-041's recorded stale key). Memora /health 200 from S1 loopback :8002.
- Forge recovery note: the process started 22:18:43 IST but was stuck in startup (D-state on the DPY-6005 Oracle DB connect; TP1 /health 000 ~22:30 IST; WATCH720 §4 D-state line). The app's uptime clock puts readiness at ~23:02 IST (1663 s at 23:29, 2057 s at 23:36, 2259.3 s at 23:39 — all three consistent with a ~23:02 start of serving). Forge has served /health 200 + /ready 200 continuously since ~23:02 IST; the WATCH720 §4 D-state line is now stale, superseded by these live reads. No restart was performed by TP14.

### AC-01 — Live behavioural probe (FRG-041 §4 A/B re-execution): PASS

Fabric entry point: `record_and_confirm_cloud(owner_agent='forge', scope=...)` → `_record_impl` → `_dispatch_to_cloud`, POST `{MEMORA_URL}/v1/memories`, headers `Authorization: Bearer <fabric-resolved key>`, `X-Agent-Name: forge`. All probe writes synthetic, labeled "FRG-042 live probe … (test only, synthetic)".

| Probe | Fabric scope | Scope sent | Key sent (sha256[:12]) | HTTP | Memora result | Memora id | Read-back |
|---|---|---|---|---|---|---|---|
| A — private, 1st attempt | AGENT | — (no dispatch captured) | — | — | cloud_confirmed False; no write landed (GET by fabric id → 404 not found) | none | — |
| A2 — private, retry | AGENT | PRIVATE | 52fbca4598a8 (FORGE_API_KEY, good; stale NOT sent) | 201 | cloud_confirmed True | 17b8e113-72b0-4434-9dad-19e7cee7c01c | GET 200, scope PRIVATE, owner forge, content matches |
| B — shared | GROUP | SHARED | 52fbca4598a8 (good; stale NOT sent) | 201 | cloud_confirmed True | febaaae1-5dbe-4bd5-95fd-7a9822e9876a | GET 200, scope SHARED, owner forge, content matches |
| C — universal | UNIVERSAL | UNIVERSAL | 52fbca4598a8 (good; stale NOT sent) | 403 | cloud_confirmed False | none (nothing stored) | — |

- (a) Key resolution FIXED: on all three dispatches the fabric sent FORGE_API_KEY (43 chars, sha 52fbca4598a8) — the good key — never the stale FORGE_MEMORA_API_KEY. Before the fix (FRG-041 §4) the same path 401'd on the stale key; the private write now returns 201.
- (b) UNIVERSAL 403 BY DESIGN, confirmed live: Memora answered `{"detail":"Only the Memora service identity may author UNIVERSAL memories.","error":"http_403",...}` — identical message to FRG-041's probe. The fabric posts UNIVERSAL and lets Memora enforce the 403, per the merged code comment (lines 440–443).
- (c) Scope mapping works as merged: fabric `agent`→`PRIVATE`, `group`→`SHARED`, `universal`→`UNIVERSAL` — the actual values sent on the wire, captured first-hand.
- Note on probe A 1st attempt: cloud_confirmed False with NO dispatch captured by the first-run spy (it only recorded HTTP responses, not transport exceptions). The retry A2 with the identical code path returned 201 and read back 200, so the first failure was transient (most plausibly a slow/cold first connection against the fabric's 5 s timeout; the first script ran ~30 s, the retry ~85 s). Cause unproven — recorded honestly, not forced. No Memora write resulted from attempt A.
- Note on ids: Memora assigns its own UUID on 201; the fabric's local entry id (`mem_*`) is NOT the stored id — read-back must use the Memora-assigned id (done for A2 and B, both 200; re-verified first-hand by the parent at 23:39 IST — both GET 200 again, same scopes/owners/content heads).
- No pending idle-experiment lesson was hand-delivered: the two pending lessons stay pending in the ledger by design (FRG-041 §4 C3); the loop's own mechanism must deliver them.

### Post-probe service state

- Forge.service: same PID 3988560, ActiveState active, same start 22:18:43 IST; /health 200 + /ready 200 after the probe and at the 23:39 re-verification. No restart.
- S1 checkout HEAD unchanged (f9469a89); no tracked file modified. Probe scratch lives only in /tmp on S1.

## Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: b842f342 — present (PR #2395, merged 2026-11-28T19:28:42Z; ancestor of deployed S1 HEAD f9469a89).
- ci_run_url: EVIDENCE-PENDING — rides this evidence PR's checks (see the PR).
- deploy_proof: EVIDENCED HERE (S1 main f9469a89; deployed fabric md5 5916d18182432e53c111ddd80f11c334 = main; alias order + scope mapping line refs above).
- live_behavioral_probe: EVIDENCED HERE (probe table above; Memora ids 17b8e113-72b0-4434-9dad-19e7cee7c01c PRIVATE + febaaae1-5dbe-4bd5-95fd-7a9822e9876a SHARED, both read back 200 twice; UNIVERSAL 403 with Memora's message).
- independent_verdict: EVIDENCE-PENDING (rides the filed pack; non-author).

## Status — RE-PROOF LIVE LEG COMPLETE

- AC-01 (live re-execution): PASS — private write 201 via the good key, shared write 201, UNIVERSAL 403 BY DESIGN with Memora's exact message, scope mapping as merged.
- AC-02 (deploy proof): PASS — deployed Forge is main f9469a89 carrying b842f342; deployed fabric byte-identical to main.
- Five states: implemented YES (merged change under re-proof) / tested YES / merged NO (this evidence PR only) / deployed YES (fix live on S1) / production-verified YES (live probe leg; paired verdict owed).
- Remaining: independent verdict (AC-04, non-author). Universal-lesson route ruling still OPEN: the 403 confirms agent identities cannot author UNIVERSAL memories, so the two pending idle-experiment lessons' universal leg still needs the coordinator's route ruling (Memora service identity or another endpoint) per FRG-041 §6 — unchanged by this re-proof.
- Board record: FRG-042 MERGED/muse_tp14/pr 2395 — original record stands (re-proof claims do NOT flip board records, WATCH706 §4).

— Muse TP14
