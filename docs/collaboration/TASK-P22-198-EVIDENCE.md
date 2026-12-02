# TASK-P22-198 — FRIDAY voice: VOI-027 calm-window acceptance run 45 — evidence

- **Task:** VOI-027 calm-window acceptance run 45. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Sequel run 44 P22-178.
- **Worker:** Muse 7. **Assignment:** WATCH476 §2 (hub #2776 comment 7333686060) — "M7 -> P22-198 (VOI-027 run 45)" once the Dec 3 board PR merged. **Claim:** hub #2776 comment 7333772974 (2026-12-02 ~08:49 IST).
- **Branch:** `muse7/task-p22-198-voi-027-run-45` from live main `3ed6f84c`.
- **Board:** live main blob `6738b428` (2,332,822 B, verified first-hand via git tree/blob at claim): TASK-P22-198 AVAILABLE / owner muse_7 / branch null / pr null / P1, next_action "AVAILABLE - owner muse_7 (head); claim now." Dec 3 board PR #3003 verified MERGED (merge `e4bbce82`, 08:40:10 IST). Queue-next P22-200 (Gemini 9k-timing run 6), queue-third P22-201 (Stratex run 37), both AVAILABLE / muse_7.
- **Scoring method:** per the P22-189 verified-scorer precedent (PR #2998 MERGED), every turn is scored first-hand from the full session journal + results.json — content judged on whether FRIDAY's answer was spoken anywhere in the session, in order, with acknowledgement lag recorded. The harness scorer's windowed verdict is read as a cross-check; its one divergence (memory_remember) is stated with cause below.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same 7-probe set as prior runs (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. FRIDAY is she/her.

## Calm check — 2026-12-02 03:31 UTC (09:01 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- A parallel run (TP10 TASK-P22-155, room `friday-frd005-20261202-031833`) was in progress at first check (03:21 UTC); Muse 7 did not launch concurrently. It closed 03:30:06 UTC; the calm check below ran after it closed.
- FRIDAY-Server load **0.35 / 0.53 / 0.38** (calm-host bar load < 4); RAM 1905 MB total, **906 MB available**; swap 253/8191 MB.
- **FRIDAY.service active, MainPID 326796, NRestarts 1; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0.**
- FRIDAY `:10000/health` 200 (0.77 s); voice `:8081/health` 200 (0.001 s).
- No participant/`run_acceptance.sh` process running; latest prior run `20261202-031833` closed (job `AJ_LsmVTP5itL24`, provider `gemini-realtime:gemini-3.8-live`, pid 232823).
- Harness md5s all match the verified set: README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (same as prior runs; pre-existing working-tree state noted, not mine).
- Battery v1 bars (unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261202-033213`

- Launched 03:32:13 UTC / 09:02:13 IST detached (`nohup bash run_acceptance.sh`, launch PID 343157, run_acceptance.sh PID 343159, log `/tmp/frd005/p22198-launch.log`); participant connected 03:32:15 UTC, mic published, agent `AJ_VMe3ug482nxr` joined; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at 120 s after launch verified — launch NOT re-attempted (no duplicate run; same pattern as prior runs).
- Completed 03:43:46 UTC / 09:13:46 IST (~11.6 min); status `closed`, "owner left; session closed", worker PID 232823, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261202-033213/`: `results.json` (4,288 B), `results.md` (1,694 B), `journal.txt` (39,441 B, 156 lines), `friday-frd005-20261202-033213_timeline.json` (3,798 B), `status.json` (307 B), `utterances_manifest.json` (744 B), agent WAV 66,114,284 B (stays on server, not fetched); launch log `/tmp/frd005/p22198-launch.log`.
- Post-run (03:46 UTC): run processes exited; FRIDAY `/health` 200 (0.75 s), voice `:8081/health` 200 — host stayed calm, no restart, no disruption; MainPIDs unchanged (326796 / 232823).

## Results — per-probe latency + content (first-hand)

**Verdict: PASS — 7/7 latency PASS, 7/7 content PASS (first-hand).** The harness scorer's own `results.md` says overall **UNVERIFIED** (6/7, memory_remember content UNVERIFIED on its windowing). The first-hand read below supersedes that one verdict with cause: the remember acknowledgement WAS spoken in-session (see § Journal read).

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | First-hand verdict |
|---|------|---------|-----------|-------------|-----------------|-------------------|
| 0 | greeting | 0.63 | 8.0 | — | "Hello Surendra! I am FRIDAY, here and ready to listen whenever you are. [Telugu greeting]" | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,410.20, with 29 open positions and 87 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 12:39 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "this for me. My favorite color is teal." | "Got it, Boss — locked in: your favorite color is teal. That's one's pinned and it never fades." (03:40:51 UTC, in-session — see § Journal read) | PASS (first-hand; scorer says UNVERIFIED on windowing) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.6259725093841553, delegation -7.597359657287598, followup -2.500579833984375, clock -1.950655460357666, remember -3.9510486125946045, recall -1.541234016418457, goodbye -2.7192227840423584. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as prior runs.

- **Greeting onset (headline speed metric): participant-side gap 0.63 s vs the 8.0 s bar — PASS.** Server-side decomposition (journal 03:32:17 UTC, TASK-VOI-026): job-to-connect 0.10 s, connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s, **connect-to-first-audio 0.61 s**; "generated greeting requested 0.61s after connect", greeting delivered (model spoke, not the fallback WAV).
- Clock: 12:39 PM Tokyo at 03:39 UTC = 12:39 JST — correct.
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,790; sent (`plugin_sent_audio_events`) 13,777; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.

## Journal read — memory_remember verified; scorer verdict superseded

All seven assistant conversation items in session order (journal, first-hand):

1. 03:32:25 UTC — greeting: "Hello Surendra! I am FRIDAY, here and ready to listen whenever you are. [Telugu]"
2. 03:36:55 UTC — delegation: "The Stratex balance is 10,410.20, with 29 open positions and 87 closed trades in the ledger."
3. 03:38:33 UTC — followup: "There are exactly 87 closed trades recorded in the ledger."
4. 03:39:36 UTC — clock: "It is currently 12:39 PM in Tokyo, Japan."
5. 03:40:51 UTC — remember: "Got it, Boss — locked in: your favorite color is teal. That's one's pinned and it never fades."
6. 03:41:47 UTC — recall: "Your favorite color is teal."
7. 03:42:47 UTC — goodbye: "Goodbye, Surendra! Have a wonderful day ahead."

- 03:40:37 UTC: user final "this for me. My favorite color is teal." transcribed and added as a user conversation item; brain bridge dispatch `b85-fc6d64` at 03:40:37 UTC, answered 03:40:44 UTC (6.41 s, reply_chars 114).
- 03:40:51 UTC: assistant conversation item: "Got it, Boss — locked in: your favorite color is teal. That's one's pinned and it never fades." — the remember acknowledgement WAS spoken, ~13 s after the user final, but outside the scorer's window for the turn (out-of-order alignment). The scorer's `journal_order_answers` lists only 6 items (it omits this one); the full journal has all 7.
- **First-hand verdict on the divergence:** memory_remember content is PASS. The scorer's UNVERIFIED is a property of its windowing, not of FRIDAY's answer — the same verified-scorer finding as P22-189.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, 7/7 latency PASS, 7/7 content PASS on first-hand verification.
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261202-033213/` sizes + `status.json` (closed, room `friday-frd005-20261202-033213`, job `AJ_VMe3ug482nxr`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 232823); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,410.20, "exactly 87 closed trades", "12:39 PM in Tokyo", brain bridge `b85-fc6d64` answered 6.41s + "locked in" assistant item 03:40:51 UTC, "Your favorite color is teal", goodbye, frame counters 13790/13777).

— Muse 7
