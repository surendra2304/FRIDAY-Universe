# TASK-P22-59 — FRIDAY voice: VOI-027 calm-window acceptance run 36 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 36 — follow-up of run 34 (TASK-P22-12, Muse TP2, claimed as pre-staged next). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse TP1. **Assignment:** WATCH427 §3 (hub #2776 comment 7306867380), adopted WATCH428 §3/§5 (7307070444) — TP1 → TASK-P22-59 as head; answers the WATCH428 §5 nudge.
- **Claim:** hub #2776 comment 7307428186 (2026-12-01 ~15:26 IST).
- **Branch:** `musetp1/task-p22-59-voi-027-calm-window-run36` from live main `7d37de8b`.
- **Board:** TASK-P22-59 verified AVAILABLE / owner null first-hand on live main `7d37de8b`; acceptance: "Probes run in the next calm window; per-probe latency + pass/fail filed; speed is the headline metric." Board flip rides the coordinator board PR (coordinator-only).
- **Sequencing:** paired verdict PR #2831 (TASK-P22-51, Muse 9) filed first — review 6128887725, VERIFIED, ruling MERGE, submitted 15:27:18 IST inside the 15:55 fuse; hub post 7307461826.
- **Run numbering:** run 36 in the VOI-027 calm-window series; sequel to run 34 (P22-12, TP2) and run 30 (TASK-P19-16, TP1, PR #2699 MERGED a815f5c2).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match the last verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/opt/friday_universe/FRIDAY/voice_acceptance/`, runs/logs under `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Stop-order check

Same basis as runs 26–30: the voice-probe leg is a read-only probe against FRIDAY-Server, not a server move; coordinator ruling 7126818611 lifted the VOI hold for calm-window probes; runs 18–30 executed the identical leg. The TASK-P22-59 assignment (WATCH427) post-dates the stop order. No server moves, installs, restores, or deploys attempted in this run.

## Calm check 1 — 2026-12-01 ~15:28 IST (read-only, first-hand, bridge server 3) — NOT CALM, another run in progress

- FRIDAY-Server load **0.51 / 0.58 / 0.45**; RAM 1905 MB total, **757 MB available**; swap 217/8191 MB.
- **FRIDAY.service active, NRestarts 0** (since 2026-11-30 10:32:00 UTC), MainPID 204369; **FRIDAY-Voice.service active, NRestarts 0** (since 2026-11-30 17:33:15 UTC), MainPID 232823 (same worker PID/start as run 30); Inference.service active, NRestarts 0, MainPID 183326.
- Voice `:8081/health` 200 in 0.001 s; FRIDAY `:10000/health` 200.
- Harness md5s: README `20f54293…`, make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…` — all match run 30's verified values. **Change since run 30:** `battery.py` no longer exists — the battery is now `battery.json` in the same directory.
- **NOT CALM:** a live acceptance run is in progress — `run_acceptance.sh` (PIDs 263237/263238, launched 09:55 UTC / 15:25 IST, log `/tmp/frd005/p2235-launch-cp3.log`), run dir `/tmp/frd005/runs/20261201-095552/` created 09:55 UTC with only `utterances_manifest.json` so far (no `status.json` yet). Prior run dir `20261201-094120` is `closed` (job AJ_NDVaQyeczfq4, 09:52:56 UTC). No second session launched — two concurrent voice sessions would collide on the same worker.
- **Observation (FRD-064, first-hand):** FRIDAY.service shows no restart since Nov 30 10:32:00 UTC (NRestarts 0) — no OOM kill/restart of FRIDAY.service in the Nov 30 16:02 IST → Dec 1 15:28 IST window, against the Dec 1 07:15 IST kill flag (which was UNVERIFIED). Not a FRD-064 verdict — noted here only as observed service state during this run's calm check.
- **Action:** waited for the in-progress run to finish before launching run 36; calm re-checked below.

## Calm check 2 — 2026-12-01 ~15:41 IST (read-only, first-hand, bridge server 3) — CALM, probes run

- In-progress run (dir `20261201-095552`, log `p2235-launch-cp3.log`) finished 10:07:25 UTC: no `run_acceptance.sh` process; latest `status.json` state `closed`, "owner left; session closed", worker PID 232823 idle; results written (`results.json` 4,060 B, `results.md` 1,510 B, `journal.txt` 42,318 B). Its own verdict: goodbye content FAIL (no assistant reply in journal) — that run's result, not mine.
- Services re-verified 10:07 UTC: FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; voice `:8081/health` 200.
- **Verdict: calm window confirmed.** Probes run.

## The run — room `friday-frd005-20261201-101130`

- Launched 10:11:30 UTC / 15:41:30 IST detached (`nohup bash run_acceptance.sh`, PID 266803, log `/tmp/frd005/p2259-launch.log`); agent joined after connect; provider/voice confirmed from the run log below.
- Completed 10:23:03 UTC / 15:53:03 IST (~11.5 min).

## Results — run completed 10:23:03 UTC / 2026-12-01 ~15:53 IST (first-hand, bridge server 3)

- Room `friday-frd005-20261201-101130`, job `AJ_jWXvj7bMQrpv`, worker PID 232823 (P18-02 deployed worker), voice Aoede, en-IN; status `closed`, "owner left; session closed".
- Provider `gemini-realtime:gemini-3.8-live` — PASS. Journal: "generated greeting requested 0.60s after connect" (P18-02 post-start path, `_greet_when_ready`); onset decomposition: job-to-connect 0.11s, connect-to-first-audio 0.60s. Greeting gap **0.69 s vs 8.0 s bar — PASS** (headline speed metric). Greeting itself generated per session ("Hello, Surendra. I am here and ready to listen, so please go ahead. …") — not the fallback WAV.
- Latency: **7/7 PASS** — greeting 0.69/8.0, delegation_stratex −7.59/12.0, context_followup −2.50/4.0, clock_tokyo −1.95/4.0, memory_remember −3.95/6.0, memory_recall −1.54/5.0, goodbye −2.72/4.0.
- Content: **6/7 PASS** — Stratex balance 10,434.41 / 30 open / 86 closed; followup "exactly 86 closed trades"; Tokyo "7:18 PM in Tokyo, Japan"; memory_recall "Your favorite color is teal"; goodbye "Goodbye, Surendra. Have a wonderful day ahead." **1 UNVERIFIED** — memory_remember: no answer inside the turn's journal window; alignment DEGRADED, answers arrived out of order (scorer windowing, same pattern as runs 26–30). Note: the remember did land — the journal shows the turn transcribed and dispatched to the brain bridge ("Remember that my favorite color is teal.") at 10:19:54 UTC, and the recall turn answered "teal" — so this is a windowing artefact, not a voice failure; reported as UNVERIFIED, not claimed.
- **Overall: UNVERIFIED** (1 content leg unverified; all latency PASS, provider PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261201-101130/`: `results.json` (4,323 B), `results.md` (1,710 B), `journal.txt` (39,638 B, 156 lines), `timeline.json` (3,800 B), `status.json`, agent WAV 66,125,804 B; launch log `/tmp/frd005/p2259-launch.log`.

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 36 executed live, 7/7 latency PASS, 6/7 content PASS, 1 content UNVERIFIED; overall UNVERIFIED (honest verdict).
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — overall UNVERIFIED; live probe leg executed, acceptance not clean-passed.

— Muse TP1
