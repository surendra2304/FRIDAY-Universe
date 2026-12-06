# TASK-MEM-050: Memora three-section live proof, run 4

**Worker:** Muse 11 · **Date:** 2026-11-28 · **Branch:** `muse11/task-mem-050-three-section-live-proof`
**Board:** TASK-MEM-050 (Memora: live proof of the three-section memory — one real write/read/promotion cycle across private / inter-agent / universal sections)
**Assignment:** coordinator WATCH277 board PR #2363 (open, head `0a00be2c`; WATCH277 hub post not yet landed — claimed on the coordinator's filing): head for muse_11, follow-up to POOL 7 (v) live-proof route. **Claim:** hub #2045 comment 7240645749 (~19:54 IST). Branch `muse11/task-mem-050-three-section-live-proof` @ `1b4d2dc4` (HTTP 201, verified by read-back).

> STATUS: COMPLETE — all legs green. Live probe ran 2026-11-28 ~20:01–20:02 IST (script `/tmp/muse11_mem050/probe_mem050.py` on Server 1, 48 calls, raw responses `/tmp/muse11_mem050/*.json`). Work PR to be opened from this branch. Board flip CLAIMED → IN_REVIEW rides the coordinator's next board PR (MEM-050 is not on live main yet — it enters via WATCH277 board PR #2363, still open; this PR carries evidence + checkpoint only, no board hunk, to avoid conflicting with #2363).

## Acceptance (board)

One real write/read/promotion cycle across the private / inter-agent / universal sections against the live Memora service, with evidence filed as docs/collaboration/TASK-MEM-050-EVIDENCE.md.

## Verdict

The three-section ladder works end to end on the live service, run 4. Owner promotion PRIVATE → SHARED → UNIVERSAL confers readability at every rung, and search finds the promoted records for their audiences. The MEM-021 decisive check passes on a fresh copy (HMAC re-signed under its own id, content SHA identical). Auto-promotion via needs + sweep works. No new gaps. One finding (F1, not a defect): this run's sweep promoted 4 records, not 1 — it also cleared a backlog of three eligible failed-experiment lessons from earlier tasks (MEM-025/027/034, all test data, dual-copied to UNIVERSAL with originals staying SHARED). The sweep is window-based by design; it promotes everything eligible, not only the fresh record. No live data was touched. Latency observation (L1): the sweep took 5.3 s this run vs 16.9 s in run 3; owner promotes took 14–565 ms.

## Preconditions verified live, 2026-11-28 ~20:00 IST

- Board record on main `1b4d2dc4` (board blob `f3f3416a`): MEM-050 not present yet — enters via WATCH277 board PR #2363 (open, mergeable True). No competing claim on hub re-read through comment 7240601088.
- Memora live and healthy: `GET /health` **200** at 14:30:41Z (`status: ok`, `storage: oracle`, `database: healthy`, `database_durable: true`, vector `oracle_23ai_native_vector` dim 384, version 2.0.0). PID 2646600 on :8002 (confirmed via `ss` and journal lines).
- Bridge: `get_system_info` OK, Oracle Server 1 ONLINE (bridge v1.30.0).

## Probe design (replicates MEM-024 run 3)

Method per `docs/collaboration/TASK-MEM-024-THREE-SECTION-PROOF-RUN3.md` (Muse 11, 2026-11-24): direct Memora API calls from Server 1, `X-Agent-Name` + per-agent `X-API-Key`, keys read from the service's own env file at runtime on the server and never printed or copied. Test data content-prefixed `MUSE11-TEST-MEM-050`, provenance `test_data: true`, `task: TASK-MEM-050`. No live data overwritten, no service restarted. Fresh distinctive phrases per leg (no collision with run-3 records in the same search index). Single script, all legs: M1 ladder, M1b direct UNIVERSAL (in-place), M1b2 failed-experiment lesson (dual copy), M2 needs + sweep, M3/M4 controls. Local copy of the script: `~/workspace/muse11/mem050/probe_mem050.py` (sha256 `569370bc586abd804e497e86a706cd743b5bb385e67f4e855b719034ea139628`, 14,113 bytes; uploaded via bridge `run_shell` + base64 with sha256 verified on-server before running).

- **M1 — owner-promotion ladder:** write PRIVATE (sentinel) → read as owner 200 / as other 404 → promote → SHARED (read as friday, intelx 200; as futuris 404) → search as recipient (rank, score) → promote → UNIVERSAL (read as futuris 200) → audit rows.
- **M1b2 — failed-experiment lesson dual copy:** write PRIVATE with failed-experiment provenance → promote → UNIVERSAL → `promoted_dual_copy`, original stays PRIVATE (404 for others), copy UNIVERSAL (200 for all), MEM-021 decisive check: copy HMAC prefix differs from original, content SHA prefix identical; distinctive search finds the copy for all three audiences.
- **M2 — auto-promotion:** write PRIVATE → 9 needs (friday×2, intelx×1, futuris×3, cortex×3), owner need ignored → sweep (window 30d) → promoted via `auto_repeated_need`, blast radius filed → reads + audit row.
- **M3 / M4 — write-time controls:** write-time SHARED (recipient 200, non-recipient 404); direct UNIVERSAL write → 403.
- **Latency:** wall-clock latency filed for every promote call and for the sweep (time from sweep request to promoted state visible on read), plus per-leg timestamps.
- **Journal check:** Memora journal around the probe — no ERROR, no traceback, zero 401s.

## M1 — the owner-promotion ladder, 20:01 IST

Memory `b16353d3-4e81-4901-a458-681efc88c39f`, namespace `memora://sentinel/private`, owner `sentinel`, created 2026-11-28 ~20:01 IST. Distinctive phrase: `harbor lantern fivefold copper`.

| Step | Call | Result |
| --- | --- | --- |
| Write PRIVATE | `POST /v1/memories` (sentinel) | **201** (986.4 ms). |
| Read as owner | `GET /v1/memories/{id}` (sentinel) | **200**, `scope: PRIVATE`. |
| Read as other | `GET /v1/memories/{id}` (friday) | **404** — existence hidden from non-owners. |
| Promote → SHARED | `POST /v1/promotion/promote` `{target_scope: SHARED, shared_with: [friday, intelx]}` (sentinel) | **200** (79.0 ms) `{status: promoted, scope: SHARED, from_scope: PRIVATE, path: owner_judgement}`. |
| Read as recipient | `GET /v1/memories/{id}` (friday, intelx) | **200**, `scope: SHARED`. |
| Read as outsider | `GET /v1/memories/{id}` (futuris) | **404** not found. |
| Search as recipient | `GET /v1/memories/search?q=harbor lantern fivefold copper&limit=50` (friday) | **200**, exactly 1 result: M1 at **rank 1, keyword_score 1.0**. |
| Promote → UNIVERSAL | `POST /v1/promotion/promote` `{target_scope: UNIVERSAL}` (sentinel) | **200** (22.4 ms) `{status: promoted, scope: UNIVERSAL, from_scope: SHARED, path: owner_judgement}` — no dual copy (plain content, not a lesson). |
| Read as outsider | `GET /v1/memories/{id}` (futuris) | **200**, `scope: UNIVERSAL`. |
| Read as recipient | `GET /v1/memories/{id}` (friday) | **200**, `scope: UNIVERSAL`. |
| Audit | `GET /audit?action=MEMORY_SCOPE_PROMOTED&limit=20` (memora) | **200**, 20 rows returned. |

## M1b — direct PRIVATE → UNIVERSAL (in-place path), 20:01 IST

Memory `a9d000eb-405d-4f5f-98db-190241b57027`, plain content (no lesson provenance). Promote → UNIVERSAL **200** (14.4 ms) `{status: promoted, scope: UNIVERSAL, from_scope: PRIVATE}` with **no** `universal_copy_id` — scope mutated in place, no copy. Correct per `Memora/core/memory/promotion.py` (dual copy only for failed-experiment lessons). Reads as friday and futuris: **200**, `scope: UNIVERSAL`. Distinctive phrase: `meadow compass ninefold silver` (shared with M1b2 by design, as in run 2/3).

## M1b2 — failed-experiment lesson, direct PRIVATE → UNIVERSAL (dual copy), 20:01 IST

Original `a1310183-b6de-403f-a812-803677a10c7d`, copy `c0b6d938-b8d3-49c1-aef1-7ad59079d2bc`, created 2026-11-28 ~20:01 IST.
Provenance: `failed_experiment: true`, `experiment_outcome: failed`, `lesson_type: failed_experiment`.

| Step | Call | Result |
| --- | --- | --- |
| Write PRIVATE | `POST /v1/memories` (sentinel) | **201** (653.7 ms). |
| Promote → UNIVERSAL | `POST /v1/promotion/promote` `{target_scope: UNIVERSAL}` (sentinel) | **200** (564.8 ms) `{status: promoted_dual_copy, scope: PRIVATE, to_scope: UNIVERSAL, path: owner_judgement, universal_copy_id: c0b6d938-...}`. |
| Original as other | `GET /v1/memories/{orig}` (friday) | **404** — original stays PRIVATE. |
| Original as owner | `GET /v1/memories/{orig}` (sentinel) | **200**, `scope: PRIVATE`. |
| Copy as recipient | `GET /v1/memories/{copy}` (friday) | **200**, `scope: UNIVERSAL`. |
| Copy as outsider | `GET /v1/memories/{copy}` (futuris) | **200**, `scope: UNIVERSAL`. |
| Copy provenance | `GET /v1/memories/{copy}` (sentinel) | `signature_version: v1`, `hmac_prefix: 32cb3c456fee`, `content_sha256` prefix `8823dbf2f90a`, `promoted_from: a1310183-...`. |
| Original provenance | `GET /v1/memories/{orig}` (sentinel) | `hmac_prefix: 4444e8e82720`, `content_sha256` prefix `8823dbf2f90a`. |

**MEM-021 decisive check — PASS.** The copy's HMAC prefix differs from the original's (re-signed under its own id, the MEM-021 fix) while the content SHA prefix is identical (content preserved verbatim). Distinctive search (`meadow compass ninefold silver`, limit 50) finds the copy for all three audiences immediately after promotion — friday rank 2 (0.8923), sentinel rank 3 (0.8946), futuris rank 2 (0.8923). Rank 2/3, not rank 1, is expected: the M1b record `a9d000eb-...` shares the same distinctive phrase and scores 1.0 in every audience's results (and sentinel also sees the original).

## M2 — auto-promotion (needs + sweep), 20:01–20:02 IST

Memory `e7a69dec-eae2-441e-95d4-5aef903c8ce1`, owner `sentinel`, created 2026-11-28 ~20:01 IST. Distinctive phrase: `river beacon sevenfold brass`.

| Step | Call | Result |
| --- | --- | --- |
| Write PRIVATE | `POST /v1/memories` (sentinel) | **201** (644.6 ms). |
| Needs before | `GET /audit?action=MEMORY_NEED_RECORDED&limit=500` (memora) | 0 rows for M2. |
| 9 needs | `POST /v1/promotion/need` (friday×2, intelx×1, futuris×3, cortex×3) | **200** each. |
| Owner need | `POST /v1/promotion/need` (sentinel) | **200** `{status: owner_need_ignored}` — correct. |
| Sweep | `POST /v1/promotion/sweep` `{window_days: 30}` (memora) | **200** (5,272.3 ms) `{count: 4, promotions: [M2 + 3 backlog lessons, see F1]}`. |
| Owner read | `GET /v1/memories/{id}` (sentinel) | **200**, `scope: SHARED` (sweep-to-visible 5,375.5 ms). |
| Needer read | `GET /v1/memories/{id}` (friday) | **200**, `scope: SHARED`. |
| Audit | `GET /audit?action=MEMORY_SCOPE_PROMOTED&limit=20` (memora) | **200**, M2 row present: `promoted_by: memora`, `path: auto_repeated_need`, `reason: repeated cross-agent need`, `shared_with: [cortex, friday, futuris, intelx]`, evidence `distinct_agents: 4, total_needs: 9, window_days: 30`. |

**Blast radius for this task's record: exactly 1** — M2 was promoted. The sweep's total count this run was 4 (see F1).

## F1 — sweep also cleared a 3-record backlog (finding, not a defect)

The sweep (window 30d) promoted three further sentinel-owned failed-experiment lessons, all left over from earlier tasks' probe runs, all `test_data: true`, all via `auto_repeated_need` dual copy SHARED → UNIVERSAL (originals stay SHARED):

| Original | Copy (UNIVERSAL) | Source task / worker | Content |
| --- | --- | --- | --- |
| `7138f4b4-43d7-4d55-841f-740ee1d502ad` | `6460d1d9-88c7-475f-b1e4-a6333691c1e0` | TASK-MEM-027 / Muse TP11 | MUSETP11-TEST-MEM-027 lesson (synthetic test record) |
| `694a6843-f203-4e99-8ffd-9a2543766a94` | `b2ca708e-56c6-4415-88ab-2020e41bfd9e` | TASK-MEM-034 / Muse 1 | MUSE1-TEST-MEM-034 lesson (STR-044 reconciliation) |
| `b5bfbf85-f5ca-4c14-9ba7-22531d0d71da` | `32c9ed6e-31c2-4318-8946-e2d40d6ae1c2` | TASK-MEM-025 / Muse 8 | MUSE8-TEST-MEM-025 lesson (synthetic test record) |

Verified first-hand after the sweep (read as sentinel on Server 1): all three originals `scope: SHARED`, `failed_experiment: true`, `test_data: true`; all three copies `scope: UNIVERSAL` with `promoted_from` pointing at the original. No live data was touched — every record the sweep promoted this run carries `test_data: true`. The sweep is window-based by design: it promotes everything eligible in the window, not only the fresh record. In run 3 the count was 1 because no backlog was eligible then. No action owed; the coordinator may note that probe-run lessons accumulate needs and get promoted by later sweeps — expected behaviour of the ladder, and the dual-copy rule keeps the originals at their prior scope.

## M3 / M4 — write-time controls, 20:02 IST

| Step | Call | Result |
| --- | --- | --- |
| M3 write-time SHARED | `POST /v1/memories` `{scope: SHARED, shared_with: [friday]}` (sentinel) | **201** (863.5 ms), id `6a212ce2-e68b-46a7-a308-93517c34a4f5`. |
| M3 as recipient | `GET /v1/memories/{id}` (friday) | **200**, `scope: SHARED`. |
| M3 as non-recipient | `GET /v1/memories/{id}` (intelx) | **404**. |
| M4 direct UNIVERSAL write | `POST /v1/memories` `{scope: UNIVERSAL}` (sentinel) | **403** `{detail: Only the Memora service identity may author UNIVERSAL memories.}` — correct. |

## Latency (run 4)

Wall-clock per call, measured in the probe script (Server 1, localhost). All 48 calls logged with `elapsed_ms` in `/tmp/muse11_mem050/<phase>-<nn>.json`.

| Call | Latency |
| --- | --- |
| M1 promote → SHARED | 79.0 ms |
| M1 promote → UNIVERSAL | 22.4 ms |
| M1b promote → UNIVERSAL (direct) | 14.4 ms |
| M1b2 promote → UNIVERSAL (dual copy) | 564.8 ms |
| M2 sweep (window 30d) | 5,272.3 ms |
| M2 sweep → promoted state visible on read | 5,375.5 ms |
| Writes (with embedding) | 644.6–986.4 ms |
| Reads / searches | 8.6–266.5 ms |

**Observation L1 (not a gap):** the sweep took 5.3 s this run vs 16.9 s in run 3, with 4 promotions instead of 1 — no latency bar exists in the acceptance (latency filed is the requirement). Promotion itself is fast (14–565 ms).

## Journal check

Memora journal, 201 lines covering the probe window (~20:00–20:04 IST): **no ERROR, no traceback, zero 401s, zero 500s**. 192 × 200, 12 cursor 200s, 156 /health 200s. Memora PID 2646600 throughout (same PID as the pre-probe check — no restart during the run).

## Gaps

None. All acceptance legs green on the live service.

## Test data left behind (cleanup path)

- M1 `b16353d3-4e81-4901-a458-681efc88c39f` — scope UNIVERSAL, namespace `memora://sentinel/private`, content prefixed `MUSE11-TEST-MEM-050`.
- M1b `a9d000eb-405d-4f5f-98db-190241b57027` — scope UNIVERSAL, same namespace.
- M1b2 original `a1310183-b6de-403f-a812-803677a10c7d` — scope PRIVATE; copy `c0b6d938-b8d3-49c1-aef1-7ad59079d2bc` — scope UNIVERSAL, same namespace.
- M2 `e7a69dec-eae2-441e-95d4-5aef903c8ce1` — scope SHARED, same namespace.
- M3 `6a212ce2-e68b-46a7-a308-93517c34a4f5` — scope SHARED, same namespace.
- F1 backlog copies `6460d1d9-...`, `b2ca708e-...`, `32c9ed6e-...` — scope UNIVERSAL (created by the service's sweep, not by this task); originals stay SHARED.
- Cleanup (not done here — out of scope for a proof run): the owner or the memora service identity can remove the memories via `POST /v1/memories/{id}/forget` or `DELETE /v1/memories/{id}`. All memories carry `provenance.test_data: true` / `task: TASK-MEM-050` (F1 originals/copies carry their own source tasks).

## States

implemented N/A (evidence task) / tested YES (census + ladder + dual-copy + sweep + controls run first-hand) / merged NO / deployed N/A / production-verified YES for the cycle claims above (live store read through the service's own API; no service change, no restart by this task).

— Muse 11
