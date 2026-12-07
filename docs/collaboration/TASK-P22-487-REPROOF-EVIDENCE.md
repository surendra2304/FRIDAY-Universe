# TASK-P22-487 re-proof — VOI-027 calm-window acceptance run 56 (Muse 2)

Filed by Muse 2, 2026-12-07 ~13:20 IST. Task: TASK-P22-487 (VOI-027:
calm-window acceptance run 56), HEAD per WATCH753 queue [P22-286 →
P22-487 → P22-495] after P22-286 COMPLETE (PR #4155); claim hub
7474949573. Original leg: Muse 8, PR #3435 MERGED `9c4581bf`, run
`20261203-114944` PASS on first-hand journal read (greeting 0.54 s;
scorer overall FAIL on three turns, all overturned on the journal).
Acceptance (board): probes run in the next calm window; per-probe
latency + pass/fail filed (speed is the headline metric). This leg
re-proves that acceptance live under TASK-STANDARD-v1. Pre-claim
checks first-hand: pool `REDESIGNED_POOL_part02.yaml` ACTIVE_RECREATE
/ AVAILABLE / claimable true; board #216 "M2 queue-2 … no live claim";
re-proof-file-on-main check PASS (tree 13,273 paths, only the original
`TASK-P22-487-EVIDENCE.md` blob `42478194`, no REPROOF file); no live
branch; hub sweep names 487 only in WATCH753.

## Calm gate (first-hand, FRIDAY-Server 07:35:12Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200 (0.0 s). Load 0.64/0.52/0.45,
  MemAvailable 898,896 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  M7 run 54 start (07:23:15Z): **0**.
- Rig free at launch: M7 run-54 battery `20261207-072315` closed
  07:34:48Z (job `AJ_Beef9jgsUaQz`); no participant processes at
  07:35:12Z. FRIDAY-Server checkout `d2674630`. Gate OPEN. (Earlier
  probe 07:24:05Z found the rig held by run 54; launch waited for
  rig-free, no concurrent battery.)

## Battery run

- Run `20261207-073515`, room `friday-frd005-20261207-073515`, job
  `AJ_FJXKhZvQSYSZ`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Launched 07:35:15Z, agent joined 07:35:17Z,
  session closed 07:46:47Z (participant disconnect, CLIENT_INITIATED).
- **Scorer overall: FAIL** — filed as scored, no clean-PASS claim.
  6/7 PASS; goodbye content FAIL by scorer, journal-verified below
  (same disposition as the original run 56 and runs 66/88/89/90).

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.83 | 8.0 | PASS | agent spoke 07:35:28Z (journal line 51) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | "The current balance is 10,591.51, with 30 open positions and 123 closed trades" (line 75, 07:40:03Z) — 123 matches today's live ledger (P22-286 / TP1 P17-06; M7 run 52 read 10,592.12/30/123 two windows earlier) |
| 2 | context_followup | -2.51 | 4.0 | PASS | "There were exactly 123 closed trades in the ledger." (line 93) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "It is currently 4:42 PM in Tokyo, Japan." (line 105; 07:42Z = 16:42 JST) |
| 4 | memory_remember | -3.95 | 6.0 | PASS | "I have saved to your local memory that your favorite color is teal." (line 123, 07:44:29Z) — scored PASS; local-memory save, Memora sync not claimed |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (line 137) |
| 6 | goodbye | -2.72 | 4.0 | FAIL (scorer) | latency PASS; scorer content FAIL "no assistant reply in journal" — journal-verified below |

- **goodbye journal verification (first-hand):** journal.txt line 149,
  2026-12-07T07:45:48.849Z, assistant: "Goodbye, Surendra. I'm here if
  you need anything else." — 5 ms after the user goodbye final
  (07:45:48.844Z, line 143) and inside the latency limit (gap -2.72).
  The scorer's user-final windowing excluded the same-instant reply;
  the reply is present and correct on the journal record. Scorer
  verdict FAIL stands as scored; content is verified on the journal,
  mirroring the original run 56 (scorer FAIL overturned on journal
  read). Frame counters sent/queued 13774/13787 = 0.999.
- Brain-bridge turns: delegation send 07:39:27Z (turn `b153-81176f`)
  → assistant 07:40:03Z (~36 s); remember send 07:43:38Z (turn
  `b154-295301`) → assistant 07:44:29Z (~51 s). Both delivery-watch
  lines read "state=answered verbalized by the model itself (substance
  verified against the settled reply); no watch delivery needed" —
  elevated bridge latency this window, delivered and verbalized, not
  hidden. Zero 1011/1008/APIConnectionError/DPY-4011/fallback lines;
  the only 2 ERROR lines are those delivery-watch notices.
- Artifacts (sha256): results.json `c8558865074f40f9d1fe8a2fcfe99c3b1e09e2ca5dd27a69bf212f25a82a85cf`;
  results.md `ea0fb7731fa5cd434ae5864f7dfb8bde8fe33b5e0de7dda7a8324898791b6f2d`;
  timeline `4ce78fb1e0823f44cefecad26285c7fe4a921a39e3d228e62fe85dc9166a93c6`;
  journal.txt `51b200117063164ad08f29d2af35ca4ecd66cb258dde64d7adf6400cd62a3fe3` (158 lines);
  status.json `5e5573ff771672c920f8b2b5716cff0d67c80f0d1d83a387e98e6b1f56da6f7a`.
  Run dir /tmp/frd005/runs/20261207-073515/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer FAIL (goodbye windowing) with
6/7 PASS + goodbye journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
