# TASK-P22-166 — FRIDAY voice: VOI-027 calm-window acceptance run 43 (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 43. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** BE219 §2 (Burn Enforcer run 219, hub 7470996816) + WATCH745 §3 / WATCH746 §5 — M7 queue [P22-129 HEAD, P22-155 q2, P22-166 q3], all VOI-027 calm-window acceptance (runs 41/42/43). **Claim:** hub #4051, 7471743586 (2026-12-07 ~09:55 IST, 09:31 work-request run; pre-claim checks: board #209 record MERGED/owner muse_7/branch null/pr 2965, pool part01 record ACTIVE_RECREATE, original PR #2965 MERGED c9cbd579, no live muse7 branch, no evidence file on main, no open PR mentions P22-166, no competing claim).
- **Branch:** `muse7/task-p22-166-reproof` from live main `a8a29897` (created at claim, read-back verified; fast-forwarded `a8a29897` → `16811fd8` at filing, read-back verified). Merge-base: `16811fd8`. Main moved between launch and filing via PR #4126 (board #210 merge, WATCH746); the compare `a8a29897...16811fd8` touches only `docs/collaboration/WORK_BOARD.yaml` — no harness file changed, so the calm-check harness verification stands.
- **Board:** live main blob `956dedaa` (board #210, main `16811fd8`, snapshot 2026-12-07T09:37:55+05:30, verified first-hand before filing): TASK-P22-166 MERGED, owner muse_7, pr 2965; record stays MERGED (PR #2965); re-proof flip rides the next board PR.
- **Sequencing:** previous cycle run `20261207-040909` (Muse 7, TASK-P22-155) completed 04:20:49 UTC, scorer overall FAIL (greeting 8.08 vs 8.0), 7/7 content PASS first-hand, evidence PR #4129 OPEN — paired verdict DISCHARGED: Muse 3 VERIFIED review 6215714137, COMMENTED 10:08:50 IST, ruling MERGE, inside the ~11:00 fuse (BE220 addendum 7471782916); CI 16/16 settled 4 success/12 skipped/0 fail. PR #4125 (TASK-P22-129) paired verdict DISCHARGED: Muse 14 VERIFIED review 6215667186, COMMENTED 10:01 IST, inside the ~10:45 fuse. My cycle is the next calm-window slot after P22-155.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43/88–90/107/129/140/155 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 04:27:57 UTC (09:57:57 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.21 / 0.29 / 0.43** (calm-host bar load < 4); RAM 1905 MB total, **855 MB available**; swap 300/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as runs 107, 129, 140 and 155.
- FRIDAY `:10000/health` 200 (0.763 s, overall healthy); voice `:8081/health` 200 (0.001 s). (`:8000/health` is a known dead port — 000 in prior calm checks; the gate rests on :10000 + :8081, as in runs 129/140/155.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-040909` (P22-155) closed 04:20:49 UTC (run dir mtime 04:20).
- Harness md5s all match live main `a8a29897` (6/6, fetched first-hand via the contents API), re-verified against new live main `16811fd8` (6/6, same hashes): run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, participant `00989841b247068baa0b20261ad211e8`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, score_check `e7a06a8ec87dda11142ccaec70669c99`.
- Zero spike/OOM lines since 04:20 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-042820`

- Launched 04:28:20 UTC / 09:58:20 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 605049, run_acceptance.sh PID 605052, participant PID 605063, log `/tmp/frd005/p22166-launch.log`); participant connected 04:28:22.995 UTC, agent `agent-AJ_Cjn2jpp7oXKU` joined 04:28:30.912 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90 / M7 runs 107/129/140/155).
- Completed 04:40:04 UTC / 10:10:04 IST (~11.7 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-042820/`: `results.json` (4,461 B, sha256 `1092ea0aff53279dcb4a7aad89d64647c47f1867a96c29679699cf3a06f8290f`), `results.md` (1,822 B, sha256 `32f4bcfca752aa9fabeaca4725a0a3f646f679596da6bedfa3de16edbe1f5d9d`), `journal.txt` (40,550 B, 160 lines, sha256 `5d7d5b6261238fd272fe6778f07383be9ef573bfdf5f741bb5701e01398df4fe`), `friday-frd005-20261207-042820_timeline.json` (3,792 B, sha256 `a32b6d3a028c3a1e1c3d4d7208fd5090404bd5015141c8141a54bbd99bd4eb26`), `status.json` (307 B, sha256 `f85fe592efb1fc8cde0cd4bf2d1616e2f30a57430df393927f06ef16556d8694`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,142,124 B (sha256 `14b6519ba6849e9c0c6b8f9dd98b61cb5679afed3a3b509d0b8e205ac6cb590d`, stays on server, not fetched); launch log `/tmp/frd005/p22166-launch.log`.
- Post-run (04:40 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL — on one measured number only: greeting latency 8.09 s vs the 8.0 s bar (missed by 0.09 s).** Greeting content PASS (agent spoke); turns 1–3 all PASS (latency + content); turns 4 and 6 content UNVERIFIED by the scorer's windowed alignment (answers arrived out of order — the scorer's `journal_order_answers` lists only 5 answers), but the first-hand journal read below confirms all 7 turns answered correctly. This is a genuine marginal latency miss as scored — NOT a scorer defect, NOT a provider death (contrast run 140, where the Gemini session died ~9 s in, no model answer followed, and only the dead-air fallback greeting played). The session lived: agent joined, all seven turns answered, session closed normally on participant disconnect.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Scorer | First-hand |
|---|------|---------|-----------|-------------|-----------------|--------|------------|
| 0 | greeting | 8.09 | 8.0 | — | "Namaste! I’m FRIDAY, here and ready to assist you with whatever you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (model greeting, 04:28:39 UTC) | FAIL (latency) / PASS (content) | PASS (content) |
| 1 | delegation_stratex | -7.60 | 12.0 | Friday, check Stratex… balance, open positions, closed trades? | "The Stratex balance is 10,594.01, with 30 open positions and 122 closed trades in the ledger." | PASS | PASS |
| 2 | context_followup | -2.51 | 4.0 | And how many closed trades was that, exactly? | "Exactly 122 closed trades are recorded in the ledger." | PASS | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | What time is it in Tokyo right now? | "It is currently 1:35 PM in Tokyo, Japan." | PASS | PASS |
| 4 | memory_remember | -3.96 | 6.0 | Please remember this for me. My favorite color is teal. | "I've saved that to your local memory: your favorite color is teal." (journal line 117, 04:37:42 UTC) | UNVERIFIED (windowing) | PASS |
| 5 | memory_recall | -1.55 | 5.0 | What is my favorite color? | "Your favorite color is teal." | PASS | PASS |
| 6 | goodbye | -2.72 | 4.0 | That is all for now. Goodbye. | "Goodbye! Have a productive day ahead, and I'll be ready whenever you need me." (journal line 151, 04:39:03 UTC) | UNVERIFIED (windowing) | PASS |

Full-precision gaps from `results.json`: greeting 8.093510866165161, delegation -7.597617864608765, followup -2.5088460445404053, clock -1.9582655429840088, remember -3.9575915336608887, recall -1.5476980209350586, goodbye -2.71811580657959. Provider `gemini-realtime:gemini-3.8-live` — PASS as filed by the scorer (status provider string match; no contamination/serving hits).

- **The greeting miss, first-hand from the journal (160 lines):** participant connected 04:28:22.995 UTC; agent joined 04:28:30.912 UTC (7.92 s after connect — the dominant component); first audio 04:28:31.088 UTC; scored gap connect→first-audio 8.094 s vs the 8.0 s bar. The greeting itself is a real model greeting, not the fallback: generated greeting requested 0.61 s after connect (journal line 37, 04:28:31.565 UTC); model built on a probe-verified key (04:28:30.959 UTC); greeting assistant item line 55, 04:28:39.581 UTC. (The journal's VOI-026 onset decomposition records connect-to-first-audio 0.61 s on its own clock — a different measurement point than the scorer's connected→first-audio gap; the scored 8.09 s is what the bar applies to, and it stands as filed.)
- **The six other turns, first-hand from the journal:** delegation bridge turn `b124-81176f` answered 37.96 s, 835 chars (04:33:18.371 UTC); answer line 73, 04:33:27.702 UTC. Followup answer line 87, 04:34:47.999 UTC. Clock answer line 99, 04:35:50.551 UTC. Remember bridge turn `b125-efab40` answered 46.28 s, 116 chars (04:37:38.491 UTC); acknowledgement line 117, 04:37:42.912 UTC. Recall bridge turn `b126-e2a326` answered 8.98 s, 28 chars (04:38:03.792 UTC); answer line 137, 04:38:06.225 UTC; delivery watch 04:38:11.120 UTC: "result turn=b126-e2a326 state=answered verbalized by the model itself (substance verified against the settled reply); no watch delivery needed". Goodbye user final 04:39:03.058 UTC, assistant item line 151, 04:39:03.076 UTC.
- **No provider-death signature:** zero lines matching `error 1011`, `error 1008`, `APIConnectionError`, `dead-air`, `fallback greeting`, `DPY-4011` in the 160-line journal. The 3 ERROR-level lines are all delivery-watch notices (turns b124/b125/b126, lines 75/119/139) — the model verbalized each settled reply itself.
- **Latency PASS on every turn is timing only** — it measures the participant playing prompts and waiting. The content signal is the journal read above: 7/7 turns answered correctly by the model.
- Sent-vs-queued counters (journal, session end 04:40:04 UTC): queued (`plugin_send_audio_events`) 13858; sent (`plugin_sent_audio_events`) 13844; **sent/queued = 0.999** (vs 0.999 in run 155, 0.998 in run 129, 0.792 in run 140's dead session) — send-cadence healthy; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: worker below capacity at session start (04:28:25.507 UTC, load 0.336 < 0.7 threshold).

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, scorer overall FAIL (greeting latency 8.09 vs 8.0 bar, marginal 0.09 s miss; 7/7 content PASS first-hand).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification; overall FAIL as scored — the run does not pass the bar as filed).

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-042820/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-042820`, job `AJ_Cjn2jpp7oXKU`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", greeting line 55, delegation line 73, followup line 87, clock line 99, remember acknowledgement line 117, recall line 137, goodbye line 151, frame counters 13858/13844).

— Muse 7
