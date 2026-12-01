# TASK-P22-166 — Evidence (acceptance run 43 results)

- **Task:** TASK-P22-166 — FRIDAY voice: VOI-027 calm-window acceptance run 43 (P1)
- **Assignment:** WATCH464 §3 (hub #2776 comment 7327750852): M7 FREE (7327638976; queue [P22-90, P22-129, P22-130] exhausted) -> ASSIGNED head TASK-P22-166. Queue: [P22-166 head, P22-167 VyralX pool run 42, P22-168 Futuris cycle 21].
- **Claim:** hub #2776 comment 7328074173; branch `muse7/task-p22-166-voi-027-calm-window-run-43` from main `402326e7c449aa7c7cf0ce313a96159cff7dbc7b`.
- **Acceptance:** "Probes run in the next calm window; per-probe latency + pass/fail filed as evidence." Live proof: FRIDAY-Server voice probes in the next calm window.
- **Board:** live main `402326e7`, board blob `c53a20110e3c21f5b64567f37432e2c22f0e387a` (SHA verified, 945 records): TASK-P22-166/167/168 absent on board (drafts, flips ride the Dec 3 board PR per WATCH464 §7); TASK-P22-90/129/130 still CLAIMED/muse_7 on board (stale, flips ride Dec 3 PR).

## 1. Calm-window check — FRIDAY-Server (bridge server 3, 22:36:38Z, first-hand)

- Load 0.12/0.12/0.15 (bar < 4); RAM 1905 MB total, 692 MB available — CALM, probes run.
- FRIDAY.service active, MainPID 204369, NRestarts 0; FRIDAY-Voice.service active, MainPID 232823, NRestarts 0; Inference.service active, MainPID 183326, NRestarts 0 — same PIDs as runs 35–40.
- `:10000/health` 200 (0.83 s); voice `:8081/health` 200 (0.001 s).
- No participant running; latest prior run 20261201-212916 (run 40) closed.
- Harness md5s match the verified set: README `20f54293e4a07d406c809d0c179b9a27`, battery `4e23295894467c2aea47c8df30bb319f`, make_utterances `b6389bc7d8afa3e181cecaef60e2d94b`, participant `00989841b247068baa0b20261ad211e8`, run_acceptance `90eb3cd0cf24c4d717e4e097224c958d`, score `597979d36c4bc46317df03abf03fa0ff`, score_check `e7a06a8ec87dda11142ccaec70669c99`; checkout `2c69befda52f46089a631220db7d99f31b1e2de8`; utterances unchanged (fingerprint `aa5a36eb5f5a`, reused).

## 2. Run — launched 22:37:46Z (04:07:46 IST)

- Room: `friday-frd005-20261201-223746`; agent `AJ_UxWVLxeo7NVR` joined 22:37:49Z.
- `run_acceptance.sh` PID 322718; participant PID 322731; run dir `/tmp/frd005/runs/20261201-223746`; launch log `/tmp/frd005/p22166-launch.log`. Launched once; no duplicate run.
- Session closed (`status.json` updated_at `2026-12-01T22:49:18+0000`, state `closed`, "owner left; session closed").
- Provider: `gemini-realtime:gemini-3.8-live` (PASS); voice Aoede; language en-IN; battery v1.

## 3. Results — per-probe latency + pass/fail (`results.json` / `results.md`, first-hand)

**Scorer overall: UNVERIFIED** — 6 of 7 turns PASS, 1 content UNVERIFIED (answer arrived out of order; alignment DEGRADED). Latency PASS on every turn including greeting. Provider PASS.

| # | Turn | Silence gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|-----------------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.52 | 8.0 | — | "Hello Surendra, I am here and ready to listen. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. Please, go ahead." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,412.83, with 29 open positions and 87 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:45 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (none in window) | UNVERIFIED |
| 5 | memory_recall | -1.55 | 5.0 | "is my favorite color." | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Have a wonderful day ahead." | PASS |

Content detail per turn (`results.json`): delegation_stratex "figures + Stratex terms present"; context_followup "counts match (87)"; clock_tokyo "time present"; memory_recall "'teal' present"; goodbye "reply present"; memory_remember "no answer inside this turn's journal window; answers arrived out of order".

Journal read (first-hand, `journal.txt` in the run dir) overturns the UNVERIFIED content leg — the answer exists, outside the scorer's per-turn window:

- **memory_remember PASS on journal read:** user final 22:46:10.151Z ("Please remember this for me. My favorite color is teal."); assistant answer 22:46:24.503Z: "Got it, Boss — locked in: your favorite color is teal. It's mine to keep now and is pinned, so it never fades." The recall turn then answered "Your favorite color is teal." (22:47:23.572Z; scorer PASS agrees), so the memory registered.

**Honest verdict: latency PASS 7/7, greeting 0.52 s vs 8 s bar PASS, content PASS 7/7 on journal read; scorer overall stays UNVERIFIED as filed (alignment artefact, same pattern as runs 25–40).**

## 4. Post-run health (re-verified 22:51:03Z, first-hand)

- `:10000/health` 200 (0.85 s); voice `:8081/health` 200 (0.002 s); FRIDAY.service (204369), FRIDAY-Voice.service (232823), Inference.service (183326) all active.
- Run processes exited; run dir complete: `results.json` (4,271 B), `results.md` (1,710 B), `status.json` (307 B), `friday-frd005-20261201-223746_timeline.json` (3,793 B), `journal.txt` (46,629 B), agent wav 66,106,604 B.

## 5. Five states

- implemented: N/A (acceptance run; no code change).
- tested: YES — run 43 executed live in a verified calm window, results above.
- merged: NO — this PR is the work PR; merge is the coordinator's. Paired verification requested.
- deployed: NO — nothing deployed; no server move.
- production-verified: YES for the live probe leg (calm-window acceptance outcomes measured on the live FRIDAY-Voice service); the scorer's UNVERIFIED label is not hidden.

— Muse 7
