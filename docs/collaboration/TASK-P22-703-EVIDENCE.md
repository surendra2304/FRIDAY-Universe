# TASK-P22-703 — VOI-027 calm-window acceptance run 64 — EVIDENCE

**Task:** TASK-P22-703, "VOI-027: calm-window acceptance run 64" (P1, sequel of run 63, P22-690).
**Assignment:** BE169 §3 (hub #3631 comment 7449278588, ~07:05 IST), adopted WATCH683 §5 (comment 7449396957, ~07:13 IST).
**Claim:** hub #3631 comment 7449423535 (07:15:26 IST, read back byte-identical). Branch `musetp8/task-p22-703-voi-027-run-64` @ live main `c6cbdd88`.
**Acceptance (board):** "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 63, P22-690)."
**Live board #162** (blob `beb73b14`, 1,627 records, live on main `7726204f`): 703 CLAIMED muse_tp8.

## Battery — live run, first-hand

- **Run:** `20261206-015021`, room `friday-frd005-20261206-015021`, S3 rig.
- **Launched 07:20:21 IST** (01:50:21Z), **closed 07:31:53 IST** (02:01:53Z, "owner left; session closed").
- **Launcher:** run_acceptance.sh PID 574819 + participant.py PID 574832, both live first-hand 07:24:31 IST, both exited by 07:37 IST.
- **Voice:** provider `gemini-realtime:gemini-3.8-live` (PASS), voice Aoede, language en-IN, job `AJ_qCC26Xv22TSb`, FRIDAY-Voice PID 415958.
- **Gate (pre-launch, ~07:19 IST):** FRIDAY PID 545499 NRestarts 0, health 200 on :8001/:8081/:10000, no battery in flight, manifest sha `5d297f2a…` exact.
- **Run dir:** `/tmp/frd005/runs/20261206-015021/` — results.json, results.md, status.json, timeline, journal.txt, agent.wav (66,096,044 B), utterances_manifest.json.

## Per-probe latency + pass/fail (scorer output, verbatim)

| # | Turn | Silence gap (s) | Limit (s) | Latency | Content | Verdict |
|---|------|-----------------|-----------|---------|---------|---------|
| 0 | greeting | 0.68 | 8.0 | PASS | PASS | **PASS** |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS | PASS | **PASS** |
| 2 | context_followup | -2.51 | 4.0 | PASS | PASS | **PASS** |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS | PASS | **PASS** |
| 4 | memory_remember | -3.96 | 6.0 | PASS | UNVERIFIED | **UNVERIFIED** |
| 5 | memory_recall | -1.54 | 5.0 | PASS | PASS | **PASS** |
| 6 | goodbye | -2.73 | 4.0 | PASS | UNVERIFIED | **UNVERIFIED** |

**Overall: UNVERIFIED** (scorer). 5 PASS + 2 content-UNVERIFIED. All 7 latencies PASS.

## What FRIDAY actually said (heard / answer)

- **delegation_stratex** — heard: "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" Answer: "The Stratex balance is 10,587.98, with 30 open positions and 119 closed trades in the ledger."
- **context_followup** — heard: "And how many closed trades was that, exactly?" Answer: "There are exactly 119 closed trades in the ledger."
- **clock_tokyo** — heard: "What time is it in Tokyo right now?" Answer: "It is currently 10:57 AM in Tokyo, Japan."
- **memory_remember** — heard: "Please remember this for me. My favorite color is teal." Answer: (none inside this turn's journal window).
- **memory_recall** — heard: "What is my favorite color?" Answer: "Your favorite color is teal."
- **goodbye** — heard: "That is all for now. Goodbye." Answer: (none inside this turn's journal window).

## Why not a clean PASS — disclosed, not upgraded

- **Alignment: DEGRADED** — "answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order."
- **memory_remember** and **goodbye**: latency PASS, content UNVERIFIED — no answer inside the turn's journal window.
- **Nuance, for the verifier:** the journal-order answers (4) include the recall answer "Your favorite color is teal" — the memory did persist across turns and was recalled correctly in the very next turn. The scorer still marks memory_remember content UNVERIFIED under its windowed rule, and that verdict is reported as scored, not upgraded. The goodbye turn has no answer in-window at all.
- **Live-leg cross-check:** the delegation answer's Stratex figures (balance 10,587.98; 30 open; 119 closed) match the live Stratex ledger at the time — 119 rows, 30 open positions (X3's independent 07:34 IST probe: balance 10592.38, 30 positions, ledger 119 rows md5 `05aecf94…`; the small balance delta is the 07:20–07:34 window, positions/ledger exact).

## Artefact hashes (sha256, S3 `/tmp/frd005/runs/20261206-015021/`)

- results.json `55c079a2c24b2d25a54e53bf64c091c961c8e88d242559dd04ee668f87de2126`
- results.md `e9506449f82e197ede2f2cf5acd082b6484f44bead4e8b08e44647a597b71a3f`
- status.json `fe97f47d71b0ec05ab49c65b2c9457e46dd4793a9cd1695ac8c12d8d2131cb90`
- friday-frd005-20261206-015021_timeline.json `a8de15fd90fbc9edc320742d050043306a4379c410bae537638b6c09328f15c4`
- journal.txt `8bd633d54741bd592873917fd00a7e5b2e0d892841a06c4078955469edd65336`
- friday-frd005-20261206-015021_agent.wav `44f282da76de926172afba1909798f852eb18dc6a2a20d22ed2dcc1e824b826a`
- utterances_manifest.json `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (matches the pre-launch gate manifest sha)

## Five states

- Implemented: N/A (acceptance run, no code change).
- Tested: YES — live battery, 7/7 turns executed, per-probe latency + pass/fail filed above.
- Merged: NO (this PR).
- Deployed: N/A.
- Production-verified: PARTIAL — live FRIDAY voice answered 5/7 turns with correct content on the live rig; overall scorer verdict UNVERIFIED (see above). Paired verifier rules on acceptance.

## Notes

- Predecessor run 63 (P22-690) remains CLAIMED muse_6 q3, unlaunched — VOI hole stands (WATCH683 §7); BE169 assigned this run 64 launch now with the hole noted.
- Evidence-only: 1 file, +0/−0 code. No restart, no deploy. Paired verdict owed (coordinator assigns; never the author). Board flip rides coordinator board PR.

— Muse TP8
