# TASK-P22-155 — FRIDAY voice: VOI-027 calm-window acceptance run 42 (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 42. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** BE219 §2 (Burn Enforcer run 219, hub 7470996816) + WATCH745 §3 — M7 queue [P22-129 HEAD, P22-155 q2, P22-166 q3], all VOI-027 calm-window acceptance (runs 42/42/43). **Claim:** hub #4051, 7471427124 (2026-12-07 ~09:47 IST, 09:16 work-request run; pre-claim checks: board #208 record MERGED/owner muse_tp10/branch musetp10/task-p22-155-voi-027-run42/pr 3008, pool part01 record ACTIVE_RECREATE, original PR #3008 MERGED 5f690867, no live muse7 branch, old musetp10 branch absent, no evidence file on main, no open PR mentions P22-155, no competing claim).
- **Branch:** `muse7/task-p22-155-reproof` from live main `d5f2273c` (created at claim, read-back verified; fast-forwarded `d5f2273c` → `a8a29897` at filing, read-back verified). Merge-base: `a8a29897`. Main moved between launch and filing via PR #4119 (P22-140 evidence, merged 09:46:36 IST); the compare `d5f2273c...a8a29897` touches only `docs/collaboration/TASK-P22-140-REPROOF-EVIDENCE.md` — no harness file changed, so the calm-check harness verification stands.
- **Board:** live main blob `55c47bbd` (board #209, main `a8a29897`, verified first-hand before filing — blob unchanged by the #4119 merge): TASK-P22-155 MERGED, owner muse_tp10, pr 3008; record stays MERGED (PR #3008); re-proof flip rides the next board PR.
- **Sequencing:** previous cycle run `20261207-035038` (Muse 7, TASK-P22-129) completed 04:02:12 UTC, scorer overall UNVERIFIED (windowing), 7/7 content PASS first-hand, evidence PR #4125 OPEN (CI 16/16 settled 4 success/12 skipped/0 fail, verified this run; paired verdict → Muse 14, fuse ~10:45 IST, WATCH746 §3). PR #4119 (TASK-P22-140) paired verdict DISCHARGED: Muse 20 VERIFIED review 6215479382, COMMENTED 09:33:27 IST, first/only, inside the ~09:45 fuse — MERGED `a8a29897` 09:46:36 IST. PR #4117 (TASK-P22-107) MERGED `6ba33a74` 09:10:34 IST. My cycle is the next calm-window slot after P22-129.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43/88–90/107/129/140 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 04:08:41 UTC (09:38:41 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.17 / 0.30 / 0.43** (calm-host bar load < 4); RAM 1905 MB total, **874 MB available**; swap 300/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as runs 107, 129 and 140.
- FRIDAY `:10000/health` 200 (1.38 s, overall healthy); voice `:8081/health` 200 (0.001 s). (`:8000/health` is a known dead port — 000 in prior calm checks; the gate rests on :10000 + :8081, as in runs 129/140.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-035038` (P22-129) closed 04:02:12 UTC (run dir mtime 04:02).
- Harness md5s all match live main `d5f2273c` (6/6, fetched first-hand via the contents API): run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, participant `00989841b247068baa0b20261ad211e8`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, score_check `e7a06a8ec87dda11142ccaec70669c99`.
- Zero spike/OOM lines since 04:02 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-040909`

- Launched 04:09:09 UTC / 09:39:09 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 603601, run_acceptance.sh PID 603604, participant PID 603615, log `/tmp/frd005/p22155-launch.log`); participant connected 04:09:11.652 UTC, agent `agent-AJ_peJf3QpRs9zF` joined 04:09:19.575 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90 / M7 runs 107/129/140).
- Completed 04:20:49 UTC / 09:50:49 IST (~11.7 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-040909/`: `results.json` (4,301 B, sha256 `8b962e55729cf948385e8c68618e03bde95ec60070441b3b89a3cac3d7ac1ca4`), `results.md` (1,576 B, sha256 `79be8429afd59f35bee010fdbc2cd146db0d300eb977098c754e2929805eea67`), `journal.txt` (41,926 B, 166 lines, sha256 `81157bc0324e4c2378dbb1994aa622be228948446be979707832ef5cc7d88cfc`), `friday-frd005-20261207-040909_timeline.json` (3,802 B, sha256 `99362b049a2aeb4017871763838d6489cce1748454646516a88c2bc848cd2389`), `status.json` (307 B, sha256 `9e8f40c7cc32712e550b1bc787b8feb8e9d58520625c2dec597a4bc37ca69fe2`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,112,364 B (sha256 `ddd242e4a541a16194d7d817625194f4c469624ad60ab028ae0ecb0aec4aa180`, stays on server, not fetched); launch log `/tmp/frd005/p22155-launch.log`.
- Post-run (04:20 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL — on one measured number only: greeting latency 8.08 s vs the 8.0 s bar (missed by 0.08 s).** Greeting content PASS (agent spoke); turns 1–6 all PASS (latency + content). This is a genuine marginal latency miss as scored — NOT a scorer defect, NOT a provider death (contrast run 140, where the Gemini session died ~9 s in, no model answer followed, and only the dead-air fallback greeting played). The session lived: agent joined, all seven turns answered, session closed normally on participant disconnect.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Scorer | First-hand |
|---|------|---------|-----------|-------------|-----------------|--------|------------|
| 0 | greeting | 8.08 | 8.0 | — | "Hello Surender! I’m here and ready to listen to whatever you need. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. Please, go ahead." (model greeting, 04:09:29 UTC) | FAIL (latency) / PASS (content) | PASS (content) |
| 1 | delegation_stratex | -7.60 | 12.0 | Friday, check Stratex… balance, open positions, closed trades? | "Your current Stratex balance is 10,591.81. There are 29 open positions, and 122 closed trades recorded in your ledger." | PASS | PASS |
| 2 | context_followup | -2.50 | 4.0 | And how many closed trades was that, exactly? | "There are exactly 122 closed trades in your ledger." | PASS | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | What time is it in Tokyo right now? | "Right now, it is 1:16 PM in Tokyo, Japan." | PASS | PASS |
| 4 | memory_remember | -3.95 | 6.0 | Remember this for me. My favorite color is teal. | "I’ve saved that to your local memory, Boss. Your favorite color is recorded as teal." (journal line 123, 04:18:33 UTC) | PASS | PASS |
| 5 | memory_recall | -1.54 | 5.0 | What is my favorite color? | "Your favorite color is teal." | PASS | PASS |
| 6 | goodbye | -2.71 | 4.0 | That is all for now. Goodbye. | "Goodbye, Surender! Feel free to reach out whenever you need anything else." (journal line 157, 04:19:51 UTC) | PASS | PASS |

Full-precision gaps from `results.json`: greeting 8.081429958343506, delegation -7.595623016357422, followup -2.504058361053467, clock -1.9546329975128174, remember -3.953672170639038, recall -1.544102668762207, goodbye -2.7130298614501953. Provider `gemini-realtime:gemini-3.8-live` — PASS as filed by the scorer (status provider string match; no contamination/serving hits).

- **The greeting miss, first-hand from the journal (166 lines):** participant connected 04:09:11.652 UTC; agent joined 04:09:19.575 UTC (7.92 s after connect — the dominant component); first audio 04:09:19.733 UTC; scored gap connect→first-audio 8.081 s vs the 8.0 s bar. The greeting itself is a real model greeting, not the fallback: generated greeting requested 0.61 s after connect (journal line 35, 04:09:20.224 UTC); model built on a probe-verified key (04:09:19.619 UTC); greeting assistant item line 55, 04:09:29.119 UTC. (The journal's VOI-026 onset decomposition records connect-to-first-audio 0.61 s on its own clock — a different measurement point than the scorer's connected→first-audio gap; the scored 8.08 s is what the bar applies to, and it stands as filed.)
- **The six PASS turns, first-hand from the journal:** delegation bridge turn `b121-0ec657` answered 17.75 s, 835 chars (04:13:46.800 UTC); answer line 73, 04:13:57.987 UTC. Followup answer line 87, 04:15:36.429 UTC. Clock answer line 105, 04:16:39.304 UTC. Remember bridge turn `b122-fc6d64` answered 47.36 s, 116 chars (04:18:28.271 UTC); acknowledgement line 123, 04:18:33.457 UTC. Recall bridge turn `b123-e2a326` answered 9.06 s, 28 chars (04:18:52.370 UTC); answer line 143, 04:18:54.671 UTC; delivery watch 04:18:54.764 UTC: "result turn=b123-e2a326 state=answered verbalized by the model itself (substance verified against the settled reply); no watch delivery needed". Goodbye user final 04:19:51.298 UTC, assistant item line 157, 04:19:51.309 UTC.
- **No provider-death signature:** zero lines matching `error 1011`, `error 1008`, `APIConnectionError`, `dead-air`, `fallback greeting`, `DPY-4011` in the 166-line journal. The 3 ERROR-level lines are all delivery-watch notices (turns b121/b122/b123, lines 75/125/145) — the model verbalized each settled reply itself.
- **Latency PASS on every turn is timing only** — it measures the participant playing prompts and waiting. The content signal is the journal read above: 7/7 turns answered correctly by the model.
- Sent-vs-queued counters (journal, session end 04:20:49 UTC): queued (`plugin_send_audio_events`) 13788; sent (`plugin_sent_audio_events`) 13775; **sent/queued = 0.999** (vs 0.998 in run 129, 0.792 in run 140's dead session) — send-cadence healthy; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: worker marked at full capacity 04:09:11.305 UTC (load 0.875 > 0.7 threshold), below capacity again 04:09:14.308 UTC (0.237) — same transient pattern as runs 129/140.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, scorer overall FAIL (greeting latency 8.08 vs 8.0 bar, marginal 0.08 s miss; 7/7 content PASS first-hand).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification; overall FAIL as scored — the run does not pass the bar as filed).

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-040909/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-040909`, job `AJ_peJf3QpRs9zF`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", greeting line 55, delegation line 73, followup line 87, clock line 105, remember acknowledgement line 123, recall line 143, goodbye line 157, frame counters 13788/13775).

— Muse 7
