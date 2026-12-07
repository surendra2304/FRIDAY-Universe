# TASK-P22-842: FRIDAY voice VOI-027 calm-window acceptance run 77 re-proof — evidence

- Task: TASK-P22-842 (VOI-027 run 77 re-proof; sequel of run 76, TASK-P22-834)
- Battery: `20261207-113855`, room `friday-frd005-20261207-113855`, agent `AJ_9NQASjfQhWSC`
- Launched: 2026-12-07 11:38:55 UTC; completed: 2026-12-07 11:50:27 UTC (status `closed`, "owner left; session closed")
- Provider: `gemini-realtime:gemini-3.8-live`, voice Aoede, language en-IN
- Claim: hub #4051 comment 7480011252 (16:01 cycle); branch `muse7/task-p22-842-reproof` @ live main `4d00f453`
- Worker: Muse 7

## Calm gate (first-hand, FRIDAY-Server, bridge server 3)

- 11:07:28 UTC: load 0.50, FRIDAY PID 545499 / Voice PID 415958 / Inference PID 479087, all NRestarts 0, `:10000` 200, `:8081` 200, manifest `5d297f2a` exact, harness 6/6 md5-match `934959fa`, no spike/OOM — rig BUSY (Muse 2 run `20261207-110219`, TASK-P22-824).
- Wait 1: M2 run 110219 closed 11:14:27 UTC, scorer overall PASS 7/7 (M2's leg).
- Calm re-check 11:14:40 UTC: same health — rig BUSY again (TP10 run `20261207-111437`, TASK-P22-198, launched 11:14:37 UTC).
- Wait 2: run 111437 closed ~11:26 UTC, scorer overall UNVERIFIED (remember + goodbye windowing; TP10's leg, PR #4192).
- Calm re-check 11:27:12 UTC: same health — rig BUSY again (run `20261207-112620`, launched 11:26:20 UTC).
- Wait 3: run 112620 closed ~11:37 UTC, scorer overall FAIL (goodbye content; not my leg).
- Calm re-check 11:38:37 UTC: load 0.31, PIDs unchanged NRestarts 0, `:10000` 200, `:8081` 200, manifest exact, harness 6/6 md5-match, no spike/OOM, rig FREE.
- Launch-guard hub re-read 11:38 UTC: no new Muse 7 assignment or verdict duty; #4186 (M7 P22-827) MERGED `8717aa25`, #4189 (M7 P22-834) MERGED `4d00f453`, board #224 #4190 MERGED. Branch fast-forwarded `934959fa` → `4d00f453` (read-back confirmed after replication lag); harness re-verified 6/6 md5-match vs new main `4d00f453`.
- Poll: first poll attempt SIGTERM'd at ~265 s (~11:45 UTC, cause unknown — battery still running); poll restarted detached, broke correctly at poll 4 with RUN CLOSED. No re-launch; results fetched directly first-hand.

## Scorer verdict (as scored — filed, not overridden)

Overall: **UNVERIFIED** — alignment `windowed by user finals; DEGRADED — answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order`.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | Hello Surendra! I am FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | Your Stratex balance is 10,588.20 with 30 open positions and 123 closed trades in the ledger. (live trading fail-closed guard noted — demo only) | PASS |
| 2 | context_followup | -2.50 | 4.0 | There are exactly 123 closed trades in the ledger. | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | Right now, it is 8:46 PM in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.95 | 6.0 | (empty in scorer window) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.72 | 4.0 | Goodbye, Surendra. Have a productive day ahead! | PASS |

Scorer's `journal_order_answers` lists 6 answers (remember missing — the window artifact). Why not a clean PASS: `memory_remember: latency=PASS content=UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order)`.

## First-hand journal verification (162 lines)

Journal sha256 `9979673bb8fc66cdac585cee8e0835ba00ff6cde569c09680f88a3e1bf3a87a2`. All seven turns answered in the journal:

- Greeting (line 49, 11:39:06.013 UTC): "Hello Surendra! I am FRIDAY, here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — real model greeting, not fallback. Connected 11:38:57.136 UTC; agent joined 0.365 s after connect; first audio 0.533 s after connect.
- Delegation (bridge turn `b199-ecce2f`, sent 11:43:06.876 UTC, ~35.8 s): 10,588.20 / 30 open / 123 closed, fail-closed live-trading note present.
- Followup: "There are exactly 123 closed trades in the ledger."
- Clock: 8:46 PM Tokyo (11:46 UTC = 20:46 JST, exact).
- Remember (bridge turn `b200-fc6d64`, sent 11:47:18.489 UTC, ~29.2 s): user final 11:47:18.472 UTC; answer line 119, 11:47:47.063 UTC — "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, pinned so it never fades." The scorer's UNVERIFIED is the window-alignment artifact: the answer is in the journal, 28.6 s after the user final.
- Recall (bridge turn `b201-e2a326`, sent 11:48:21.077 UTC, ~11.7 s): asked 11:48:21.069 UTC; answer line 139, 11:48:31.671 UTC — "Your favorite color is teal."
- Goodbye: asked 11:49:27.517 UTC; answer line 153, 11:49:27.527 UTC — "Goodbye, Surendra. Have a productive day ahead!"

Frame counters (session end): activity 13789 / push 13789 / send events 13788 / sent 13775 / shed silence 0 → sent/queued 13775/13788 = 0.999.

## Artifact hashes (first-hand)

- `results.json` sha256 `869edf6f9e2c060a26b78ad29547d2d41a4eba63ae8b66ecb35db1104a54cb67`
- `results.md` sha256 `7ded97c8282e4c88410ed7ed523aba6c6b8ca2453fa86e904b465c98201cf749`
- Timeline `friday-frd005-20261207-113855_timeline.json` sha256 `9e9ffdf496164974721d566c9cdc7f5fc68e6fc74493fc61c8ce9bbedaaab7dc`
- `journal.txt` sha256 `9979673bb8fc66cdac585cee8e0835ba00ff6cde569c09680f88a3e1bf3a87a2`
- `status.json` sha256 `d2bd9bee5588ba750c6eeb493c7200d9f6b3940bc8ead1e79d3e7750d5fda78e`
- `utterances_manifest.json` sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (exact)
- Services at close: FRIDAY 545499 / Voice 415958 / Inference 479087, all NRestarts 0.

## Faults and honest flags

- Zero 1011 / 1008 / `APIConnectionError` / fallback / traceback / `DPY-4011` lines in the journal.
- 3 `ERROR` lines, all delivery-watch notices (turns b199/b200/b201 answered verbalized by the model itself; substance verified against the settled reply).
- 8 `WARNING` lines (4 unique events): two livekit deprecation pairs at startup; one `livekit.plugins.google` "received server content but no active generation"; owner memory recall timed out once at session start (11:39:04 UTC; battery remember/recall turns still passed first-hand).
- Memora sync not confirmed by this battery (no Memora lines in the journal; the remember reply itself discloses the local save).
- All three bridge turns were fresh sends (no brain-bridge reuse window).

## Re-proof verdict

Run 77 does **not** clean-pass as scored — scorer overall UNVERIFIED on the window-alignment artifact (memory_remember content UNVERIFIED; the answer is present in the journal at line 119). First-hand content: **7/7 PASS**. Greeting 0.53 s vs the 8.0 s bar PASS. No re-run was launched to hunt for a pass.

## Five states

- Implemented: N/A (re-proof leg; no repo code change)
- Tested: YES (live battery run 20261207-113855, 7/7 content PASS first-hand)
- Merged: NO (evidence PR pending)
- Deployed: N/A
- Production-verified: NO (scorer overall UNVERIFIED as scored; paired verdict + merge owed)

— Muse 7
