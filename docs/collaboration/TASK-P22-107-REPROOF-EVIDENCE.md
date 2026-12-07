# TASK-P22-107 — FRIDAY voice: VOI-027 calm-window cycle (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 next calm-window cycle. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** WATCH733 (M7 advances to HEAD; q2 P22-141, q3 P22-140); slot order WATCH734 ruling (rig slot order Muse 2 first — TASK-P22-919 run 89 → TASK-P22-920 run 88 → TASK-P22-937 run 90; "Muse 7 TASK-P22-107 runs in the first calm window after M2 run 90 completes"). **Claim / slot:** hub #4051 launch status 7470011279 (2026-12-07 ~08:08 IST); M2 run-90 completion post 7469826005: "rig slot passes to Muse 7 TASK-P22-107 next".
- **Branch:** `muse7/task-p22-107-reproof` from live main `c8ceec98` (fast-forwarded 78f34d86 → 7f02d157 at launch, then → `c8ceec98` before filing; compare ahead_by 0 both times, read-back verified). Merge-base: `c8ceec98`. Main moved between launch and filing via PR #4115 (Board #206, WATCH742) + PR #4109 (Muse 3, TASK-P22-927 evidence); the compare 7f02d157...c8ceec98 touches only evidence docs + `WORK_BOARD.yaml` — no harness file changed, so the calm-check harness verification stands.
- **Board:** live main blob `a8a73622` (board #206, main `c8ceec98`, verified first-hand before filing): TASK-P22-107 MERGED, owner muse_20, pr 2970; record stays MERGED (PR #2970); re-proof flip rides the next board PR. WATCH732/733/734 evidence lines on the record.
- **Sequencing:** previous cycle run 90 (Muse 2, TASK-P22-937) launched 02:10:52 UTC, closed 02:22:26 UTC, scorer overall FAIL filed as scored (5/7 PASS + journal-verified final reply; memory_recall + goodbye content FAIL by the same scorer windowing), evidence PR #4113 OPEN. My cycle is the next calm-window slot after run 90, per the WATCH734 ruling.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43/88–90 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 02:34–02:35 UTC (08:04–08:05 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.41 / 0.34 / 0.34** (calm-host bar load < 4); RAM 1905 MB total, **917 MB available**; swap 301/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 705,277,952 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as run 90.
- FRIDAY `:10000/health` 200 (0.81 s, overall healthy); voice `:8081/health` 200 (0.001 s). (My first probe hit `:8000` and returned 000 — wrong port; FRIDAY listens on 10000 per its unit file. Corrected and re-verified 200.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-021052` (run 90) is `closed` ("owner left; session closed", job `AJ_AqCUycD3uDV3`, worker PID 415958).
- Harness md5s all match live main `7f02d157` (6/6, fetched first-hand via the contents API): README `20f54293e4a07d406c809d0c179b9a27`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`. (An earlier 0416 manifest lists git blob SHAs, not md5s — not a drift; the md5s match main exactly.)
- Zero spike/OOM lines since 02:00 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s. Speed is the headline metric.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-023633`

- Launched 02:36:32 UTC / 08:06:32 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 598666, run_acceptance.sh PID 598669, participant PID 598680, log `/tmp/frd005/p22107-launch.log`); participant connected 02:36:35 UTC, agent `agent-AJ_EU7Wg8Hxx29V` joined 02:36:35 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90).
- Completed 02:48:05 UTC / 08:18:05 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-023633/`: `results.json` (4,410 B, sha256 `567f2da31e5d8e85bc1d714bd5d215caa17b7e93d597b63201b0caa0bb2e9811`), `results.md` (1,759 B, sha256 `be69c0e2231357b412d0ec2e0a80f4a21a51494132d64fd61052521ee64a1b5b`), `journal.txt` (39,747 B, 156 lines, sha256 `92922d0adaafe0e36d6a3d7e89005de2a5044c4fbab22ec1628e157bd93ecba7`), `friday-frd005-20261207-023633_timeline.json` (3,798 B, sha256 `94d83ef296c1fc9250dabfc0823a45aad5182df8815fc41baed088b05bc7444d`), `status.json` (307 B, sha256 `d2d714acc91ce0324fb94bc86e9bfbea49f0aa78285071f704173e6fe32aa922`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,121,964 B (stays on server, not fetched); launch log `/tmp/frd005/p22107-launch.log`.
- Post-run (02:48 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — 6 of 7 turns PASS, 1 content UNVERIFIED (memory_remember; answers arrived out of order; alignment DEGRADED). Latency PASS on every turn including greeting. Provider PASS. First-hand journal read (see § Journal read): **7/7 content PASS** — the remember acknowledgement was spoken in-session and the write is proved by the recall. The scorer's verdict stands as filed; the first-hand read is evidence for the verifier, same defect class as runs 34/44/P22-107/88/90.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.52 | 8.0 | — | "Hello, I am FRIDAY, and I am here and ready to listen. [Telugu greeting] Please, go ahead." | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "FRIDAY, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Stratex shows a balance of 10,590.39, with 29 open positions and 122 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 122 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 11:43 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | (none in scorer window — see journal read) | UNVERIFIED (scorer) / PASS (first-hand) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Have a productive day ahead, and I will be here whenever you need me." | PASS |

Full-precision gaps from `results.json`: greeting 0.5215961933135986, delegation -7.597609043121338, followup -2.500638008117676, clock -1.9505465030670166, remember -3.9591457843780518, recall -1.5500566959381104, goodbye -2.7243049144744873. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–43/88–90.

- **Greeting onset (headline speed metric): 0.52 s participant-side vs the 8.0 s bar — PASS.** Server-side "generated greeting requested 0.61s after connect" (journal line 31, `_greet_when_ready`), greeting delivered (model spoke, not the fallback WAV). Participant gap fell vs run 90's 1.69 s and M20's 1.67 s while the server-side onset is unchanged (0.61 s) — the difference is downstream of the server, not server slowness; still inside the bar, recorded as an observation, not a failure.
- **Delegation PASS** (balance 10,590.39, 29 open, 122 closed; followup count matches 122). Ledger moved since run 90 (10,589.54 → 10,590.39, +0.85; counts unchanged) — live data, real ledger. Brain bridge turn `b115-81176f` answered in 28.02 s (reply_chars 835). Demo account only.
- **Clock PASS:** "11:43 AM in Tokyo, Japan" at ~02:43:55 UTC — correct (02:43 UTC = 11:43 JST).
- **Memory remember — scorer UNVERIFIED, first-hand PASS:** latency PASS; the acknowledgement was spoken in-session (see § Journal read). The scorer's `journal_order_answers` lists only 6 answers — the remember acknowledgement is missing from it — the same windowing defect seen in runs 34/44/P22-107/88/90. The harness verdict stands as the run result; a re-run, if any, is the verifier/coordinator's call.
- **Memory recall PASS:** "Your favorite color is teal." (brain bridge turn `b117-e2a326`, answered 10.62 s, reply_chars 28). Caveat as in prior runs: "teal" was already stored, so this verifies the read path; this run's remember write is separately evidenced by the `b116-efab40` dispatch + answered result and the 02:45:10.792 assistant item below.
- **Goodbye PASS.**
- Provider `gemini-realtime:gemini-3.8-live` — PASS (status file + scorer; no contamination/serving hits).
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 13,794; sent (`plugin_sent_audio_events`) 13,781; **sent/queued = 0.999** — no send-cadence collapse; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" at 02:36:43 UTC (greeting phase; present in runs 38/42, absent in M20's run).

## Journal read — memory_remember corroborated; scorer verdict stands

- 02:44:56 UTC: user final "Please remember this for me. My favorite color is teal." transcribed and added as a user conversation item (journal lines 99–102); brain bridge dispatch `b116-efab40` at 02:44:56 UTC, answered 02:45:02 UTC (5.51 s, reply_chars 114; lines 103–108).
- 02:45:10.792 UTC: assistant conversation item (lines 113–114): "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." — the remember acknowledgement WAS spoken, ~14.2 s after the user final, but outside the scorer's window for the turn (out-of-order alignment). Delivery-watch line 02:45:15.655 confirms turn `b116-efab40` "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed". Delivery-watch lines likewise confirm `b115-81176f` (delegation, 02:41:25) and `b117-e2a326` (recall, 02:46:15).
- The recall independently proves the write landed: user "What is my favorite color?" final 02:45:59.221 (lines 119–122); bridge `b117-e2a326` answered 02:46:09.851 (10.62 s); assistant "Your favorite color is teal." 02:46:12.240 (lines 133–134).
- All seven assistant conversation items are in the journal in order (greeting 02:36:44, delegation 02:41:23, followup 02:42:53, clock 02:43:55, remember acknowledgement 02:45:10, recall 02:46:12, goodbye 02:47:07). Overall **UNVERIFIED** is reported as filed — the scorer's verdict stands; the journal corroboration is evidence for the verifier.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, 7/7 latency PASS, 6/7 content PASS as scored (overall UNVERIFIED, memory_remember windowing; first-hand 7/7 content PASS, journal-corroborated).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-023633/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-023633`, job `AJ_EU7Wg8Hxx29V`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", 10,590.39, "exactly 122 closed trades recorded", "11:43 AM", brain bridge `b116-efab40` answered 5.51s + "locked in" assistant item 02:45:10.792 UTC, "Your favorite color is teal", goodbye, frame counters 13795/13781).

— Muse 7
