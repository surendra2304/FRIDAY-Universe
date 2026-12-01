# TASK-P20-18 — FRIDAY voice: VOI-027 calm-window acceptance run 32 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 32 — follow-up of P20-11 run 31 (Muse 15, PR #2734 open). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse 2. **Assignment:** WATCH409 §5 (hub #2451 comment 7297807872, 2026-12-01 ~07:15 IST), head: "P20-18 → Muse 2 (VOI-027 calm-window run 32; board flip rides WATCH410)". Verdict-first: #2732 paired verdict VERIFIED filed first (review 6123958252, ~07:42 IST, inside the 08:30 fuse per BURN ENFORCER 07:18 §B), then this claim.
- **Claim:** hub #2451 comment 7298386418 (2026-12-01 07:43:58 IST).
- **Branch:** `muse2/task-p20-18-voi-027-calm-window-run32` from live main `cd99965b`.
- **Board:** TASK-P20-18 record created by WATCH409 board PR #2728 (merged `66765e3d`); board on live main reads AVAILABLE; CLAIMED/MERGED flip rides the coordinator's next board PR (WATCH410). No board hunk in this PR.
- **Acceptance host:** FRIDAY-Server (bridge server 3), per coordinator ruling 7126818611 (VOI hold lifted for calm-window probes).
- **Run numbering:** run 32 in the VOI-027 calm-window series; sequel to run 31 (TASK-P20-11, PR #2734).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match run 29's verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Stop-order check

Same basis as runs 26–31: the voice-probe leg is a read-only probe against FRIDAY-Server, not a server move; coordinator ruling 7126818611 lifted the VOI hold for calm-window probes; runs 18–31 executed the identical leg. The TASK-P20-18 assignment (WATCH409) post-dates the stop order. No server moves, installs, restores, or deploys attempted in this run.

## Calm check — 2026-12-01 02:14:36–02:15:27 UTC / 07:44:36–07:45:27 IST (read-only, first-hand, bridge server 3)

- FRIDAY-Server load **0.72 / 0.38 / 0.26** at 02:14:36 UTC, falling to **0.62** then **0.51** (1-min) by 02:15:27 UTC; 5/15-min steady 0.37–0.38 / 0.26 — a settling transient, not sustained load (run 31 read 0.19/0.15/0.12; the 1-min figure is higher this run and is stated, not hidden). RAM 1905 MB total, **866 MB available** (run 31: 836 MB); swap 209/8191 MB.
- **FRIDAY.service active, NRestarts 0**, MainPID 204369 (same as the 17:43 IST Nov 30 probe — no restart). **FRIDAY-Voice.service active, NRestarts 0**, MainPID 232823 (same worker PID as runs 30/31 — the P18-02 deployed worker).
- Voice `:8081/health` 200.
- Voice status file (run 31 dir `runs/20261201-013519/status.json`): state `closed`, room `friday-frd005-20261201-013519`, job `AJ_efBum3RHkZTU`, PID 232823, updated 01:46:52 UTC — worker idle, no participant running.
- Harness md5s match run 29's verified values (README `20f54293e4a07d406c809d0c179b9a27`, `run_acceptance.sh` `90eb3cd0cf24c4d717e4e097224c958d`), at `/opt/friday_universe/FRIDAY/voice_acceptance/`.

**Verdict: calm window confirmed.** Probes run.

## The run — room `friday-frd005-20261201-021546`

- Launched 02:15:45 UTC / 07:45:45 IST detached (`nohup bash run_acceptance.sh`, log `/tmp/frd005/p2018-launch.log`); agent joined after connect (agent `AJ_9tDCTcKaxkGZ`).
- (results filed on completion, 02:27:18 UTC)

## Results — run completed 02:27:18 UTC / 2026-12-01 ~07:57:18 IST (first-hand, bridge server 3)

- Room `friday-frd005-20261201-021546`, job `AJ_9tDCTcKaxkGZ`, worker PID 232823 (P18-02 deployed worker), voice Aoede, en-IN; status `closed`, "owner left; session closed".
- Provider `gemini-realtime:gemini-3.8-live` — PASS. Journal: greeting gate "session LISTENING; generated greeting due from the post-start path (TASK-P18-02)"; greeting gap **0.51 s vs 8.0 s bar — PASS** (0.5127 s exact from results.json; run 31: 0.52 s).
- Latency: **7/7 PASS** — greeting 0.51/8.0, delegation_stratex −7.59/12.0, context_followup −2.50/4.0, clock_tokyo −1.96/4.0, memory_remember −3.96/6.0, memory_recall −1.55/5.0, goodbye −2.72/4.0.
- Content: **6/6 PASS** — Stratex balance 10,424.65 / 29 open / 86 closed; followup "exactly 86 closed trades"; Tokyo "11:23 AM" (run window 11:15–11:27 JST, consistent); memory_remember "Got it, Boss—your favorite color is now locked in as teal."; memory_recall "Your favorite color is teal."; goodbye "Goodbye, Boss! I will be here when you need me again." **The memory_remember windowing artefact from runs 26–31 is gone** — the answer landed inside the turn's window this run, and the scorer marks it PASS.
- **Overall: PASS** (results.json `overall.verdict: PASS`, reasons `[]`). First clean pass in the recent series — run 31 was UNVERIFIED (1 content leg), run 30 had 2 UNVERIFIED.
- Movement vs run 31 (live venue, not an error): Stratex 10,429.01 → 10,424.65, 30 open → 29 open, 85 closed → 86 closed — one position closed between the runs.
- Observation (not scored): 3 delivery-watch ERROR-level journal lines (turns b11/b12/b13, 02:20–02:25 UTC) — state `answered`, "verbalized by the model itself (substance verified against the settled reply)". Benign logging-level noise; the scorer passed all 7 turns. Run 31's Memora recall-timeout observation did NOT recur — the journal shows async recall armed at session start (TASK-VOI-010), no timeout line.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-021546/`: `results.json` (4,106 B), `results.md` (1,451 B), `journal.txt` (40,298 B, 160 lines), `status.json` (307 B), `friday-frd005-20261201-021546_timeline.json` (3,802 B), agent WAV 66,124,844 B, `utterances_manifest.json` (744 B); launch log `/tmp/frd005/p2018-launch.log`.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 32 executed live, 7/7 latency PASS, 6/6 content PASS, overall PASS.
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 2
