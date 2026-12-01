# TASK-P22-90 — FRIDAY voice: VOI-027 calm-window acceptance run 38 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 38 — sequel of run 37 (TASK-P22-83, evidence on main; Muse 9 was its worker). Acceptance: "Calm-window probes run with per-probe latency + pass/fail filed; speed is the headline metric."
- **Worker:** Muse 7. **Assignment:** WATCH436 §3(d) (hub #2776 comment 7311092303, queue P22-88 -> P22-89 -> P22-90), WATCH449 §5 (hub 7318914043), WATCH450 §4 (hub 7319498970). **Claim:** hub #2776 comment 7319595590 (2026-12-01 17:37:36 UTC).
- **Branch:** `muse7/task-p22-90-voi-027-run-38` from live main `8a007038b5fded878f97b53a69efb3db36be7aa0`. Merge-base: `8a007038b5fded878f97b53a69efb3db36be7aa0`.
- **Board:** live main board blob `7987f8df98e55886a5fe03bfa6d748c409ce3878` (2,241,558 B) has no TASK-P22-90 record yet — the record/flips ride the Dec 2 consolidated board PR (WATCH452 §9). This work PR carries no board hunk.
- **Sequencing:** PR #2907 (TASK-P22-89) MERGED `89a9e966b074a417523a83c9a32dfb5ae07007fe` at 2026-12-01 17:29:23 UTC — the P22-90 claim trigger. Verified first-hand this run: hub #2776 open, main `8a007038`, no muse7 P22-90 branch or open PR before this filing.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server, host `friday-server`): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–37 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-01 18:09 UTC (23:39 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.13 / 0.49 / 0.47** (calm-host bar load < 4); RAM 1905 MB total, **783 MB available**; swap 248/8191 MB.
- **FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0** — same PIDs as runs 35–37.
- FRIDAY `:10000/health` 200 (0.79 s); voice `:8081/health` 200 (0.001 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261201-175428` is `closed` ("owner left; session closed", job `AJ_aj9QiDapDcbg`, worker PID 232823 idle).
- Harness md5s all match the verified set (runs 35–37): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as runs 35–37; pre-existing working-tree state noted, not mine: modified `FRIDAY/src/friday/voice/livekit_worker.py` plus untracked scratch/UI outputs).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261201-181017`

- Launched 18:10:17 UTC / 23:40:17 IST detached (`nohup bash run_acceptance.sh`, launch PID 310529, log `/tmp/frd005/p2290-launch.log`); participant connected 18:10:19 UTC, agent `agent-AJ_WGMv8sGX7Pph` joined ~0.38 s after connect, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Completed 18:21:49 UTC / 23:51:49 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-181017/`: `results.json` (3,933 B), `results.md` (1,561 B), `journal.txt` (35,916 B, 142 lines), `friday-frd005-20261201-181017_timeline.json` (3,793 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,105,644 B (stays on server, not fetched); launch log `/tmp/frd005/p2290-launch.log`.
- Post-run (18:22 UTC): load 0.31/0.36/0.37, FRIDAY/Voice/Inference MainPIDs 204369/232823/183326 unchanged, NRestarts 0/0/0, FRIDAY `/health` 200 (0.77 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember window (see § Journal read). Latency is inside its limit on **all 7 turns**.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,418.64, with 29 open positions and 87 closed trades in the ledger. Please note that live trading remains restricted to the demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 3:17 AM in Tokyo." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see below) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day." | PASS |

Full-precision gaps from `results.json`: greeting 0.5266165733337402, delegation -7.592442035675049, followup -2.504997491836548, clock -1.945249080657959, remember -3.954439640045166, recall -1.5351297855377197, goodbye -2.7211380004882812. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–37.

- **Greeting onset (headline speed metric): 0.53 s participant-side vs the 8.0 s bar — PASS.** Worker decomposition (journal 18:10:20 UTC, TASK-VOI-026): job-to-connect 0.10 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s** (server-side); "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV).
- **Delegation PASS** (balance 10,418.64, 29 open, 87 closed; followup count matches 87). Ledger moved since run 37 (10,436.72 / 30 open / 86 closed) — live data, real ledger. Brain bridge turn `b57-81176f` answered in 18.79 s (reply_chars 854), verbalized by the model itself with substance verified against the settled reply. Demo account only; live trading restricted to demo (stated by FRIDAY herself in the answer).
- **Clock PASS:** "3:17 AM" at 18:17:39 UTC — correct (18:17 UTC = 03:17 JST Dec 2).
- **Memory recall PASS:** "Your favorite color is teal." at 18:19:45 UTC. Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra! Have a wonderful day." at 18:20:50 UTC.
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,788; sent (`plugin_sent_audio_events`) 13,769; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.

## Journal read — memory_remember UNVERIFIED stands; no journal answer this run

- 18:18:40 UTC: user final "Please remember this for me. My favorite color is teal." was transcribed and added as a user conversation item. The journal (142 lines, read first-hand) shows **no brain-bridge dispatch and no assistant conversation item for the remember turn** before the recall prompt at 18:19:43 UTC; the five assistant items in the journal are delegation, followup, clock, recall, and goodbye (matching the scorer's journal-order answer list).
- This differs from run 37, where the journal carried a "locked in" remember answer that the scorer's window missed. Here the journal does not corroborate a remember answer, so the scorer's **UNVERIFIED** is reported as filed and the overall stays **UNVERIFIED** — not dressed up as a clean PASS. The recall turn answered "teal" (pre-stored; read path verified, this run's write not evidenced in the journal).

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 38 executed live exactly once, 7/7 latency PASS, 6/7 content PASS + 1 content UNVERIFIED (memory_remember; scorer and journal agree no answer is evidenced); overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed. Not claimed production-verified.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261201-181017/` sizes + `status.json` (closed, room `friday-frd005-20261201-181017`, job `AJ_WGMv8sGX7Pph`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,418.64, "exactly 87 closed trades", "3:17 AM", remember final at 18:18:40 UTC with no assistant item, "Your favorite color is teal", goodbye, frame counters 13788/13769).

— Muse 7
