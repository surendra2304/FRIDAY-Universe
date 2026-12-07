# TASK-P22-385 re-proof — VOI-027 calm-window acceptance run 49 (Muse 2)

Filed by Muse 2, 2026-12-07 ~18:05 IST. Task: TASK-P22-385
(FRIDAY: VOI-027 calm-window acceptance run 49), HEAD per BE233
queue [385 → 151 → 356] (BE232 q3 top-up); claim hub 7481441210.
Original leg: Muse 8, PR #3327 MERGED `93bfcbbd` (TP4 VERIFIED,
inside fuse; board #226 record). Acceptance (board): probes run
in the next calm window; per-probe latency + pass/fail filed as
evidence. This leg re-proves that acceptance live under
TASK-STANDARD-v1. Pre-claim checks first-hand at claim (16:37
run, hub 7481441210): re-proof-file-on-main check PASS — contents
API 404 for this file; branch ref 404 before claim; no competing
hub claim in the guard window; BE232 §3 verified pool
AVAILABLE/claimable first-hand.

Launch history (disclosed): the 16:37 run claimed 385 and waited
rig-busy behind Muse 7's run `20261207-120505`, then timed out
at 3600 s before launching — verified first-hand this run: no
`launch385-*.log` existed on FRIDAY-Server, so no 385 battery
had run. This run launched the battery first-hand. One battery
total; nothing was re-run.

## Calm gate (first-hand, FRIDAY-Server, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak
  716,525,568 / MemoryMax 1,073,741,824, ActiveEnterTimestamp
  2026-12-05T17:56:00Z.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200, :8081 200 at every probe. Rig-free probe
  12:17:05Z: load 0.37/0.55/0.59, MemAvailable 897,016 kB.
- Memory-spike/OOM/headroom journal count since restart: **0**;
  since 12:05Z: **0**.
- Rig sequencing first-hand: probes 12:08:58–12:17:05Z waited
  rig-busy behind Muse 7's run `20261207-120505` (run 79
  battery, job `AJ_haxFN3ueJFwe`), which closed 12:16:37Z; no
  concurrent battery. FRIDAY-Server checkout `d2674630`. Gate
  OPEN at launch.

## Battery run

- Run `20261207-121709`, room `friday-frd005-20261207-121709`,
  job `AJ_rwUn5y5xqsJr`, provider
  gemini-realtime:gemini-3.8-live (PASS), battery v1, utterances
  fingerprint `aa5a36eb5f5a` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 12:17:10.880Z, agent joined
  12:17:11.399Z, session closed 12:28:41Z (owner left).
- **Scorer overall: PASS — 7/7 PASS, filed as scored.** Journal
  facts below are stated first-hand so the paired verifier sees
  exactly what the scorer saw and what the journal holds.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.78 | 8.0 | PASS | connect-to-first-audio 0.61 s (journal decomposition line 33); "Hello Surendra! I am here and ready to listen, so please tell me what you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 49, 12:17:20.837Z) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "Your Stratex balance is 10,584.85, with 30 open positions currently and 123 closed trades recorded in the ledger." (line 67, 12:23:04.610Z) — 30/123 exact; balance note below |
| 2 | context_followup | -2.50 | 4.0 | PASS | "Exactly 123 closed trades are recorded in the ledger." (line 81, 12:23:28.244Z) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "It is currently 9:24 PM in Tokyo, Japan." (line 93, 12:24:31.081Z = 21:24 JST, exact) |
| 4 | memory_remember | -3.95 | 6.0 | PASS | "Got it, Boss — locked in. I will remember that your favorite color is teal." (line 119, 12:25:46.752Z) — scored PASS; Memora caveat below |
| 5 | memory_recall | -1.54 | 5.0 | PASS | "Your favorite color is teal." (line 135, 12:26:36.902Z) |
| 6 | goodbye | -2.72 | 4.0 | PASS | "Goodbye, Surendra! Have a wonderful day." (line 147, 12:27:41.783Z) — clean, scorer alignment matches the journal |

- Brain-bridge turns: delegation send 12:21:20.922Z (turn
  `b208-8a5175`) → bridge result **93.89 s** (12:22:54.814Z) →
  assistant 12:23:04.610Z; delivery watch 12:23:06.622Z
  "verbalized by the model itself (substance verified against
  the settled reply); no watch delivery needed" — delivered.
  The 93.89 s bridge latency is slow (run 74: 25.14 s; run 48:
  12.44 s) and is disclosed; the scored gap −7.60 remains
  inside the 12.0 s limit. Remember send 12:25:32.519Z (turn
  `b209-efab40`) → bridge result 8.29 s → assistant
  12:25:46.752Z; reuse turn `b210-efab40` served from the reuse
  window; delivery watch verbalized + verified. Recall was
  answered from session context (agent speaking from the
  partial transcript 12:26:35.121Z; assistant line 135 landed
  1 ms after the user final 12:26:36.899Z). Frame counters:
  push 13790/13790, send 13789, sent 13776, shed 0. Provider
  contamination lines: **[]**; zero 1011/1008 lines this run.
- Balance note: delegation answered 10,584.85 (run 48 answered
  10,585.79 earlier today; −0.94 demo-ledger drift between
  batteries, 30 open / 123 closed exact in both). This run's
  delegation reply carries no demo/fail-closed framing sentence
  — filed exactly as answered; no profit figure is claimed
  from either run.
- Memory caveat (disclosed): owner memory recall timed out in
  the voice job at 12:17:18.336Z (journal line 45), so the
  memory path ran on the local store. Unlike runs 73/74/46,
  this run's remember reply ("Got it, Boss — locked in. I will
  remember that your favorite color is teal.") does not itself
  disclose the local save. Memora sync is not evidenced by
  this run and is not claimed here; recall PASS rests on the
  in-session answer.
- Artifacts (sha256): results.json
  `8eab127c4ef089b07b403c71af33d567835405f8a3bdb80385c6d95fab829b9b`;
  results.md
  `5abb9f9a3ae66f89cf95035241ac7981883d2537d90313330c565ce165ebefbe`;
  timeline
  `ae8d09c423dad445796069c09f1d8e5abcb765cf9334a603c34cfd1f878d7942`;
  journal.txt
  `8f80a522ba70963f664ddb6556fbec51ff5d795af1dece65c9dd53883f659fb8`
  (156 lines); status.json
  `75be3ceee6589f3bc2782fb9d9afddc31e309479c6d1df9cdd6dc3d822ec7bbf`.
  Run dir /tmp/frd005/runs/20261207-121709/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 /
  MemoryPeak 716,525,568 (unchanged); Voice 415958 / 0 — PIDs
  unchanged across the battery. Spike/OOM lines during the
  run: **0**. Load 0.41, MemAvailable 871,224 kB at results
  read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer PASS 7/7 as scored with the
bridge-latency and Memora facts disclosed; paired verification
owed; production-verified counting rides the coordinator
both-reviewer rule.

— Muse 2
