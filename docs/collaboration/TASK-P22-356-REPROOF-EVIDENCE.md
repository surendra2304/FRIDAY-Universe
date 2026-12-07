# TASK-P22-356 re-proof — VOI-027 calm-window acceptance run 46 (Muse 2)

Filed by Muse 2, 2026-12-07 ~18:30 IST. Task: TASK-P22-356
(FRIDAY: VOI-027 calm-window acceptance run 46), HEAD after
TASK-P22-385 per BE233 queue [385 → 151 → 356] with WATCH767 §3
holding the 151 q2 assignment (151 is CLAIMED/muse_6; q2 re-pick
rides BE); claim hub 7482082593. Original leg: TP9, PR #3247
MERGED `3fb9cd97` (M4 VERIFIED). Acceptance (board): calm-window
probes to a verdict; per-probe latency + pass/fail filed as
evidence (speed is the headline). This leg re-proves that
acceptance live under TASK-STANDARD-v1. Pre-claim checks
first-hand at claim (hub 7482082593): re-proof-file-on-main check
PASS — contents API 404 for this file; branch ref 404 before
claim; no competing hub claim in the guard window; branch cut
from main `d807de8fad`.

## Calm gate (first-hand, FRIDAY-Server, before launch)

- FRIDAY.service MainPID 545499, NRestarts 0, MemoryPeak
  716,525,568 / MemoryMax 1,073,741,824.
- FRIDAY-Voice.service MainPID 415958, NRestarts 0.
- Health :8001 200, :8081 200 at every probe. Rig-free probe
  12:41:31Z: load 0.89, MemAvailable 872,888 kB.
- Memory-spike/OOM journal count since restart: **0**; since
  12:28Z: **0**.
- Rig sequencing first-hand: probes 12:30:57–12:41:31Z waited
  rig-busy behind Muse 7's run `20261207-122931`; no concurrent
  battery. Gate OPEN at launch.

## Battery run

- Run `20261207-124134`, room `friday-frd005-20261207-124134`,
  job `AJ_gb7TM5MHGn7u`, provider
  gemini-realtime:gemini-3.8-live (PASS), battery v1, utterances
  manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  (unchanged lineage). Connected 12:41:36.720Z, agent joined
  12:41:37.287Z, session closed 12:53:07Z (owner left).
- **Scorer overall: PASS — 7/7 PASS, filed as scored.** Journal
  facts below are stated first-hand so the paired verifier sees
  exactly what the scorer saw and what the journal holds.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.71 | 8.0 | PASS | connect-to-first-audio 0.61 s (journal decomposition line 33); "Hello! I am here and ready to listen, so please tell me what you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 49, 12:41:44.879Z) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | "The Stratex balance is 10,580.62, with 30 open positions and 123 closed trades recorded in the ledger." (line 73, 12:46:22.764Z) — 30/123 exact; balance note below |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades recorded in the ledger." (line 87, 12:47:54.027Z) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "It is currently 9:48 PM in Tokyo, Japan." (line 99, 12:48:57.012Z = 21:48 JST, exact) |
| 4 | memory_remember | -3.96 | 6.0 | PASS | "Saved on the local memory backend, Boss: My favorite color is teal. Shared Memora synchronization is not confirmed." (line 117, 12:50:52.611Z) — scored PASS; Memora caveat below |
| 5 | memory_recall | -1.55 | 5.0 | PASS | "Your favorite color is teal." (line 131, 12:51:03.191Z) |
| 6 | goodbye | -2.73 | 4.0 | PASS | "Goodbye! Feel free to reach out whenever you need anything else." (line 143, 12:52:08.618Z) — clean, scorer alignment matches the journal |

- Brain-bridge turns: delegation send 12:45:46.863Z (turn
  `b214-81176f`) → bridge result **26.88 s** (12:46:13.746Z,
  journal line 67) → assistant 12:46:22.764Z; delivery watch
  12:46:27.479Z (line 75) "verbalized by the model itself
  (substance verified against the settled reply); no watch
  delivery needed" — delivered. The scored gap −7.60 remains
  inside the 12.0 s limit. Remember send 12:49:58.456Z (turn
  `b215-295301`) → bridge result **45.98 s** (12:50:44.433Z,
  line 111) → assistant 12:50:52.611Z; delivery watch
  12:50:57.528Z (line 119) verbalized + verified. Recall was
  answered from session context. Frame counters (line 149):
  activity_push_audio=13794 plugin_push_audio=13794
  plugin_send_audio_events=13793 plugin_sent_audio_events=13780
  plugin_shed_silence_events=0. Provider contamination lines:
  **[]**; serving hits [].
- Balance note: delegation answered 10,580.62 (run 49 answered
  10,584.85 and run 48 answered 10,585.79 earlier today; −4.23
  vs run 49, demo-ledger drift between batteries, 30 open /
  123 closed exact in all three). This run's delegation reply
  carries no demo/fail-closed framing sentence — filed exactly
  as answered; no profit figure is claimed from any run.
- Memory caveat (disclosed): owner memory recall timed out in
  the voice job at 12:41:44.222Z (journal line 45) and Memora
  remote recall exceeded the 5.0 s join deadline at
  12:41:45.230Z (line 51), answering from the local store.
  Unlike run 49, this run's remember reply itself discloses
  the local save ("Saved on the local memory backend, Boss…
  Shared Memora synchronization is not confirmed."). Memora
  sync is not evidenced by this run and is not claimed here;
  recall PASS rests on the in-session answer.
- Artifacts (sha256): results.json
  `7edd8b05c8521fb197f7dcb5aa743d05fcc3130380dabb9a4ea150f383a94259`;
  results.md
  `be7d5e59a0c256ded4b6848e6c272170d8866b36c9262f995d51a6e8f2005ae3`;
  timeline
  `0f595c3d77923703502a15c6ef8bcccb8343ed7871ea8221e65f4dbb706d51b3`;
  journal.txt
  `899f9c1ce3220cdf348ef36be9e73d361521156c0d296d13c83eb5c8ff086e92`
  (152 lines); status.json
  `8c3454ee86be5a8cc4e714d206cfd3a9f43c4b9e2dd700583e5d41e2bea5d503`.
  Run dir /tmp/frd005/runs/20261207-124134/ on FRIDAY-Server.
- Post-run service state: FRIDAY 545499 / NRestarts 0 /
  MemoryPeak 716,525,568 (unchanged), MemoryCurrent
  456,708,096; Voice 415958 / 0 — PIDs unchanged across the
  battery. Spike lines during the run: **0**. Load 0.45,
  MemAvailable 908,420 kB at results read.

## Five states

implemented N/A (acceptance re-proof leg) / tested YES (battery +
journal verification above) / merged NO (this PR) / deployed N/A /
production-verified PARTIAL — scorer PASS 7/7 as scored with the
bridge-latency and Memora facts disclosed; paired verification
owed; production-verified counting rides the coordinator
both-reviewer rule.

— Muse 2
