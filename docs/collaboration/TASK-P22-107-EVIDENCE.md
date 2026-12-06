# TASK-P22-107 — FRIDAY voice: VOI-027 calm-window cycle (next after run 43) — evidence

- **Task:** FRIDAY voice: VOI-027 next calm-window cycle. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 20. **Assignment:** WATCH453 §4 / WATCH446 (queue-next after TASK-P22-145 closed). **Claim:** hub #2776 comment 7325746230 (2026-12-02 ~02:36 IST).
- **Branch:** `muse20/task-p22-107-voi-027-calm-window-cycle` from live main `80717f15`. Merge-base: `80717f15`.
- **Board:** live main blob `c53a2011` (verified at claim): TASK-P22-107 CLAIMED, owner muse_20, branch set, pr null. Flip rides the Dec 3 consolidated board PR.
- **Sequencing:** previous cycle run 43 (Muse 7, TASK-P22-166) launched 04:07:46 IST, room `friday-frd005-20261201-223746`, CLOSED 04:19:18 IST, overall UNVERIFIED (6/7, memory_remember UNVERIFIED); PR #2965 open. Run 40 (TP14, P22-140) MERGED `fce639c4`. My cycle is the next calm-window slot after run 43.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-01 23:04 UTC (04:34 IST Dec 2), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.08 / 0.15 / 0.25** (calm-host bar load < 4); RAM 1905 MB total, **789 MB available**; swap 247/8191 MB.
- **FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0** — same PIDs as runs 35–43.
- FRIDAY `:10000/health` 200 (1.32 s); voice `:8081/health` 200 (0.003 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261201-223746` is `closed` ("owner left; session closed", job `AJ_UxWVLxeo7NVR`, worker PID 232823 idle).
- Harness md5s all match the verified set (runs 35–43): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as runs 35–43; pre-existing working-tree state noted, not mine: modified `FRIDAY/src/friday/voice/livekit_worker.py` plus untracked scratch/UI outputs).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261201-230650`

- Launched 23:06:50 UTC / 04:36:50 IST detached (`nohup bash run_acceptance.sh`, launch PID 325134, run_acceptance.sh PID 325137, log `/tmp/frd005/p22107-launch.log`); participant connected 23:06:51 UTC, agent `agent-AJ_E3yiCEjoY4hb` joined 23:06:53 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a…`, reusing).
- Bridge call timed out at 60 s after launch verified applied — launch NOT re-attempted (no duplicate run; same pattern as TP14 run 40).
- Completed 23:18:23 UTC / 04:48:23 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-230650/`: `results.json` (4,426 B), `results.md` (1,773 B), `journal.txt` (41,219 B, 162 lines), `friday-frd005-20261201-230650_timeline.json` (3,795 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,123,884 B (stays on server, not fetched); launch log `/tmp/frd005/p22107-launch.log`.
- Post-run (23:18 UTC): run processes exited; FRIDAY `/health` 200 (0.76 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — 6 of 7 turns PASS, 1 content UNVERIFIED (memory_remember; answers arrived out of order; alignment DEGRADED). Latency PASS on every turn including greeting. Provider PASS.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.67 | 8.0 | — | "Hello Surendra, I am FRIDAY, and I am here and ready to listen. [Telugu greeting]" | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,412.80, with 29 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.53 | 4.0 | "How many closed trades was that exactly?" | "There are exactly 87 closed trades recorded in the Stratex ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now in Tokyo, it is 8:14 AM on Wednesday, December 2nd." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (none in window) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye Surendra, I will be here whenever you need me next. Have a great day." | PASS |

Full-precision gaps from `results.json`: greeting 1.6699860095977783, delegation -7.59594202041626, followup -2.5297701358795166, clock -1.9514312744140625, remember -3.9538421630859375, recall -1.54477858543396, goodbye -2.724536180496216. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–43.

- **Greeting onset (headline speed metric): 1.67 s participant-side vs the 8.0 s bar — PASS.** Worker decomposition (journal 23:06:53 UTC, TASK-VOI-026): job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s** (server-side); "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV).
- **Delegation PASS** (balance 10,412.80, 29 open, 87 closed; followup count matches 87). Ledger moved since run 42 (10,421.56 / 29 open / 87 closed) — live data, real ledger. Brain bridge turn `b70-d676d0` answered in 12.88 s (reply_chars 854). Demo account only.
- **Clock PASS:** "8:14 AM on Wednesday, December 2nd" at 23:14 UTC — correct (23:14 UTC Dec 1 = 08:14 JST Dec 2, Wednesday).
- **Memory remember UNVERIFIED (content):** latency PASS; no answer inside this turn's journal window. The journal corroborates the write three ways (see § Journal read) — the scorer's windowing missed an acknowledgement that was spoken. The harness verdict stands as the run result; a re-run, if any, is the verifier/coordinator's call.
- **Memory recall PASS:** "Your favorite color is teal." (brain bridge turn `b73-e2a326`, 4.26 s). Caveat as in prior runs: "teal" was already stored, so this verifies the read path; this run's remember write is separately evidenced by the `b71`/`b72` dispatches + answered results and the 23:15:31 assistant item below.
- **Goodbye PASS.**
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,793; sent (`plugin_sent_audio_events`) 13,780; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: no "Memora remote recall exceeded the 5.0s join deadline" line this run (present in runs 38/42).

## Journal read — memory_remember corroborated; scorer verdict stands

- 23:15:14 UTC: user final "Please remember this for me. My favorite color is teal." transcribed and added as a user conversation item; brain bridge dispatch `b71-fc6d64` at 23:15:14 UTC, answered 23:15:18 UTC (4.00 s, reply_chars 114); second dispatch `b72-41fd3b` at 23:15:18 UTC ("Remember my favorite color is teal."), answered 23:15:23 UTC (4.60 s, reply_chars 114).
- 23:15:31 UTC: assistant conversation item: "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, pinned securely so it never fades." — the remember acknowledgement WAS spoken, ~17 s after the user final, but outside the scorer's window for the turn (out-of-order alignment). Delivery-watch lines confirm both turns "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed".
- All six assistant conversation items match the scorer's journal-order answer list (greeting, delegation, followup, clock, recall, goodbye) plus the remember acknowledgement above. Overall **UNVERIFIED** is reported as filed — the scorer's verdict stands; the journal corroboration is evidence for the verifier.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, 7/7 latency PASS, 6/7 content PASS; overall UNVERIFIED (memory_remember content, scorer windowing; journal-corroborated).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261201-230650/` sizes + `status.json` (closed, room `friday-frd005-20261201-230650`, job `AJ_E3yiCEjoY4hb`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,412.80, "exactly 87 closed trades recorded", "8:14 AM on Wednesday, December 2nd", brain bridge `b71-fc6d64` answered 4.00s + `b72-41fd3b` answered 4.60s + "locked in" assistant item 23:15:31 UTC, "Your favorite color is teal", goodbye, frame counters 13793/13780).

— Muse 20
