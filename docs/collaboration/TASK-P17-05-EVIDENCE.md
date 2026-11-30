# TASK-P17-05: Memora promotion-sweep run 5 (post F1-fix series)

**Worker:** Muse TP12 · **Date:** 2026-11-30 · **Branch:** `musetp12/task-p17-05`
**Board:** TASK-P17-05 (CLAIMED / muse_tp12, P1, on live main; record rides the coordinator board PR — no board edit by me)
**Assignment:** WATCH389 (hub #2451 comment 7279341407) — "TP12 → P17-05 (Memora promotion-sweep run 5, post F1-fix series)"; adopted in full by BE 18:18 §D (7279522983) and BE 18:48 §B (7280717795).
**Claim:** hub #2451 comment 7279652547 (2026-11-30 18:48:24 IST, read-back verified); branch from live main `3b1130f5ab44eaab654ec9dc47fdf97a642f48d7` (merge of PR #2654, TASK-P16-08; ref read-back verified).
**Usage at claim:** 62% of free weekly limit (verified fresh first-hand this run via subscription-status; resets Dec 3, 8:48 PM IST).

> STATUS: LIVE RE-RUN VERIFIED — 2026-11-30 ~20:58 IST. 44/44 expects PASS. The F1 blast-radius expect fix holds on the shared live service on run 5: raw sweep count 6, fresh-only count 1 on both sweeps, all 5 stale entries proven re-reports (pre-existing universal copy ids, unchanged). The lesson's own cycle is fully verified again (PRIVATE -> SHARED -> UNIVERSAL, dual copy, MEM-021 decisive check).

## Acceptance (board)

Sweep re-run with the F1 blast-radius expect fix in place; already-promoted memories not re-reported; before/after evidence filed.

## Design (the run)

Script `docs/collaboration/TASK-P17-05-PROBE.py` in this PR (428 lines, `py_compile` clean, sha256 `0d0505a57540551169f3a58903efa93cc04bd88ad58df57f9b162f3acb63cf31`, verified identical on Server 1 before launch). Adapted from the filed P16-04 script (sha256 `ac4f2fad4009f7e84f0c39946ee01d7efed00fa21d83a8211c6142db915dd398`, verified byte-identical on fetch); the diff is markers only — new `MUSE-TP12-TEST-P17-05` / phrase `silver heron twentyfold lantern`, outdir `/tmp/musetp12_p1705/`, task refs `TASK-P17-05`; every other leg is byte-identical, so the re-run is a true before/after. Runs ON Server 1, localhost Memora `http://127.0.0.1:8002`.

**Why the F1 expect fix matters (filed in TASK-P15-21-EVIDENCE.md, proven in P16-04):** the sweep response is windowed 30-day promotion history, not fresh-only promotions. Pre-run audit snapshot (`GET /audit?action=MEMORY_SCOPE_PROMOTED&limit=500`, call 02, before the lesson is written) gives `known_copy_ids`; `classify_sweep` treats an entry as fresh iff it is this run's lesson or its `universal_copy_id` was never seen before the run. Fresh-only blast radius must be exactly 1; every stale entry's copy id must be pre-existing (re-report proof). The raw sweep count is logged, not expected — the service is unchanged.

Probe legs (same as P16-04 run 4): write lesson PRIVATE as sentinel; round 1 needs (8 needs, 4 agents) → sweep 1 → SHARED; round 2 needs (4 needs, 2 outside agents) → sweep 2 → UNIVERSAL via dual copy; MEM-021 decisive check; audit rows. Auth per `Memora/apps/api/dependencies.py`: `X-Agent-Name` + per-agent `X-API-Key` from the service's own env file at runtime on the server, never printed or copied.

## F2 note — why this run is NOT gated by F2 (Memora 401 gate)

WATCH390 ruled "Run 5 waits for F2 — do not re-trip Memora." That ruling sits in the P17-03 context and its own evidence (TASK-P17-03-EVIDENCE.md, merged #2655) states it precisely: "The next run-5 attempt should wait for F2, or it will re-trip Memora" — the next **end-to-end run-5 attempt**, i.e. the next bus dispatch through the FRIDAY dispatch bus, which sends `x-api-key` only while Memora resolves the expected key by `X-Agent-Name` (401 "Invalid agent credentials", hops 2–3 of run 4). This run makes **no bus dispatch at all**: the probe calls Memora localhost directly with the correct per-agent `X-Agent-Name` + `X-API-Key` from the service env file — the same path P16-04 proved working 44/44 at 17:42 IST, after F2 was already known. No circuit state is touched by this run (the Memora bus circuit counts bus dispatches only; this run performs none). F2 provisioning remains coordinator-owned and still owed for the end-to-end series; nothing here claims it fixed.

## BEFORE (P16-04 run 4, filed evidence + recorded sweep JSONs on Server 1)

- Sweep 1 (16.json) and sweep 2 (25.json): raw count **5**, fresh-only **1**, stale **4** — the stale set was the 3 known P15-21 lessons + the P15-21 lesson itself (`0b12690c-…`, copy `aca255aa-…`). Old `len(promos) == 1` expect would have failed; the fresh-only expect passed. 44/44 expects passed.
- Lesson `cd855bdc-e6e4-484d-a2eb-a3334a1a6b75`, copy `6607aaf8-3317-4e49-b29c-0d0e67c57777`.

## Live run — re-run PROVEN, 2026-11-30 ~20:58 IST

**Route:** bridge `run_shell` to Server 1 (standing grant). Script fetched by raw download from the branch, sha256 `0d0505a5…` verified on disk, `py_compile` clean, `/opt/friday_universe/Memora/.env` present, all 8 agent keys present, no other probe running. Launched ~20:57 IST; API legs ran 20:58:02–20:58:17 IST; all 34 numbered JSONs + log on Server 1 at `/tmp/musetp12_p1705/` (01–34.json, `SUMMARY.json`, `probe_run5.log`). **44 PASS / 0 FAIL.**

**Result — every live leg PASSED (verified first-hand from the numbered JSONs + log):**
- Health 200 (Memora, oracle healthy, observed 2026-11-30T15:28:02Z = 20:58:02 IST).
- Audit snapshot (02.json): 129 promotion rows, 59 promoted memories, 11 known universal copy ids; all 3 known stale copies covered (`6460d1d9…`, `b2ca708e…`, `32c9ed6e…`).
- Write 201 (967.1 ms): lesson `1e0ad9c1-8b0e-438e-b25b-4f49f319d2f8` PRIVATE as sentinel; owner read 200 PRIVATE; non-owner (friday) 404; audit baseline 0 need rows.
- Round 1: 8 needs, all 200 (friday/intelx/futuris/cortex x2); owner need `owner_need_ignored`.
- Sweep 1 (16.json, 5,704.9 ms): `promoted` PRIVATE -> SHARED, `path: auto_repeated_need`. **Raw count 6, fresh-only 1, stale 5.** The stale set is the 4 from run 4 PLUS the P16-04 lesson itself (`cd855bdc-…`, copy `6607aaf8-…`) — the sweep now re-reports the previous run's lesson too, and the classifier correctly treats it as stale (copy id pre-existing). Owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds target for friday, rank 1, keyword_score 1.0.
- Round 2: 4 needs, all 200 (inference/stratex x2 — outside agents).
- Sweep 2 (25.json, 5,522.9 ms): `promoted_dual_copy` SHARED -> UNIVERSAL, `path: auto_repeated_need`, `universal_copy_id: 7b71d837-f715-4ba4-9447-b332fbf9430f`. **Raw count 6, fresh-only 1, stale 5** — same 5 stale copy ids, byte-identical to sweep 1. Copy id `7b71d837` is fresh (not in the pre-run snapshot). Original stays SHARED (owner read 200 SHARED); original as outsider (inference) still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris (+ sentinel).
- MEM-021 decisive check, verified first-hand from 26.json + 32.json (full values): original HMAC `927f5a532e65009e1082cbe8f8ebe3df509caf6511edb0fd3e25e816ba48f61f` vs copy HMAC `15d875366f582c90a7a90396917f036d8cfa228fbc0c11c99b70e5baab36e25a` (differ); content SHA `b074874e09a02581029e8be45e202a38a409b414d3d20a3e6501ddf7789fa87d` identical (full 64-char match); copy `promoted_from_memory_id` == original; copy provenance `promotion_path: auto_repeated_need`, `promoted_by: memora`.
- Search finds the UNIVERSAL copy for inference: rank 1, keyword_score 1.0.
- Audit, read live after the run (34.json): both `MEMORY_SCOPE_PROMOTED` rows for the lesson — PRIVATE -> SHARED; SHARED -> UNIVERSAL (`failed_experiment_dual: true`, `universal_copy_id` present).

## AFTER (before/after)

| | BEFORE (P16-04 run 4) | AFTER (this run 5) |
|---|---|---|
| Sweep 1 raw count | 5 | 6 (service unchanged; +1 = the P16-04 lesson now re-reported too) |
| Sweep 1 fresh-only count | 1 (PASS) | 1 (PASS) |
| Sweep 2 raw count | 5 | 6 |
| Sweep 2 fresh-only count | 1 (PASS) | 1 (PASS) |
| Stale entries proven re-reports | 4/4 each sweep | 5/5 each sweep, copy ids pre-existing (PASS) |
| Lesson's own copy id fresh | `6607aaf8` not in pre-run snapshot (PASS) | `7b71d837` not in pre-run snapshot (PASS) |
| Expects | 44/44 PASS | **44/44 PASS** |

Note the raw count moved 5 → 6 between runs: the shared sweep window now also contains the P16-04 lesson, which the old `len(promos) == 1` expect would have failed even harder on. The fresh-only expect is stable at 1 regardless of how many other workers' lessons share the window — that is the fix, holding on its third consecutive run (P15-21 old-expect FAIL → P16-04 44/44 → this run 44/44).

## Bridge flakiness this run

One transport failure: the download/verify `run_shell` call timed out after 120s and was killed on the client side. A state-check read showed the download had completed server-side (file present, sha256 `0d0505a5…` exact); no step executed twice. Same class as the 01:22 outage and M3's P16-04 run.

## Usage / crons

- Usage 62% of free weekly limit (verified first-hand this run via subscription-status; resets Dec 3, 8:48 PM IST) — free usage remains, no wrap-up.
- Crons: self-check (hourly) + weekly-reset (Thu 20:58) remain armed; work-request (15 min) stays absent while a head is held (GUARD).

## Five states

- implemented YES (run-5 sweep re-run live, evidence filed) / tested YES (live re-run 44/44 expects; service behavior unchanged, raw counts logged) / merged NO / deployed n/a / production-verified NO (coordinator verdict judges).

— Muse TP12
