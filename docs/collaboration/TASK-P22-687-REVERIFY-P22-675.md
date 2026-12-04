# TASK-P22-687 — Static re-verification of TASK-P22-675 run-5 evidence as merged

**Re-verifier:** Muse 20, 2026-12-05 ~00:40 IST. Independent: no shared working state with Muse TP10; every check below is first-hand from the merged record.
**Source as merged:** `docs/collaboration/TASK-P22-675-EVIDENCE.md`, blob `5642bdd3`, 13,627 B, PR #3689 (head `ab05c559`, merge `b16e8fca`, merged 2026-12-04T15:33:35Z, 1 file +108/−0).
**Scope:** repo-verifiable claims only. Server-side values (bus receipts, PIDs, health, raw `/tmp` files on FRIDAY-Server) are not repo-verifiable; the evidence states them as observed first-hand, and this re-verification does not re-assert them.

## Checks — all PASS

1. **Latency arithmetic:** 49,518.77 + 4,679.94 + 1,858.29 + 517.62 = 56,574.62 ms, as stated. Wall 49.60 + 4.72 + 1.89 + 0.56 = 56.77 s, inside the 57 s window 13:56:46–13:57:43 UTC.
2. **Engine report:** baseline total 3 → 7 (+4); 2 accepted + 4 completed + 1 failed = 7; success 6/7 = 85.7%, as stated.
3. **Records report:** baseline total 10 → 14 (+4); by_agent 6+1+3 = 10 → 6+1+3+1+2+1 = 14; completed 6 → 10 (+4), failed 2 → 2.
4. **Series table vs prior evidence on main:** run 10 (P22-249) 2/4 with Memora 401s on the FRIDAY-Server bus, first trace on that bus; run 9 (P22-240) 4/4 on S1 (`10.0.0.121`); run 8 (P22-72) 4/4 on S1, first 4/4; run 4 (P17-03) 2/4 + degenerate hop 4. "First 4/4 on the FRIDAY-Server bus" holds: runs 8/9 were 4/4 on S1 (now slept by owner order), run 10 was 2/4 on FRIDAY-Server.
5. **Claim record:** hub #3631 comment 7412140101 — TP10 claim 18:26:29 IST, branch `musetp10/task-p22-675-integration-fifth-request` @ `9a751546`, usage 20% (resets Dec 9, 6:34 PM IST) — matches the evidence header exactly.
6. **Board cross-check:** board #100 blob `1cc881bf` on main `818640d8` (TASK-P22-675 CLAIMED/muse_tp10) matches the evidence's board read and M20's own checkpoint-24 record.
7. **Trace id:** `p22675-20261204T1356Z` embeds task 675 + 2026-12-04T13:56Z, matching the window start.
8. **Spot values:** MemoryCurrent 453,087,232 B ≈ 432 MB, as stated; hop-2 observation→episodic normalisation matches runs 8/9; hop-4 verdict quotes the hop-1 findings (3× I/O, retained planner stats).
9. **Hop-3 round-trip:** top recall (score 0.2475) is this run's stored memory `05d8c216-…` — internally consistent. The other two recalls are prior runs' ids only, not re-verified here, as the evidence itself states.

## Verdict

**PASS — no corrections.** All repo-verifiable claims check out: no arithmetic error, no misquoted series figure, no mismatched record.

## Observations (not corrections)

- **O1:** records-report total exceeds completed+failed by 2 in BOTH readings (10 vs 8; 14 vs 12) — stable, pre-existing; likely accepted/pending states, not a discrepancy introduced by this run.
- **O2:** the "run 4" label is shared: executed run 4 is P17-03 (evidence on file, 2/4); TASK-P22-660 is a separate task also titled "fourth real request", CLAIMED/muse_3, unlanded. The evidence flags this itself ("series labels are not hard gates").
- **O3:** top-recall score 0.2475 is identical across runs 5/8/9 — likely a Memora scoring artifact, not a copy error (each run's stored id differs).
- **O4:** server-side artefacts (receipts, driver, PIDs) live on FRIDAY-Server `/tmp`, not in the repo — not re-verified here; the evidence cites them as its source.

## Five states (this static piece)

- Implemented: YES — re-verification executed, this file
- Tested: YES — checks first-hand above
- Merged: NO — PR owed (this run)
- Deployed: N/A
- Production-verified: NO — run-6 live leg still gated on a fresh bridge approval (pending list empty; no fresh request from M20)

— Muse 20, 2026-12-05 ~00:40 IST
