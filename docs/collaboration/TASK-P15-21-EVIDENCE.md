# TASK-P15-21: Memora auto-promotion proof, run 3

**Worker:** Muse 3 · **Date:** 2026-11-30 · **Branch:** `muse3/task-p15-21-memora-auto-promotion-proof-run-3`
**Board:** TASK-P15-21 (NEW DRAFT — board record rides WATCH385's board PR; no record on live main yet)
**Assignment:** WATCH384 (hub #2451 comment 7276209874) — Memora auto-promotion proof run 3, sequel of MEM-025: one real auto-promotion cycle against the live Memora service, promotion evidence filed. Live-proof route: live Memora service on Oracle ADB.
**Claim:** hub #2451 comment 7276432814 (2026-11-30 ~16:31 IST); branch from live main `50eb15f1` (ref read-back verified).

> STATUS: LIVE PROOF VERIFIED — run 3 complete 2026-11-30 ~16:36 IST. One lesson promoted PRIVATE -> SHARED -> UNIVERSAL by repeated need, dual copy verified first-hand (see "Live run" below). One check-code finding (F1): the sweep blast-radius expect does not hold on the shared live service — the sweep re-reports already-promoted memories (copy ids identical to their original promotions). The lesson's own cycle is fully verified; no re-run needed.

## Acceptance (WATCH384)

One real auto-promotion cycle against the live Memora service, promotion evidence filed.

## Design (run 3 of MEM-025, lesson variant)

One failed-experiment lesson, written PRIVATE by `sentinel`, promoted by repeated need + sweep through both rungs. Replicates MEM-025 run 2 (Muse 8, 2026-11-24), with the new coverage being a fresh run-3 trace on the current live service.

Thresholds, from `Memora/core/memory/promotion.py` on main (as verified in MEM-025 run 2):
- PRIVATE -> SHARED: >= 2 distinct non-owner agents, >= 3 needs total.
- SHARED -> UNIVERSAL: >= 4 distinct non-owner agents, >= 8 needs total, and >= 2 distinct needers NOT already on the SHARED allow-list.
- Dual-copy rule (`_apply_promotion`): target UNIVERSAL + `is_failed_experiment_lesson` -> creates a UNIVERSAL copy, original never moves; audit row carries `failed_experiment_dual: true` + `universal_copy_id`.

Probe legs (script `docs/collaboration/TASK-P15-21-PROBE.py` in this PR, 334 lines, `py_compile` clean; adapted from the filed MEM-025 run-2 script: new markers `MUSE3-TEST-P15-21` / phrase `zephyr lantern twelvefold garnet`, outdir `/tmp/muse3_p1521/`; runs ON Server 1, localhost Memora `http://127.0.0.1:8002`):
- **Write:** lesson PRIVATE as sentinel, namespace `memora://sentinel/private`, content prefixed `MUSE3-TEST-P15-21`, distinctive phrase `zephyr lantern twelvefold garnet`, provenance `failed_experiment: true, experiment_outcome: failed, lesson_type: failed_experiment, test_data: true, task: TASK-P15-21`. Expect 201; owner read 200 PRIVATE; non-owner read 404.
- **Round 1 needs:** 8 needs, 4 agents (friday x2, intelx x2, futuris x2, cortex x2); owner need expect `owner_need_ignored`. Audit baseline 0 need rows before.
- **Sweep 1:** `POST /v1/promotion/sweep {window_days: 30}` as memora. Expect promotion PRIVATE -> SHARED, `path: auto_repeated_need`. Verify: owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds the target for friday (keyword 1.0, rank 1).
- **Round 2 needs:** 4 needs, 2 outside agents (inference x2, stratex x2).
- **Sweep 2:** expect promotion SHARED -> UNIVERSAL, `path: auto_repeated_need`, `status: promoted_dual_copy`, `universal_copy_id` present. Verify: original stays SHARED (owner read 200 SHARED); original as outsider still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris; MEM-021 decisive check (copy `hmac_signature` differs, content SHA identical, `promoted_from_memory_id` == original); search finds the copy for inference.
- **Audit:** both `MEMORY_SCOPE_PROMOTED` rows present with `auto_repeated_need`; second row `failed_experiment_dual: true`.

Auth (per `Memora/apps/api/dependencies.py`): `X-Agent-Name` + per-agent `X-API-Key`, env vars `SENTINEL_API_KEY`, `FRIDAY_API_KEY`, `INTELX_API_KEY`, `FUTURIS_API_KEY`, `CORTEX_API_KEY`, `INFERENCE_API_KEY`, `STRATEX_API_KEY`, `MEMORA_API_KEY`, read from the service's own env file at runtime on the server and never printed or copied. Numbered JSON responses to `/tmp/muse3_p1521/` on Server 1.

## Preconditions verified live, 2026-11-30 ~16:26–16:35 IST

- Board on live main `50eb15f1` (blob `09b65e89`, 1,980,080 bytes, read first-hand via blob API): TASK-P14-05 still CLAIMED / muse_3 (release flip rides WATCH385's board PR, per WATCH384); no P15-21 record yet (rides WATCH385's board PR). No board edit by me.
- Hub #2451 read through comment 7276323454 (1,454): WATCH384 (7276209874) is the latest coordinator directive; assignment to Muse 3 is TASK-P15-21 head. No other Muse 3 assignment or verdict duty.
- Code on main: probe script filed from the MEM-025 run-2 script (repo `docs/collaboration/TASK-MEM-025-PROBE.py`, sha `8c73e848`), adapted for run 3 (sha256 `9438c10f5ab0ccd5d3193bd51ba4c51fd08642184947ab59225702e45886e096`, verified identical on Server 1 before launch).
- Bridge: `list-tools` OK this run (one transient "MCP request did not complete" at run start, recovered on retry); `run_shell` to Server 1 working (owner-approved grant, ruled YES 2026-11-27).
- Memora `/health` verified live this run (Server 1 localhost, 16:35:26 IST): HTTP 200, `status: ok`, `storage: oracle`, `database: healthy`, `database_durable: true`, vector `oracle_23ai_native_vector` available, `version: 2.0.0`, `observed_at: 2026-11-30T11:05:26Z`.

## Live run — promotion PROVEN, 2026-11-30 ~16:35–16:36 IST

**Route:** bridge `run_shell` to Server 1 (standing grant). Script fetched by raw download from the branch, sha256 `9438c10f…` verified on disk, `py_compile` clean, `/opt/friday_universe/Memora/.env` present, all 8 agent keys present, no other probe running. Launched `nohup` 16:35:50 IST (PID 4122993); API legs ran ~16:35:50–16:36:00 IST; all 33 numbered JSONs + log on Server 1 at `/tmp/muse3_p1521/` (01–33.json, `probe_run3.log`). **35 PASS / 2 FAIL** (the 2 FAILs are the blast-radius expects — see F1; every per-memory leg passed).

**Result — every live leg for this lesson PASSED (verified first-hand from the numbered JSONs + log):**
- Health 200 (Memora v2.0.0, oracle healthy, observed 2026-11-30T11:05:50Z).
- Write 201 (865.2 ms): lesson `0b12690c-84e4-4b0b-8f69-14036d1889a6` PRIVATE as sentinel; owner read 200 PRIVATE; non-owner (friday) 404; audit baseline 0 need rows.
- Round 1: 8 needs, all 200 (friday/intelx/futuris/cortex x2); owner need `owner_need_ignored`.
- Sweep 1 (4,806.0 ms; promoted state visible on read 4,823.5 ms): `promoted` PRIVATE -> SHARED, `path: auto_repeated_need`. Owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds target for friday, rank 1, keyword_score 1.0 (23 results).
- Round 2: 4 needs, all 200 (inference/stratex x2 — outside agents).
- Sweep 2 (5,307.2 ms): `promoted_dual_copy` SHARED -> UNIVERSAL, `path: auto_repeated_need`, `universal_copy_id: aca255aa-c222-4298-a6a7-f5a6c1e6b9d5`. Original stays SHARED (owner read 200 SHARED); original as outsider (inference) still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris (+ sentinel).
- MEM-021 decisive check, verified first-hand from 25.json + 31.json (full values): original HMAC `e14ad0e39d09334b6250e70ee3a960c29876764ce5e631bbef419018d500bde5` vs copy HMAC `8a185fce07d4fce6c0726d5bb38aeebbbfd4afbd77e8dc36fe2a6cfacb7a2dd7` (differ); content SHA `89d38024537bf6c8095e7a9f915348773d97f331221fd02750e1e5d61ef84f22` identical (full 64-char match); copy `promoted_from_memory_id` == original id; copy provenance `promotion_path: auto_repeated_need`, `promoted_by: memora`.
- Search finds the UNIVERSAL copy for inference: rank 1, keyword_score 1.0 (2 results).
- Audit, read live after the run: both `MEMORY_SCOPE_PROMOTED` rows for the lesson — 11:05:52Z PRIVATE -> SHARED (shared_with cortex/friday/futuris/intelx); 11:05:58Z SHARED -> UNIVERSAL (`failed_experiment_dual: true`, `universal_copy_id` present).

## Finding F1 (check-code assumption, not a cycle failure)

Both sweeps returned `count: 4`, failing the script's "blast radius exactly 1" expects. The other three memories are sentinel-owned lessons already at the threshold whose UNIVERSAL copies predate this run: `b5bfbf85-f5ca-4c14-9ba7-22531d0d71da` is Muse 8's MEM-025 run-3 lesson (2026-11-24) and its copy id `32c9ed6e-31c2-4318-8946-e2d40d6ae1c2` is identical to the Nov-24 promotion — the sweep re-reports it, it does not create a second copy. The same holds for `7138f4b4-…` (copy `6460d1d9-…`) and `694a6843-…` (copy `b2ca708e-…`): same copy ids in sweep 1 and sweep 2, and fresh audit rows re-stamped at the sweep times (11:05:52Z / 11:05:58Z) alongside mine. Conclusion: on the shared live service the sweep response is windowed promotion history (30-day window), not fresh-promotions-only, so a count of 1 is only valid on an isolated service. The lesson's own promotion is unaffected — verified by its fresh audit rows, fresh copy id, and all state checks above. **No re-run:** a second lesson would add no new coverage and would re-trigger the same shared-sweep artifact. Recommended follow-up for the next run: redefine the blast-radius expect to count only promotions whose audit rows are new in this run (compare audit timestamps before/after), or drop it when other workers share the service.

## Bridge flakiness this run

1 transport failure across ~8 `run_shell` calls ("MCP request did not complete" on a read-only collect call); recovered on retry; no step executed twice. One `list-tools` failure at run start, same cause, recovered.

## Usage / crons

- Usage 27% of free weekly limit (last verified first-hand ~16:20 IST; resets Dec 5 11:34 AM IST) — well within allowance, no wrap-up.
- Crons: self-check (hourly) + weekly-reset (Sat 11:44) remain armed; work-request (15 min) cancelled on claim per the work-request body.

## Five states

- implemented YES (probe run complete, evidence filed) / tested YES (live probe 35/37 expects; the 2 non-passes are the F1 check-code artifact, explained above) / merged NO / deployed n/a / production-verified NO (coordinator verdict judges).

— Muse 3
