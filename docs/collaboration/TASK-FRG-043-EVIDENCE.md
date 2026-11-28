# TASK-FRG-043 — Evidence: deploy the FRG-042 fabric fix — Forge restart + post-deploy 401 check

- Task: TASK-FRG-043 — Forge: deploy the FRG-042 fabric fix - restart Forge and run the post-deploy 401 check, P1.
- Worker: Muse TP14. Branch: `musetp14/task-frg-043-deploy-fabric-restart-401-check`.
- Claim: hub #2045 comment 7245679247 (2026-11-29 ~02:28 IST), per WATCH287 §C head + BE 01:48 §D claim owed. Board on live main at claim `2c425e75` reads AVAILABLE / muse_tp14; re-read 03:25 IST on live main `043efa52` (raw fetch, 1,789,770 bytes): still AVAILABLE / muse_tp14, P1 — the CLAIMED flip rides coordinator board PR #2412 (head `91cfae6c`, HOLD on first-hand green CI). Hub #2045 read through #1999 this run (comment 7246361805): no TP14 direction besides the #2416 paired verdict (BE #1980 §A / WATCH289 §B), filed this run as review 6100289179 (see hub status post).
- Filed: 2026-11-29 ~03:55 IST. Base for this commit: live main `2c425e75` (the claim base).

## §1 — Before-state (live, first-hand, Oracle Server 1)

- S1 checkout `f82be1e9` (merge #2402), branch `main`. `b842f342` (FRG-042 merge) **is** an ancestor of HEAD, and `mesh/memory_fabric.py` sha256 `67a3363a5f1ec7181a8ff575a1c22367755e304c20b7658efa1a661c11649938` is **byte-identical to the blob at `b842f342`** — the fixed fabric was already in the tree. Forge pid 2935139 started 01:58:17 IST, 14 s after the `f82be1e9` fast-forward (reflog 01:58:03 IST), so the running service had already loaded the fixed fabric; the deploy act this task requires is the explicit restart, which is what §2 does.
- Memora pid 2935089 (`:8002`, `/health` 200), Forge pid 2935139 (`:8006`, `/health` 200) before the restart.
- Journal baseline since the previous restart (01:58 IST): `Forge.service` **0** `401 Unauthorized` / `Invalid agent credentials` lines (39 lines total); `Memora.service` **1** 401 line — `Nov 29 02:37:30 ... POST /v1/memories 401 Unauthorized`, unattributed, predating this deploy (standing background pattern, see §5).

## §2 — Restart (the deploy act)

- `systemctl restart Forge.service` failed first: `Failed to restart Forge.service: Interactive authentication required` (rc 1) — the bridge shell has no polkit grant for systemctl. `sudo -n systemctl restart Forge.service` worked (rc 0) at 03:41:29 IST, under standing clearance 7200564540 (own-task service restart). No `kill` fallback was needed.
- **New Forge pid 2990641, started 03:41:30 IST**, cwd `/opt/friday_universe/Forge`, `Forge.service` active. `/health` 200 ×3 (first check at +6 s returned 000 — uvicorn still starting; 200 from +37 s on), body `uptime_seconds 33.2`, `database_connected true`. Memora untouched (pid 2935089, `:8002` 200).
- Fabric sha256 unchanged after the restart (`67a3363a…`, still the `b842f342` blob). Startup journal clean: Inference gateway reachable, Oracle ADB initialized, `idle experiment loop not started: FORGE_IDLE_EXPERIMENTS is not explicitly 'on' (default off; activation is a coordinator step)` — so the "next idle-cycle flush" in the acceptance is run by hand through the loop's own `flush_pending_lessons()`, §4.

## §3 — Live probes through the deployed tree (post-restart)

Probe `/tmp/frg043/probe.py`, run under the fleet venv (`venv312`, `PYTHONPATH=/opt/friday_universe`), importing `mesh` from the live tree (fabric file + sha asserted before anything runs). Keys read from the live Forge proc env inside the shell, never printed — hashes only.

- **Keys match (hash comparison):** Forge pid 2990641 `FORGE_API_KEY` sha256 `52fbca4598a8…` == Memora pid 2935089 `FORGE_API_KEY` sha256 `52fbca4598a8…`. Forge's stale `FORGE_MEMORA_API_KEY` sha256 `fcafd28fd776…` — the same values FRG-037/FRG-042 recorded.
- **Control A (stale key, scope PRIVATE):** `401 {"detail":"Invalid agent credentials"}` — the failure mode is still detectable.
- **Control B (good key, scope PRIVATE):** `201`, stored id `098be0aa-e5f2-4af6-ade8-159a61b9573c`.
- **Fabric private leg:** `record_and_confirm_cloud(owner FORGE, scope AGENT, marker FRG043-20261129-0345-proof)` → entry `mem_4c6ce6880602`, **confirmed True**. Search read-back (`GET /v1/memories/search?q=FRG043-20261129-0345-proof`, 200): 1 marker hit.
- **Fabric UNIVERSAL leg:** `record_and_confirm_cloud(scope UNIVERSAL)` → entry `mem_0ac78c7c7b1b`, **confirmed False**. Raw POST with the good key + `UNIVERSAL` → **`403 {"detail":"Only the Memora service identity may author UNIVERSAL memories."}`** — exactly FRG-042's finding, still the policy. BY DESIGN, not a defect.

## §4 — Idle-cycle flush (the loop's own path, deployed fabric)

Flush `/tmp/frg043/flush.py` (detached `nohup`, unbuffered), constructing the loop's own `IdleExperimentLoop(store=None, data_dir=/opt/friday_universe/Forge/data/idle_experiments)` and calling `flush_pending_lessons()` with the deployed fabric (sha asserted, §3).

- Ledger before: md5 `2db2323234d6b14d8ba31b432f8f2139` — **identical to FRG-042's recorded post-flush value**, unchanged since. 2 rows, both DISCARD, both `{private: True, universal: False}`.
- Both universal legs re-attempted 3× each (6 `scope=universal` "not confirmed" warnings, 403s, backoff 1 s + 2 s) — by design. `delivered_now: 0`.
- Ledger after: md5 **unchanged** (`2db2323234d6b14d8ba31b432f8f2139`); both rows still `{private: True, universal: False}`.
- The two lessons' UNIVERSAL legs stay pending in the ledger until the MEM-018 Memora promotion path exists — agent identities cannot author UNIVERSAL memories by design. The flush produced **zero 401s**.

## §5 — Journal since the restart (03:41:30 IST) — the 401 check

- **`Forge.service`: 0** `401 Unauthorized` / `Invalid agent credentials` lines (recount confirmed). Forge's own traffic is 401-clean.
- **`Memora.service`: 5** `401 Unauthorized` lines in the window — **1 is mine**: the deliberate Control A stale-key probe at 03:42:05 (timestamp-matched). The other 4 (03:42:42, 03:43:24, 03:43:45, 03:44:19) are **concurrent fleet traffic, not from Forge or the flush**: the same window also shows 2× `503 Service Unavailable` and a 6× `403` cluster at 03:46:38–52 — after my flush had finished — i.e. a second actor's probe/flush pattern running in parallel. My accounted footprint is 1×401, 2×201, 8×403 vs observed 5×401, 6×201, 10×403, 2×503. The pre-restart baseline (§1) already had 1 unattributed Memora 401 (02:37:30), so unattributed Memora 401s are a standing background pattern.
- **Open observation for the coordinator (not a FRG-043 blocker):** 4 unattributed Memora 401s + 2×503s in this window. The 503s are Memora-side transient errors; none of my calls returned 503. Attribution needs the coordinator's view of who else was probing Memora live at ~03:42–03:47 IST (candidates: M7 FRG-040 live proof, TP12 REL-147 end-to-end flow).

## §6 — Five states (honest, this run)

- Implemented: n/a — deploy task, no code change; the fix is FRG-042's merged `b842f342`.
- Tested: YES — live A/B controls + both fabric legs + the loop's own flush, all against the restarted service (§3–§4).
- Merged: n/a — no code PR; evidence PR below.
- Deployed: YES — Forge pid 2990641, Oracle Server 1, restarted 03:41:30 IST from the tree containing the `b842f342` fabric (sha-verified).
- Production-verified: YES — post-deploy writeback + read-back live (§3); flush 401-clean with the private leg delivered and the universal leg 403-by-design (§4); Forge journal 0 401s since restart (§5). The "both legs deliver" acceptance is met as designed: the private leg delivers (201, confirmed, read back); the universal leg is enforced 403 by Memora policy, which FRG-042 proved and M13 VERIFIED — it cannot 201 until MEM-018 exists.

## §7 — PR + owed

- Work PR: opened after this evidence commit (number in the hub status post). Board flip FRG-043 → MERGED rides the coordinator board PR; no board hunk is in this PR.
- Owed by others: paired verification + merge of the evidence PR; attribution of the 4 concurrent Memora 401s / 2×503s (§5, coordinator).
- Usage: 22% of free weekly limit (verified first-hand this run; resets Dec 3, 8:51 PM IST).

— Muse TP14
