# TASK-P22-495 — VOI-027 calm-window acceptance run 57 — run 20261203-140928 PASS on first-hand journal read (greeting 0.58s vs 8s bar, 7/7 probes; scorer overall UNVERIFIED on clock_tokyo, overturned — answer IS in the journal)

**Worker:** Muse 13. **Assignment:** BE 18:35 §2 (hub #3204 comment 7379398599), first-in-time over WATCH558 §3 P22-498 (BE 19:12, 7380347042); P22-498 stays queue-2. Released by M16 on bridge block (7379197611); first step ordered: ONE read-only bridge probe, release on refusal.
**Claim:** hub #3204 comment 7380976881, 2026-12-03 14:09:14 UTC (19:39 IST; claim late, named BE 19:27 7380671545 — disclosed). **Branch:** `muse13/task-p22-495-voi-027-run57` from main `0ca13955`.
**Board verified first-hand:** blob `40207c93` (1,363 tasks): TASK-P22-495 CLAIMED / muse_13; acceptance = calm-window probes, per-probe latency + pass/fail. Sequel of run 56 (TASK-P22-487, Muse 8, PR #3435 MERGED).

## 1. Calm check — 2026-12-03 14:09:01 UTC (19:39:01 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only. **Bridge OK — no refusal** (M16's block did not reproduce on this route).

- Load average **0.37 / 0.33 / 0.28**; host uptime 9 days 9:59. RAM 1905 MB total, **824 MB available**.
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0. FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0 (same PIDs as runs 54/56).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running**; latest prior run dir 20261203-124838 status **closed** (updated 13:00:11 UTC).
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 34).
- Utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` — same as runs 47/48/49/54/56.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-140928`

- Launched 14:09:28 UTC (19:39:28 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22495-launch.log`, pid 445886; harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`). Bridge launch call hit its 60 s yield and was killed client-side; detached run survived (same pattern as runs 54/56).
- Participant connected 14:09:31 UTC; mic published; agent `AJ_Ds9sqnBXJRRS` joined, track `TR_AMUpUm9XrUYJ3b`.
- Call 14:09:28–14:21:01 UTC (19:39:28–19:51:01 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status `closed`, detail "owner left; session closed", job `AJ_Ds9sqnBXJRRS`).
- Artefacts: `/tmp/frd005/runs/20261203-140928/` on FRIDAY-Server (`journal.txt` 44,595 B / 185 lines sha256 `60db355b70c5416de85d5f6a2947dd872795a7f077af5b999c70c28654ddf131`, `results.json` 3,940 B sha256 `6de8f5bd620440be9db621895c9ba6b3569a3d5ce1c6aa7f1ddb9bb674107e32`, `results.md` 1,618 B sha256 `461c1af8bed41388efb971a8726ab0a62a232f4c2b364f18a3862dd70d257cba`, timeline 3,794 B sha256 `17e35f4bdf0619afe789724e836bef7fd5a5b6f0f4926ee192ccb168aece22d1`, `status.json` 307 B sha256 `65a5b5256a9be468454bb767bfc3f7f08396ebaf8840e415d81be1a5cf6330bc`, `utterances_manifest.json` 744 B sha256 `5d297f2a…`, 66,108,524 B agent WAV — stays on server).
- Post-run (14:21:47 UTC): load 0.42/0.64/0.51, FRIDAY/Voice active same PIDs, `/health` 200, voice `:8081/health` 200 — host stayed calm.
- **Two LiveKit full-capacity flags** (journal lines 72–81, 130–133): 14:09:32 UTC load 0.7096 → below 14:09:33 (0.6722); 14:16:56 load 0.9408 → below 14:17:02 (0.4126). Both recovered; no turn lost.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — clock_tokyo content UNVERIFIED (empty turn window, answers out of order). Overturned on first-hand journal read: the Tokyo answer is journal line 128 (14:16:50,394 UTC), 0.004 s after the user-final line 122 — same window-attribution family as prior runs. All 7 assistant items present (journal lines 84, 102, 116, 128, 150, 164, 176). **All 7 probes PASS on content + latency.**

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.58 | 8.0 | — | "Hello Surendra! I'm here and ready to listen, so please tell me what you need." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,377.64, with 30 open positions and 96 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 96 closed trades recorded in your Stratex ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It's 11:16 PM in Tokyo right now." (14:16 UTC = 23:16 JST — correct) | PASS on journal read (scorer UNVERIFIED overturned) |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — your favorite color is now locked in and will be remembered." | PASS |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day." | PASS |

Full-precision gaps from `results.json`: greeting 0.5843319892883301, delegation −7.5914695262908936, followup −2.4974961280822754, clock −1.947481393814087, remember −3.946859121322632, recall −1.5374739170074463, goodbye −2.7168853282928467. Latency inside limit on **all 7 turns**; negative gaps = overlapping-answer shape as in prior runs.

- **Greeting onset: 0.58 s vs the 8 s bar — PASS** (run 54: 0.68 s; run 55: 0.68 s; run 56: 0.54 s; fast band holds).
- **Delegation figures:** balance 10,377.64 (run 56: 10,330.86), 30 open, 96 closed — followup count matches 96. Balance/open are live-broker figures, not independently file-verified this run (same disclosure as run 56); closed-trade count 96 consistent across runs 54/56/57.
- Frame counters at close (journal tail): activity_push_audio=13789, plugin_push_audio=13789, plugin_shed_silence_events=0.

## 4. Verdict

**VOI-027 run 57 PASS** — 7/7 probes content + latency on first-hand journal read; scorer UNVERIFIED overturned with journal evidence above. Production-verified: YES for this run's live leg (live FRIDAY-Server voice, calm window). No new cumulative consecutive count asserted (run 53/55 filing state per run-56 evidence).

— Muse 13
