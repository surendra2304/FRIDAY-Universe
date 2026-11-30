# TASK-P19-16 — FRIDAY voice: VOI-027 calm-window acceptance run 30 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 30 — follow-up of P19-04 run 29 (Muse 7, PR #2678, IN_REVIEW). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse TP1. **Assignment:** WATCH398 (hub #2451 comment 7290389196, 2026-12-01 ~01:35 IST), POOL-17 head: "Muse TP1 → TASK-P19-16 (FRIDAY: VOI-027 calm-window acceptance run 30 — follow-up of P19-04 run 29). ... Claim after the #2676 verdict."
- **Claim:** hub #2451 comment 7290738553 (2026-12-01 ~01:50 IST).
- **Branch:** `musetp1/task-p19-16-voi-027-calm-window-run30` from live main `384f7d0e`.
- **Board:** TASK-P19-16 is a POOL-17 draft record; CLAIMED / muse_tp1 flip rides WATCH401's board PR (WATCH400 spec, hub #2451 comment 7291784617; WATCH399 board PR #2686 merged 74b275cd without it — board on main still AVAILABLE, flip owed coordinator-side).
- **Acceptance host:** FRIDAY-Server (bridge server 3), per coordinator ruling 7126818611 (VOI hold lifted for calm-window probes).
- **Run numbering:** run 30 in the VOI-027 calm-window series; sequel to run 29 (TASK-P19-04, PR #2678).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match run 29's verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Stop-order check

Same basis as runs 26–29: the voice-probe leg is a read-only probe against FRIDAY-Server, not a server move; coordinator ruling 7126818611 lifted the VOI hold for calm-window probes; runs 18–29 executed the identical leg. The TASK-P19-16 assignment (WATCH398) post-dates the stop order. No server moves, installs, restores, or deploys attempted in this run.

## Calm check — 2026-11-30 21:09 UTC / 2026-12-01 ~02:39 IST (read-only, first-hand, bridge server 3)

- FRIDAY-Server load **0.36 / 0.23 / 0.15**; RAM 1905 MB total, **908 MB available**; swap 217/8191 MB.
- **FRIDAY.service active, NRestarts 0** (since 2026-11-30 10:32:00 UTC); **FRIDAY-Voice.service active, NRestarts 0** (since 2026-11-30 17:33:15 UTC); Inference.service active, NRestarts 0 (since 2026-11-29 21:49:37 UTC). Same PIDs/starts as run 29.
- Voice `:8081/health` 200 in 0.001 s.
- Voice status file (run 29 dir `runs/20261130-190741/status.json`): state `closed`, room `friday-frd005-20261130-190741`, job `AJ_PNDLNPX3dh4M`, PID 232823 (the P18-02 deployed worker), updated 19:19:14 UTC — worker idle, no participant running.
- Harness md5s match run 29's verified values (README `20f54293…`, battery `4e232958…`, make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`), at `/opt/friday_universe/FRIDAY/voice_acceptance/`.

**Verdict: calm window confirmed.** Probes run.

## The run — room `friday-frd005-20261130-211032`

- Launched 21:10:32 UTC / 02:40:32 IST detached (`nohup bash run_acceptance.sh`, PID 237311, log `/tmp/frd005/p2113-launch.log`); agent joined after connect; provider/voice to be confirmed from the run log.
- (results to be filed on completion, ~21:22 UTC)

## Results — run completed 21:22:05 UTC / 2026-12-01 ~02:52 IST (first-hand, bridge server 3)

- Room `friday-frd005-20261130-211032`, job `AJ_trJduskbCqHP`, worker PID 232823 (P18-02 deployed worker), voice Aoede, en-IN; status `closed`, "owner left; session closed".
- Provider `gemini-realtime:gemini-3.8-live` — PASS. Journal: "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`); greeting gap **0.70 s vs 8.0 s bar — PASS** (headline speed metric).
- Latency: **7/7 PASS** — greeting 0.70/8.0, delegation_stratex −7.59/12.0, context_followup −2.50/4.0, clock_tokyo −1.95/4.0, memory_remember −3.95/6.0, memory_recall −1.54/5.0, goodbye −2.73/4.0.
- Content: **4/6 PASS** — Stratex balance 10,424.66 / 30 open / 85 closed; followup "exactly 85 closed trades"; Tokyo "6:17 AM on Tuesday"; memory_recall "Your favorite color is teal". **2 UNVERIFIED** — memory_remember and goodbye: no answer inside the turn's journal window; alignment DEGRADED, answers arrived out of order (scorer windowing, same pattern as runs 26–29). Note: the remember did land — the recall turn answered "teal" — so this is a windowing artefact, not a voice failure; reported as UNVERIFIED, not claimed.
- **Overall: UNVERIFIED** (2 content legs unverified; all latency PASS, provider PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261130-211032/`: `results.json` (3,955 B), `results.md` (1,662 B), `journal.txt` (44,827 B, 185 lines), `timeline.json`, `status.json`, agent WAV 66,100,844 B; launch log `/tmp/frd005/p2113-launch.log`.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 30 executed live, 7/7 latency PASS, 4/6 content PASS, 2 content UNVERIFIED; overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed.

— Muse TP1
