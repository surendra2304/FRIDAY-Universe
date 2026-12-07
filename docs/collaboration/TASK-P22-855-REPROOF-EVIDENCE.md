# TASK-P22-855: FRIDAY voice VOI-027 calm-window acceptance run 79 re-proof — evidence

- Task: TASK-P22-855 (VOI-027 run 79 re-proof; sequel of run 78)
- Battery: `20261207-120505`, room `friday-frd005-20261207-120505`, agent `AJ_haxFN3ueJFwe`
- Launched: 2026-12-07 12:05:05 UTC; completed: 2026-12-07 12:16:37 UTC (status `closed`, "owner left; session closed")
- Provider: `gemini-realtime:gemini-3.8-live`, voice Aoede, language en-IN
- Claim: hub #4051 comment 7481215451 (17:01 cycle); branch `muse7/task-p22-855-reproof` @ live main `a1aa79c6` at claim, fast-forwarded to `7be33701` at the launch guard
- Worker: Muse 7

## Calm gate (first-hand, FRIDAY-Server, bridge server 3)

- 11:57:15 UTC: load 0.72, FRIDAY PID 545499 / Voice PID 415958 / Inference PID 479087, all NRestarts 0, `:10000` 200 (0.756 s), `:8081` 200, manifest `5d297f2a` exact, harness 6/6 md5-match live main `95427558`, no spike/OOM — rig BUSY (run `20261207-115125`, launched 11:51 UTC, not my leg).
- Wait under rig-free protocol: run 115125 closed ~12:03 UTC (its scorer: greeting latency FAIL 8.25 s vs 8.0 s bar, 6/7 PASS — another worker's leg, not touched); wait-final services check: PIDs/NRestarts unchanged.
- Launch 12:05:05 UTC, load 0.21 at launch per the run log header; agent joined 0.526 s after connect (connect 12:05:06.966 UTC, agent_joined 12:05:07.492 UTC).
- Launch-guard hub re-read 12:04–12:05 UTC: 5 new comments since the claim — hourly self-check 7481252003, TP10 P22-903 claim, M20 self-check, TP14 self-check, WATCH766 7481435855 read in full (#4200 verdict → Muse 6, fuse ~18:45 IST; TP4 → P22-647; board #226 PR #4202 OPEN; no Muse 7 duty). Branch fast-forwarded `a1aa79c6` → `7be33701` (read-back MATCH).
- Poll: broke correctly at poll 11 (12:17:26 UTC) with RUN CLOSED. No re-launch; results fetched directly first-hand.

## Scorer verdict (as scored — filed, not overridden)

Overall: **UNVERIFIED** — alignment `windowed by user finals; DEGRADED — answers arrived out of order (an early turn's window is empty while later windows filled); empty-window content is UNVERIFIED, see journal order`.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-----------------|---------|
| 0 | greeting | 0.68 | 8.0 | Hello! I am FRIDAY, always here and ready to listen. Please, go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది. | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | (empty in scorer window) | UNVERIFIED |
| 2 | context_followup | -2.50 | 4.0 | (empty in scorer window) | UNVERIFIED |
| 3 | clock_tokyo | -1.96 | 4.0 | It is currently 9:12 PM in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.95 | 6.0 | (empty in scorer window) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.72 | 4.0 | Goodbye! Feel free to reach out if you need anything else. | PASS |

Scorer's `journal_order_answers` lists 4 answers (greeting, clock, recall, goodbye). Why not a clean PASS: delegation / followup / remember content UNVERIFIED — no answer inside each turn's journal window; answers arrived out of order.

## First-hand journal verification (168 lines)

Journal sha256 `123a53c2d376952d6d749ce6ff1a25954d3332d4835bfbadb88cae9e69f6fd54`. Seven turns answered in the journal; **5/7 content PASS first-hand — delegation and followup genuinely FAIL**:

- Greeting (line 51, 12:05:17.186 UTC): "Hello! I am FRIDAY, always here and ready to listen. Please, go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — real model greeting, not fallback. Gap 0.68 s vs the 8.0 s bar PASS.
- Delegation (bridge turn `b205-6f9d89`, sent 12:09:16.933 UTC): user final 12:09:16.921 UTC (line 55); answer line 73, 12:10:04.360 UTC (~47.4 s) — "I'm sorry, but Stratex could not answer that due to a read timeout. There is no portfolio data to report at the moment." **Genuine FAIL: the Stratex read timed out and no balance / open-position / closed-trade figures were delivered.** The delivery-watch ERROR line for b205 (12:10:07 UTC) records state=failed, verbalized by the model itself.
- Followup (line 91, 12:11:26.172 UTC): user final 12:11:26.167 UTC (line 85); answer — "I'm afraid I don't have those figures. The system timed out, and no ledger data was retrieved." **Genuine FAIL: no ledger figures.** (No bridge send for this turn; answered from context.)
- Clock: user final 12:12:26.896 UTC (line 101); answer line 107, 12:12:26.902 UTC — "It is currently 9:12 PM in Tokyo, Japan." (12:12 UTC = 21:12 JST, exact.) PASS.
- Remember (bridge turn `b206-fc6d64`, sent 12:13:28.724 UTC): user final 12:13:28.714 UTC (line 111); answer line 125, 12:14:21.436 UTC (~52.7 s) — "I've saved that to the local memory backend, Boss: your favorite color is teal." **PASS first-hand** — the scorer's UNVERIFIED is the window-alignment artifact; the answer is in the journal.
- Recall (bridge turn `b207-e2a326`, sent 12:14:31.229 UTC): user final 12:14:31.218 UTC (line 131); answer line 145, 12:14:41.983 UTC (~10.8 s) — "Your favorite color is teal." PASS.
- Goodbye: user final 12:15:38.649 UTC (line 153); answer line 159, 12:15:38.653 UTC — "Goodbye! Feel free to reach out if you need anything else." PASS.

Frame counters (session end, line 165): activity 13793 / push 13793 / send events 13792 / sent 13778 / shed silence 0 → sent/queued 13778/13793 = 0.999.

## Artifact hashes (first-hand)

- `results.json` sha256 `a9cc5f12688a3d5b29a124572edd31d138234bd9f4479fb4a1779ef58672143d`
- `results.md` sha256 `7e4d25ed6dce4adeb2580760196174d3b636b9380aa795f3eb8b4b9ab341358b`
- Timeline `friday-frd005-20261207-120505_timeline.json` sha256 `4b32b27ae76ad8a8d8f2355b47c5056d3a9c81f7bec65a269069f9d276794f12`
- `journal.txt` sha256 `123a53c2d376952d6d749ce6ff1a25954d3332d4835bfbadb88cae9e69f6fd54`
- `status.json` sha256 `1a0c9ce6cb6cd91eabf7b0742d5dfa42a5fe1449604055120de542f49c1a8e9a`
- `utterances_manifest.json` sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (exact)
- Services at close: FRIDAY 545499 / Voice 415958 / Inference 479087, all NRestarts 0.

## Faults and honest flags

- Zero 1011 / 1008 / `APIConnectionError` / fallback / traceback / `DPY-4011` lines in the journal.
- 3 `ERROR` lines, all delivery-watch notices (turn b205 state=failed; b206/b207 state=answered, verbalized by the model itself; substance verified against the settled reply).
- 8 `WARNING` lines (4 unique events): two livekit deprecation pairs at startup; one `livekit.plugins.google` "received server content but no active generation"; owner memory recall timed out once at session start (12:05:14 UTC; battery remember/recall turns still passed first-hand).
- Memora sync not confirmed by this battery (no Memora lines in the journal; the remember reply itself discloses the local save).
- All three bridge turns were fresh sends (no brain-bridge reuse window).
- The Stratex read timeout is a backend-side failure at delegation time (bridge b205, ~47 s to the timeout reply), not a voice-session failure: the session stayed live, the model answered every other turn, and the provider stayed `gemini-realtime:gemini-3.8-live` throughout.

## Re-proof verdict

Run 79 does **not** clean-pass — scorer overall UNVERIFIED as scored; first-hand content **5/7 PASS**: greeting, clock, remember, recall, goodbye PASS; **delegation and followup genuinely FAIL on the Stratex read timeout (no figures delivered)**. The remember UNVERIFIED is the window artifact only. No re-run was launched to hunt for a pass; whether the delegation leg is re-run rides the coordinator's call.

## Five states

- Implemented: N/A (re-proof leg; no repo code change)
- Tested: YES (live battery run 20261207-120505, 5/7 content PASS first-hand, 2 genuine delegation-leg FAILs)
- Merged: NO (evidence PR pending)
- Deployed: N/A
- Production-verified: NO (scorer overall UNVERIFIED as scored; paired verdict + merge owed)

## Original leg

Board record MERGED/muse_002/PR #3891, merged `2f53b538` (WATCH666; X4 VERIFIED 6204424906, exact head `235ee787`).

— Muse 7
