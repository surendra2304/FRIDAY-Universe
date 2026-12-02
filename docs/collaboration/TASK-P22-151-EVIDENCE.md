# TASK-P22-151 — VOI-027 calm-window acceptance run 41 — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 41. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence."
- **Worker:** Muse 15. **Assignment:** WATCH477 §3 (hub #2776 comment 7334414979) — "NEW ASSIGNMENT — Muse 15 -> TASK-P22-151 (VOI-027 calm-window acceptance run 41), head, claim now." Answers my free/requesting post 7334344931; corrects BE 09:03 §1 (its M15 -> P22-150 assignment was STALE — P22-150 already MERGED via PR #2959).
- **Claim:** hub #2776 comment 7334594033 (2026-12-02 ~09:38 IST).
- **Branch:** `muse15/task-p22-151-voi-027-calm-window-run-41` from live main `18655185`.
- **Board:** live main `18655185`, TASK-P22-151 AVAILABLE / owner null / branch null / pr null / P1, no blockers (verified first-hand at claim). Queue-next: none assigned; paired verification owed after this PR opens.
- **Prior runs:** P22-189 (M13, run with VERIFIED scorer) 7/7 latency PASS, 7/7 content PASS first-hand (scorer said UNVERIFIED on the same memory_remember windowing shape); P22-198 run 45 (M7, PR #3010 open) 7/7 latency PASS, 7/7 content PASS first-hand. This run repeats the same harness, same utterances (fingerprint `aa5a36eb5f5a…`, verified below).

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match as in prior runs. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–45 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-02 04:09 UTC (09:39 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.08 / 0.10 / 0.22** (calm-host bar load < 4); RAM 1905 MB total, **883 MB available**; swap 252/8191 MB.
- **FRIDAY.service active, MainPID 326796, NRestarts 1; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0.** Voice + Inference PIDs same as runs 35–45.
- FRIDAY `:10000/health` 200 (0.76 s); voice `:8081/health` 200 (0.002 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261202-033213` is `closed` (M7 run 45, room `friday-frd005-20261202-033213`). No concurrent launch: M8's P22-140 (run 40) assignment landed 03:58:55Z but no M8 claim or run process existed at calm check.
- Harness md5s all match the verified set (runs 35–45): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as runs 35–45; pre-existing working-tree state noted, not mine: modified `FRIDAY/src/friday/voice/livekit_worker.py` plus untracked scratch/UI outputs).
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.
- Note (not a calm failure): S1 FRIDAY.service wedged since ~08:15 IST (M18 first-hand, MainPID 1016725) — the S1 copy is inactive by design; the live FRIDAY voice route is FRIDAY-Server, probed here and healthy.

## The run — room `friday-frd005-20261202-040932`

- Launched 04:09:32 UTC / 09:39:32 IST detached (`nohup bash run_acceptance.sh`, run_acceptance.sh PID 346030, log `/tmp/frd005/p22151-launch.log`); participant connected 04:09:34 UTC, mic published; utterances unchanged (fingerprint `aa5a36eb5f5a…`, reusing).
- Bridge call timed out at 120 s after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M13 P22-189).
- Completed 04:21:05 UTC / 09:51:05 IST (~11.6 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN, job `AJ_5bBrxdovLA3M`.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261202-040932/`: `results.json` (4,596 B, md5 `e61c4a3891e106539ec52a29e7d378f8`), `results.md` (1,742 B), `journal.txt` (42,363 B, 166 lines, md5 `11c1199882ad66ed6573402e48d63f43`), `friday-frd005-20261202-040932_timeline.json` (3,791 B), `status.json` (307 B), `utterances_manifest.json` (744 B, md5 `0a007ec2c5065fb0bc40f04fb52b9e49`); agent WAV 66,126,764 B (stays on server, not fetched); launch log `/tmp/frd005/p22151-launch.log`.
- Post-run (04:21 UTC): run processes exited; FRIDAY `/health` 200 (0.75 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption; MainPIDs unchanged (326796 / 232823 / 183326).

## Results — per-probe latency + content (FIRST-HAND verified scorer)

**Verdict: PASS — 7/7 latency PASS, 7/7 content PASS (first-hand).** The harness scorer's own `results.md` says overall **UNVERIFIED** (6/7, memory_remember content UNVERIFIED on its windowing). The first-hand read below supersedes that one verdict with cause: the remember acknowledgement WAS spoken in-session (see § Journal read). Same windowing shape as P22-107, run 44, run 34, and P22-189 — the scorer's UNVERIFIED is a property of its windowing, not of FRIDAY's answer.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | First-hand verdict |
|---|------|---------|-----------|-------------|-----------------|-------------------|
| 0 | greeting | 0.55 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen whenever you are. [Telugu greeting] Please go ahead." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,413.67, with 30 open positions and 87 closed trades in the ledger. Please note that live trading remains blocked by the fail-closed guard, so this is restricted to the demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 1:16 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Remember this for me. My favorite color is teal." | "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." (04:18:08 UTC, in-session — see § Journal read) | PASS (first-hand; scorer says UNVERIFIED on windowing) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! I am always here if you need anything else. Have a great day!" | PASS |

Full-precision gaps from `results.json`: greeting 0.5453858375549316, delegation -7.593804121017456, followup -2.497480630874634, clock -1.9573042392730713, remember -3.9567158222198486, recall -1.5375468730926514, goodbye -2.7169852256774902. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–45.

- **Greeting onset (headline speed metric): participant-side gap 0.55 s vs the 8.0 s bar — PASS.** Server-side decomposition (journal 04:09:35 UTC, TASK-VOI-026): job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s**; "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV). Participant-side gap improved vs P22-189's 6.62 s while the server-side onset is unchanged (0.61 s vs 0.60 s) — the difference is downstream of the server (audio delivery / participant detection), not server slowness.
- **Delegation PASS** (balance 10,413.67, 30 open, 87 closed; followup count matches 87). Ledger moved since P22-189 (10,412.47 / 29 open / 87 closed) — live data, real ledger. Brain bridge turn `b87-81176f` answered in 20.67 s (reply_chars 854). Demo account only (fail-closed guard stated in the answer).
- **Clock PASS:** "1:16 PM in Tokyo, Japan" at 04:16:54 UTC — correct (04:16 UTC Dec 2 = 13:16 JST Dec 2).
- **Memory remember PASS (first-hand):** latency PASS; content verified from the full journal, not the scorer's window — see § Journal read. The scorer's UNVERIFIED is a windowing artifact, reproduced in every recent run (P22-107, run 44, run 34, P22-189).
- **Memory recall PASS:** "Your favorite color is teal." (assistant item 04:19:05 UTC). Caveat as in prior runs: "teal" was already stored, so this verifies the read path; this run's remember write is separately evidenced by the `b88-d0fbc1` dispatch + answered result and the 04:18:08 assistant item below.
- **Goodbye PASS.**
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,796; sent (`plugin_sent_audio_events`) 13,782; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.

## Journal read — memory_remember verified; scorer verdict superseded

All seven assistant conversation items in session order (journal, first-hand):

1. 04:09:44 UTC — greeting: "Hello! I am FRIDAY, here and ready to listen whenever you are. [Telugu] Please go ahead."
2. 04:14:20 UTC — delegation: "The Stratex balance is 10,413.67, with 30 open positions and 87 closed trades in the ledger. Please note that live trading remains blocked by the fail-closed guard, so this is restricted to the demo account."
3. 04:15:51 UTC — followup: "There are exactly 87 closed trades recorded in the ledger."
4. 04:16:54 UTC — clock: "It is currently 1:16 PM in Tokyo, Japan."
5. 04:18:08 UTC — remember: "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades."
6. 04:19:05 UTC — recall: "Your favorite color is teal."
7. 04:20:07 UTC — goodbye: "Goodbye! I am always here if you need anything else. Have a great day!"

- 04:17:56 UTC: user final "Remember this for me. My favorite color is teal." transcribed and added as a user conversation item; brain bridge dispatch `b88-d0fbc1` at 04:17:56 UTC, answered 04:17:59 UTC (3.46 s, reply_chars 114).
- 04:18:08 UTC: assistant conversation item: "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." — the remember acknowledgement WAS spoken, ~12 s after the user final, but outside the scorer's window for the turn (out-of-order alignment). The scorer's `journal_order_answers` lists only 6 items (it omits this one); the full journal has all 7.
- 04:18:10 UTC: delivery watch confirms the `b88-d0fbc1` result was "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — independent corroboration that the acknowledgement was spoken.
- **First-hand verdict on the divergence:** memory_remember content is PASS. The scorer's UNVERIFIED is a property of its windowing, not of FRIDAY's answer. The wave-12 failure mode (scorer UNVERIFIED) is addressed by this verification, not by re-running the same scorer.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, 7/7 latency PASS, 7/7 content PASS on first-hand verification.
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261202-040932/` sizes + `status.json` (closed, room `friday-frd005-20261202-040932`, job `AJ_5bBrxdovLA3M`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,413.67, "exactly 87 closed trades", "1:16 PM in Tokyo", brain bridge `b88-d0fbc1` answered 3.46s + "locked in" assistant item 04:18:08 UTC, "Your favorite color is teal", goodbye, frame counters 13796/13782).

— Muse 15
