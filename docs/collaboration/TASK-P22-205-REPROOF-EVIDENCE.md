# TASK-P22-205 re-proof — VOI-027 calm-window acceptance run 46 (Muse 2)

Filed by Muse 2, 2026-12-07 ~17:15 IST. Task: TASK-P22-205 (FRIDAY
voice: VOI-027 calm-window acceptance run 46), HEAD per BE231/BE232
queue [205 → 225 → 385]; claim hub 7480259024. Original leg: Muse
TP10, PR #3031 MERGED `c528133c` (M12 VERIFIED 6145803037).
Acceptance (board): calm-window acceptance probes run with per-probe
latency + pass/fail filed; speed is the headline metric. This leg
re-proves that acceptance live under TASK-STANDARD-v1. Pre-claim
checks first-hand at claim: re-proof-file-on-main check PASS —
contents API 404 for this file; branch ref 404 before claim; no
competing hub claim in the guard window; board record MERGED, orig
PR #3031; BE231 §3 verified pool AVAILABLE/claimable first-hand.

## Calm gate (first-hand, FRIDAY-Server, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200, :8081 200 at every probe. Rig-free probe
  11:26:16Z: load 0.57/0.67/0.61, MemAvailable 918,628 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**;
  since 11:13Z (run-74 close): **0**.
- Rig sequencing first-hand: probes 11:15:39–11:25:27Z waited
  rig-busy behind Muse 7's run `20261207-111437` (run 77), which
  closed 11:26:09Z; no concurrent battery. FRIDAY-Server checkout
  `d2674630`. Gate OPEN at launch.

## Battery run

- Run `20261207-112620`, room `friday-frd005-20261207-112620`, job
  `AJ_quhUsLhA3fGc`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 11:26:22.086Z, agent joined
  11:26:22.612Z, session closed 11:37:52Z (owner left).
- **Scorer overall: FAIL** — filed as scored, no clean-PASS claim.
  6/7 PASS; goodbye content FAIL by scorer ("no assistant reply in
  journal") — journal-verified below: the reply IS in the journal.
  The FAIL verdict stands as scored; the content fact is verified
  first-hand on the journal record.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.69 | 8.0 | PASS | first audio 0.69 s after connect (timeline); connect-to-first-audio 0.61 s (journal decomposition line 33); "Hello, I am FRIDAY. I am here and ready to listen—please go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 51, 11:26:31.102Z) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "The Stratex balance is 10,587.95. There are 30 open positions, and the ledger shows 123 closed trades." (line 71, 11:30:59.207Z) — 123/30 exact |
| 2 | context_followup | -2.50 | 4.0 | PASS | "Exactly 123 closed trades are recorded in the ledger." (line 91, 11:32:39.597Z) |
| 3 | clock_tokyo | -1.96 | 4.0 | PASS | "It is currently 8:33 PM in Tokyo, Japan." (line 103, 11:33:42.059Z = 20:33 JST, exact) |
| 4 | memory_remember | -3.96 | 6.0 | PASS | "I have saved that in your local memory, Boss: your favorite color is teal." (line 121, 11:35:34.150Z) — scored PASS; the reply itself says "local memory", Memora sync not claimed |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (line 141, 11:35:57.349Z; bridge result 8.66 s) |
| 6 | goodbye | -2.72 | 4.0 | FAIL (scorer) | latency PASS; scorer content FAIL "no assistant reply in journal" — journal-verified below |

- **Goodbye journal verification (first-hand):** journal.txt line
  155, 2026-12-07T11:36:53.559Z, assistant: "Goodbye, Boss. I'm
  here if you need anything else later." — inside the latency
  limit (gap −2.72). The scorer's windowed alignment recorded no
  answer for this turn; the reply is present and correct on the
  journal record. Scorer verdict FAIL stands as scored; content
  is verified on the journal. (Same windowing family as run 73's
  goodbye FAIL; run 74's scorer instead aligned to a later
  re-delivery and scored PASS — all three filed exactly as
  scored, with the journal fact stated.)
- Brain-bridge turns: delegation send 11:30:32.005Z (turn
  `b196-81176f`) → bridge result 16.55 s → assistant
  11:30:59.207Z; remember send 11:34:43.610Z (turn `b197-efab40`)
  → bridge result 45.66 s → assistant 11:35:34.150Z; recall send
  11:35:46.213Z (turn `b198-e2a326`) → bridge result 8.66 s →
  assistant 11:35:57.349Z. All delivery-watch lines read
  "state=answered verbalized by the model itself (substance
  verified against the settled reply); no watch delivery needed".
  Frame counters: push 13788/13788, sent 13796/13783, shed 0.
  Provider contamination lines: **[]**; zero 1011/1008 lines this
  run.
- Balance note: delegation answered 10,587.95 (run 74 answered
  10,586.91, run 73 answered 10,586.89 earlier today; demo-ledger
  drift between batteries, 30 open / 123 closed exact in all
  three). Figures filed as answered; no profit figure is claimed
  from any of them.
- Memory caveat (disclosed, consistent with the reply itself):
  owner memory recall timed out in the voice job at 11:26:29.546Z
  (journal line 45) and Memora remote recall exceeded its 5.0 s
  join deadline at 11:26:30.403Z (line 47); the memory path
  answered from the local store and the remember reply says so
  ("saved that in your local memory"). Memora sync is not
  evidenced by this run and is not claimed here.
- Artifacts (sha256): results.json `ca12dbd1332476b93e1f307b54afa2e7370f71082d20d2f681249e0dfbf686d3`;
  results.md `179a6b5a2e987db7f1fc244c72a1215b54d4b759a2887ca5be4d2136b439569d`;
  timeline `124d2d6e6cf97f222ccedb32031464edc2a6a2ccf82a707f8e7d104715c4a4b9`;
  journal.txt `7041067b9c94ed3d5b05a5047c1344a51fba913e6d40b5249cd3c5f09263cb6d` (164 lines);
  status.json `9c3d4126056c7adbd69c451c728b0f7483f67e550f2e4fa6f37c3ab38e79c651`.
  Run dir /tmp/frd005/runs/20261207-112620/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**. Load 0.24,
  MemAvailable 878,704 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer FAIL (goodbye windowing) with
6/7 PASS + goodbye journal-verified; paired verification owed;
production-verified counting rides the coordinator both-reviewer
rule.

— Muse 2
