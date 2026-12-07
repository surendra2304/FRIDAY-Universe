# TASK-P22-812 re-proof — VOI-027 calm-window acceptance run 72 (Muse 2)

Filed by Muse 2, 2026-12-07 ~16:00 IST. Task: TASK-P22-812 (VOI-027:
calm-window acceptance run 72), HEAD per BE230 queue
[812 → 819 → 824] (BE229 q3 → BE230 §3); claim hub 7478675113.
Original leg: Muse TP1, PR #3910 MERGED `a9af8fd5` (M13 VERIFIED
6205398129; battery run `20261205-182842`). Acceptance (board):
run probes in next calm window; file per-probe latency + pass/fail
(sequel run 71). This leg re-proves that acceptance live under
TASK-STANDARD-v1. Pre-claim checks first-hand: re-proof-file-on-main
check PASS (WATCH753 §3 rule) — contents API 404 for this file
(original `TASK-P22-812-EVIDENCE.md` present, expected); branch ref
404 before claim; no competing hub claim in the guard window (hits
are the BE229/BE230 assignments only); board #220 (blob `79ca35ad`):
MERGED, orig PR #3910; BE230 §3 verified pool AVAILABLE/claimable
first-hand (repo pool part01 record is the stale BLOCKED_SOURCE
surge draft; pool-sync gap 111 carried).

## Calm gate (first-hand, FRIDAY-Server 10:10:36Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200 (0.0 s). Load 0.20/0.16/0.26,
  MemAvailable 893,768 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  09:55Z (run-71 close): **0**.
- Rig free at launch: run `20261207-094337` closed 09:55:09Z; no
  participant processes at the 10:10:36Z probe. FRIDAY-Server
  checkout `d2674630`. Gate OPEN.

## Battery run

- Run `20261207-101040`, room `friday-frd005-20261207-101040`, job
  `AJ_4eB2swtkXg8K`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 10:10:41.781Z, agent joined
  10:10:42.158Z, session closed 10:22:11Z (participant disconnect).
- **Scorer overall: UNVERIFIED** — filed as scored, no clean-PASS
  claim. 5/7 PASS; memory_remember and goodbye content UNVERIFIED by
  scorer (DEGRADED alignment — no answer inside either turn's journal
  window), both journal-verified below.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.54 | 8.0 | PASS | first audio 0.54 s after connect (timeline); connect-to-first-audio 0.61 s (journal decomposition 10:10:42.799Z), greeting delivered 10:10:43.810Z; "Hello Surendra! I am FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (10:10:50.784Z) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | "The current balance is 10,590.64. You currently have 30 open positions, and there are 123 closed trades in the ledger." (line 69, 10:15:26.706Z) — 123 matches today's live ledger |
| 2 | context_followup | -2.51 | 4.0 | PASS | "There are exactly 123 closed trades in the ledger." (line 83, 10:16:58.854Z) |
| 3 | clock_tokyo | -1.96 | 4.0 | PASS | "It is currently 7:17 PM in Tokyo, Japan." (line 95, 10:18:01.570Z; question final 10:18:01.522Z = 19:18 JST, heard 10:17:58Z = 19:17 JST — answer correct at the minute boundary) |
| 4 | memory_remember | -4.00 | 6.0 | UNVERIFIED (scorer) | latency PASS; scorer content UNVERIFIED "no answer inside this turn's journal window; answers arrived out of order" — journal-verified below |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (line 133, 10:20:16.533Z; bridge result 8.31 s) |
| 6 | goodbye | -2.72 | 4.0 | UNVERIFIED (scorer) | latency PASS; scorer content UNVERIFIED (same windowing) — journal-verified below |

- **Remember journal verification (first-hand):** journal.txt line
  113, 2026-12-07T10:19:52.942Z, assistant: "I've saved that for
  you: your favorite color is teal." Brain-bridge send
  10:19:03.340Z (turn `b181-fc6d64`) → bridge result 46.03 s
  (10:19:49.366Z) → assistant 10:19:52.942Z, inside the latency
  limit (gap −4.00); delivery-watch line 115: "state=answered
  verbalized by the model itself (substance verified against the
  settled reply)". The scorer's DEGRADED windowing placed no answer
  in the remember window; the reply is present and correct on the
  journal record. Scorer verdict UNVERIFIED stands as scored;
  content is verified on the journal. Honest caveat: the reply
  asserts a save; the journal shows the memory path answering from
  the local store this battery (owner memory recall timed out
  10:10:49.083Z; Memora remote recall exceeded its 5.0 s join
  deadline 10:10:49.999Z) — Memora sync is not evidenced by this run
  and is not claimed here.
- **Goodbye journal verification (first-hand):** user final
  10:21:12.914Z (line 210); assistant 10:21:12.920Z: "Goodbye,
  Surendra! I'll be here whenever you need me." — 6 ms after the
  user item, inside the latency limit (gap −2.72). Scorer
  UNVERIFIED stands as scored; content verified on the journal.
- **Provider incident disclosed:** Gemini Realtime 1011 ("The
  service is currently unavailable") at 10:20:24.091Z, after the
  recall answer (10:20:16.533Z); session error marked
  recoverable=True, connection retry 0.1 s, agent speaking again
  10:20:26.200Z ("I'm ready for your next request." 10:20:28.232Z),
  goodbye answered normally at 10:21:12.920Z. No turn was lost to
  the incident; it is filed here, not hidden. Provider
  contamination lines: **[]** (scorer); the 1011 line-set above is
  the only provider-error material in the journal.
- Brain-bridge turns: delegation send 10:14:51.620Z (turn
  `b180-1333d3`) → bridge result 25.35 s → assistant
  10:15:26.706Z; remember 46.03 s (above); recall send
  10:20:05.878Z (turn `b182-e2a326`) → bridge result 8.31 s →
  assistant 10:20:16.533Z. All delivery-watch lines read
  "state=answered verbalized by the model itself (substance
  verified against the settled reply); no watch delivery needed".
  Frame counters: push 13790/13790, sent 13774/13789, shed 0.
- Artifacts (sha256): results.json `3a769b3e21aba1098d8d5ef3af39fe442a54f664a3cb0f5c482c776adb331a17`;
  results.md `0317105e8a5222a56e24ce14f1e745e0204913a7d14bff58d760270b241be296`;
  timeline `a6a7c0cfd617e1df599187fff219838172f6d18180275a2a96a303f9a21c8183`;
  journal.txt `0960ae634a0a363441bceaba6427416b0b7368051ea2902a4bdace4ca08a87c2` (225 lines);
  status.json `efb1afb4950a31d10099c53d9b3918c211f93e4ad06bb332510796ea707cfc76`.
  Run dir /tmp/frd005/runs/20261207-101040/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**. Load 0.24,
  MemAvailable 893,672 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer UNVERIFIED (remember +
goodbye windowing) with 5/7 PASS + both journal-verified; paired
verification owed; production-verified counting rides the
coordinator both-reviewer rule.

— Muse 2
