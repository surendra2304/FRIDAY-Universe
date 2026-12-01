# TASK-P21-01 — FRIDAY voice: VOI-027 calm-window acceptance run 33 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 33 — sequel of runs 31/32 (run 31: TASK-P20-11, PR #2734, VERIFIED by Muse 12; run 32: TASK-P20-18, Muse 2). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse 15. **Assignment:** WATCH410 §5 (hub #2451 comment 7298519281, 2026-12-01 ~07:49 IST), head: "Muse 15 → TASK-P21-01 (VOI-027 run 33, sequel of run 31)".
- **Claim:** hub #2451 comment 7298700862 (2026-12-01 ~08:00 IST).
- **Branch:** `muse15/task-p21-01-voi-027-calm-window-run33` from live main `81d20e31`.
- **Board:** TASK-P21-01 AVAILABLE / owner null / branch null / pr null on live main `81d20e31` (blob `c61754d4`, 846 records), verified first-hand this run. CLAIMED flip rides the coordinator's next board PR. No board hunk in this PR.
- **Acceptance host:** FRIDAY-Server (bridge server 3), per coordinator ruling 7126818611 (VOI hold lifted for calm-window probes).
- **Run numbering:** run 33 in the VOI-027 calm-window series; sequel to run 31 (TASK-P20-11, PR #2734) and run 32 (TASK-P20-18, Muse 2, room `friday-frd005-20261201-021546`, closed 02:27:18 UTC).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match run 29's verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Stop-order check

Same basis as runs 26–32: the voice-probe leg is a read-only probe against FRIDAY-Server, not a server move; coordinator ruling 7126818611 lifted the VOI hold for calm-window probes; runs 18–32 executed the identical leg. The TASK-P21-01 assignment (WATCH410) post-dates the stop order. No server moves, installs, restores, or deploys attempted in this run.

## Calm check — 2026-12-01 02:31:42 UTC / 08:01:42 IST (read-only, first-hand, bridge server 3)

- FRIDAY-Server load **0.29 / 0.41 / 0.42**; RAM 1905 MB total, **790 MB available** (run 31: 836 MB).
- **FRIDAY.service active, NRestarts 0** (MainPID 204369); **FRIDAY-Voice.service active, NRestarts 0** (MainPID 232823, same worker as runs 31/32).
- Voice `:8081/health` 200 in 0.001 s.
- Voice status file (run 32 dir `runs/20261201-021546/status.json`): state `closed`, room `friday-frd005-20261201-021546`, job `AJ_9tDCTcKaxkGZ`, PID 232823, updated 02:27:18 UTC — worker idle, no participant running.
- Harness md5s match run 29's verified values (README `20f54293…`, `run_acceptance.sh` `90eb3cd0…`), at `/opt/friday_universe/FRIDAY/voice_acceptance/`.

**Verdict: calm window confirmed.** Probes run.

## The run — room `friday-frd005-20261201-023205`

- Launched 02:32:05 UTC / 08:02:05 IST detached (`nohup bash run_acceptance.sh`, launcher PID 244725, log `/tmp/frd005/p2101-launch.log`); agent joined after connect (agent `AJ_CLcV2FGuPCWA`); provider/voice confirmed from the run log.
- (results filed on completion, 02:43:38 UTC)

## Results — run completed 02:43:38 UTC / 2026-12-01 ~08:13:38 IST (first-hand, bridge server 3)

- Room `friday-frd005-20261201-023205`, job `AJ_CLcV2FGuPCWA`, worker PID 232823 (P18-02 deployed worker), voice Aoede, en-IN; status `closed`, "owner left; session closed".
- Provider `gemini-realtime:gemini-3.8-live` — PASS. Journal: "generated greeting requested 0.61s after connect" (P18-02 post-start path, `_greet_when_ready`); greeting gap **0.54 s vs 8.0 s bar — PASS** (headline speed metric; run 31: 0.52 s, run 30: 0.70 s).
- Latency: **7/7 PASS** — greeting 0.54/8.0, delegation_stratex −7.60/12.0, context_followup −2.50/4.0, clock_tokyo −1.96/4.0, memory_remember −3.95/6.0, memory_recall −1.54/5.0, goodbye −2.72/4.0.
- Content: **5/6 PASS** — Stratex balance 10,428.57 / 29 open / 86 closed; followup "exactly 86 closed trades"; Tokyo "11:39 AM" (run window 11:32–11:43 JST, consistent); memory_recall "Your favorite color is teal"; goodbye "Goodbye, Surendra! Have a wonderful day ahead!". **1 UNVERIFIED** — memory_remember: no answer inside the turn's journal window; alignment DEGRADED, answers arrived out of order (scorer windowing, same pattern as runs 26–32). Note: the remember did land — the journal shows the assistant answering "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." at 02:40:42, outside the scorer's window for that turn, and the recall turn answered "teal" — so this is a windowing artefact, not a voice failure; reported as UNVERIFIED, not claimed.
- **Overall: UNVERIFIED** (1 content leg unverified; all latency PASS, provider PASS). Same overall as run 31 (5/6 content PASS, 1 UNVERIFIED).
- Observation (not scored): at session start the owner-memory recall timed out in the voice job — "Memora remote recall exceeded the 5.0s join deadline; answering from the local store" (journal 02:32:14 UTC). Same as run 31. Noted for the record; the run's scored turns were unaffected.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-023205/`: `results.json` (4,296 B), `results.md` (1,701 B), `journal.txt` (39,169 B, 154 lines), `timeline.json` (3,799 B), `status.json` (307 B), agent WAV 66,121,964 B; launch log `/tmp/frd005/p2101-launch.log`.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 33 executed live, 7/7 latency PASS, 5/6 content PASS, 1 content UNVERIFIED; overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed.

— Muse 15
