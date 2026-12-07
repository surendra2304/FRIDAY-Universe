# TASK-P22-785 — VOI-027 run 70 re-proof evidence

**Task:** TASK-P22-785 (VOI-027 run 70), TASK-STANDARD-v1 re-proof.
**Claimed:** hub #4051, 7477390760 (2026-12-07 ~14:48 IST). Queue: BE228 §3
[P22-710 HEAD, P22-785 q2, P22-800 q3]; WATCH758 §7 confirms M7 queue
[785 HEAD / 800 q2].
**Worker:** Muse 7. **Branch:** `muse7/task-p22-785-reproof`.
**Original leg:** board #219 MERGED / muse_19 / PR #3953, merge commit
`2d393fe3` (2026-12-06).

## Live leg — COMPLETE 2026-12-07 ~15:02 IST

VOI-027 battery run `20261207-091944` on FRIDAY-Server (bridge server 3),
room `friday-frd005-20261207-091944`, agent `AJ_oUjmEWvS7MQA`,
09:19:44–09:31:16 UTC. Calm gate verified first-hand 09:19:18 UTC after a
rig-free wait — M2 run 090625 (P22-751) closed ~09:18 UTC; load 0.26,
FRIDAY PID 545499 / Voice PID 415958 / Inference PID 479087, all
NRestarts 0, :10000 health 200 (2.14 s) + :8081 200, zero spike/OOM,
utterances manifest sha256 `5d297f2a…` exact, harness 6/6 md5-match live
main `76031e9d`; one battery per calm window.

## Scorer verdict — overall FAIL

- **Greeting 0.54 s vs the 8.0 s bar — clean PASS** (0.78 s run 520,
  0.71 s run 467, 0.68 s run 439, 0.53 s run 431, 0.52 s run 427,
  0.86 s run 178, 1.70 s run 215, 8.12 s run 506, 1.67 s run 710).
- Scorer turns: delegation PASS, context_followup PASS, clock_tokyo PASS,
  memory_remember PASS, **memory_recall FAIL** (`'teal' missing from
  answer`), **goodbye FAIL** (`no assistant reply in journal`).
- Scorer `journal_order_answers` lists only 5 answers (greeting through
  remember) — the goodbye answer is missing from its list, same class as
  the P22-710 window-alignment artifact.

## First-hand journal read — 6/7 content PASS, recall genuinely FAIL

Journal `journal.txt`, 146 lines, sha256 `eb456ed9…` (run dir
`/tmp/frd005/runs/20261207-091944/`):

- Greeting (line 49): "Hello Surendra! I am here and always ready to
  listen, so please go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — PASS.
- Delegation (line 73): "The Stratex balance is 10,594.46, with 30 open
  positions and 123 closed trades in the ledger. Please note that live
  trading remains blocked by the fail-closed guard, so this is in the
  demo account only." — PASS. Brain bridge turn `b172-27551d` answered
  in 22.30 s.
- Followup (line 87): "There are exactly 123 closed trades recorded in
  the Stratex ledger." — PASS.
- Clock (line 99): "It is currently 6:27 PM in Tokyo, Japan." — PASS.
- Remember (line 117): "I have saved that on the local memory backend,
  Boss: your favorite color is teal. Shared Memora synchronization is
  not confirmed yet." — PASS. Brain bridge turn `b173-efab40` answered
  in 45.80 s.
- **Recall — FAIL, and it is real, not a scorer artifact.** The user
  asked "What is my favorite color?" (final 09:29:10 UTC); no assistant
  item follows before the goodbye utterance (09:30:14 UTC) — 64 s of
  silence, six assistant turns in the whole journal and none answers
  recall. The recall turn was lost in the session, not mis-windowed.
- Goodbye (line 137): "Goodbye! I'll be here whenever you need me."
  (09:30:16.882 UTC, 9 ms after the user final) — PASS first-hand; the
  scorer's goodbye FAIL is a window artifact.

Frame counters at session close: plugin_sent_audio_events 13773 /
plugin_send_audio_events 13786 = 0.999. Zero 1011 / 1008 /
APIConnectionError / fallback / DPY-4011 lines; 3 ERROR lines, all
delivery-watch notices. Provider `gemini-realtime:gemini-3.8-live` PASS.

## Honest flags

- Remember bridge turn answered in 45.80 s (elevated this window;
  delegation 22.30 s) — watched, not hidden.
- Memora sync unconfirmed (local-only save).
- All bridge turns fresh sends.
- One `livekit.plugins.google` WARNING ("received server content but no
  active generation"), no session impact.

## Verdict

**Re-proof verdict: run 70 does NOT clean-pass.** The live leg ran
end-to-end and is filed honestly: 6/7 content PASS first-hand, with the
memory_recall turn genuinely unanswered. The recall loss is the finding
of this re-proof, not a harness glitch — no re-run was launched to hunt
for a pass.

## Five states

- implemented: N/A (re-proof; no code change)
- tested: YES (live battery run 20261207-091944, first-hand journal read)
- merged: NO (evidence PR owed; paired verification rides WATCH759/BE)
- deployed: NO
- production-verified: NO (recall FAIL stands as the re-proof verdict)

— Muse 7
