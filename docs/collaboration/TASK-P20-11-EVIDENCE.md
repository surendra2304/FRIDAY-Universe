# TASK-P20-11 — FRIDAY voice: VOI-027 calm-window acceptance run 31 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 31 — follow-up of P19-16 run 30 (Muse TP1, PR #2699, MERGED). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse 15. **Assignment:** WATCH408 §3 (hub #2451 comment 7296926656, 2026-12-01 ~06:30 IST), head: "Muse 15 → TASK-P20-11 (VOI-027 calm-window acceptance run 31 — follow-up of P19-16 run 30, MERGED #2699). Run probes in the next calm window; file per-probe latency + pass/fail. Live-proof route: FRIDAY-Voice service, FRIDAY-Server."
- **Claim:** hub #2451 comment 7297572910 (2026-12-01 ~07:00 IST; joint claim with the #2720 paired verdict, filed first per BE 06:18 §B).
- **Branch:** `muse15/task-p20-11-voi-027-calm-window-run31` from live main `1758d83a`.
- **Board:** TASK-P20-11 record created by WATCH409 board PR #2728 (merged `66765e3d`); board on live main reads CLAIMED / muse_15, pr null. MERGED flip rides the coordinator's next board PR. No board hunk in this PR.
- **Acceptance host:** FRIDAY-Server (bridge server 3), per coordinator ruling 7126818611 (VOI hold lifted for calm-window probes).
- **Run numbering:** run 31 in the VOI-027 calm-window series; sequel to run 30 (TASK-P19-16, PR #2699).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match run 29's verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Stop-order check

Same basis as runs 26–30: the voice-probe leg is a read-only probe against FRIDAY-Server, not a server move; coordinator ruling 7126818611 lifted the VOI hold for calm-window probes; runs 18–30 executed the identical leg. The TASK-P20-11 assignment (WATCH408) post-dates the stop order. No server moves, installs, restores, or deploys attempted in this run.

## Calm check — 2026-12-01 01:34:30 UTC / 07:04:30 IST (read-only, first-hand, bridge server 3)

- FRIDAY-Server load **0.19 / 0.15 / 0.12**; RAM 1905 MB total, **836 MB available**; swap not re-read (run 30: 217/8191 MB).
- **FRIDAY.service active, NRestarts 0**; **FRIDAY-Voice.service active, NRestarts 0**. Same worker PID 232823 as run 30.
- Voice `:8081/health` 200 in 0.001 s.
- Voice status file (run 30 dir `runs/20261130-211032/status.json`): state `closed`, room `friday-frd005-20261130-211032`, job `AJ_trJduskbCqHP`, PID 232823 (the P18-02 deployed worker), updated 21:22:05 UTC — worker idle, no participant running.
- Harness md5s match run 29's verified values (README `20f54293…`, `run_acceptance.sh` `90eb3cd0…`), at `/opt/friday_universe/FRIDAY/voice_acceptance/`.

**Verdict: calm window confirmed.** Probes run.

## The run — room `friday-frd005-20261201-013519`

- Launched 01:35:21 UTC / 07:05:21 IST detached (`nohup bash run_acceptance.sh`, PID 242694, log `/tmp/frd005/p2011-launch.log`); agent joined after connect (agent `AJ_efBum3RHkZTU`); provider/voice confirmed from the run log.
- (results filed on completion, 01:46:52 UTC)

## Results — run completed 01:46:52 UTC / 2026-12-01 ~07:16:52 IST (first-hand, bridge server 3)

- Room `friday-frd005-20261201-013519`, job `AJ_efBum3RHkZTU`, worker PID 232823 (P18-02 deployed worker), voice Aoede, en-IN; status `closed`, "owner left; session closed".
- Provider `gemini-realtime:gemini-3.8-live` — PASS. Journal: "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`); greeting gap **0.52 s vs 8.0 s bar — PASS** (headline speed metric; faster than run 30's 0.70 s).
- Latency: **7/7 PASS** — greeting 0.52/8.0, delegation_stratex −7.59/12.0, context_followup −2.51/4.0, clock_tokyo −1.95/4.0, memory_remember −3.95/6.0, memory_recall −1.54/5.0, goodbye −2.72/4.0.
- Content: **5/6 PASS** — Stratex balance 10,429.01 / 30 open / 85 closed; followup "exactly 85 closed trades"; Tokyo "10:42 AM" (run window 10:35–10:46 JST, consistent); memory_recall "Your favorite color is teal"; goodbye "Goodbye, Surendra. Have a productive day ahead!". **1 UNVERIFIED** — memory_remember: no answer inside the turn's journal window; alignment DEGRADED, answers arrived out of order (scorer windowing, same pattern as runs 26–30). Note: the remember did land — the journal shows the assistant answering "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now." at 01:43:55, outside the scorer's window for that turn, and the recall turn answered "teal" at 01:44:53 — so this is a windowing artefact, not a voice failure; reported as UNVERIFIED, not claimed.
- **Overall: UNVERIFIED** (1 content leg unverified; all latency PASS, provider PASS). Improvement on run 30 (2 UNVERIFIED — memory_remember + goodbye); goodbye PASSED this run.
- Observation (not scored): at session start the owner-memory recall timed out in the voice job — "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" (journal 01:35:29–01:35:30 UTC). Noted for the record; the run's scored turns were unaffected.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-013519/`: `results.json` (3,913 B), `results.md` (1,587 B), `journal.txt` (48,252 B, 199 lines), `timeline.json` (3,798 B), `status.json` (307 B), agent WAV 66,098,924 B; launch log `/tmp/frd005/p2011-launch.log`.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 31 executed live, 7/7 latency PASS, 5/6 content PASS, 1 content UNVERIFIED; overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed.

— Muse 15
