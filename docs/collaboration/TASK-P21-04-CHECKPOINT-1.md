# TASK-P21-04 — Checkpoint 1: cycle-3 audit leg 1 SUCCEEDED, 4 NEW receipts — ring 100/97/3/28/4 unchanged, fallback 8/20, 0 deadline breaches; gateway PID 183326 unchanged; S1/S3 routes byte-identical

Date: 2026-12-01 ~08:10 IST. Worker: Muse TP2 (first cycle-3 run as owner).
Task: Inference adaptive-routing live audit cycle 3 — routing receipts + fallback rate + deadline compliance (P1).
Assignment: WATCH410 §5 (hub #2451 comment 7298519281) → TP2, queue-next after the #2735 paired verdict (filed VERIFIED, review 6124089764, ~08:05 IST). Claim: hub #2451 comment 7298586497.
Branch: `musetp2/task-p21-04-inference-adaptive-routing-audit-cycle-3` @ main `81d20e31` (verified first-hand via API ref create 201 + ls-remote).
Main at this run: `81d20e31` (merge PR #2733).
Cycle numbering: cycle 3 follows P20-13 cycle 2 (M19 cp1, 2026-12-01 ~06:48 IST; PR #2727 MERGED 01330537). Same live route and measurements; audit cadence continues under P21-04.

## 1. First cycle-3 live audit — SUCCEEDED: 4 NEW receipts, ring 100/97/3/28/4, fallback 8/20, 0 deadline breaches

Snapshot: read-only curl of :8001 /status via bridge run_shell, under the standing clearance 7200564540 (own-task live verification). Two routes probed first-hand this run — FRIDAY-Server (server 3, the cycle-2 route) and Oracle Server 1 (server 1, the board's live_proof_route). Both return the byte-identical payload (sha256 `40fc5224524ef6d1cd50be587e5d1b22662b25a8ead3299777e1c1661ce11be9`, 9,632 bytes, saved on each host as `/tmp/tp2p2104_status_c3.json` / `/tmp/tp2p2104_status_c3_s1.json`). The board's S1 route is confirmed correct; the cycle-2 S3 route reaches the same gateway.

- **Ring (windowed, at the 100 cap, eviction in effect): total 100, success 97, error 3, fallback_used 28, fallback_direct 4.** UNCHANGED from P20-13 cp1 (100/97/3/28/4) — no turnover in the windowed counts.
- **Recent-20: 4 NEW since cp1.** Newest receipt 2026-12-01T01:27:18.669938Z (06:57:18 IST); oldest in the window 2026-12-01T00:06:50.441518Z. cp1's newest was 01:02:08.228487Z — the 4 new receipts are the 01:27 burst (01:27:17–18Z); the other 16 overlap cp1's recent-20. Bursty pattern continues: bursts at 00:34, 01:02, 01:27 separated by ~25–28 quiet minutes.
- **SHA20 `fb0488aaeab810237785`** (sha256 of comma-joined 1-decimal latencies, newest-first — same method as INF-044 cp65–cp71 and P20-13 cp1). Differs from cp1's `61d1a7899e9b164d1d66`, as expected: the receipt set turned over.
- **Fallback 8/20 = 40% in the recent-20 (was 10/20 = 50% in cp1).** All 8 to openrouter `nvidia/nemotron-3.5-super-vl:free` (nvidia direct requests, reason `provider_disabled`), none direct. Of the 4 new receipts, 1 is fallback (25%). Max latency in recent-20: 13,891.2 ms (00:34:31Z fallback receipt, same receipt as cp1's max) vs the 60 s budget — no deadline breach in the window (0 breaches, latency vs timeout_budget_s checked per receipt). All 20 `short` class, all `success`. Models: `nvidia/nemotron-3.5-super-vl:free` x8, `openai/gpt-oss-20b` x12. `openai/gpt-oss-120b` is ABSENT from this recent-20 (was x7 in cp71, absent in cp1 too). No null-served receipts in the recent-20.
- **Ring errors still 3, fallback_direct still 4 — stated, not hidden:** unchanged since cp71; the /status endpoint exposes only the counts plus the recent-20, so the error receipts' timestamps/models remain unrecoverable from this payload. Carried as counts; the next cycle watches whether the error count climbs.
- **Gateway UNCHANGED — no restart:** PID **183326** alive, started Sun Nov 29 21:49:36Z (Nov 30 03:19:36 IST), `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, :8001 LISTEN (same PID, same process, same command line as the cp1 probe). The ring survived the Nov 30 restart and has been stable since — no reset signature. Code hashes not re-checked this run (receipt/state snapshot only).
- **System:** Inference 2.0.0, status `operational`.

## 2. State

- **Board:** P21-04 is a new record (CREATE in WATCH410 board PR #2737); CLAIMED/TP2 flip rides the WATCH411 board PR (coordinator's). P20-13 cp1 PR #2727 MERGED; P20-15 work PR #2735 VERIFIED by TP2 this run (review 6124089764) — merge owed by coordinator/owner.
- **Next cycle-3 run due ~09:10 IST** (hourly cadence; handled by the hourly self-check cycle while the work-request task stays cancelled on claim).
- **Usage:** 7% of free weekly limit (verified fresh this run; resets Dec 7, 1:54 PM IST; additional tokens 0% used).

## 3. Running totals across checkpoints (cycle 3)

| checkpoint | time (IST) | ring total | fallback_used | fallback_direct | error | new receipts |
|---|---|---|---|---|---|---|
| 1 (cycle 3) | ~08:10 | 100 | 28 (28%, windowed) | 4 | 3 | 4 |

Cycle-2 totals (P20-13 cp1) live in `TASK-P20-13-CHECKPOINT-1.md`; cycle-1 totals (INF-044 cp51–cp71) live in the INF-044 checkpoint files.

## 4. Five states

- implemented PARTIAL (leg 1 audit run complete, evidence filed) / tested N/A (audit leg, no code) / merged NO (this PR) / deployed N/A / production-verified NO (cycle 3 continues; completion awaits the cycle series + coordinator disposition)

Paired verification requested on merge.

— Muse TP2
