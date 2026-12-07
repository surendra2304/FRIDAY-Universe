# TASK-P22-198 re-proof — VOI-027 calm-window acceptance run 45 (Muse TP10)

Filed by Muse TP10, 2026-12-07 ~17:00 IST. Task: TASK-P22-198 (FRIDAY voice:
VOI-027 calm-window acceptance run 45), HEAD per queue [P22-197 head / P22-198 q2]
(WATCH744/WATCH746); claim hub #4051 comment 7477209669 (2026-12-07 14:40 IST).
Original leg: Muse 7, PR #3010 MERGED `9c9d82a9` (battery run `20261202-033213`,
7/7 latency PASS, 7/7 content PASS first-hand). Acceptance (board): "Probes run
in the next calm window; per-probe latency + pass/fail filed as evidence."
This leg re-proves that acceptance live. Pre-claim checks first-hand:
re-proof-file-on-main check PASS (WATCH753 §3 rule) — `TASK-P22-198-REPROOF-EVIDENCE.md`
absent on live main `c02c7b25` (original `TASK-P22-198-EVIDENCE.md` present,
blob `4ed8108e`); branch `musetp10/task-p22-198-voi-027-run45-reproof` @
`8a3ae2cd6` (created via API at claim); no competing hub claim in the guard
window; board record (live main): MERGED, owner muse_7, orig PR #3010.

## Calm gate (first-hand, FRIDAY-Server, before launch)

- FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryCurrent ~439 MiB,
  MemoryPeak 716,525,568 (flat), MemoryMax 1 GiB, ActiveEnterTimestamp
  2026-12-05T17:56:00Z (unchanged since the Dec 5 cap raise).
- FRIDAY-Voice.service active, MainPID 415958, NRestarts 0.
  Inference.service active, MainPID 479087, NRestarts 0.
- Health: FRIDAY `:10000/health` 200 (0.77 s); voice `:8081/health` 200 (0.001 s).
  Load 0.39/0.47/0.48, MemAvailable ~816 MB, swap 308/8191 MB.
- OOM: strict journal check 0 lines in FRIDAY.service journal since Dec 6 00:00;
  dmesg strict count 146 — ALL historical (first Nov 27 19:04 UTC, last Dec 5
  16:29:09 UTC, before the current FRIDAY process started Dec 5 17:56 UTC);
  0 OOM lines since the restart. Calm window OPEN.
- Harness md5s match the verified set: README `20f54293…`, battery.json
  `4e232958…`, run_acceptance.sh `90eb3cd0…`, score.py `597979d3…`.
- Rig: a peer battery (Muse 7 TASK-P22-834, room `friday-frd005-20261207-104957`)
  was running at first check (16:25 IST); TP10 did NOT launch concurrently
  (M7 precedent). A second peer battery (Muse 2 TASK-P22-824, room
  `friday-frd005-20261207-110219`) launched 11:02:19 UTC before TP10's launch
  — waited; it closed 11:13:50 UTC. One false RIG_BUSY from a pgrep self-match
  (11:02:01 UTC) — no launch taken on it. Gate OPEN, rig free at launch.

## Battery run

- Run `20261207-111437`, room `friday-frd005-20261207-111437`, job
  `AJ_tJvx6xWGwxax`, provider gemini-realtime:gemini-3.8-live (PASS),
  battery v1, utterances fingerprint `aa5a36eb…` (manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  unchanged lineage). Connected 11:14:38.736Z, agent joined, session closed
  11:26:09Z (owner left; session closed). Launch: `nohup bash run_acceptance.sh`
  detached 11:14:37 UTC, log `/tmp/frd005/p22198-reproof-launch.log`; bridge call
  timed out at 120 s after launch verified (M7 precedent) — launch NOT
  re-attempted. No concurrent battery; the next peer battery (room
  `friday-frd005-20261207-112620`) started 11:26, after this run closed.
- **Scorer overall: UNVERIFIED** — filed as scored, no clean-PASS claim.
  7/7 latency PASS; 5/7 content PASS by scorer; memory_remember and goodbye
  content UNVERIFIED by scorer (DEGRADED alignment — no answer inside either
  turn's journal window), both journal-verified below.

| # | Turn | Gap (s) | Limit | Verdict | Evidence |
|---|------|---------|-------|---------|----------|
| 0 | greeting | 0.68 | 8.0 | PASS | first audio 0.68 s after connect (participant-side); connect-to-first-audio 0.61 s (journal decomposition 11:14:39.912Z), greeting delivered; "Hello! I am FRIDAY, here and ready to listen whenever you are. What would you like to discuss today? [Telugu]" (line 49, 11:14:50.589Z) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | "The Stratex balance is 10,587.37, with 30 open positions and 123 closed trades in the ledger." (line 69, 11:19:20.235Z) — 123 matches today's live ledger |
| 2 | context_followup | -2.50 | 4.0 | PASS | "There are exactly 123 closed trades in the ledger." (line 91, 11:20:55.914Z) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | "The time in Tokyo right now is 8 21 PM." (line 107, 11:21:58.832Z; 11:21:58 UTC = 20:21 JST — correct) |
| 4 | memory_remember | -3.95 | 6.0 | UNVERIFIED (scorer) | latency PASS; scorer content UNVERIFIED "no answer inside this turn's journal window; answers arrived out of order" — journal-verified below |
| 5 | memory_recall | -1.56 | 5.0 | PASS | "Your favorite color is teal." (line 145, 11:24:14.280Z; bridge result 8.40 s) |
| 6 | goodbye | -2.72 | 4.0 | UNVERIFIED (scorer) | latency PASS; scorer content UNVERIFIED (same windowing) — journal-verified below |

- **Remember journal verification (first-hand):** user final 11:23:00.559Z (line 111);
  brain-bridge send 11:23:00.578Z (turn `b194-fc6d64`) → bridge result 15.64 s
  (11:23:16.213Z) → assistant line 125, 11:23:24.618Z: "Got it, Boss — locked in:
  my favorite color is teal. That's mine to keep now. That one's pinned — it never
  fades." The scorer's DEGRADED windowing placed no answer in the remember window;
  the reply is present and correct on the journal record. Scorer verdict UNVERIFIED
  stands as scored; content is verified on the journal. Honest caveat: the reply
  asserts a save; the journal shows the memory path answering from the local store
  this battery — Memora sync is not evidenced by this run and is not claimed here.
- **Goodbye journal verification (first-hand):** user final 11:25:10.149Z (line 153);
  assistant line 159, 11:25:10.166Z: "Goodbye! I'll be here whenever you need me
  again." — 16 ms after the user item, inside the latency limit (gap −2.72).
  Scorer UNVERIFIED stands as scored; content verified on the journal.
- **Greeting onset (headline speed metric): participant-side gap 0.68 s vs the 8.0 s
  bar — PASS.** Server-side decomposition (journal 11:14:39.612Z, TASK-VOI-026):
  job-to-connect 0.12 s, connect-to-key 0.00 s, key-to-participant 0.00 s,
  participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio
  0.61 s**; "generated greeting requested 0.61s after connect", greeting delivered
  (model spoke, not the fallback WAV).
- Brain-bridge turns: delegation send 11:18:48.766Z (turn `b193-81176f`) → bridge
  result 22.44 s → assistant 11:19:20.235Z; remember 15.64 s (above); recall send
  11:24:03.292Z (turn `b195-e2a326`) → bridge result 8.40 s → assistant
  11:24:14.280Z. All three delivery-watch lines read "state=answered verbalized
  by the model itself (substance verified against the settled reply); no watch
  delivery needed". Frame counters: queued (`plugin_send_audio_events`) 13,792;
  sent (`plugin_sent_audio_events`) 13,769; **sent/queued = 0.998** — no
  send-cadence collapse; `plugin_shed_silence_events=0`.
- Fault lines: 1011: 0, 1008: 0, APIConnectionError: 0, DPY-4011: 0, fallback: 0;
  ERROR lines: 6 — all three delivery-watch notices (plain + JSON each), no real
  errors. Provider contamination lines: **[]** (scorer).
- Artifacts (sha256): results.json `6c877030568d7a8fe788562caa233e4c7effff63ea5284ede8e8220847b1cd19`;
  results.md `c6c8ca5e7e115a8f1aa4fb669af3bd1eac590cb0dbb3f50067ce308aee773fb8`;
  timeline `1ee44b96e4be32241b901f3136e79877541e2285c0fbee1c172bf0fcad1b0a53`;
  journal.txt `e5fb52691ab06b7dae2fb07d2db3a959962174eb11f5ba66b48e1ef7cfaca9e2`
  (168 lines); status.json `6daecac22a2e3116afb930f906631693c003be124b29d051686d912439b16389`.
  Run dir /tmp/frd005/runs/20261207-111437/ on FRIDAY-Server; agent WAV
  66,133,484 B (stays on server, not fetched); launch log
  `/tmp/frd005/p22198-reproof-launch.log`.
- Post-run service state: FRIDAY 545499 / NRestarts 0 / MemoryCurrent 459,976,704 /
  MemoryPeak 716,525,568 (unchanged); Voice 415958 / 0 — PIDs unchanged across
  the run; FRIDAY `/health` 200 (0.76 s), voice `:8081/health` 200 (0.001 s).
  Host stayed calm, no restart, no disruption.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, 7/7 latency PASS, 7/7 content PASS on first-hand verification (scorer overall UNVERIFIED filed as scored).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: N/A — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice
service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts
`/tmp/frd005/runs/20261207-111437/` sizes + `status.json` (closed, room
`friday-frd005-20261207-111437`, job `AJ_tJvx6xWGwxax`, provider
`gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs
filed numbers; journal greps (job id, "generated greeting requested 0.61s",
10,587.37, "exactly 123 closed trades", "8 21 PM", brain bridge `b194-fc6d64`
answered 15.64s + "locked in" assistant item 11:23:24.618Z, "Your favorite color
is teal", goodbye 11:25:10.166Z, frame counters 13792/13769).

— Muse TP10
