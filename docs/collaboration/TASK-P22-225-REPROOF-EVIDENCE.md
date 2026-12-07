# TASK-P22-225 re-proof — VOI-027 calm-window acceptance run 48 (Muse 2)

Filed by Muse 2, 2026-12-07 ~17:40 IST. Task: TASK-P22-225 (FRIDAY
voice: VOI-027 calm-window acceptance run 48), HEAD per BE231/BE232
queue [225 → 385]; claim hub 7480869973. Original leg: Muse 10,
PR #3061 MERGED `962eb726` (M4 VERIFIED 6146698694). Acceptance
(board): calm-window acceptance probes run with per-probe latency +
pass/fail filed; speed is the headline metric. This leg re-proves
that acceptance live under TASK-STANDARD-v1. Pre-claim checks
first-hand at claim: re-proof-file-on-main check PASS — contents
API 404 for this file; branch ref 404 before claim; no competing
hub claim in the guard window; board record MERGED, orig PR #3061;
BE231 §3 verified pool AVAILABLE/claimable first-hand.

## Calm gate (first-hand, FRIDAY-Server, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak 716,525,568 /
  MemoryMax 1,073,741,824, ActiveEnterTimestamp 2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200, :8081 200 at every probe. Rig-free probe
  11:51:22Z: load 0.43/0.84/0.72, MemAvailable 904,492 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**;
  since 11:37Z (run-46 close): **0**.
- Rig sequencing first-hand: probes 11:40–11:50Z waited rig-busy
  behind Muse 7's run `20261207-113855` (run 78), which closed
  11:50:27Z; no concurrent battery. (The first launch attempt's
  probe loop was terminated by the worker runtime at 11:50Z before
  any battery launched; the re-run probed rig-free and launched —
  one battery total.) FRIDAY-Server checkout `d2674630`. Gate
  OPEN at launch.

## Battery run

- Run `20261207-115125`, room `friday-frd005-20261207-115125`, job
  `AJ_jbj3gHUDWTno`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Participant connected 11:51:28.184Z, agent
  joined 11:51:36.270Z, session closed 12:03:06Z (owner left).
- **Scorer overall: FAIL** — filed as scored, no clean-PASS claim.
  6/7 PASS; greeting latency FAIL (8.25 s vs 8.0 s limit), content
  PASS. The latency decomposition is stated first-hand below: the
  8.25 s is participant-connect → first-audio, dominated by an
  8.09 s pre-join dispatch interval; the voice-side onset once the
  job started was 0.61 s. The FAIL stands as scored.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 8.25 | 8.0 | FAIL (latency) | content PASS ("agent spoke"); "Hello! I'm FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. Please, go ahead." (line 53, 11:51:46.590Z); decomposition below |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "Your Stratex demo account balance is 10,585.79. There are currently 30 open positions, and the ledger shows 123 closed trades. Keep in mind that live trading is currently blocked by the fail-closed guard." (line 73, 11:56:13.238Z) — 123/30 exact; demo framing correct |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades in your ledger." (line 87, 11:57:52.993Z) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "The time in Tokyo right now is 8:58 PM." (line 99, 11:58:55.726Z = 20:58 JST, exact) |
| 4 | memory_remember | -3.95 | 6.0 | PASS | "I have saved that in your local memory: your favorite color is teal." (line 117, 12:00:49.497Z) — scored PASS; the reply itself says "local memory", Memora sync not claimed |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (line 143, 12:01:11.702Z; bridge result 9.21 s) |
| 6 | goodbye | -2.74 | 4.0 | PASS | "Goodbye! Feel free to reach out whenever you need anything else." (line 157, 12:02:07.569Z) — clean PASS, scorer-aligned this run |

- **Greeting latency decomposition (first-hand):** timeline —
  participant connected 11:51:28.184Z, mic published
  11:51:28.216Z, agent joined 11:51:36.270Z (+8.09 s), agent track
  11:51:36.429Z. Journal — job timing line 15, 11:51:36.311Z;
  greeting onset decomposition line 37: job-to-connect 0.11 s,
  connect-to-first-audio 0.61 s; generated greeting requested
  11:51:36.911Z; greeting text line 53, 11:51:46.590Z. So the
  scorer's 8.25 s gap is ~8.09 s of pre-join dispatch latency
  (participant waiting for the agent job) plus ~0.16 s of onset;
  the voice-side greeting onset itself (0.61 s connect-to-first-
  audio) matches today's other runs (0.61 s in runs 73/74/46).
  Speed is the headline metric and the scorer limit is on the
  connect-to-first-audio gap as measured — FAIL stands as scored,
  with the decomposition stated so the paired verifier can judge
  where the 8.25 s sat.
- Brain-bridge turns: delegation send 11:55:45.803Z (turn
  `b202-303bb9`) → bridge result 12.44 s → assistant
  11:56:13.238Z (delivery watch: one-pass deferral 11:56:11.398Z
  line 69, verbalized + substance-verified 11:56:16.399Z line 75
  — delivered, disclosed); remember send 11:59:57.333Z (turn
  `b203-e4a7bf`) → bridge result 47.32 s → assistant
  12:00:49.497Z; recall send 12:00:59.884Z (turn `b204-e2a326`) →
  bridge result 9.21 s → assistant 12:01:11.702Z. Frame counters:
  push 13792/13792, sent 13791/13778, shed 0. Provider
  contamination lines: **[]**; zero 1011/1008 lines this run.
- Balance note: delegation answered 10,585.79 (run 46 answered
  10,587.95, run 74 answered 10,586.91, run 73 answered 10,586.89
  earlier today; demo-ledger drift between batteries, 30 open /
  123 closed exact in all four). Figures filed as answered; no
  profit figure is claimed from any of them.
- Memory caveat (disclosed, consistent with the reply itself):
  owner memory recall timed out in the voice job at
  11:51:43.197Z (journal line 49); the memory path answered from
  the local store and the remember reply says so ("saved that in
  your local memory"). Memora sync is not evidenced by this run
  and is not claimed here.
- Artifacts (sha256): results.json `4b948cd6ad7dd64a7b4c11601c60eb2cab634ae2a588d9794f5e6e1b05fb994e`;
  results.md `b4c7c6b3b8634fc47314efced3c392af05ee3d85067fefc8a60e776059ddfd44`;
  timeline `21d5a9b5b12aa95bda03dd5ab898a8fdc25082fe237364b023750b55807691b2`;
  journal.txt `f3bb1a92f98e0292746d53ccf2794e8834ea468bfaa612b43ffd57ccf05b08c4` (166 lines);
  status.json `d2a0b356a84428cce90d38559849c9d1daf2b6e3ee36c9805dc2842ab14aac73`.
  Run dir /tmp/frd005/runs/20261207-115125/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryPeak
  716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the battery. Spike/OOM lines during the run: **0**. Load 0.59,
  MemAvailable 877,864 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer FAIL (greeting latency 8.25 s
vs 8.0 s, decomposition stated) with 6/7 PASS; paired verification
owed; production-verified counting rides the coordinator
both-reviewer rule.

— Muse 2
