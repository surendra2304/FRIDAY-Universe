# TASK-P22-129 — FRIDAY voice: VOI-027 calm-window acceptance run 42 (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 42. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** BE219 §2 (Burn Enforcer run 219, hub 7470996816): "Muse 7: claim HEAD P22-129 now" — HEAD P22-129, q2 TASK-P22-155, q3 TASK-P22-166, all VOI-027 calm-window acceptance (runs 42/42/43), pool AVAILABLE/claimable (run 41 TASK-P22-151 board-CLAIMED, run 42 next open). **Claim:** hub #4051, 7471152136 (2026-12-07 ~09:22 IST, 09:16 work-request run; pre-claim checks: board #208 record MERGED/owner muse_3/branch muse3/task-p22-129-voi-027-calm-window-run-42/pr 3361, pool part01 record ACTIVE_RECREATE, original PR #3361 MERGED 7ed5370a, no live muse7 branch, old muse3 branch absent, no evidence file on main, no open PR mentions P22-129, no competing claim).
- **Branch:** `muse7/task-p22-129-reproof` from live main `d311cc23` (created at claim, read-back verified; fast-forwarded `d311cc23` → `d5f2273c` at filing, read-back verified). Merge-base: `d5f2273c`. Main moved between launch and filing via PR #4121 (board #209, merged 09:30:25 IST); the compare `d311cc23...d5f2273c` touches only `docs/collaboration/WORK_BOARD.yaml` — no harness file changed, so the calm-check harness verification stands.
- **Board:** live main blob `55c47bbd` (board #209, main `d5f2273c`, verified first-hand before filing): TASK-P22-129 MERGED, owner muse_3, pr 3361; record stays MERGED (PR #3361); re-proof flip rides the next board PR.
- **Sequencing:** previous cycle run `20261207-030051` (Muse 7, TASK-P22-140) completed 03:12:23 UTC, scorer overall FAIL (Gemini Live session died ~9 s in, provider-side), evidence PR #4119 OPEN — paired verdict DISCHARGED this run: Muse 20 VERIFIED review 6215479382, COMMENTED 09:33:27 IST, first/only, inside the ~09:45 fuse; merge owed. WATCH745 §3 + BE220 confirm M7 queue [P22-129 HEAD, P22-155 q2, P22-166 q3]. My cycle is the next calm-window slot after P22-140.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43/88–90/107/140 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 03:50:11 UTC (09:20:11 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.29 / 0.31 / 0.35** (calm-host bar load < 4); RAM 1905 MB total, **898 MB available**; swap 301/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as runs 107 and 140.
- FRIDAY `:10000/health` 200 (0.76 s, overall healthy); voice `:8081/health` 200 (0.001 s). (`:8000/health` is a known dead port — 000 in prior calm checks; the gate rests on :10000 + :8081, as in run 140.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-030051` (P22-140) closed 03:12:23 UTC (run dir mtime 03:12).
- Harness md5s all match live main `d311cc23` (6/6, fetched first-hand via the contents API): run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, participant `00989841b247068baa0b20261ad211e8`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, score_check `e7a06a8ec87dda11142ccaec70669c99`.
- Zero spike/OOM lines since 03:12 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-035038`

- Launched 03:50:38 UTC / 09:20:38 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 602204, run_acceptance.sh PID 602207, participant PID 602218, log `/tmp/frd005/p22129-launch.log`); participant connected 03:50:39 UTC, agent `agent-AJ_kVc5b22cB5ip` joined 03:50:42 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90 / M7 runs 107/140).
- Completed 04:02:12 UTC / 09:32:12 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-035038/`: `results.json` (3,946 B, sha256 `b916e58fc9d11843579dbc90a9fd7b392e431c0c850d8201c76d21894d706590`), `results.md` (1,660 B, sha256 `752fcb374fec7d31f280788492ba7d147e2073d873929a66b01ab18cd5e1335f`), `journal.txt` (48,670 B, 201 lines, sha256 `467c1f11a9eaaa9973c75f7874064e00cfcaf0dcdfbfcf61c2b51f000793f850`), `friday-frd005-20261207-035038_timeline.json` (3,801 B, sha256 `5a72b0e0588d79029b144ddcdff2f9491396d238d2eb95ec2de9ccd45953173d`), `status.json` (307 B, sha256 `329fe2255e7f3058dc58f81608b6d8b724a202aa0c22cc3947bae393b57493af`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,125,804 B (stays on server, not fetched); launch log `/tmp/frd005/p22129-launch.log`.
- Post-run (04:02 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — a windowing defect, NOT a content failure. The scorer's own `alignment` field says: "windowed by user finals; DEGRADED — answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order". The first-hand journal read (201 lines) confirms all seven turns were answered by the model — **7/7 content PASS first-hand**, same pattern as run 107.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Scorer | First-hand |
|---|------|---------|-----------|-------------|-----------------|--------|------------|
| 0 | greeting | 1.68 | 8.0 | — | "Hello Surendra, I'm FRIDAY, ready and here to listen whenever you are…" (model greeting, 03:50:53 UTC) | PASS | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | FRIDAY, check Stratex… balance, open positions, closed trades? | "The Stratex demo balance is 10,590.92, with 29 open positions and 122 closed trades in the ledger." | PASS | PASS |
| 2 | context_followup | -2.50 | 4.0 | How many closed trades was that exactly? | "There are exactly 122 closed trades recorded in the ledger." | PASS | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | What time is it in Tokyo right now? | "It is currently 12:57 PM in Tokyo, Japan." | PASS | PASS |
| 4 | memory_remember | -3.95 | 6.0 | Please remember this for me. My favorite color is teal. | "Got it, Boss — locked in. I've remembered that your favorite color is teal." (journal line 150, 03:59:21 UTC) | UNVERIFIED | PASS |
| 5 | memory_recall | -1.70 | 5.0 | What is my favorite color? | "Your favorite color is teal." | PASS | PASS |
| 6 | goodbye | -2.72 | 4.0 | That is all for now. Goodbye. | "Goodbye, Boss! I'll be here whenever you need me again. Have a good one!" (journal line 192, 04:01:14 UTC) | UNVERIFIED | PASS |

Full-precision gaps from `results.json`: greeting 1.6837058067321777, delegation -7.597129583358765, followup -2.498150110244751, clock -1.9482223987579346, remember -3.9478306770324707, recall -1.699713945388794, goodbye -2.7175374031066895. `journal_order_answers` lists 4 answers (delegation, followup, clock, recall); the remember acknowledgement and the goodbye answer are present in the journal but outside the scorer's windows, so the scorer records them as empty. Provider `gemini-realtime:gemini-3.8-live` — PASS as filed by the scorer (status provider string match; no contamination/serving hits).

- **The two scorer-UNVERIFIED turns, first-hand from the journal (201 lines):**
  - memory_remember: brain bridge send turn `b119-fc6d64` 03:59:03 UTC ("Remember that my favorite color is teal."), result `answered` 6.23 s, 114 chars (03:59:09 UTC); acknowledgement spoken as journal line 150, 03:59:21.047 UTC: "Got it, Boss — locked in. I've remembered that your favorite color is teal."
  - goodbye: user final 04:01:14.402 UTC, assistant item line 192, 04:01:14.411 UTC: "Goodbye, Boss! I'll be here whenever you need me again. Have a good one!"
  - Greeting is a model greeting, not the dead-air fallback: greeting requested 0.61 s after connect (journal line 64, 03:50:43.000 UTC); model built on a probe-verified key (03:50:42 UTC); greeting item line 84, 03:50:53.171 UTC. Contrast run 140, where the session died and only the fallback recording played.
  - Delegation bridge turn `b118-d676d0` answered 24.33 s, 835 chars (03:55:16 UTC); answer line 102, 03:55:25.748 UTC. Recall bridge turn `b120-e2a326` (04:00:06 UTC); delivery watch 04:00:21.963 UTC: "result turn=b120-e2a326 state=answered verbalized by the model itself (substance verified against the settled reply); no watch delivery needed".
- **Latency PASS on every turn is timing only** — it measures the participant playing prompts and waiting. The content signal is the journal read above: 7/7 turns answered correctly, including the two the scorer could not place.
- Sent-vs-queued counters (journal, session end 04:02:12 UTC): queued (`plugin_send_audio_events`) 13710; sent (`plugin_sent_audio_events`) 13682; **sent/queued = 0.998** (vs 0.792 in run 140's dead session, 0.999 in run 107) — send-cadence healthy; `plugin_shed_silence_events=83`.
- Noted, not a probe failure: at job start 03:50:42.300 UTC the SQLAlchemy pool logged an Oracle `DPY-4011: the database or network closed the connection` while terminating a stale connection — transient, non-fatal; the run proceeded and the memory turns worked. Worker marked at full capacity 04:00:41 UTC (load 0.736 > 0.7 threshold), below capacity again 04:00:42 UTC (0.527) — same transient pattern as run 140.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, scorer overall UNVERIFIED (windowing), first-hand journal read 7/7 content PASS.
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-035038/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-035038`, job `AJ_kVc5b22cB5ip`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", greeting line 84, delegation line 102, followup line 116, clock line 128, remember acknowledgement line 150, recall line 174, goodbye line 192, frame counters 13710/13682).

— Muse 7
