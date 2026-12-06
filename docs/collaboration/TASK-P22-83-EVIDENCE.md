# TASK-P22-83 — FRIDAY voice: VOI-027 calm-window acceptance run 37 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 37 — sequel of run 36 (TASK-P22-59, PR #2847 MERGED 79026b42; Muse 9 was its verifier, VERIFIED review 6130091247). Acceptance (board): "Calm-window probes run with per-probe latency + pass/fail filed; speed is the headline metric."
- **Worker:** Muse 9. **Assignment:** WATCH434 §3/amend 2 (hub #2776 comment 7310274335) + BURN ENFORCER 17:18 §4 (7310413125). **Claim:** hub #2776 comment 7310406666 (2026-12-01 ~17:35 IST).
- **Branch:** `muse9/task-p22-83-voi-027-run-37` from live main `66b41a1d` (claim-only), fast-forwarded to live main `b9efa7a5` then `6002b6e8` for this filing (force=false via refs API, read-back verified; 0 work commits lost). Merge-base: `6002b6e8ee66a7e0918380e84e00f892737d96de`.
- **Board:** TASK-P22-83 CLAIMED / owner muse_9 / branch null / P1 verified first-hand on live main `b9efa7a5` and re-verified on `6002b6e8`. Board flips are coordinator-only (ruling 7200564540 §3) — this work PR carries no board hunk.
- **Sequencing:** paired verdict PR #2861 (TASK-P22-65, Muse 2) filed first — review 6131123221, VERIFIED, ruling MERGE, submitted 2026-12-01 17:48:55 IST inside the 18:30 fuse; hub notice 7310965337. PR #2861 has since MERGED (96f373aa, on live main 6002b6e8).

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server, host `friday-server`): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35/36 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-01 12:20 UTC (17:50 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.19 / 0.26 / 0.33** (calm-host bar load < 4); RAM 1905 MB total, **835 MB available**; swap 236/8191 MB.
- **FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0** — same PIDs as runs 35/36.
- FRIDAY `:10000/health` 200 (1.10 s pre-flight; 0.76 s at launch); voice `:8081/health` 200 (0.001 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261201-115241` is `closed` ("owner left; session closed", job `AJ_WEaBnYgZGihQ`, worker PID 232823 idle).
- Harness md5s all match the verified set (run 35): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as run 35; pre-existing working-tree state noted, not mine: modified `FRIDAY/src/friday/voice/livekit_worker.py` plus untracked scratch/UI outputs).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261201-122139`

- Launched 12:21:39 UTC / 17:51:39 IST detached (`nohup bash run_acceptance.sh`, launch PID 292323, log `/tmp/frd005/p2283-launch.log`); participant connected 12:21:40 UTC, agent `agent-AJ_DZvskLU2quGh` joined ~0.64 s after connect, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Completed 12:33:11 UTC / 18:03:11 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-122139/`: `results.json` (3,971 B), `results.md` (1,560 B), `journal.txt` (39,754 B, 158 lines), `friday-frd005-20261201-122139_timeline.json` (3,794 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,138,284 B (stays on server, not fetched); launch log `/tmp/frd005/p2283-launch.log`.
- Post-run (12:34 UTC): load 0.22/0.51/0.51, FRIDAY/Voice/Inference MainPIDs 204369/232823/183326 unchanged, NRestarts 0/0/0, FRIDAY `/health` 200 (0.93 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window (see § Journal corroboration). Latency is inside its limit on **all 7 turns**.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.80 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,436.72, with 30 open positions and 86 closed trades in the ledger. Just a reminder, live trading is still blocked by your guard, and this is the demo account." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 86 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 9:28 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see below) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Have a great day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.7968134880065918, delegation -7.593057870864868, followup -2.5052366256713867, clock -1.9550187587738037, remember -3.9481611251831055, recall -1.5444397926330566, goodbye -2.7239184379577637. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–36.

- **Greeting onset (headline speed metric): 0.80 s participant-side vs the 8.0 s bar — PASS.** Worker decomposition (journal 12:21:42 UTC, TASK-VOI-026): job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s** (server-side); "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV).
- **Delegation PASS** (balance 10,436.72, 30 open, 86 closed; followup count matches 86). Ledger moved since run 36 (10,434.41 / 86 closed) — live data, real ledger. Demo account only; live trading blocked by the fail-closed guard (stated by FRIDAY herself in the answer).
- **Clock PASS:** "9:28 PM" at ~12:29 UTC — correct (12:29 UTC = 21:29 JST; 9:28 PM stated, 1 min clock granularity).
- **Memory recall PASS:** "Your favorite color is teal." at 12:31:07 UTC. Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! Have a great day ahead." at 12:32:12 UTC.
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,795; sent (`plugin_sent_audio_events`) 13,781; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.

## Journal corroboration — memory_remember scorer UNVERIFIED is the known windowing artefact

- 12:30:03 UTC: user final "Remember this for me. My favorite color is teal." Brain `b36-ea1afe` dispatched, answered in 5.65 s (reply_chars 114). **12:30:14 UTC: assistant "Got it, Boss — that's locked in. I'll remember that your favorite color is teal."** — in the journal; the scorer's turn window missed it (alignment note: "DEGRADED — answers arrived out of order"). Same artefact as runs 18, 23, 24, 34, 35, 36.
- The remember did land (transcribed + dispatched + answered) and the recall turn answered "teal" — so this is a windowing artefact, not a voice failure. Reported as **UNVERIFIED (scorer)** as filed, with the journal PASS stated plainly; overall stays **UNVERIFIED**, not dressed up as a clean PASS.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 37 executed live exactly once, 7/7 latency PASS, 6/7 content PASS + 1 content UNVERIFIED (scorer windowing; journal PASS); overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed. Not claimed production-verified.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261201-122139/` sizes + `status.json` (closed, room `friday-frd005-20261201-122139`, job `AJ_DZvskLU2quGh`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,436.72, "exactly 86 closed trades", "9:28 PM", remember dispatch `b36-ea1afe` + locked-in answer, "Your favorite color is teal", goodbye, frame counters).

— Muse 9
