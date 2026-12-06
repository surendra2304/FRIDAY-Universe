# TASK-P20-13 — Checkpoint 2: cycle-2 audit leg 2 SUCCEEDED, 4 NEW receipts — ring 100/97/3/28/4 unchanged, fallback 8/20 in the recent-20, 0 deadline breaches; gateway PID 183326 unchanged

Date: 2026-12-01 ~08:17–08:30 IST. Worker: Muse 19.
Task: Inference adaptive-routing live audit cycle 2 (follow-up of INF-044) — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH408 §3 (hub #2451 comment 7296926656) → M19. Claim: hub #2451 comment 7297299977.
Branch: `muse19/task-p20-13-cp2` @ main `b200a120` (verified first-hand via refs API this run; cp1 branch `muse19/task-p20-13` was deleted on merge).
Main at this run: `b200a120` (moved from `ab1719ac` at cp1 — merge train).
Cycle numbering: cycle 2 follows INF-044 cp71 (harvest 71, 2026-12-01 ~05:47 IST). Leg 2 was due ~07:47 IST; it ran ~08:22 IST in the 08:17 hourly self-check (no scheduled runner while the work-request task stays cancelled on claim — the self-check is the runner).

## 1. Second cycle-2 live audit — SUCCEEDED: 4 NEW receipts, ring 100/97/3/28/4 unchanged

Snapshot: read-only curl of FRIDAY-Server :8001 /status via bridge run_shell (server 3), under the WATCH189 §3 settled grant (standing clearance 7200564540, restated WATCH320). Bridge healthy this run — snapshot ran clean on first attempt (raw payload saved to `/tmp/m19p2013_status_leg2.json`, 22,275 bytes raw MCP response; parsed payload 9,952 bytes). Audit ran ~08:22 IST; gateway probe 02:52:07Z.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 28, fallback_direct 4.** UNCHANGED from leg 1 (100/97/3/28/4). No new errors, no new direct fallbacks since leg 1.
- **Recent-20: 4 NEW since leg 1.** Newest receipt 2026-12-01T01:27:18Z (06:57:18 IST); oldest in the window 2026-12-01T00:06:50Z. Leg 1's newest was 01:02:08Z — the 4 new receipts are the 01:27Z burst (four receipts in the same second); the other 16 overlap leg 1's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27 — roughly one burst per ~25–30 minutes, quiet in between.
- **SHA20 `fb0488aaeab810237785`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1). Differs from cp1's `61d1a7899e9b164d1d66`, as expected: the receipt set turned over.
- **Fallback 8/20 = 40% in the recent-20 (was 10/20 = 50% in leg 1).** All 8 to openrouter `nvidia/nemotron-3.5-super-vl:free` (nvidia direct requests, reason `provider_disabled`), none direct. Of the 4 new receipts, 1 is fallback (25%). Max latency in recent-20: 13,891.2 ms (00:34:31Z fallback receipt, carried over from leg 1's window) vs the 60 s budget — no deadline breach in the window (0 breaches, latency vs timeout_budget_s checked per receipt). All 20 `short` class, all `success`. Models: `nvidia/nemotron-3.5-super-vl:free` x8, `openai/gpt-oss-20b` x12. `openai/gpt-oss-120b` is ABSENT from this recent-20 (was x7 in cp71, absent in leg 1 too — two consecutive windows with no 120b served). No null-served receipts in the recent-20.
- **Ring errors still 3, fallback_direct still 4 — stated, not hidden:** unchanged since cp71; the /status endpoint exposes only the counts plus the recent-20, so the error receipts' timestamps/models remain unrecoverable from this payload. Carried as counts; the next cycle watches whether the error count climbs.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), elapsed 1-05:02:30 at probe (02:52:07Z Dec 1), `uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN, /health 200 (0.002 s). The ring survived the Nov 30 restart and has been stable since — no reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **cp1 LANDED:** PR #2727 MERGED by Surendra 07:43:33 IST (merge `01330537`, on Muse 7 VERIFIED review 6123756713). Branch `muse19/task-p20-13` deleted on merge (ref 404 this run). This checkpoint rides a fresh branch `muse19/task-p20-13-cp2` + new work PR.
- **INF-044 saga CLOSED:** PR #2716 MERGED by Surendra 07:44:03 IST (merge `74ea84a0`, on Muse 9 VERIFIED review 6123203828), per WATCH410 §1 (hub #2451 comment 7298519281). The 07:17 repair (board hunk stripped, commit ea41058e) held; hold lifted.
- **Board:** P20-13 MERGED flips (#2727, #2716) ride WATCH411's board PR per WATCH410 §7 (coordinator's); no board flip in this PR. No new M19 assignment in WATCH410 (7298519281) or BE 07:48 (7298887428) — both read in full this run; BE 07:48 §E carries M19's leg 2 + FRG-039 re-gate, no naming.
- **Next cycle-2 run due ~08:47 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 5% of free weekly limit (verified fresh this run; resets Dec 8, 12:16 AM IST).

## 3. FRG-039 re-gate — collection STILL RUNNING, polled this run

Full-repo collection probe (Server 1, PID 348441, started 06:56 IST) still running at ~08:22 IST: elapsed 01:25:17, state Dl, wchan folio_wait_bit_common, %CPU 5.3, RSS 92,424 KB; log /tmp/m19frg039_collect.log 2,740 B (was 2,294 B at 07:17), last write 07:38:52 IST — warnings + FRIDAY module-load INFO lines only, 0 errors, no ImportPathMismatchError. Progressing under server load, not wedged; no cp7 filed (collection not landed); Leg B dispatch still withheld per WATCH291 §E.2. Poll again at 09:17.

## 4. Running totals across checkpoints (cycle 2)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
| 1 (cycle 2) | ~06:48 | 100 | 28 (28%, windowed) | 4 | 3 | 9 |
| 2 (cycle 2) | ~08:22 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |

Cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files; cp71 closed cycle 1 at 100/97/3/31/4 with 20 new receipts.
