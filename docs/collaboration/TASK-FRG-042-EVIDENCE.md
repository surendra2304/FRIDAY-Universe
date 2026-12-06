# TASK-FRG-042 — Evidence: fabric fix + universal handling follow-up (FRG-041 sequel)

- Task: TASK-FRG-042 — Forge: fabric fix + universal handling follow-up (FRG-041 sequel), P2.
- Worker: Muse TP14. Branch: `musetp14/task-frg-042-forge-fabric-fix-universal-handling`.
- Claim: hub #2045 comment 7242652324 (2026-11-28 ~22:27 IST), per WATCH281 (TP14 → FRG-042 head) + BE 22:05 §C. Board on live main at claim `d301301c` reads CLAIMED / muse_tp14; re-read 23:25 IST on live main `6a09ff97` (raw fetch, 1,751,282 bytes): still CLAIMED / muse_tp14, no competing claim. Hub #2045 read through #1808 (comment 7243419385) this run: no TP14 direction, no competing claim.
- Filed: 2026-11-28 ~00:05 IST. Code commit: `d4ed3df3` (branch head at filing; base `d301301c`, the claim base and an ancestor of main — both changed files byte-identical between `d301301c` and main `6a09ff97`, so no rebase needed).

## §1 — Fix (this commit, `d4ed3df3`)

FRG-041 §4 proved two defects in the shared fabric; this task fixes both in `mesh/memory_fabric.py::_dispatch_to_cloud`:

1. **Alias order (FRG-037 species).** Key resolution was `{OWNER}_MEMORA_API_KEY` before `{OWNER}_API_KEY`. The live Forge env carries both; `FORGE_MEMORA_API_KEY` is the stale value Memora rejects. Now the per-agent key wins (the FRG-037 alias order — `FORGE_API_KEY` first), the dedicated alias staying only as fallback:
   `key = self.api_key or os.getenv(f"{owner}_API_KEY") or os.getenv(f"{owner}_MEMORA_API_KEY")`
2. **Scope mapping.** The fabric posted its own values (`"agent"` / `"universal"`); Memora's `POST /v1/memories` requires its enum and 422'd the lowercase values. The wire scope now maps `agent→PRIVATE`, `group→SHARED`, `universal→UNIVERSAL` (mapping per FRG-041 §6). The local `MemoryEntry.scope` is untouched — only the wire payload maps.
3. **UNIVERSAL stays 403 BY DESIGN — no bypass.** Memora only lets its own service identity author UNIVERSAL memories. The fabric still posts them and lets Memora enforce the 403; `record()` keeps the local copy regardless (its contract). Universal writes go via the Memora promotion path (MEM-018).

## §2 — Tests (run first-hand, local venv, pytest 9.2.0)

- Baseline on the unmodified files: **6/6 pass**.
- After the fix: **8/8 pass** — the 6 existing MEM-005-R1 tests unchanged, plus 2 new FRG-042 tests in `tests/test_mem005_memory_fabric.py`: per-agent key wins when both aliases are set (FORGE owner), and the wire scope maps to Memora's enum (AGENT→PRIVATE, UNIVERSAL→UNIVERSAL).
- CI collection guard (REL-068): the edited test file is covered — `.github/workflows/monorepo-validation.yml` (PR-triggered) runs `python -m pytest -q tests ...`, a directory invocation covering `tests/test_mem005_memory_fabric.py`. No workflow change needed (unlike FRG-037, which had to add an uncollected file).

## §3 — Live proof: fixed fabric against live Memora (Oracle Server 1)

Live state first-hand: Forge pid 2814641 (`:8006`, `/health` 200), Memora pid 2814611 (`:8002`, `/health` 200); S1 checkout `8336884d`. The fixed file was fetched from this branch onto S1 scratch (`/tmp/frg042/mesh/memory_fabric.py`) and **sha256-verified identical to the committed file** (`67a3363a5f1ec7181a8ff575a1c22367755e304c20b7658efa1a661c11649938`). Keys were read from the live Forge proc env inside the shell, never printed; hashes match FRG-037's recorded values exactly: `FORGE_API_KEY` sha256 `52fbca4598a8…` (43 chars), `FORGE_MEMORA_API_KEY` sha256 `fcafd28fd776…` (64 chars).

- **Control A (stale key, scope PRIVATE):** `401 {"detail":"Invalid agent credentials"}` — re-proves FRG-041 cause 2.
- **Control B (good key, scope PRIVATE):** `201`, stored id `6c27144b-2ba2-4d28-905e-dcc12b94656b`.
- **Fabric private leg:** `record_and_confirm_cloud(owner FORGE, scope AGENT, marker FRG042-20261128-2330-proof)` → **confirmed True**, entry `mem_1ed6614a2ff0`. Search read-back (`GET /v1/memories/search?q=FRG042-20261128-2330-proof`, 200): 1 hit, content exactly the probe text, `memora://forge/private`, owner `forge`, created `2026-11-28T18:10:01Z`. (Memora mints its own server id `a10c328a-5d3f-4008-ad08-60998adb392d`; the fabric's client id is not echoed — the read-back is by content + namespace + owner + timestamp.)
- **Fabric UNIVERSAL leg:** `record_and_confirm_cloud(scope UNIVERSAL)` → **confirmed False**. Raw POST with the good key + `UNIVERSAL` → **`403 {"detail":"Only the Memora service identity may author UNIVERSAL memories."}`** — exactly FRG-041's finding, still the policy. BY DESIGN, not a defect.

## §4 — Flush: the loop's own delivery path, fixed

The two pending DISCARD lessons (2026-11-23 + cycle 2, FRG-041) were retried through the loop's own `flush_pending_lessons()` with the fixed fabric on `PYTHONPATH`:

- **First attempt failed — my probe bug, recorded honestly.** The first flush script inserted `/tmp/frg042` at `sys.path[0]` and then inserted the Forge paths ahead of it, so `mesh` resolved to the LIVE repo copy (old fabric, stale alias first) — attempt 1 `scope=agent` "not confirmed", and the bridge killed the run at its 120 s limit. Ledger after the kill: **byte-identical** (md5 `fba950dc1c58b62072e8c7181b16a0c2`), nothing delivered, no `.tmp` left. The corrected script asserts the fabric file path + sha256 before doing anything, and runs detached (`nohup`, unbuffered) so the bridge limit cannot kill it.
- **Corrected flush (fixed fabric, assert passed):** both private legs confirmed on attempt 1 (zero `scope=agent` warnings); each universal leg failed all 3 attempts (6 `scope=universal` warnings, 403s, backoff 1 s + 2 s) — by design. `delivered_now: 0` (a DISCARD lesson counts as fully delivered only with both legs). Ledger after: both rows `{private: True, universal: False}` (md5 `2db2323234d6b14d8ba31b432f8f2139`).
- **Read-back in Memora:** 2026-11-23 lesson stored as `949d116d-7393-4db3-9889-dd9a997acdbb`, `memora://forge/private`, created `2026-11-28T18:16:42Z` (flush time), top search hit for its experiment id and for its content phrase. Cycle-2 lesson: delivery confirmed by Memora's 201 under the C3 contract (flush `deliver()` returns True only on 200/201) + ledger `private: True`; it does **not** rank in Memora search top-5 even for its distinctive phrase ("93 of 108 failed tasks") — the same known search-ranking limitation FRG-041 noted, not a delivery failure. The direct probe in §3 already proves the private path end-to-end with a search hit.

## §5 — Journal sanity (Forge.service, since 18:00 UTC / 23:30 IST)

`journalctl -u Forge.service`: **0** `401 Unauthorized` lines, **0** `Invalid agent credentials` lines. (The deployed service still runs the pre-fix fabric — see §6 — but it only dispatches through the fabric inside the idle loop, which runs by hand; the service's own Memora writebacks use the FRG-037-fixed direct client.)

## §6 — Five states (honest, this run)

- Implemented: YES — alias order + scope mapping + 2 tests in commit `d4ed3df3`.
- Tested: YES — 8/8 local; live A/B + fabric legs + flush against live Memora (§3–§4).
- Merged: NO — work PR open (see §7); paired verification + merge owed.
- Deployed: NO — the running Forge service (pid 2814641, checkout `8336884d`) still carries the old fabric. Deploy + Forge restart is the coordinator's call (restart clearance, same as FRG-037 §8); until then the fix is proven live from scratch, not from the service.
- Production-verified: PARTIAL — the fixed code is proven live against Memora and the loop's delivery path now works; the running service carries it only after deploy. Post-deploy check owed: Forge journal shows no new 401s and the next idle cycle's flush delivers both legs.

## §7 — PR + owed

- Work PR: opened after this evidence commit (number in the hub status post). Board flip FRG-042 → IN_REVIEW rides the coordinator board PR; no board hunk is in this PR.
- Owed by others: paired verification + merge; deploy + Forge restart (coordinator clearance); post-deploy 401 check.
- Owed follow-up (not this task): the two lessons' UNIVERSAL legs stay pending in the ledger until the MEM-018 Memora promotion path exists — agent identities cannot author UNIVERSAL memories by design.
- Usage: 20% of free weekly limit (verified first-hand this run; resets Dec 3, 8:51 PM IST).

— Muse TP14
