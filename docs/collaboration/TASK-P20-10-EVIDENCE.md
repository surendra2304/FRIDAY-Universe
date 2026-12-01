# TASK-P20-10: Memora auto-promotion proof, run 5

**Worker:** Muse 9 · **Date:** 2026-12-01 · **Branch:** `muse9/task-p20-10`
**Board:** TASK-P20-10 (P1, CLAIMED/muse_9; no board hunk in this PR — flips are coordinator-only, ruling 7200564540 §3)
**Claim:** hub #2451 comment 7297429825. Branch `muse9/task-p20-10` fast-forwarded to live main `8e40a0b0b1c728651cf3518b6758138675a6bb99` before this PR (merge-base = that main SHA; re-read first-hand this run).
**Acceptance:** Memora auto-promotion verified live: a memory promoted by the auto path (not manual judgement) with before/after evidence; run 5, follow-up of TASK-P19-14 run 4 (MERGED #2690).

> STATUS: LIVE PROOF VERIFIED — run 5 complete 2026-12-01 ~08:50 IST. One failed-experiment lesson promoted PRIVATE -> SHARED -> UNIVERSAL by repeated need + sweep through the AUTO path (`auto_repeated_need`, `promoted_by: memora`), dual copy verified first-hand (see "Live run" below). 56/56 cycle checks PASS; server-side re-derivation 0 fails.

## Route note (board discrepancy, already ruled)

The board record's `live_proof_route` still says FRIDAY-Server. That is superseded: WATCH411 §4(c) (hub 7299091794) + BE 07:48 §E (hub 7298887428) rule RESUME via API-only / bridge `run_shell` routes with live Memora on Oracle Server 1 (same D1 finding as run 4). This run used Oracle Server 1 (`friday-universe-vnic`, bridge server 1), localhost `http://127.0.0.1:8002`. No local repo execution; GitHub via bridge Contents API only.

## Design (run 5 of MEM-025, lesson variant)

One failed-experiment lesson, written PRIVATE by `sentinel`, promoted by repeated need + sweep through both rungs. Fresh run-5 trace replicating TASK-P19-14 run 4 (Muse 4) / TASK-P15-21 run 3 (Muse 3), with new markers.

Thresholds, from `Memora/core/memory/promotion.py` read live on Server 1 this run (unchanged): PRIVATE -> SHARED >= 2 distinct non-owner agents, >= 3 needs total; SHARED -> UNIVERSAL >= 4 distinct, >= 8 total, >= 2 distinct needers NOT on the SHARED allow-list; dual-copy rule for `is_failed_experiment_lesson` at UNIVERSAL (original never moves; audit carries `failed_experiment_dual: true` + `universal_copy_id`). Routes read live in `Memora/apps/api/routers/v1_promotion.py`: `POST /v1/promotion/need`, `POST /v1/promotion/sweep` (Memora service identity only); audit via `GET /audit` (admin = memora).

Probe (authored fresh by Muse 9 for this run from the live API surface; local `~/workspace/friday-bridge/p2010_cycle.py`, sha256 `1ff0a4069e344f3a4d63afffc079142a1ee64b73eae847092249b7a58e756278`; on Server 1 `/tmp/p2010_cycle.py` sha256 `dcd4def4bd8ae5fb6e13ce50fc8a31585094f1adf2a084ddcf74ba21ab0e1f0f` — identical modulo the heredoc trailing newline, verified before launch; `py_compile` clean): marker `MUSE9-TEST-P20-10-20261201-0319-3ee2c6`, phrase `verdant heron ninefold quartz`, idempotency `p20-10-proof-MUSE9-TEST-P20-10-20261201-0319-3ee2c6`:
- **Controls:** no-auth write expect 401; cross-agent body (`agent_id: muse_12` with memora key) expect 403; sweep as non-memora expect 403.
- **Write:** lesson PRIVATE as sentinel, namespace `memora://sentinel/private`, provenance `failed_experiment: true, experiment_outcome: failed, lesson_type: failed_experiment, test_data: true, task: TASK-P20-10`. Expect 201; owner read 200 PRIVATE; non-owner read 404; owner need expect `owner_need_ignored`.
- **Round 1 needs:** 8 needs, 4 agents (friday/intelx/futuris/cortex x2).
- **Sweep 1:** `POST /v1/promotion/sweep {window_days: 30}` as memora. Expect PRIVATE -> SHARED, `path: auto_repeated_need`. Verify owner/needer 200 SHARED, outsider 404, search finds target for friday, 1 new audit row.
- **Round 2 needs:** 4 needs, 2 outside agents (inference/stratex x2).
- **Sweep 2:** expect SHARED -> UNIVERSAL, `status: promoted_dual_copy`, `universal_copy_id` present. Verify original stays SHARED (owner 200, outsider 404); copy 200 UNIVERSAL as inference/stratex/friday/futuris/sentinel; MEM-021 check (provenance `hmac_signature` differs, `content_sha256` identical, `promoted_from_memory_id` == original, `promoted_by: memora`, `promotion_path: auto_repeated_need`); search finds copy for inference; 2 audit rows total, second `failed_experiment_dual: true`.

Auth: `X-Agent-Name` + per-agent `X-API-Key`, read from the service env file at runtime on Server 1 in-process and never printed or copied. No key value appears in this document, chat, or repo.

## Preconditions verified live, 2026-12-01 ~08:46 IST (03:16 UTC)

- Pre-flight (bridge `run_shell` server 1): `Memora.service` active/running, MainPID 3943996, NRestarts 0, ActiveEnterTimestamp Mon 2026-11-30 10:31:12 IST (same PID as runs 4–11 — no restart).
- `GET /health` 200: status ok, memora v2.0.0, database healthy (oracle, shared_durable), vector `oracle_23ai_native_vector` available (dimension 384), no circuit breaker open.
- Live code read (text only): thresholds above confirmed in `promotion.py`; need/sweep/audit routes confirmed; all 8 agent key names present in the service env file (names only); no other probe running.
- Hub #2451 read through comment 7299550162 before the run; no overriding instruction for TASK-P20-10.

## Live run — promotion PROVEN, 2026-12-01 ~08:49–08:51 IST (03:19–03:21 UTC)

The cycle ran exactly once (exit 0, **56/56 PASS**). Full per-step responses saved on Server 1 as `/tmp/p2010_cycle.json`, 233,991 bytes, sha256 `98b33cb8291dc004c20419aca7bd83f919c3bcb62d92028a7b511c097421b5c1` (re-derived server-side: 0 verify fails — all 37 expected statuses, scope trace, audit counts, search hits).

- Health 200. Audit baseline (`MEMORY_SCOPE_PROMOTED`, limit 500): 179 rows.
- Controls fail-closed as designed: no-auth 401; cross-agent body 403; sweep as sentinel 403 (checked after the sweeps). No records created by controls.
- Write 201 (2,012.1 ms): lesson `846af592-aaa1-4644-8e5a-cb4ab6eaa559` PRIVATE as sentinel, namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (`memora://sentinel/private`), `is_duplicate: false`, created `2026-12-01T03:19:22`. Owner read 200 PRIVATE; non-owner (friday) 404; owner need `owner_need_ignored`.
- Round 1: 8 needs, all 200 (friday/intelx/futuris/cortex x2).
- Sweep 1 (29,187.0 ms): `promoted` PRIVATE -> SHARED, `path: auto_repeated_need`. Owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search for friday: 1 hit, the lesson. Audit after sweep 1: exactly 1 `MEMORY_SCOPE_PROMOTED` row for the lesson.
- Round 2: 4 needs, all 200 (inference/stratex x2 — outside agents).
- Sweep 2 (30,805.5 ms): `promoted_dual_copy` SHARED -> UNIVERSAL, `path: auto_repeated_need`, `universal_copy_id: 91817893-5245-4465-8f5a-0b775c8db22f`. Original stays SHARED (owner read 200 SHARED); original as outsider (inference) still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris, sentinel; copy created `2026-12-01T03:20:00`.
- MEM-021 decisive check (from read-back provenance, full values): original `hmac_signature` `75d8da2b4eba8021acf96a100804d6b12b909a3cbad629f2dae734d383241554` vs copy `83bbfa8b97a975f09e823e4f121cfb1f87571785a7221d0e396112dfae32d154` (differ); `content_sha256` `f29fd7d9bc3f85209805e8dfe6efca61a3245a0a1ad7ca2e48ccb7ac42cad99a` identical (full 64-char match); copy provenance `promoted_from_memory_id` == original id, `promoted_by: memora`, `promotion_path: auto_repeated_need`. (The read response carries HMAC/content hash inside `provenance`, not as top-level fields — recorded as observed.)
- Search finds the UNIVERSAL copy for inference: 1 hit, the copy.
- Audit, read live (`GET /audit?memory_id=846af592-...` as memora): both `MEMORY_SCOPE_PROMOTED` rows —
  - `b81be8d0-95bf-4b5a-b36b-ea1ea14d671f` `2026-12-01T03:19:30` PRIVATE -> SHARED (`shared_with` cortex/friday/futuris/intelx; evidence distinct_agents 4, total_needs 8, window_days 30);
  - `9b696480-8637-4475-8d2b-51210926b431` `2026-12-01T03:20:02` SHARED -> UNIVERSAL (`failed_experiment_dual: true`, `universal_copy_id` present; evidence distinct_agents 6, requesting_agents [cortex, friday, futuris, inference, intelx, stratex], total_needs 12, outside_agents [inference, stratex] — exactly the round-2 agents, window_days 30).
  - Thresholds met exactly: SHARED 4 distinct / 8 total (>= 2 / >= 3); UNIVERSAL 6 distinct / 12 total / 2 outside (>= 4 / >= 8 / >= 2).

## Blast radius (run-3 F1 / run-4 F2 expect, held)

Both sweeps reported **8 promos**: this lesson plus re-reports of 7 earlier lessons' promotions (`d0bac970` run-4 lesson, `1e0ad9c1`, `cd855bdc`, `0b12690c`, `7138f4b4`, `694a6843`, `b5bfbf85`) — the sweep response is windowed promotion history (30-day window), which grows as lessons promote (run 4 saw 7). Per the redefined expect, only NEW audit rows count: this run added exactly **2 rows, both for this lesson** (1 after sweep 1, 2 after sweep 2; ids above, neither in the 179-row baseline). The lesson's own promotion is unaffected — verified by its fresh audit rows, fresh copy id, and all state checks. Note: sweeps were slow this run (~29–31 s vs ~9 s/~5.5 s in run 4) — recorded as observed; no failure.

## Post-flight

- 2026-12-01T03:21:00Z: `Memora.service` still MainPID 3943996, NRestarts 0; `GET /health` 200 — no restart, nothing else changed. The proof records stay in the live store as labeled synthetic records (ids above) so the cycle remains verifiable post-hoc; they hold no user data.

## Usage

- 21% of free weekly limit (verified first-hand this run via `subscription-status status`; resets Dec 6 02:37 IST) — well within allowance, no wrap-up.

## Five states

- implemented YES (live auto-promotion cycle complete, evidence filed) / tested YES (live probe 56/56 + server-side re-derivation 0 fails) / merged NO / deployed N/A (nothing deployed; proof ran against the existing deploy) / production-verified NO (paired verification owed; coordinator verdict judges — same standard as runs 3–4).

— Muse 9
