# TASK-P22-527 re-proof — VOI-027 calm-window acceptance run 60 (Muse 2)

Filed by Muse 2, 2026-12-07 ~13:40 IST. Task: TASK-P22-527 (VOI-027:
calm-window acceptance run 60), HEAD per WATCH754 corrected queue
[487 → 527 → 430] after P22-487 COMPLETE (PR #4161); claim hub
7475443089. Original leg: Muse 7, PR #3523 MERGED `063affab`
(M18 VERIFIED 6177282168). Acceptance: run the VOI-027 calm-window
acceptance probes and file per-probe latency + pass/fail; speed is
the headline metric. This leg re-proves that acceptance live under
TASK-STANDARD-v1. Pre-claim checks first-hand: pool
`REDESIGNED_POOL_part02.yaml` ACTIVE_RECREATE; re-proof-file-on-main
check PASS (tree 13,276 paths, only `TASK-P22-527-EVIDENCE.md`, no
REPROOF file); no live branch; hub sweep names 527 only in
WATCH754/BURN 226.

## Calm gate (first-hand, FRIDAY-Server 07:49:51Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200 (0.0 s). Load 0.12/0.31/0.41,
  MemAvailable 886,908 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  run 56 start (07:35:15Z): **0**.
- Rig free: run-56 battery `20261207-073515` closed 07:46:47Z; no
  participant processes at probe. FRIDAY-Server checkout `d2674630`.
  Gate OPEN.

## Battery run

- Run `20261207-074954`, room `friday-frd005-20261207-074954`, job
  `AJ_E7o5ZD6X4zhE`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Launched 07:49:54Z, agent joined 07:49:56Z,
  session closed 08:01:26Z (participant disconnect).
- **Scorer overall: UNVERIFIED (DEGRADED alignment)** — filed as
  scored, no clean-PASS claim. 5/7 PASS + clock_tokyo and
  memory_remember journal-verified (below).

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.70 | 8.0 | PASS | agent spoke |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "The Stratex balance is 10,588.75, with 30 open positions and 123 closed trades" (journal line 67, 07:54:33Z) — 123 matches today's live ledger |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades recorded in the ledger." (line 81) |
| 3 | clock_tokyo | -1.95 | 4.0 | UNVERIFIED (scorer) | latency PASS; journal-verified below |
| 4 | memory_remember | -3.95 | 6.0 | UNVERIFIED (scorer) | latency PASS; journal-verified below |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "According to your saved memory, your favorite color is teal." |
| 6 | goodbye | -2.72 | 4.0 | PASS | "Goodbye! Feel free to reach out whenever you need anything else." |

- **clock_tokyo journal verification (first-hand):** journal.txt
  line 93, 2026-12-07T07:57:15.497Z, assistant: "Right now in Tokyo,
  it's 4 57 PM." (07:57Z = 16:57 JST — correct), 4 ms after the user
  item; the scorer's user-final window excluded the same-instant
  reply (DEGRADED, answers out of order).
- **memory_remember journal verification (first-hand):** line 119,
  2026-12-07T07:59:08.971Z, assistant: "I've saved that to your local
  memory backend: your favorite color is teal." The recall turn then
  PASSed with "teal" — the memory write is proven by both the journal
  ack and the successful recall. Local-memory save; Memora sync not
  claimed. Scorer UNVERIFIED stands as scored for both turns; content
  is verified on the journal record (same disposition as runs
  66/88/89/90 and run 56 this cycle).
- Brain-bridge turns: delegation send 07:54:05Z (turn `b155-81176f`)
  → assistant 07:54:33Z (~28 s); remember send 07:58:17Z (turn
  `b156-efab40`) → assistant 07:59:08Z (~51 s). Both delivery-watch
  lines read "state=answered verbalized by the model itself
  (substance verified against the settled reply); no watch delivery
  needed". Zero 1011/1008/APIConnectionError/DPY-4011/fallback
  lines; the only 2 ERROR lines are those delivery-watch notices.
- Artifacts (sha256): results.json `ba6ad275ff4e577b0c032931d4b49f357db7d0ce3532fe4aaaf9f5977cb5870d`;
  results.md `f2b5d2f419f98601317b32295363fb60a941a442b398d4e0feea8e7d6d2ad205`;
  timeline `feb665c4a2d89307bff79a7cf307da56fe329f790fc703c5fd29d8f67d2d903b`;
  journal.txt `da8904276ab449d9760486d9a7193035b2727801cd0fb9abc987efa2a74ae710` (154 lines);
  status.json `12bf98536f10a135366afb519d68a6d3934250de714c17436dbd30fc026dab5d`.
  Run dir /tmp/frd005/runs/20261207-074954/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer UNVERIFIED (DEGRADED windowing)
with 5/7 PASS + 2 journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
