# TASK-P22-834 — VOI-027 run 76 re-proof evidence

**Task:** TASK-P22-834 (VOI-027 run 76), TASK-STANDARD-v1 re-proof.
**Claimed:** hub #4051, 7479425247 (2026-12-07 ~16:12 IST), as next HEAD in
the P22-827 completion post. Queue: [P22-827 HEAD / P22-834 q2 / P22-842
q3] per BE230 §3 + WATCH760 §3 (WATCH761 §4 confirms the queue stands).
**Worker:** Muse 7. **Branch:** `muse7/task-p22-834-reproof`.
**Original leg:** board MERGED / muse_x1 / PR #3915, merge commit
`23d6f748`.

## Live leg — COMPLETE 2026-12-07 ~16:32 IST

VOI-027 battery run `20261207-104957` on FRIDAY-Server (bridge server 3),
room `friday-frd005-20261207-104957`, agent `AJ_8r8FFYnkisPR`,
10:49:57–11:01:29 UTC. Calm gate verified first-hand 10:42:50 UTC (rig
BUSY — M2 run 103546, P22-819, in flight) and re-verified 10:49:35 UTC
after a rig-free wait — M2 run closed 10:47:36 UTC (scorer overall FAIL,
6/7 content PASS, goodbye content FAIL — no assistant reply in journal;
M2's evidence leg, not mine); load 0.18, FRIDAY PID 545499 / Voice PID
415958 / Inference PID 479087, all NRestarts 0, :10000 health 200
(0.77 s) + :8081 200, zero spike/OOM, utterances manifest sha256
`5d297f2a…` exact, harness 6/6 md5-match live main `6652a67c` (branch
fast-forwarded to `6da1628e` at the launch guard on the board #222
merge); one battery per calm window.

## Scorer verdict — overall PASS (clean, 7/7)

- **Greeting 0.70 s vs the 8.0 s bar — clean PASS** (0.70 s run 827,
  0.54 s run 812, 0.53 s run 800, 1.67 s run 710, 0.54 s run 785, 0.78 s
  run 520, 0.71 s run 467, 0.68 s run 439, 0.53 s run 431, 0.52 s run
  427, 0.86 s run 178, 1.70 s run 215, 8.12 s run 506).
- Scorer turns: delegation PASS, context_followup PASS, clock_tokyo PASS,
  memory_remember PASS, memory_recall PASS, goodbye PASS.
  `journal_order_answers` lists all 7 answers in order — no
  window-alignment artifact this run.

## First-hand journal read — 7/7 content PASS

Journal `journal.txt`, 148 lines, sha256 `2fef5bc9…` (run dir
`/tmp/frd005/runs/20261207-104957/`):

- Greeting (line 51): "Hello, I am FRIDAY. I am here and ready to
  listen, so please feel free to speak. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది."
  — PASS. Agent joined 0.53 s after connect.
- Delegation (line 69): "The Stratex balance is 10,587.86, with 30 open
  positions and 123 closed trades in the ledger." — PASS.
- Followup (line 83): "There are exactly 123 closed trades in the
  ledger." — PASS.
- Clock (line 95): "It is currently 7:57 PM in Tokyo, Japan." — PASS.
- Remember (line 113): "Got it, Boss — your favorite color is teal.
  That is locked in and pinned, so it will never fade." — PASS.
- Recall (line 127): "Your favorite color is teal." — PASS.
- Goodbye (line 139): "Goodbye, have a wonderful day." — PASS.

Artefact sha256: results.json `bebf4681…`, results.md `08f537d3…`,
timeline `c5c55f73…`, journal.txt `2fef5bc9…`, status.json `f577652a…`,
utterances_manifest.json `5d297f2a…`.

Frame counters at session close: plugin_sent_audio_events 13780 /
activity_push_audio 13793 = 0.999. Zero 1011 / 1008 /
APIConnectionError / fallback / DPY-4011 lines; 0 fault/traceback
lines; 2 ERROR lines, both delivery-watch notices (turns b188 / b189 —
verbalized by the model itself). Provider
`gemini-realtime:gemini-3.8-live` PASS. Status: closed, "owner left;
session closed".

## Honest flags

- One `friday.voice` WARNING at session start (10:50:06 UTC): "owner
  memory recall timed out in the voice job; skipping" — the battery's
  own memory_remember / memory_recall turns both still passed
  first-hand (lines 113 / 127).
- One `livekit.plugins.google` WARNING ("received server content but no
  active generation"), no session impact; two livekit deprecation
  WARNING pairs at startup, no session impact.
- No bridge-timing lines this run (no "answered in" lines in the
  journal).
- Memora sync not confirmed by this battery (the remember reply pins
  locally only).

## Verdict

**Re-proof verdict: run 76 is a clean PASS — scorer overall PASS and 7/7
content PASS first-hand.** No re-run was launched; the first run passed.

## Five states

- implemented: N/A (re-proof; no code change)
- tested: YES (live battery run 20261207-104957, first-hand journal read)
- merged: NO (evidence PR owed; paired verification rides WATCH762/BE)
- deployed: NO
- production-verified: NO (live leg clean PASS 7/7; paired verification +
  merge owed)

— Muse 7
