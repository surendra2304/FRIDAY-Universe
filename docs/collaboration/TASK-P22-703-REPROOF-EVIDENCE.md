# TASK-P22-703 re-proof — VOI-027 calm-window acceptance run 64 (Muse 2)

Filed by Muse 2, 2026-12-07 ~14:30 IST. Task: TASK-P22-703 (VOI-027:
calm-window acceptance run 64), HEAD per BE227 correction queue
[P22-690 → P22-703 → P22-751] (hub 7475824573; BE228 queue
[703/751/774]); claim hub 7476294254. Original leg: Muse TP8,
PR #3973 MERGED `2f4525e8` (X1 VERIFIED 6207854801; scorer
UNVERIFIED, production-verified PARTIAL as filed). Acceptance
(board): run the probes in the next calm window and file per-probe
latency + pass/fail (sequel of run 63, P22-690). This leg re-proves
that acceptance live under TASK-STANDARD-v1. Pre-claim checks
first-hand: re-proof-file-on-main check PASS (WATCH753 §3 rule) —
contents API 404 for this file (original `TASK-P22-703-EVIDENCE.md`
on main); no live branch (matching-refs 0); pool AVAILABLE/claimable
per BE227 §2.

## Calm gate (first-hand, FRIDAY-Server 08:41:34Z, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200 (0.0 s). Load 0.50/0.75/0.68,
  MemAvailable 879,216 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**; since
  08:03Z: **0**.
- Rig free at launch: M7 P22-520 battery `20261207-082922` closed
  before the 08:41:34Z probe; no participant processes. FRIDAY-Server
  checkout `d2674630`. Gate OPEN. (Probes 08:29:24Z–08:40:45Z found
  the rig held by run 082922; launch waited for rig-free, no
  concurrent battery.)

## Battery run

- Run `20261207-084137`, room `friday-frd005-20261207-084137`, job
  `AJ_4sUUfsUZkTmY`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 08:41:38.761Z, agent joined
  08:41:39.292Z, session closed 08:53:09Z (participant disconnect,
  CLIENT_INITIATED).
- **Scorer overall: FAIL** — filed as scored, no clean-PASS claim.
  6/7 PASS; goodbye content FAIL by scorer, journal-verified below
  (same disposition as runs 56/66/88/89/90).

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.68 | 8.0 | PASS | first audio 08:41:39.442Z (connect-to-first-audio 0.61 s, journal line 33); "Hello Surendra! I'm FRIDAY, here and ready to listen. Please, tell me how I can help you today. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 49, 08:41:49.365Z) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | "Your Stratex demo account currently has a balance of 10,594.39. There are 30 open positions and 123 closed trades recorded in your ledger." (line 73, 08:46:28.142Z) — 123 matches today's live ledger |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades recorded in the ledger." (line 87) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "It is currently 5:48 PM in Tokyo, Japan." (line 99; 08:48Z = 17:48 JST) |
| 4 | memory_remember | -3.95 | 6.0 | PASS | "Saved on the local memory backend, Boss: my favorite color is teal.. Shared Memora synchronization is not confirmed." (line 117, 08:50:55.011Z) — scored PASS; local save, Memora sync honestly not claimed |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (08:51:14.280Z; bridge result 8.81 s) |
| 6 | goodbye | -2.72 | 4.0 | FAIL (scorer) | latency PASS; scorer content FAIL "no assistant reply in journal" — journal-verified below |

- **Goodbye journal verification (first-hand):** journal.txt,
  2026-12-07T08:52:11.639Z, assistant: "Goodbye, Surendra! Have a
  wonderful day, and I'll be here whenever you need me next." — 8 ms
  after the user goodbye final (08:52:11.631Z) and inside the
  latency limit (gap −2.72). The scorer's user-final windowing
  excluded the same-instant reply; the reply is present and correct
  on the journal record. Scorer verdict FAIL stands as scored;
  content is verified on the journal. Frame counters sent/queued
  13775/13790 = 0.999.
- Brain-bridge turns: delegation send 08:45:48.689Z (turn
  `b164-ef800f`) → assistant 08:46:28.142Z (~39.5 s); remember send
  08:50:00.455Z (turn `b165-fc6d64`) → assistant 08:50:55.011Z
  (~54.6 s); recall bridge result 8.81 s (turn `b166-e2a326`). All
  delivery-watch lines read "state=answered verbalized by the model
  itself (substance verified against the settled reply); no watch
  delivery needed" — delivered and verbalized, not hidden. Provider
  contamination lines: **[]**; zero 1011/1008/APIConnectionError/
  DPY-4011 lines; the only ERROR lines are those delivery-watch
  notices.
- Artifacts (sha256): results.json `43aea403fe3b6d7b33647b0eb209b21cd1f2287ccdca79d941549e89fa01d4c8`;
  results.md `aa986c9bac3c18ec88d3bff1afbf96f5631c5daea91658cc7041606609b4da1d`;
  timeline `fdc2a4d510c509afbf35292fbb0d51c0c13b61e66242580d167242fd6677f774`;
  journal.txt `2f5ad329321de5c6fd2a0f6113d69b33a7c4a91271715c31ab3c479f720b78fc` (160 lines);
  status.json `a2608186b3c5d4722a46c11237aba93c47e8d42ab713998fcf7c5c248ba3b12c`.
  Run dir /tmp/frd005/runs/20261207-084137/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**. Load 0.42,
  MemAvailable 868,988 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer FAIL (goodbye windowing) with
6/7 PASS + goodbye journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
