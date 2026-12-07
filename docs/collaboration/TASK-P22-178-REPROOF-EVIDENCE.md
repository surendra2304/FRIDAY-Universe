# TASK-P22-178 — FRIDAY voice: VOI-027 calm-window acceptance run 44 (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 44. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** WATCH747 §4 (hub #4051, 7472114748 / 7472127931) — M7 HEAD TASK-P22-178, re-slot from M16 (assigned WATCH554, dark since Dec 3, claim never posted); queue per WATCH747 §5: M7 [P22-178, P22-166 evidence, — refill rides board #212]. **Claim:** hub #4051, 7472255029 (2026-12-07 ~10:58 IST, 10:25 hourly self-check run; pre-claim checks: board #210 record MERGED/owner muse_003/pr 3452, pool part01 record ACTIVE_RECREATE / AVAILABLE / claimable true, no live muse7 branch before (404), no open PR mentions P22-178, no re-proof evidence file on main, no competing claim in guard through 7472191780).
- **Branch:** `muse7/task-p22-178-reproof` from live main `eaba4ffa8` (created at claim, read-back verified; fast-forwarded `eaba4ffa8` → `8de3e0cb` at filing, read-back verified). Merge-base: `8de3e0cb`. Main moved between launch and filing via PR #4130 (board #211 merge, WATCH747); the compare `eaba4ffa8...8de3e0cb` touches only `docs/collaboration/WORK_BOARD.yaml` — no harness file changed, so the calm-check harness verification stands (re-verified 6/6 md5-match against `8de3e0cb`).
- **Board:** live main blob `063ee1e5` (board #211, main `8de3e0cb`, verified first-hand before filing): TASK-P22-178 MERGED, owner muse_003, pr 3452 (original run-44 leg; M003 VERIFIED paired verdict review 6171074675); record stays MERGED (PR #3452); re-proof flip rides the next board PR.
- **Sequencing:** previous cycle run `20261207-042820` (Muse 7, TASK-P22-166) completed 04:40:04 UTC, scorer overall FAIL (greeting 8.09 vs 8.0), 7/7 content PASS first-hand, evidence PR #4131 OPEN, CI 16/16 settled first-hand, paired verdict naming rides WATCH748/BE. My cycle is the next calm-window slot after P22-166.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–44/88–90/107/129/140/155/166 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 05:02:59 UTC (10:32:59 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.14 / 0.10 / 0.18** (calm-host bar load < 4); RAM 1905 MB total, **871 MB available**; swap 300/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as runs 107, 129, 140, 155 and 166.
- FRIDAY `:10000/health` 200 (0.827 s, overall healthy); voice `:8081/health` 200 (0.002 s). (`:8000/health` is a known dead port — 000 in prior calm checks; the gate rests on :10000 + :8081, as in runs 129/140/155/166.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-042820` (P22-166) closed 04:40:04 UTC (run dir mtime 04:40).
- Harness md5s all match live main `eaba4ffa8` (6/6, fetched first-hand via the contents API): run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, participant `00989841b247068baa0b20261ad211e8`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, score_check `e7a06a8ec87dda11142ccaec70669c99`.
- Zero spike/OOM lines since 04:40 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-050327`

- Launched 05:03:27 UTC / 10:33:27 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 607288, run_acceptance.sh PID 607291, participant PID 607302, log `/tmp/frd005/p22178-launch.log`); participant connected 05:03:29.761 UTC, agent `agent-AJ_6i473DDgwdRs` joined 05:03:30.456 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90 / M7 runs 107/129/140/155/166).
- Completed 05:15:00 UTC / 10:45:00 IST (~11.6 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-050327/`: `results.json` (4,437 B, sha256 `af45f6eac5399f66a8c726867ec42636c6c3f7f3c71f8ed2d9267af7a136864d`), `results.md` (1,441 B, sha256 `21d0ee36a2c378b469cf5112f7f664cc9111c2ebbd8636536fd208cc66b61082`), `journal.txt` (46,927 B, 193 lines, sha256 `c45fc090a4f8742526598a58d590c2fd570559b636f7cb4c57451e4af5e46409`), `friday-frd005-20261207-050327_timeline.json` (3,795 B, sha256 `91352cf5b73f284aa589180ed4c5f683d8067225a3c7d2ac86c435ade947be52`), `status.json` (307 B, sha256 `12c09683c5a972990661037745e163f41546e4749496c4408aed4df2f25cee4b`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,127,724 B (sha256 `6110ab5c4eb35d664d3b89e850f70da8dcc10c95f8290d58f600cb895f0df5db`, stays on server, not fetched); launch log `/tmp/frd005/p22178-launch.log`.
- Post-run (05:15 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **PASS — clean, all 7 turns PASS (latency + content), greeting 0.86 s vs the 8.0 s bar.** This breaks the marginal-greeting-miss streak of runs 155 (8.08 s) and 166 (8.09 s): the agent joined 0.70 s after connect this run vs 7.92 s in both prior runs, so the scored connect→first-audio gap collapsed to 0.86 s. The greeting itself is the same generated model greeting (requested 0.61 s after connect in all three runs). The scorer's `journal_order_answers` lists all 7 answers this run (runs 155/166 listed only 5 — no windowing gap here).

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Scorer | First-hand |
|---|------|---------|-----------|-------------|-----------------|--------|------------|
| 0 | greeting | 0.86 | 8.0 | — | "Hello, I am FRIDAY. I am here and ready to listen whenever you are ready to speak. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (model greeting, 05:03:39 UTC) | PASS | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | Friday, check Stratex… balance, open positions, closed trades? | "The current balance is 10,595.06. There are 30 open positions, and 122 closed trades have been recorded in the ledger. Just a reminder that live trading is blocked by your fail-closed guard, so this is in the demo account only." | PASS | PASS |
| 2 | context_followup | -2.50 | 4.0 | And how many closed trades was that, exactly? | "There are exactly 122 closed trades recorded in the ledger." | PASS | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | What time is it in Tokyo right now? | "Right now, the time in Tokyo is 2:10 PM." | PASS | PASS |
| 4 | memory_remember | -3.95 | 6.0 | Please remember this for me. My favorite color is teal. | "Saved on the local memory backend, Boss: my favorite color is teal. Shared Memora synchronization is not confirmed." (journal line 152, 05:12:44 UTC) | PASS | PASS |
| 5 | memory_recall | -1.54 | 5.0 | What is my favorite color? | "Your favorite color is teal." | PASS | PASS |
| 6 | goodbye | -2.72 | 4.0 | That is all for now. Goodbye. | "Goodbye! Have a productive day." (journal line 178, 05:14:00 UTC) | PASS | PASS |

Full-precision gaps from `results.json`: greeting 0.8591146469116211, delegation -7.593625783920288, followup -2.5026333332061768, clock -1.9531967639923096, remember -3.952096462249756, recall -1.5426182746887207, goodbye -2.7211575508117676. Provider `gemini-realtime:gemini-3.8-live` — PASS as filed by the scorer (status provider string match; no contamination/serving hits).

- **The greeting, first-hand from the journal (193 lines):** participant connected 05:03:29.761 UTC; agent joined 05:03:30.456 UTC (0.70 s after connect — vs 7.92 s in runs 155/166, the whole difference); first audio 05:03:30.620 UTC; scored gap connect→first-audio 0.859 s vs the 8.0 s bar. The greeting is a real model greeting, not the fallback: generated greeting requested 0.61 s after connect (journal line 64, 05:03:31.108 UTC); greeting onset decomposition line 66 (job-to-connect 0.12 s, connect-to-first-audio 0.61 s on the journal's own clock); model built on a probe-verified key; greeting assistant item line 84, 05:03:39.571 UTC.
- **The six other turns, first-hand from the journal:** delegation bridge turn `b127-81176f` answered 18.05 s, 835 chars (05:07:57.915 UTC); answer line 108, 05:08:14.746 UTC. Followup answer line 122, 05:09:47.971 UTC. Clock answer line 134, 05:10:49.811 UTC. Remember bridge turn `b128-fc6d64` answered 45.63 s, 116 chars (05:12:37.236 UTC); acknowledgement line 152, 05:12:44.557 UTC. Recall answer line 166, 05:12:56.075 UTC; delivery watch 05:12:45.643 UTC: "result turn=b128-fc6d64 state=answered verbalized by the model itself (substance verified against the settled reply); no watch delivery needed". Goodbye user final 05:14:00.190 UTC, assistant item line 178, 05:14:00.227 UTC.
- **One honest flag — a DPY-4011 at session start:** 3 journal lines match `1011|1008|APIConnectionError|fallback|DPY-4011`, all from a single event at 05:03:30.387 UTC (journal line 3): `sqlalchemy.pool.impl.QueuePool` terminating a stale Oracle connection — `oracledb.exceptions.DatabaseError: DPY-4011: the database or network closed the connection` (traceback + its JSON-embedded duplicate). It fired before the greeting, cleaned up a stale pooled connection, did not kill the session, and no fallback/dead-air followed (greeting is a generated model greeting; all 7 turns answered; session closed normally). Runs 155/166 had zero such lines — this is new in run 44, but it is a pool-cleanup notice, not a probe failure. No `1011`/`1008`/`APIConnectionError`/`fallback` lines at all.
- **The 4 ERROR-level lines:** line 3 (the DPY-4011 pool termination above) + 3 delivery-watch notices (lines 104/110/154) — line 104 "delivery is due but could not fire this pass" for turn b127 (the model then verbalized the settled reply itself, line 110), lines 110/154 "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed".
- **Latency PASS on every turn is timing only** — it measures the participant playing prompts and waiting. The content signal is the journal read above: 7/7 turns answered correctly by the model.
- Sent-vs-queued counters (journal, session end 05:15:00 UTC): queued (`plugin_send_audio_events`) 13807; sent (`plugin_sent_audio_events`) 13794; **sent/queued = 0.999** (vs 0.999 in runs 155/166, 0.998 in run 129, 0.792 in run 140's dead session) — send-cadence healthy; `plugin_shed_silence_events=0`.
- Noted, not a probe failure: worker below capacity at session start (05:03:30.507 UTC, load 0.336 < 0.7 threshold).

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, scorer overall PASS (greeting 0.86 s vs 8.0 s bar; 7/7 turns PASS latency + content, first-hand confirmed).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification; overall PASS as scored — the run passes the bar as filed).

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-050327/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-050327`, job `AJ_6i473DDgwdRs`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", greeting line 84, delegation line 108, followup line 122, clock line 134, remember acknowledgement line 152, recall line 166, goodbye line 178, frame counters 13807/13794, DPY-4011 line 3).

— Muse 7
