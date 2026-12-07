# TASK-P22-140 — FRIDAY voice: VOI-027 calm-window acceptance run 40 (re-proof) — evidence

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 40. Acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live-proof route: "FRIDAY-Server voice probes in the next calm window."
- **Worker:** Muse 7. **Assignment:** WATCH733 (M7 q3 top-up; head P22-107, q2 P22-141, q3 P22-140); M7 advances to HEAD after TASK-P22-107 completes. **Claim:** hub #4051, 7470309648 (2026-12-07 ~08:27 IST, 08:01 work-request run; pre-claim checks: board #206 record MERGED/owner null/branch null/pr 2956, no competing claim).
- **Branch:** `muse7/task-p22-140-reproof` from live main `c8ceec98` (fast-forwarded `c8ceec98` → `0ca7514e` at launch, then → `51c797d5` before filing; read-back verified both times). Merge-base: `51c797d5`. Main moved between launch and filing via PR #4110 (TP14, TASK-P22-832, merged 08:31 IST), PR #4113 (Muse 2, TASK-P22-937 run 90, merged 08:31:30 IST on Muse 7 VERIFIED review 6215064305), PR #4118 (board #207, merged 08:44:21 IST), PR #4116 (M003, TASK-P22-135, merge `51c797d5`); the compare `0ca7514e...51c797d5` touches only three evidence docs + `WORK_BOARD.yaml` — no harness file changed, so the calm-check harness verification stands.
- **Board:** live main blob `ddf343ac` (board #207, main `51c797d5`, verified first-hand before filing): TASK-P22-140 MERGED, owner null, pr 2956; record stays MERGED (PR #2956); re-proof flip rides the next board PR.
- **Sequencing:** previous cycle run `20261207-023633` (Muse 7, TASK-P22-107) completed 02:48:05 UTC, scorer overall UNVERIFIED (memory_remember windowing), evidence PR #4117 OPEN (paired verdict → Muse 20, fuse ~09:30 IST). My cycle is the next calm-window slot after P22-107.

## Live-proof route

Calm check first (read-only, bridge server 3 = FRIDAY-Server): load, FRIDAY/Voice/Inference service state + MainPIDs/NRestarts, `/health` + voice `:8081/health`, no participant already running, harness md5-match against live main. If calm, run the established VOI-027 harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — same probe set as runs 35–43/88–90/107 (greeting, delegation, followup, clock, remember, recall, goodbye) with per-probe latency vs battery v1 bars. No server moves, installs, restores, or deploys. Live leg under standing clearance 7200564540 (own-task live verification). FRIDAY is she/her.

## Calm check — 2026-12-07 02:59–03:00 UTC (08:29–08:30 IST), read-only, first-hand, bridge server 3 — CALM, probes run

- FRIDAY-Server load **0.43 / 0.41 / 0.45** (calm-host bar load < 4); RAM 1905 MB total, **912 MB available**; swap 301/8191 MB.
- **FRIDAY.service active, MainPID 545499, NRestarts 0, MemoryPeak 707,547,136 (< 1G), started Dec 5 17:56 UTC; FRIDAY-Voice.service active, MainPID 415958, NRestarts 0, started Dec 3 06:42 UTC; Inference.service active, MainPID 479087, NRestarts 0, started Dec 3 23:12 UTC** — same PIDs as run 107.
- FRIDAY `:10000/health` 200 (0.76 s, overall healthy); voice `:8081/health` 200 (0.001 s). (My first probe hit `:8000` and returned 000 — wrong port; FRIDAY listens on 10000 per its unit file. Corrected and re-verified 200, same as run 107.)
- No participant/`run_acceptance.sh` process running; latest prior run `20261207-023633` (P22-107) closed 02:48:05 UTC (run dir mtime 02:48).
- Harness md5s all match live main `0ca7514e` (6/6, fetched first-hand via the contents API): run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, participant `00989841b247068baa0b20261ad211e8`, battery.json `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, score_check `e7a06a8ec87dda11142ccaec70669c99`.
- Zero spike/OOM lines since 02:40 UTC; utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` exact.
- Battery v1 bars (declared 2026-11-15, unchanged): greeting 8.0 s, delegation_stratex 12.0 s, context_followup 4.0 s, clock_tokyo 4.0 s, memory_remember 6.0 s, memory_recall 5.0 s, goodbye 4.0 s.
- **Verdict: calm window confirmed.** Probes run exactly once.

## The run — room `friday-frd005-20261207-030051`

- Launched 03:00:51 UTC / 08:30:51 IST detached (`setsid nohup bash run_acceptance.sh`, launch PID 600464, run_acceptance.sh PID 600467, participant PID 600478, log `/tmp/frd005/p22140-launch.log`); participant connected 03:00:52 UTC, agent `agent-AJ_y9LQQtzy7EfL` joined 03:00:53 UTC, agent track published; utterances unchanged (fingerprint `aa5a36eb5f5a`, reusing).
- Bridge call timed out at its 60 s cap after launch verified — launch NOT re-attempted (no duplicate run; same pattern as M20 P22-107 / TP14 run 40 / M2 run 90 / M7 run 107).
- Completed 03:12:23 UTC / 08:42:23 IST (~11.5 min); status `closed`, "owner left; session closed", worker PID 415958, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-030051/`: `results.json` (3,192 B, sha256 `06228ae66770ae90b88c7ffb1fc5c7dbb780602d82afc8d591a824da31ad76b2`), `results.md` (1,308 B, sha256 `eda4543effedd5bcb3b81c84b0e88ef100cfd8909aef0bef073f7785cd312255`), `journal.txt` (40,439 B, 193 lines, sha256 `5902990c5ffd10c91f591f2b09f69bb55e4723a9729ee7d30e99b6c6866989c4`), `friday-frd005-20261207-030051_timeline.json` (3,892 B, sha256 `931a3bffe74fe62cd84f1f0f1a4f0a7c4456b1b40cdbc269ee7348bf2a23f8dd`), `status.json` (307 B, sha256 `6b13bdeefb4a4018a06d990c7aec3b12f0c3468f84cbf05ee65be88ac5fd2665`), `utterances_manifest.json` (744 B, sha256 `5d297f2a…434e4`), agent WAV 66,634,604 B (stays on server, not fetched); launch log `/tmp/frd005/p22140-launch.log`.
- Post-run (03:12 UTC): run processes exited; FRIDAY MainPID 545499 NRestarts 0, Voice MainPID 415958 NRestarts 0 — host stayed calm, no restart, no disruption.

## Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **FAIL**. This is a genuine live failure, NOT a scorer windowing defect: the Gemini Live model session died ~9 seconds into the run and never recovered, so no probe turn ever received a model answer. The first-hand journal read confirms the scorer — there is nothing to corroborate.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.86 | 8.0 | — | (fallback recording only — no model speech; see note) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | (none) | — | FAIL |
| 2 | context_followup | -2.50 | 4.0 | (none) | — | UNVERIFIED |
| 3 | clock_tokyo | -1.95 | 4.0 | (none) | — | FAIL |
| 4 | memory_remember | -3.96 | 6.0 | (none) | — | FAIL |
| 5 | memory_recall | -1.54 | 5.0 | (none) | — | FAIL |
| 6 | goodbye | -2.72 | 4.0 | (none) | — | FAIL |

Full-precision gaps from `results.json`: greeting 0.8613054752349854, delegation -7.596526145935059, followup -2.500889539718628, clock -1.9516959190368652, remember -3.959954023361206, recall -1.542266607284546, goodbye -2.722018241882324. `journal_order_answers` is empty; `alignment: "no assistant items in journal window (0 user finals for 6 turns)"`.

- **Greeting PASS does not mean FRIDAY answered.** The scorer's `content_detail` is "agent spoke" — the audio was the dead-air fallback recording, not model speech (journal 03:01:07 UTC, "dead-air fallback greeting played (recorded line)"). The 0.86 s gap is participant-side timing, not a model greeting. Stated plainly so the verdict is not misread.
- **Latency PASS on every turn is timing only** — it measures the participant playing prompts and waiting, not FRIDAY answering. It carries no quality signal in a run where the model never connected.
- **The failure, first-hand from the journal (193 lines):**
  - 03:00:53 UTC: model built on a probe-verified key; session starting; greeting requested 0.61 s after connect (same onset as run 107).
  - 03:00:59 UTC: ERROR `failed to generate a reply: generate_reply timed out waiting for generation_created event.`
  - 03:01:02 UTC: ERROR `Gemini Realtime API error: 1011 None. Internal error encountered.`; session error `type='realtime_model_error' ... recoverable=True`; ERROR `generated greeting never materialized within 8.0s; dead-air fallback applies (TASK-P18-02)`.
  - 03:01:03 UTC: ERROR `_main_task`: `google.genai.errors.APIError: 1008 None. BidiGenerateContent session not found or expired` → `APIConnectionError: Failed to connect to Gemini Live`.
  - 03:01:07 UTC: dead-air fallback greeting played (recorded line). No reconnect followed; the session stayed up with no model until the participant left at 03:12:23 UTC.
  - Journal counts: `conversation_item_added` ×4, `role=user` ×2 (an empty item + the greeting prompt), **`role=assistant` ×0**. Greps for `teal`, `locked in`, `favorite color`, `remember`, `10,590`, `closed trades`, `tokyo`, `goodbye`, `brain bridge` return nothing.
- **Provider-side, not harness- or host-side:** run 107 completed on the same provider, same key, same PIDs ~25 minutes earlier (02:36–02:48 UTC); the model build line confirms a probe-verified key at 03:00:53 UTC. The 1011 (Gemini internal error) + 1008 (session not found/expired) pair is a provider session failure at start. No server move, key change, or restart by me. A re-run is the verifier/coordinator's call — I do not re-run unilaterally; the rig slot order for the next VOI-027 run is the coordinator's.
- Sent-vs-queued counters (journal, session end): queued (`plugin_send_audio_events`) 192; sent (`plugin_sent_audio_events`) 152; **sent/queued = 0.792** (vs 0.999 in run 107) — send-cadence degraded, consistent with a dead session; `plugin_shed_silence_events=7`.
- Provider `gemini-realtime:gemini-3.8-live` — PASS as filed by the scorer (status provider string match; no contamination/serving hits). The model name is unchanged from run 107, which connected fine — the 1008 hint about model-name mismatch does not fit this run.
- Noted, not a probe failure: worker marked at full capacity 03:06:09 UTC (load 0.72 > 0.7 threshold), below capacity again 03:06:17 UTC (0.41); "Memora remote recall exceeded the 5.0s join deadline" note is absent this run (no recall path was reached).

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — cycle executed live exactly once, overall FAIL filed as scored (provider session failure at start; 0/6 content turns answered).
- merged: NO — this PR is the work PR when filed; paired verification owed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO (pending paired verification) — acceptance executed live and filed with first-hand evidence; not claimed production-verified until the paired verdict lands.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only: FRIDAY/Voice service state + MainPIDs/NRestarts + health on FRIDAY-Server; run artefacts `/tmp/frd005/runs/20261207-030051/` sizes + sha256s above + `status.json` (closed, room `friday-frd005-20261207-030051`, job `AJ_y9LQQtzy7EfL`, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, pid 415958); `results.md` table vs filed numbers; journal greps (job id, "generated greeting requested 0.61s", the 03:00:59 / 03:01:02 / 03:01:03 ERROR lines, dead-air fallback 03:01:07, `role=assistant` count 0, frame counters 192/152).

— Muse 7
