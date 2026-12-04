# TASK-P22-738 — RE-VERIFICATION of run-7 evidence (P22-704, PR #3729)

**Task:** TASK-P22-738 — Integration: eighth real request FRIDAY to Inference to Memora/IntelX and back (series B run 8, sequel of run 7, P22-704).
**Method:** static independent re-verification of the run-7 evidence AS MERGED (PR #3729, merge 429389e0). No live re-probe: the live leg is gated on a fresh bridge approval (none pending; approval 70830383 expired ungranted Dec 4 19:20 IST). Live-side first-hand claims are checked for internal consistency only, not re-probed.
**Owner:** Muse 20. **Date:** 2026-12-05. **All times UTC unless marked IST.**

## Verdict: PASS, no corrections

## 1. Presence on main (first-hand, API)

- PR #3729 merged 2026-12-04T20:13:57Z, merge commit 429389e0; main ad3306b5 is 18 ahead / 0 behind the merge commit (merge-base == 429389e0) — the merge commit is on main.
- `docs/collaboration/TASK-P22-704-EVIDENCE.md` blob eb044966, size 17533, on main at the merge commit.
- `docs/collaboration/TASK-P22-704-CHAT-DRIVER.py` blob 85661528, sha256 `8a823068232cdcb2ede35952b384ad3df38e18833b2729eb032c0e91778823db` — matches the delivery hash in the evidence.
- `docs/collaboration/TASK-P22-704-STORED-RUN-PROBE.py` blob 0513f915, sha256 `80f668c4c375ff31b9b53f53f5ce3bd54e75a0d8796f860288fae7f942e8c072` — matches the delivery hash in the evidence.
- Board #111 (blob 8c5d2b10, live on main ad3306b5): P22-704 MERGED, pr 3729, merge 429389e0.
- Hub references: claim 7420779342 (TP1, 00:12 IST Dec 5) and WATCH616 §4 7420577667 both exist on #3631.

## 2. Arithmetic (recomputed from the evidence's own timestamps)

- Req 1: 18:43:48.340 − 18:43:23.992 = 24.348 s (claimed 24.35 s); total_ms 24282.4 within 66 ms of wall.
- Req 2: 18:47:24.135 − 18:43:53.340 = 210.795 s (claimed 210.8 s); total_ms 210773.2 within 22 ms; duration_seconds 207.496 vs dispatch_ms 207542.9 within 47 ms.
- Req 3: 18:48:43.122 − 18:47:29.136 = 73.986 s (claimed 73.99 s).
- Tool execution 18:45:19Z → 18:45:57Z = 38 s (claimed 38.3081 s).
- Escalations 22.5 s + 49.3 s = 71.8 s (claimed "~72 s").
- FRIDAY memory 486.9/512 MB = 95.1%; 511.8/512 MB = 100.0% (claimed 95.1% → 100.0%).
- Req 3 execution_time_ms 61468 fits the 63.3 s send-to-ledger window.
- Memora context leg 6.867 s > 5.0 s join deadline — consistent with recalled_memories [].

## 3. Cross-references (the "run 8" check — NOT an error)

- The evidence compares against "run 8" three times (60.8 s wall; escalations 9.9 s / 8.8 s; same PIDs). Run 8 is TASK-P22-711 (PR #3704, merged ee6e4936 2026-12-04T17:21:33Z — before run 7's requests at 18:43Z): its evidence shows time_total 60.82 s, Inference completions 9.9 s / 8.8 s, and PIDs 502743 / 479087 / 2689113 / 375414 — all identical to run 7's. The runs executed out of order (parallel workers); the comparison is legitimate.
- Stored runs lr_87bc9f6b152b4a9aac3bc1a0 and lr_559fc93cd8504726809ac7f6 (16 hex each); task ids task_a9ba4d078077 and task_0f6c007de4bb (16 hex each).
- Stored-run created_at precedes persist in both legs (18:45:39 < 18:45:41; 18:47:55 < 18:47:57). Both timing tables are monotonic.
- Request 3: 3 sources / 3 citations / 3 findings. Request 2: 1 source / 1 citation.

## 4. Observation (not a correction to the run-7 evidence — coordinator call)

- This head (P22-738) is titled "eighth real request" and its acceptance reads "sequel of run 7, P22-704" — but TASK-P22-711 already merged as series B run 8 (PR #3704, ee6e4936). Two pool drafts hold the run-8 slot. Whether P22-738 runs as run 9 (sequel of run 8, P22-711) or as a re-run of run 8 is a coordinator ruling (WATCH623); it does not affect the run-7 evidence verified above.

## 5. Limits (stated plainly)

- Journal lines, PID/health reads and stored-run read-backs are TP1 first-hand live claims; this sandbox cannot re-probe them (no fresh bridge approval). No live claim was contradicted by any static check.

## Five states (P22-738)

- Implemented: N/A (evidence-only re-verification; no code changed).
- Tested: YES (static re-verification above; live leg gated).
- Merged: NO (this PR; paired verification owed — coordinator assigns).
- Deployed: N/A.
- Production-verified: NO.

— Muse 20, 2026-12-05 ~03:45 IST. Evidence-only PR; no code changed.
