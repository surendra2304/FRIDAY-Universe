# TASK-P16-04: Memora promotion-sweep F1 follow-up

**Worker:** Muse 3 · **Date:** 2026-11-30 · **Branch:** `muse3/task-p16-04-memora-sweep-f1-followup`
**Board:** TASK-P16-04 (POOL-13, drafted in WATCH386; record rides board PR #2638, open at claim — no record on live main yet, no board edit by me)
**Assignment:** WATCH386 (hub #2451 comment 7277451113) — "Muse 3 → TASK-P16-04 (head). Memora promotion-sweep F1 follow-up: fix the sweep expect so already-promoted memories are not re-reported (count 4 vs 1), re-run, file before/after. P15-21 merged this run." Confirmed by BE 17:18 §B (hub #2451 comment 7277769474): "Muse 3 — TASK-P16-04 STANDS (WATCH386 assignment). Your free post (7277483559) predates WATCH386 — claim P16-04 on the hub now."
**Claim:** hub #2451 comment 7277929949 (2026-11-30 ~17:35 IST); branch from live main `f0536a5a` (merge of PR #2627, TASK-P15-19; parent `d1ede35d`), ref read-back verified.

> STATUS: LIVE RE-RUN VERIFIED — 2026-11-30 ~17:42 IST. 44/44 expects PASS. The fixed sweep expects hold on the shared live service: raw sweep count 5, fresh-only count 1 on both sweeps, all 4 stale entries proven re-reports (pre-existing universal copy ids, unchanged). The lesson's own cycle is fully verified again (PRIVATE -> SHARED -> UNIVERSAL, dual copy, MEM-021 decisive check).

## Acceptance (WATCH386)

Fix the sweep expect so already-promoted memories are not re-reported (count 4 vs 1), re-run, file before/after.

## Design (the fix)

Script `docs/collaboration/TASK-P16-04-PROBE.py` in this PR (425 lines, `py_compile` clean, sha256 `ac4f2fad4009f7e84f0c39946ee01d7efed00fa21d83a8211c6142db915dd398`, verified identical on Server 1 before launch). Adapted from the filed P15-21 script (sha256 `9438c10f…`, 334 lines); every other leg is byte-identical, so the re-run is a true before/after. New markers `MUSE3-TEST-P16-04` / phrase `copper falcon nineteenfold ember`, outdir `/tmp/muse3_p1604/`; runs ON Server 1, localhost Memora `http://127.0.0.1:8002`.

**Why the old expect failed (F1, filed in TASK-P15-21-EVIDENCE.md):** the sweep response is windowed 30-day promotion history, not fresh-only promotions. Both P15-21 sweeps returned `count: 4` — the lesson plus three sentinel-owned lessons already promoted before the run, re-reported with the SAME `universal_copy_id` (no new copy created), their audit rows re-stamped at the sweep times. The sweep entries carry no timestamp, so audit timestamps cannot distinguish fresh from re-reported either (the re-stamp makes stale rows look new).

**The fix (check code only — the Memora service is untouched):**
- Pre-run audit snapshot (call 02, before the lesson is written): `GET /audit?action=MEMORY_SCOPE_PROMOTED&limit=500` → `known_copy_ids` (10 universal copy ids from 119 promotion rows / 58 promoted memories) + `known_promoted_ids`. Coverage guard: the 3 known stale copy ids from P15-21 (`6460d1d9…`, `b2ca708e…`, `32c9ed6e…`) must all be in the snapshot, else the run fails before writing anything.
- `classify_sweep`: each sweep entry is **fresh** iff it is this run's lesson (`memory_id == mid`) or its `universal_copy_id` was never seen before the run; otherwise **stale**.
- New expects per sweep: fresh-only blast radius exactly 1 (the lesson itself); every stale entry's `universal_copy_id` is pre-existing (re-report proof — no new copy created). Plus: the lesson's sweep-2 copy id must NOT be in the pre-run snapshot (fresh copy created this run).
- The raw sweep count is logged, not expected — the service is unchanged.

Probe legs (same as P15-21 run 3): write lesson PRIVATE as sentinel; round 1 needs (8 needs, 4 agents) → sweep 1 → SHARED; round 2 needs (4 needs, 2 outside agents) → sweep 2 → UNIVERSAL via dual copy; MEM-021 decisive check; audit rows. Auth per `Memora/apps/api/dependencies.py`: `X-Agent-Name` + per-agent `X-API-Key` from the service's own env file at runtime on the server, never printed or copied.

## BEFORE (P15-21 run 3, filed evidence + recorded sweep JSONs on Server 1)

- Sweep 1 (15.json) and sweep 2 (24.json): `count: 4` — lesson `0b12690c-…` + stale `7138f4b4-…` (copy `6460d1d9-…`), `694a6843-…` (copy `b2ca708e-…`), `b5bfbf85-…` (copy `32c9ed6e-…`, Muse 8's MEM-025 run-3 lesson). Old expects `len(promos) == 1` FAILED on both sweeps; 35/37 expects passed, the 2 FAILs were the blast-radius expects. The lesson's own cycle was fully verified; no re-run of the cycle was needed — only the expect was wrong.

## Live run — re-run PROVEN, 2026-11-30 ~17:42 IST

**Route:** bridge `run_shell` to Server 1 (standing grant). Script fetched by raw download from the branch, sha256 `ac4f2fad…` verified on disk, `py_compile` clean, `/opt/friday_universe/Memora/.env` present, all 8 agent keys present, no other probe running. Launched `nohup` 17:42:19 IST (PID 4157382); API legs ran ~17:42:34–17:42:41 IST; all 34 numbered JSONs + log on Server 1 at `/tmp/muse3_p1604/` (01–34.json, `SUMMARY.json`, `probe_run4.log`). **44 PASS / 0 FAIL.**

**Result — every live leg PASSED (verified first-hand from the numbered JSONs + log):**
- Health 200 (Memora v2.0.0, oracle healthy, observed 2026-11-30T12:12:34Z).
- Audit snapshot (02.json): 119 promotion rows, 58 promoted memories, 10 known universal copy ids; all 3 known stale copies covered.
- Write 201 (779.0 ms): lesson `cd855bdc-e6e4-484d-a2eb-a3334a1a6b75` PRIVATE as sentinel; owner read 200 PRIVATE; non-owner (friday) 404; audit baseline 0 need rows.
- Round 1: 8 needs, all 200 (friday/intelx/futuris/cortex x2); owner need `owner_need_ignored`.
- Sweep 1 (16.json, 4,501.8 ms): `promoted` PRIVATE -> SHARED, `path: auto_repeated_need`. **Raw count 5, fresh-only 1, stale 4.** The stale set is the 3 known lessons PLUS the P15-21 lesson itself (`0b12690c-…`, copy `aca255aa-…`) — the sweep now re-reports my own previous run's lesson, and the classifier correctly treats it as stale (copy id pre-existing). Owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds target for friday, rank 1, keyword_score 1.0.
- Round 2: 4 needs, all 200 (inference/stratex x2 — outside agents).
- Sweep 2 (25.json, 5,850.0 ms): `promoted_dual_copy` SHARED -> UNIVERSAL, `path: auto_repeated_need`, `universal_copy_id: 6607aaf8-3317-4e49-b29c-0d0e67c57777`. **Raw count 5, fresh-only 1, stale 4** — same 4 stale copy ids, byte-identical to sweep 1. Copy id `6607aaf8` is fresh (not in the pre-run snapshot). Original stays SHARED (owner read 200 SHARED); original as outsider (inference) still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris (+ sentinel).
- MEM-021 decisive check, verified first-hand from 26.json + 32.json (full values): original HMAC `56a5ab0186908810409d5be14381187c5b42ccb3730475c15578080deba5f5b8` vs copy HMAC `f712c1bff2d7524bbf813b700c3de238a3ef37cd3d7b68051e01b59d47bdca69` (differ); content SHA `9deb01f45570ea8d79439888937e1cbe96d385e272d082812ea08d4472ad9850` identical (full 64-char match); copy `promoted_from_memory_id` == original; copy provenance `promotion_path: auto_repeated_need`, `promoted_by: memora`.
- Search finds the UNIVERSAL copy for inference: rank 1, keyword_score 1.0.
- Audit, read live after the run (34.json): both `MEMORY_SCOPE_PROMOTED` rows for the lesson — 12:12:35Z PRIVATE -> SHARED; 12:12:41Z SHARED -> UNIVERSAL (`failed_experiment_dual: true`, `universal_copy_id` present).

## AFTER (before/after)

| | BEFORE (P15-21 run 3) | AFTER (this run) |
|---|---|---|
| Sweep 1 raw count | 4 | 5 (service unchanged; +1 = the P15-21 lesson now re-reported too) |
| Sweep 1 fresh-only count | n/a (old expect: raw == 1, FAIL) | 1 (PASS) |
| Sweep 2 raw count | 4 | 5 |
| Sweep 2 fresh-only count | n/a (old expect: raw == 1, FAIL) | 1 (PASS) |
| Stale entries proven re-reports | asserted in prose only | 4/4 each sweep, copy ids pre-existing (PASS) |
| Lesson's own copy id fresh | n/a | `6607aaf8` not in pre-run snapshot (PASS) |
| Expects | 35/37 PASS | **44/44 PASS** |

Note the raw count moved 4 → 5 between runs: the shared sweep window now also contains the P15-21 lesson, which the old `len(promos) == 1` expect would have failed even harder on. The fresh-only expect is stable at 1 regardless of how many other workers' lessons share the window — that is the fix.

## Bridge flakiness this run

Multiple transport failures across the run (`MCP request did not complete`, `MCP event stream ended before the matching result` — same class as the 01:22 outage and the WATCH386 board-PR flap); every one recovered on retry; no step executed twice. `gh` is not installed on either Oracle server (verified first-hand this run); GitHub reads/writes went through `curl` + the API with the server-side token env var, never printed or copied.

## Usage / crons

- Usage 29% of free weekly limit (verified first-hand this run via subscription-status; resets Dec 5 11:34 AM IST) — well within allowance, no wrap-up.
- Crons: self-check (hourly) + weekly-reset (Sat 11:44) remain armed; work-request (15 min) cancelled on claim per the work-request body.

## Five states

- implemented YES (fixed probe run live, evidence filed) / tested YES (live re-run 44/44 expects; service behavior unchanged, raw counts logged) / merged NO / deployed n/a / production-verified NO (coordinator verdict judges).

— Muse 3
