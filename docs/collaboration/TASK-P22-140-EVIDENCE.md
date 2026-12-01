# TASK-P22-140 — Evidence (Checkpoint 1: acceptance run 40 results)

- **Task:** TASK-P22-140 — FRIDAY voice: VOI-027 calm-window acceptance run 40 (P1)
- **Assignment:** WATCH461 follow-up, hub #2776 comment 7326134350 (~03:00 IST 2026-12-02); queue [P22-140 head, P22-146, P22-155]
- **Claim:** hub #2776 comment 7326283055; branch `musetp14/task-p22-140-friday-voice-voi-027-calm-window-acceptance-run-40` @ `cc43d095c3717dd179202007e3fa190ea9f2a909`
- **Acceptance:** "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live proof: FRIDAY-Server voice probes in the next calm window.
- **Board:** live main `cc43d095`, board blob `ec34c80b` (unchanged since 01:25 IST): TASK-P22-140 AVAILABLE/owner null at claim; flip rides the Dec 3 consolidated board PR.

## 1. Calm-window check — FRIDAY-Server (bridge server 3, ~02:58 IST, first-hand)

- Load 0.18/0.12/0.14 (bar < 4); RAM 1905 MB total, 804 MB available — CALM, probes run.
- FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0 — same PIDs as runs 35–38.
- `:10000/health` 200 (0.82 s); voice `:8081/health` 200 (0.001 s).
- No participant running; latest prior run 20261201-195238 closed.
- Harness md5s match the verified set (runs 35–38); checkout `2c69befd`; utterances unchanged (fingerprint `aa5a36eb5f5a`, reused).

## 2. Run — launched 02:59:17 IST (21:29:17 UTC)

- Room: `friday-frd005-20261201-212916`; agent `AJ_qdht5q7ud7De` joined 21:29:59 UTC.
- `run_acceptance.sh` PID 319823; participant PID 319836; run dir `/tmp/frd005/runs/20261201-212916`; launch log `/tmp/frd005/p22140-launch.log`.
- Launch call hit a bridge service restart mid-flight — launch verified applied, NOT re-launched (no duplicate run).
- Session closed 03:10:49 IST (`status.json` updated_at `2026-12-01T21:40:49+0000`, state `closed`, "owner left; session closed").
- Provider: `gemini-realtime:gemini-3.8-live` (PASS); voice Aoede; language en-IN; battery v1.

## 3. Results — per-probe latency + pass/fail (`results.json` / `results.md`, first-hand)

**Overall: UNVERIFIED** — 5 of 7 turns PASS, 2 content UNVERIFIED (answers arrived out of order; alignment DEGRADED). Latency PASS on every turn including greeting. Provider PASS.

| # | Turn | Silence gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|-----------------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.71 | 8.0 | — | "Hello! I am FRIDAY, here and ready to assist you whenever you need. Please, go ahead. నమస్కారం, మీరు ఏమి చేయాలనుకుంటున్నారు?" | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current Stratex balance is 10,418.22, with 29 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | (none in window) | UNVERIFIED |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (none in window) | UNVERIFIED |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Feel free to reach out whenever you need further assistance." | PASS |

Content detail per turn (`results.json`): delegation_stratex "figures + Stratex terms present"; context_followup "counts match (87)"; memory_recall "'teal' present"; goodbye "reply present"; clock_tokyo and memory_remember "no answer inside this turn's journal window; answers arrived out of order".

## 4. Why not a clean PASS

- `clock_tokyo`: latency=PASS, content=UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order).
- `memory_remember`: latency=PASS, content=UNVERIFIED (same).
- `journal_order_answers` holds 5 answers (greeting, Stratex delegation, followup, teal recall, goodbye); the Tokyo-time answer and the remember acknowledgement are absent from their windows. The recall turn still answered "teal" correctly, so the memory itself registered.

## 5. Post-run health (re-verified ~03:25 IST, first-hand)

- `:10000/health` 200 (0.80 s); voice `:8081/health` 200 (0.001 s); FRIDAY.service, FRIDAY-Voice.service, Inference.service all active.
- Run processes exited; run dir complete: `results.json`, `results.md`, `status.json`, `friday-frd005-20261201-212916_timeline.json`, `journal.txt`, agent wav 66,108,524 B.

## 6. Checkpoint status

- **Checkpoint 1 FILED:** run 40 executed in a verified calm window; results filed here as measured (overall UNVERIFIED). Paired verdict owed after filing. No re-run launched: the harness verdict stands as the run result; a re-run, if any, is the verifier/coordinator's call.
- P10-04 / P10-05 / P10-06 cp1s MERGED stand; all cp2 legs owner-gated/parked.
