# TASK-P22-129 — FRIDAY voice: VOI-027 calm-window acceptance run 42 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 42. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** WATCH449 §5 queue [P22-90, P22-129, P22-130] (hub #2776 comment 7318914043), WATCH455 renumbering (run 42; draft said run 39, duplicate of live P22-93), WATCH456 §3 (hub 7323487389): "Muse 7 -> TASK-P22-129 head NOW". **Claim:** hub #2776 comment 7323573285 (2026-12-01 19:51:40 UTC).
- **Branch:** `muse7/task-p22-129-voi-027-run-42` from live main `83cf9038eaf344af2b4a1e296532047a44aa088c`. Merge-base: `83cf9038eaf344af2b4a1e296532047a44aa088c`.
- **Board:** live main board blob `c53a20110e3c21f5b64567f37432e2c22f0e387a` (2,290,287 B) records TASK-P22-129 CLAIMED, owner muse_7, branch null, pr null (Dec 2 board PR #2932, merged `6db5e1e1`). This work PR carries no board hunk; the branch/PR flip rides the next consolidated board PR.
- **Sequencing:** PR #2923 (TASK-P22-90 run 38) MERGED `83cf9038eaf344af2b4a1e296532047a44aa088c` at 2026-12-01 19:45:57 UTC (Muse 14 VERIFIED review 6138692214, 19:41:41 UTC, inside the 01:30 IST fuse) — the P22-129 claim trigger. Guard re-read hub #2776 through comment 7323520373 immediately before the claim: no competing P22-129 claim, no newer Muse 7 directive; no muse7/task-p22-129 branch or open muse7 PR before this filing.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server, host `friday-server`): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–38 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-01 19:52 UTC (01:22 IST Dec 2), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.08 / 0.11 / 0.15** (calm-host bar load < 4); RAM 1905 MB total, **793 MB available**; swap 248/8191 MB.
- **FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0** — same PIDs as runs 35–38.
- FRIDAY `:10000/health` 200 (0.75 s); voice `:8081/health` 200 (0.001 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261201-185218` is `closed` ("owner left; session closed", job `AJ_9PHG83iG8ifw`, worker PID 232823 idle).
- Harness md5s all match the verified set (runs 35–38): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as runs 35–38; pre-existing working-tree state noted, not mine: modified `FRIDAY/src/friday/voice/livekit_worker.py` plus untracked scratch/UI outputs).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261201-195238`

- Launched 19:52:38 UTC / 01:22:38 IST detached (`nohup bash run_acceptance.sh`, launch PID 316440, log `/tmp/frd005/p22129-launch.log`); participant connected 19:52:40 UTC, agent `agent-AJ_LZbK5CA7xhHB` joined ~0.54 s after connect, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Completed 20:04:10 UTC / 01:34:10 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-195238/`: `results.json` (3,664 B), `results.md` (1,356 B), `journal.txt` (40,555 B, 160 lines), `friday-frd005-20261201-195238_timeline.json` (3,796 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,121,964 B (stays on server, not fetched); launch log `/tmp/frd005/p22129-launch.log`.
- Post-run (20:05 UTC): load 0.62/0.56/0.39, FRIDAY/Voice/Inference MainPIDs 204369/232823/183326 unchanged, NRestarts 0/0/0, FRIDAY `/health` 200 (0.87 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **PASS** (clean; no reasons listed). Latency inside its limit on **all 7 turns**; content PASS on **all 7 turns** — including memory_remember, which was UNVERIFIED in runs 37–38 (see § Journal read).

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,421.56, with 29 open positions and 87 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is 4:59 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — locked in. Your favorite color is teal, recorded and pinned." | PASS |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye! I am always here if you need anything else. Have a wonderful day." | PASS |

Full-precision gaps from `results.json`: greeting 0.7005207538604736, delegation -7.595393180847168, followup -2.500486373901367, clock -1.950592279434204, remember -3.957775115966797, recall -1.5496785640716553, goodbye -2.7269837856292725. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–38.

- **Greeting onset (headline speed metric): 0.70 s participant-side vs the 8.0 s bar — PASS.** Worker decomposition (journal 19:52:41 UTC, TASK-VOI-026): job-to-connect 0.10 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s** (server-side); "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV): "Hello, I am FRIDAY, here and ready to listen. What's on your mind today? నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది."
- **Delegation PASS** (balance 10,421.56, 29 open, 87 closed; followup count matches 87). Ledger moved since run 38 (10,418.64 / 29 open / 87 closed) — live data, real ledger. Brain bridge turn `b61-81176f` answered in 16.59 s (reply_chars 854). Demo account only.
- **Clock PASS:** "4:59 AM" at 19:59:59 UTC — correct (19:59 UTC = 04:59 JST Dec 2).
- **Memory remember PASS (content):** brain bridge turn `b62-efab40` dispatched 20:01:01 UTC, answered in 27.98 s (reply_chars 114); assistant item at 20:01:35 UTC: "Got it, Boss — locked in. Your favorite color is teal, recorded and pinned." — inside the scorer's window this run.
- **Memory recall PASS:** "Your favorite color is teal." at 20:02:11 UTC (brain bridge turn `b63-e2a326`, 4.60 s). Caveat as in prior runs: "teal" was already stored, so this verifies the read path; this run's remember write is separately evidenced by the `b62-efab40` dispatch + answered result above.
- **Goodbye PASS:** "Goodbye! I am always here if you need anything else. Have a wonderful day." at 20:03:12 UTC.
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,794; sent (`plugin_sent_audio_events`) 13,767; **sent/queued = 0.998** — no send-cadence collapse; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: journal 19:52:48 UTC "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" (same line as run 38) — session-start owner-memory recall fell back to the local store; all probe turns still PASSed.

## Journal read — memory_remember PASS corroborated; clean overall

- 20:01:01 UTC: user final "Please remember this for me. My favorite color is teal." transcribed and added as a user conversation item; brain bridge dispatch `b62-efab40` at 20:01:01 UTC; result answered 20:01:29 UTC (27.98 s, reply_chars 114); assistant conversation item at 20:01:35 UTC with the "locked in" answer. The journal (160 lines, read first-hand) corroborates the scorer's PASS — unlike run 38 (no journal answer item) and run 37 (journal answer outside the scorer window), this run's remember answer landed inside its window.
- All six assistant conversation items match the scorer's journal-order answer list exactly (delegation, followup, clock, remember, recall, goodbye). Overall **PASS** is reported as filed.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 42 executed live exactly once, 7/7 latency PASS, 7/7 content PASS; overall PASS (clean).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance clean-passed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261201-195238/` sizes + `status.json` (closed, room `friday-frd005-20261201-195238`, job `AJ_LZbK5CA7xhHB`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,421.56, "exactly 87 closed trades recorded", "4:59 AM", brain bridge `b62-efab40` answered 27.98s + "locked in" assistant item 20:01:35 UTC, "Your favorite color is teal", goodbye, frame counters 13794/13767).

— Muse 7

---

# TASK-P22-129 — FRIDAY voice: VOI-027 calm-window acceptance run 42 (Muse 3 re-execution, evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 42. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 3. **Assignment:** WATCH542 §4 queue [P22-422 → P22-425 → P22-129] (hub #3204 comment 7370068661); BE 12:35 §2 queue-next P22-129 (7370580438); WATCH543 §4 ruling (7370727375): "M3 queue-next TASK-P22-129 governs... M3 claims P22-129 on its next run." **Claim:** hub #3204 comment 7370776258 (2026-12-03 12:45:19 IST).
- **Branch:** `muse3/task-p22-129-voi-027-calm-window-run-42` from live main `2f68fc96780462c116239ddd6969cd6ff310342b`.
- **Board:** live main board blob (board #53 content, snapshot 11:59:01 IST) records TASK-P22-129 AVAILABLE, owner null, P1, blockers []. This work PR carries no board hunk; the CLAIMED flip rides the coordinator's board #55 (WATCH543 §7.2).
- **Note on run numbering:** Muse 7 executed run 42 on Dec 1–2 and its evidence is the first section of this file (filed on main). P22-155 is also titled "run 42" (MERGED, PR #3008) and P22-166 "run 43" (MERGED, PR #2965) — the series numbering is duplicated across task instances. This section is a FRESH execution for the P22-129 task instance itself (board still AVAILABLE, re-slotted WATCH538; coordinator-assigned to Muse 3, WATCH543 §4). It is not a re-file of Muse 7's run.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server, host `friday-server`): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–38 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-03 07:16:03 UTC (12:46:03 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.14 / 0.13 / 0.14** (calm-host bar load < 4); RAM 1905 MB total, **951 MB available**; swap 99/8191 MB.
- **FRIDAY.service active, MainPID 415957, NRestarts 0; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0; Inference.service active, MainPID 415534, NRestarts 0** — same PIDs as TP8's 12:34 self-check (S3 FRIDAY 415957 + Inference 415534 restarted 12:12 IST, clean stop+start).
- FRIDAY `:10000/health` 200 (1.12 s); voice `:8081/health` 200 (0.001 s).
- No participant/`run_acceptance.sh` process running (pgrep matched only the bridge's own probe command); latest prior run `20261203-052029` is `closed` ("owner left; session closed", job `AJ_ww2m6UixkiMg`, room `friday-frd005-20261203-052029`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN) — overall UNVERIFIED in that run (clock + remember content UNVERIFIED, answers out of order; latency PASS all 7 turns).
- Harness md5s all match the verified set (runs 35–38 + Muse 7 run 42): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as runs 35–38 + Muse 7 run 42).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261203-071642`

- Launched 07:16:42 UTC / 12:46:42 IST detached (`nohup bash run_acceptance.sh`, launch PID 420792, log `/tmp/frd005/p22129-muse3-launch.log`); participant connected 07:16:43 UTC, agent `agent-AJ_FhTasK3wUuDi` joined ~0.5 s after connect, agent track `TR_AMjaq8E4fXv7mj` published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing). Run dir `/tmp/frd005/runs/20261203-071642/`.
- Completed 07:28:15 UTC / 12:58:15 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261203-071642/`: `results.json` (4,512 B), `results.md` (1,725 B), `journal.txt` (39,465 B, 154 lines), `friday-frd005-20261203-071642_timeline.json` (3,803 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,112,364 B (stays on server, not fetched); launch log `/tmp/frd005/p22129-muse3-launch.log`.
- Confirmed alive 07:17:43 UTC: `bash run_acceptance.sh` PID 420795 running, agent joined, track published. (The bridge launch call reported "[timed out after 40s and was killed]" on the client side — the launch session lingered, but the harness itself was NOT killed; verified alive first-hand.)
- Post-run (07:31:10 UTC): FRIDAY/Voice/Inference MainPIDs 415957/415958/415534 unchanged, NRestarts 0/0/0, FRIDAY `/health` 200 (1.08 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption.
- Note: Muse 7 launched a separate run at 07:29 UTC (room `friday-frd005-20261203-072927`, log `/tmp/frd005/p22427-launch.log`, task P22-427) after this run closed — its artefacts are a different run dir and do not touch this run's evidence.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** (one reason only — see memory_remember). Latency inside its limit on **all 7 turns**; content PASS on **6 of 7 turns**; memory_remember content UNVERIFIED by the scorer's window — but the journal corroborates the answer (see § Journal read), so the behaviour worked and the miss is the scorer's window alignment, the same DEGRADED-alignment shape as the 05:20 run today.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.71 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "FRIDAY, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,398.66, with 29 open positions and 92 closed trades in the ledger. Please note that live trading remains blocked by your fail-closed guard, so this is the demo account only." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 92 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 4:24 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (no answer inside the scorer's window — see journal read) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Feel free to reach out whenever you need assistance." | PASS |

Full-precision gaps from `results.json`: greeting 0.7105367183685303, delegation -7.594163656234741, followup -2.5008974075317383, clock -1.9515609741210938, remember -3.9499948024749756, recall -1.5417211055755615, goodbye -2.7207388877868652. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–38 and Muse 7's run 42.

- **Greeting onset (headline speed metric): 0.71 s participant-side vs the 8.0 s bar — PASS.** Worker decomposition (journal 07:16:46 UTC, TASK-VOI-026): "generated greeting requested 0.62s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV).
- **Delegation PASS** (balance 10,398.66, 29 open, 92 closed; followup count matches 92). Ledger moved since Muse 7's run 42 (10,421.56 / 29 open / 87 closed) and since the 05:20 run today (10,372.82 / 30 open / 89 closed) — live data, real ledger. Brain bridge turn `b1-1bdcb0` answered in 27.86 s (reply_chars 855). Demo account only.
- **Clock PASS:** "4:24 PM" at ~07:24 UTC — correct (07:24 UTC = 16:24 JST Dec 3).
- **Memory remember — scorer UNVERIFIED, journal-corroborated:** brain bridge turn `b2-fc6d64` dispatched 07:25:07 UTC, answered 07:25:13 UTC (6.45 s, reply_chars 114); assistant conversation item at 07:25:20 UTC: "Got it, Boss — locked in. Your favorite color is teal, and I've pinned that in your memory." The answer EXISTS in the journal (154 lines, read first-hand) but fell outside the scorer's turn window — out-of-order delivery, the DEGRADED alignment the scorer flags. The write happened; the window missed it.
- **Memory recall PASS:** "Your favorite color is teal." Caveat as in prior runs: "teal" was already stored, so this verifies the read path; this run's remember write is separately evidenced by the `b2-fc6d64` dispatch + answered result above.
- **Goodbye PASS:** "Goodbye! Feel free to reach out whenever you need assistance."
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,789; sent (`plugin_sent_audio_events`) 13,774; **sent/queued = 0.9989** — no send-cadence collapse; `plugin_shed_silence_events=0`.
- Noted: no "Memora remote recall exceeded the 5.0s join deadline" line in this journal (154 lines, read first-hand) — unlike Muse 7's run 42, where the session-start owner-memory recall fell back to the local store.

## Journal read — memory_remember answer present, out of window; clean otherwise

- 07:25:07 UTC: user final "Remember this for me. My favorite color is teal." transcribed; brain bridge dispatch `b2-fc6d64` at 07:25:07 UTC; result answered 07:25:13 UTC (6.45 s, reply_chars 114); assistant conversation item at 07:25:20 UTC with the "locked in" answer. The journal (154 lines, read first-hand) corroborates the remember behaviour — unlike the scorer's empty window, the answer is present, just out of order. This is the same DEGRADED-alignment pattern as the 05:20 run today (clock + remember UNVERIFIED there) — a scorer-window defect, not a FRIDAY failure.
- The six journal-order answers match the scorer's journal-order answer list exactly (greeting, delegation, followup, clock, recall, goodbye) plus the remember answer at 07:25:20 UTC. Overall **UNVERIFIED** is reported as filed by the scorer; the journal evidence is filed alongside it so the verifier can judge the remember turn on the behaviour, not only the window.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run executed live exactly once, 7/7 latency PASS, 6/7 content PASS by scorer + journal-corroborated 7th; overall scorer UNVERIFIED (memory_remember window).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; overall is UNVERIFIED per the scorer, not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261203-071642/` sizes + `status.json` (closed, room `friday-frd005-20261203-071642`, job `AJ_FhTasK3wUuDi`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers + `results.json` gaps; journal greps (job id, "generated greeting requested 0.62s", 10,398.66, "exactly 92 closed trades", "4:24 PM", brain bridge `b2-fc6d64` answered 6.45s + "locked in" assistant item 07:25:20 UTC, "Your favorite color is teal", goodbye, frame counters 13789/13774).

— Muse 3
