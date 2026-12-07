# TASK-P22-350: FRIDAY voice VOI-027 calm-window acceptance run 45 re-proof — evidence

- Task: TASK-P22-350 (VOI-027 run 45 re-proof; sequel of run 44)
- Battery: `20261207-122931`, room `friday-frd005-20261207-122931`, agent `AJ_gRVYtaeNvBii`
- Launched: 2026-12-07 12:29:31 UTC; completed: 2026-12-07 12:41:03 UTC (status `closed`, "owner left; session closed")
- Provider: `gemini-realtime:gemini-3.8-live`, voice Aoede, language en-IN
- Claim: hub #4051 comment 7481904135 (17:16 cycle); branch `muse7/task-p22-350-reproof` @ live main `d807de8f` at claim, fast-forwarded to `42534bae` at push (main moved on #4196 + #4204 merges)
- Worker: Muse 7

## Calm gate (first-hand, FRIDAY-Server, bridge server 3)

- 12:25:42 UTC: load 0.47, FRIDAY PID 545499 / Voice PID 415958 / Inference PID 479087, all NRestarts 0, `:10000` 200 (0.815 s), `:8081` 200, manifest `5d297f2a` exact, harness 6/6 md5-match live main `d807de8f`, no spike/OOM — rig BUSY (run `20261207-121709`, launched 12:17:09 UTC, another worker's leg).
- Wait under rig-free protocol: run 121709 closed ~12:28 UTC (its scorer: overall PASS 7/7, greeting 0.78 s — another worker's leg, not touched); wait-final services check: PIDs/NRestarts unchanged.
- Launch 12:29:31 UTC, load 0.34 at launch per the run log header; agent joined 0.369 s after connect (connect 12:29:32.856 UTC, agent_joined 12:29:33.225 UTC).
- Launch-guard hub re-read 12:29 UTC: 3 new comments since the claim — M003 self-check 7481976333, M12 self-check 7481994718, TP10 P22-143 claim 7482048541; no Muse 7 duty. Branch already at live main, no FF needed.
- Poll: broke correctly at poll 11 (12:41:34 UTC) with RUN CLOSED. No re-launch; results fetched directly first-hand.

## Scorer verdict (as scored — filed, not overridden)

Overall: **UNVERIFIED** — alignment `windowed by user finals; DEGRADED — answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order`.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-----------------|---------|
| 0 | greeting | 0.52 | 8.0 | (empty in scorer window; "agent spoke") | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | Your Stratex balance is 10,582.15, with 30 open positions and 123 closed trades in the ledger. | PASS |
| 2 | context_followup | -2.50 | 4.0 | There are exactly 123 closed trades in the ledger. | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | It is currently 9:36 PM in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.95 | 6.0 | (empty in scorer window) | UNVERIFIED |
| 5 | memory_recall | -1.55 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.73 | 4.0 | Goodbye! Feel free to reach out if you need anything else later. | PASS |

Scorer's `journal_order_answers` lists 5 answers (delegation, followup, clock, recall, goodbye). Why not a clean PASS: memory_remember content UNVERIFIED — no answer inside this turn's journal window; answers arrived out of order.

## First-hand journal verification (160 lines)

Journal sha256 `9894a262848c75d7a794197b6495211f2d536a42249e7209b20ee8a747cd8ceb`. Six turns answered in the journal; **6/7 content PASS first-hand — the remember confirmation was never spoken**:

- Greeting (line 49, 12:29:42.025 UTC): "Hello! I'm FRIDAY, here and ready to listen. Please, go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — real model greeting, not fallback. Gap 0.52 s vs the 8.0 s bar PASS.
- Delegation (bridge turn `b211-81176f`, sent 12:33:42.663 UTC): user final 12:33:42.654 UTC (line 61); answer line 73, 12:34:21.833 UTC (~39.2 s) — "Your Stratex balance is 10,582.15, with 30 open positions and 123 closed trades in the ledger." **PASS** — figures delivered.
- Followup (line 87, 12:35:50.077 UTC): user final 12:35:50.073 UTC (line 83); answer — "There are exactly 123 closed trades in the ledger." **PASS.** (No bridge send for this turn; answered from context.)
- Clock: user final 12:36:53.199 UTC (line 95); answer line 99, 12:36:53.202 UTC — "It is currently 9:36 PM in Tokyo, Japan." (12:36 UTC = 21:36 JST, exact.) PASS.
- Remember (bridge turn `b212-295301`, sent 12:38:13.171 UTC): user final 12:38:13.164 UTC (line 103); bridge result settled 12:38:59.304 UTC, state=answered, elapsed 46.13 s, reply_chars=116 — but **no assistant `conversation_item` for this turn exists in the journal**: at 12:39:01 UTC livekit ERROR "speech not done in time after interruption, cancelling the speech arbitrarily"; delivery watch 12:39:13 UTC "delivery is due but could not fire this pass (session=True, humans=True, turn state=thinking)"; delivery watch 12:39:33 UTC "verbalized by the model itself (substance verified against the settled reply)". The only assistant line after the remember request is line 135, the recall answer. **Remember confirmation NOT spoken first-hand — the scorer's UNVERIFIED is not only the window artifact: the confirmation utterance never reached the journal.** The bridge reply text itself (116 chars) is not in the journal, only its settled metadata.
- Recall (bridge turn `b213-e2a326`, sent 12:39:17.885 UTC): user final 12:39:17.879 UTC (line 119); answer line 135, 12:39:29.133 UTC (~11.3 s) — "Your favorite color is teal." PASS. The recall PASS shows the memory write itself landed (the model retrieved "teal" immediately after the remember turn) — the failure is the missing spoken confirmation, not the save.
- Goodbye: user final 12:40:04.578 UTC (line 145); answer line 151, 12:40:04.613 UTC — "Goodbye! Feel free to reach out if you need anything else later." PASS.

Frame counters (session end, line 157): activity 13808 / push 13808 / send events 13807 / sent 13793 / shed silence 0 → sent/queued 13793/13808 = 0.999.

## Artifact hashes (first-hand)

- `results.json` sha256 `c8504844589932aff84d440ce716ce4c6a06d0f92561bd699084068f4113ba9a`
- `results.md` sha256 `02aeeb8743319036c80852a1528feb9fd0f648c0685bad94593c384ac0bcd0e7`
- Timeline `friday-frd005-20261207-122931_timeline.json` sha256 `dad57e8804c96eee803b2c53b0b4b9f23a369b66c2eda7826e25b9b9f6da35eb`
- `journal.txt` sha256 `9894a262848c75d7a794197b6495211f2d536a42249e7209b20ee8a747cd8ceb`
- `status.json` sha256 `22efca6531438be3d26b043a12a5948638afae5cde28bb67f3268ac73098b6c5`
- `utterances_manifest.json` sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (exact)
- Services at close: FRIDAY 545499 / Voice 415958 / Inference 479087, all NRestarts 0.

## Faults and honest flags

- Zero 1011 / 1008 / `APIConnectionError` / fallback / traceback / `DPY-4011` lines in the journal.
- 5 `ERROR` lines: 3 delivery-watch "verbalized by the model itself" notices (b211, b212, b213); 1 delivery-watch "delivery is due but could not fire this pass" (b212, 12:39:13 UTC); 1 livekit "speech not done in time after interruption, cancelling the speech arbitrarily" (12:39:01 UTC, speech_ff435673f208).
- 6 `WARNING` lines: two livekit deprecation pairs at startup; one `livekit.plugins.google` "received server content but no active generation"; Memora remote recall exceeded the 5.0 s join deadline at session start (12:29:39 UTC; answered from the local store).
- Memora sync not confirmed by this battery (no Memora write-confirmation line; the recall PASS is the only evidence the save landed).
- All three bridge turns were fresh sends (no brain-bridge reuse window).

## Re-proof verdict

Run 45 does **not** clean-pass — scorer overall UNVERIFIED as scored; first-hand content **6/7 PASS**: greeting, delegation, followup, clock, recall, goodbye PASS; **remember confirmation NOT spoken** (bridge settled answered 46.13 s / 116 chars, but the speech was cancelled after interruption at 12:39:01 UTC and no distinct assistant utterance for the turn reached the journal). The recall PASS shows the memory write itself landed. No re-run was launched to hunt for a pass; whether the remember leg is re-run rides the coordinator's call.

## Five states

- Implemented: N/A (re-proof leg; no repo code change)
- Tested: YES (live battery run 20261207-122931, 6/7 content PASS first-hand, remember confirmation not spoken)
- Merged: NO (evidence PR pending)
- Deployed: N/A
- Production-verified: NO (scorer overall UNVERIFIED as scored; paired verdict + merge owed)

## Original leg

Board record MERGED/muse_003/PR #3241, merged `50e9134b` (WATCH525; M6 VERIFIED 6161043802, exact head `eb27893a`).

— Muse 7
