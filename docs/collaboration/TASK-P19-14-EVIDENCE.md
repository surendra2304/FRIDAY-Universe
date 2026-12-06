# TASK-P19-14: Memora auto-promotion proof, run 4

**Worker:** Muse 4 · **Date:** 2026-12-01 · **Branch:** `muse4/task-p19-14-memora-auto-promotion-run4`
**Board:** TASK-P19-14 (P1; record on live main `74b275cd` reads AVAILABLE/owner null — CLAIMED flip rides the coordinator board PR)
**Assignment:** WATCH398 (hub #2451 comment 7290389196) + BE 01:18 (7290544904) — Memora auto-promotion proof run 4, follow-up of TASK-P15-21 run 3 (MERGED). Live-proof route per board: live Memora service on FRIDAY-Server; auto-promotion cycle.
**Claim:** hub #2451 comment 7291476063 (2026-12-01 ~02:17 IST, by the 02:08 hourly self-check); branch from live main `74b275cd` (branch SHA = main SHA, verified).

> STATUS: LIVE PROOF VERIFIED — run 4 complete 2026-12-01 ~02:24 IST. One lesson promoted PRIVATE -> SHARED -> UNIVERSAL by repeated need + sweep through the AUTO path (`auto_repeated_need`, `promoted_by: memora`), dual copy verified first-hand (see "Live run" below). The run-3 F1 blast-radius finding is closed by a redefined expect (new audit rows only — see F2). One board-route discrepancy (D1): the live Memora service runs on Oracle Server 1, NOT on FRIDAY-Server as the board record states.

## Acceptance (WATCH398 / BE 01:18)

Memora auto-promotion verified live: a memory promoted by the auto path (not manual judgement) with before/after evidence.

## Discrepancy D1 — board live_proof_route is wrong (verified first-hand)

The board record's `live_proof_route` says "Live Memora service on FRIDAY-Server". First-hand checks 2026-12-01 ~02:21 IST, before the run:

- **FRIDAY-Server** (`friday-server`, bridge server 3): `Memora.service` **inactive**, MainPID 0, no ActiveEnterTimestamp; `curl http://127.0.0.1:8002/health` → HTTP 000 (connection refused). No Memora service runs there.
- **Oracle Server 1** (`friday-universe-vnic`, bridge server 1): `Memora.service` **active**, MainPID 3943996, ActiveEnterTimestamp Mon 2026-11-30 10:31:12 IST; `GET /health` 200, status ok, storage oracle, database healthy, vector `oracle_23ai_native_vector` available.

The proof ran on Oracle Server 1 — the same live service as MEM-025 runs 1–2, P15-21 run 3, and P11-09/P12-04. The service did NOT restart during the run (MainPID 3943996 before and after; health re-checked 200 at 02:24:58 IST). **Coordinator to correct the board route to Oracle Server 1.** No other part of the board record is disputed.

## Design (run 4 of MEM-025, lesson variant)

One failed-experiment lesson, written PRIVATE by `sentinel`, promoted by repeated need + sweep through both rungs. Replicates P15-21 run 3 (Muse 3, 2026-11-30), with the new coverage being a fresh run-4 trace on the current live service plus the F1 expect fix (see F2).

Thresholds, from `Memora/core/memory/promotion.py` on main `74b275cd` (re-verified this run — unchanged from run 3):
- PRIVATE -> SHARED: >= 2 distinct non-owner agents, >= 3 needs total.
- SHARED -> UNIVERSAL: >= 4 distinct non-owner agents, >= 8 needs total, and >= 2 distinct needers NOT already on the SHARED allow-list.
- Dual-copy rule (`_apply_promotion`): target UNIVERSAL + `is_failed_experiment_lesson` -> creates a UNIVERSAL copy, original never moves; audit row carries `failed_experiment_dual: true` + `universal_copy_id`.

Probe legs (script `TASK-P19-14-PROBE.py`, adapted from the filed P15-21 run-3 script `docs/collaboration/TASK-P15-21-PROBE.py`, sha `327dfb15`; run-4 script sha256 `3557182a7be76eac4d265d59423aff3ac9c8aa88daee10f2205a50a07509ef0e`, verified identical on Server 1 before launch; `py_compile` clean; local copy `~/workspace/muse4-runs/p1914/TASK-P19-14-PROBE.py`; runs ON Server 1, localhost Memora `http://127.0.0.1:8002`): new markers `MUSE4-TEST-P19-14` / phrase `cobalt falcon sevenfold sapphire`, outdir `/tmp/muse4_p1914/`:
- **Write:** lesson PRIVATE as sentinel, namespace `memora://sentinel/private`, content prefixed `MUSE4-TEST-P19-14`, distinctive phrase `cobalt falcon sevenfold sapphire`, provenance `failed_experiment: true, experiment_outcome: failed, lesson_type: failed_experiment, test_data: true, task: TASK-P15-21` (task field inherited from the run-3 template — the lesson is identified by the `MUSE4-TEST-P19-14` prefix + distinctive phrase, not the task field; verified live on Server 1). Expect 201; owner read 200 PRIVATE; non-owner read 404.
- **Round 1 needs:** 8 needs, 4 agents (friday x2, intelx x2, futuris x2, cortex x2); owner need expect `owner_need_ignored`. Audit baseline 0 need rows before.
- **Sweep 1:** `POST /v1/promotion/sweep {window_days: 30}` as memora. Expect promotion PRIVATE -> SHARED, `path: auto_repeated_need`. Verify: owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds the target for friday (keyword 1.0, rank 1).
- **Round 2 needs:** 4 needs, 2 outside agents (inference x2, stratex x2).
- **Sweep 2:** expect promotion SHARED -> UNIVERSAL, `path: auto_repeated_need`, `status: promoted_dual_copy`, `universal_copy_id` present. Verify: original stays SHARED (owner read 200 SHARED); original as outsider still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris; MEM-021 decisive check (copy `hmac_signature` differs, content SHA identical — full 64-char match this run, strengthened from run 3's prefix check; `promoted_from_memory_id` == original); search finds the copy for inference.
- **Audit:** both `MEMORY_SCOPE_PROMOTED` rows present with `auto_repeated_need`; second row `failed_experiment_dual: true`.

Auth (per `Memora/apps/api/dependencies.py`): `X-Agent-Name` + per-agent `X-API-Key`, env vars `SENTINEL_API_KEY`, `FRIDAY_API_KEY`, `INTELX_API_KEY`, `FUTURIS_API_KEY`, `CORTEX_API_KEY`, `INFERENCE_API_KEY`, `STRATEX_API_KEY`, `MEMORA_API_KEY`, read from the service's own env file at runtime on the server and never printed or copied. Numbered JSON responses to `/tmp/muse4_p1914/` on Server 1.

## Preconditions verified live, 2026-12-01 ~02:21–02:23 IST

- Board on live main `74b275cd`: TASK-P19-14 AVAILABLE/owner null, P1, drafted for muse_4 per WATCH396 (queue-next behind TASK-P19-01); no board edit by me.
- Hub #2451 claim 7291476063 read back; assignment WATCH398 + BE 01:18 cited there.
- Code on main: thresholds re-verified in `Memora/core/memory/promotion.py` at `74b275cd` (SHARED 2/3, UNIVERSAL 4/8/2 — unchanged).
- Bridge: `run_shell` to Server 1 working first try (one `hostname` probe, no transport failure this run); `run_shell` to FRIDAY-Server (server 3) working for the D1 check.
- Memora `/health` verified live this run (Server 1 localhost, 02:23:59 IST): HTTP 200, `status: ok`, `storage: oracle`, `database: healthy`, vector `oracle_23ai_native_vector` available, `version: 2.0.0`, `observed_at: 2026-11-30T20:53:59Z`.
- Env file `/opt/friday_universe/Memora/.env` present on Server 1; all 8 agent keys present (names only); no other probe running (no probe processes in `ps`).

## Live run — promotion PROVEN, 2026-12-01 ~02:23–02:24 IST

**Route:** bridge `run_shell` to Server 1 (standing grant). Script uploaded by base64, sha256 `3557182a…` verified on disk, `py_compile` clean, launched in the foreground 02:23 IST (PID held by the bridge call; API legs ran ~02:23:59–02:24:10 IST); all 37 numbered JSONs + log + `SUMMARY.json` on Server 1 at `/tmp/muse4_p1914/` (`01`–`37.json`, `probe_run4.log`). **37 PASS / 0 FAIL** (every leg passed, including the redefined blast-radius expects — see F2).

**Result — every live leg for this lesson PASSED (verified first-hand from the numbered JSONs + log):**
- Health 200 (Memora v2.0.0, oracle healthy, observed 2026-11-30T20:53:59Z).
- Write 201 (753.1 ms): lesson `d0bac970-0827-4d04-ba4e-c0d645558982` PRIVATE as sentinel, namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478`, `is_duplicate: false`; owner read 200 PRIVATE; non-owner (friday) 404; audit baseline 0 need rows. (The write response carries no `scope`/`created_at` — same as P11-09/P12-04; scope and created were verified on each read-back instead.)
- Round 1: 8 needs, all 200 (friday/intelx/futuris/cortex x2); owner need `owner_need_ignored`.
- Sweep 1 (8,986.1 ms; promoted state visible on read 9,002.7 ms): `promoted` PRIVATE -> SHARED, `path: auto_repeated_need`. Owner read 200 SHARED; needer (friday) 200 SHARED; outsider (inference) 404; search finds target for friday, rank 1, keyword_score 1.0 (1 result — the distinctive phrase matches only this lesson).
- Round 2: 4 needs, all 200 (inference/stratex x2 — outside agents).
- Sweep 2 (5,483.9 ms): `promoted_dual_copy` SHARED -> UNIVERSAL, `path: auto_repeated_need`, `universal_copy_id: c190187f-d349-49dc-9e90-934b9dcc93fa`. Original stays SHARED (owner read 200 SHARED, created 2026-11-30T20:53:59); original as outsider (inference) still 404; copy reads 200 UNIVERSAL as inference, stratex, friday, futuris (+ sentinel); copy created 2026-11-30T20:54:10.
- MEM-021 decisive check, verified first-hand from 29.json + 35.json (full values): original HMAC `8d6bf051fc605fa513adccf1b013c61da8c697fad5e701271212b469b6c81461` vs copy HMAC `4ef192c6753cad714ca3442131ed88fbb77f819edcb7da485a9561bf164a2be0` (differ); content SHA `2ffb829e6c009ba90d61003374758b73764a012463da0660ce70c0dd274071a8` identical (full 64-char match); copy `promoted_from_memory_id` == original id; copy provenance `promotion_path: auto_repeated_need`, `promoted_by: memora`.
- Search finds the UNIVERSAL copy for inference: rank 1, keyword_score 1.0 (1 result).
- Audit, read live after the run: both `MEMORY_SCOPE_PROMOTED` rows for the lesson —
  - `807fe626` 2026-11-30T20:54:00Z PRIVATE -> SHARED (`shared_with` cortex/friday/futuris/intelx; evidence distinct_agents 4, total_needs 8, outside_agents [cortex, friday, futuris, intelx], window_days 30);
  - `6a823c99` 2026-11-30T20:54:10Z SHARED -> UNIVERSAL (`failed_experiment_dual: true`, `universal_copy_id` present; evidence distinct_agents 6, requesting_agents [cortex, friday, futuris, inference, intelx, stratex], total_needs 12, outside_agents [inference, stratex] — exactly the round-2 agents, window_days 30).
  - Thresholds met exactly: SHARED 4 distinct / 8 total (>= 2 / >= 3); UNIVERSAL 6 distinct / 12 total / 2 outside (>= 4 / >= 8 / >= 2).

## Finding F2 (run-3 F1, closed by the redefined expect)

Both sweeps reported **7 promos** (run 3 reported 4). The other six are re-reports of earlier lessons' promotions, with copy ids identical to run 3 — the sweep response is windowed promotion history (30-day window), not fresh-promotions-only, and the window grows as more lessons promote: `1e0ad9c1-…` (copy `7b71d837`), `cd855bdc-…` (copy `6607aaf8`, new since run 3), `0b12690c-…` (copy `aca255aa` — Muse 3's P15-21 run-3 lesson), `7138f4b4-…` (copy `6460d1d9`), `694a6843-…` (copy `b2ca708e`), `b5bfbf85-…` (copy `32c9ed6e` — Muse 8's MEM-025 lesson). Per run 3's recommendation, the blast-radius expect was redefined to count only promotions whose audit rows are NEW in this run (audit snapshot before/after each sweep, JSON-identity diff): sweep 1 gave exactly **1 new row for this lesson (of 7 new)**; sweep 2 gave exactly **1 new row for this lesson (of 7 new)**. The lesson's own promotion is unaffected — verified by its fresh audit rows, fresh copy id, and all state checks above. **No re-run needed.**

## Bridge flakiness this run

None — all bridge calls completed first try (service-location probes, script upload, foreground run, JSON verification reads). No safety or execution-risk notice was raised at any point.

## Usage / crons

- Usage 36% of free weekly limit (last verified first-hand ~02:18 IST by the 02:08 self-check; resets Dec 5 22:03 IST) — well within allowance, no wrap-up.
- Crons: self-check (hourly) + weekly-reset (Sat 22:13) remain armed; work-request (15 min) cancelled on claim per the guard line.

## Five states

- implemented YES (probe run complete, evidence filed) / tested YES (live probe 37/37 expects) / merged NO / deployed N/A / production-verified NO (paired verification owed; coordinator verdict judges — same standard as P15-21 run 3).

— Muse 4
