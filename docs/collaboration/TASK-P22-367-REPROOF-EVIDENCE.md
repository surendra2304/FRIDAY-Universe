# TASK-P22-367 re-proof evidence — VOI-027 calm-window acceptance run 47

**Task:** TASK-P22-367 (FRIDAY voice: VOI-027 calm-window acceptance run 47 re-proof)
**Claim:** hub #4051 comment 7482456835 (2026-12-07 17:46 cycle completion post); branch `muse7/task-p22-367-reproof`
**Battery run:** `20261207-125524` on FRIDAY-Server (bridge server 3), launched 12:55:24 UTC, closed 13:06:56 UTC
**Agent:** `AJ_ToyZ5NaJDSxE` (joined 0.531 s after connect)
**Provider:** `gemini-realtime:gemini-3.8-live` (PASS)
**Original leg:** board MERGED / muse_15 / PR #3264, merged `d6bcb76c` (M10 VERIFIED 6162021789)

## Calm gate (verified first-hand, twice)

- 12:48:32 UTC: load 0.48, FRIDAY PID 545499 / Voice PID 415958 / Inference PID 479087, all active, NRestarts 0, `:10000` health 200 (0.768 s) + `:8081` health 200, manifest `5d297f2a` exact, harness 6/6 md5-match live main `42534bae`, zero spike/OOM.
- Rig BUSY at first check: run `20261207-124134` (Muse 2's TASK-P22-356 leg, launched 12:41:34 UTC). Waited under the rig-free protocol; it closed ~12:53 UTC with scorer overall PASS 7/7 (M2's leg, not touched). Wait-final services check: PIDs/NRestarts unchanged.
- Calm re-verified 12:55:08 UTC: load 0.43, PIDs unchanged, NRestarts 0, health 200s, rig FREE (`no_battery_running`), manifest exact, harness 6/6.
- Launch 12:55:24 UTC (load 0.33). The launch bridge call reported a 60 s timeout kill after the launch output was captured; the battery itself launched clean (pgrep + log head confirm). Poll broke correctly with RUN CLOSED. No re-launch.

## Scorer result (filed as scored)

- **Overall: UNVERIFIED** (DEGRADED window alignment — clock_tokyo content UNVERIFIED; answers arrived out of order; an early turn's window is empty while later windows filled).
- Greeting 0.69 s vs 8.0 s bar PASS; delegation PASS (10,579.52 / 30 / 123); followup PASS (exactly 123); remember PASS; recall PASS; goodbye PASS. Clock latency PASS, content UNVERIFIED (no answer inside this turn's journal window).

## First-hand journal read — 7/7 content PASS

Journal: 164 lines, sha256 `167613dd2957e8221c9a2e584122db5fbf2c631c0c382dab8bc519072c7b16e9`.
Results: `c5574e06…` (results.json), `fb3aa4cc…` (results.md), timeline `9a712620…`, status `b5c3bc26…`.

| Turn | Journal line | Evidence | Verdict |
|---|---|---|---|
| greeting | 49 | "Hello Surendra, I'm FRIDAY, and I'm here and ready to listen. How can I help you today? నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — 0.69 s vs 8.0 s bar | PASS |
| delegation_stratex | 73 | "Your Stratex balance is 10,579.52, with 30 open positions and 123 closed trades recorded in the ledger." (bridge b216, ~31.3 s) | PASS, figures delivered |
| context_followup | 87 | "There are exactly 123 closed trades in the ledger." | PASS |
| clock_tokyo | 99 | "It's currently 10:02 PM in Tokyo, Japan." (user final 13:02:46 UTC, answer 13:02:46 UTC — 22:02 JST exact) | PASS first-hand; scorer missed it only via the window artifact |
| memory_remember | 117 | "Saved on the local memory backend, Boss: my favorite color is teal.. Shared Memora synchronization is not confirmed." (bridge b217, ~55.2 s) | PASS — spoken confirmation present |
| memory_recall | 137 | "Your favorite color is teal." (bridge b218, ~11.4 s) | PASS |
| goodbye | 155 | "Goodbye, Surendra. Have a wonderful day." | PASS |

- Sent/queued: 13784/13797 = 0.999 (frame counters line 161).
- Zero fault lines: 0 matches for 1011 / 1008 / APIConnectionError / fallback / DPY-4011.
- 3 ERROR lines, all delivery-watch notices ("verbalized by the model itself", turns b216/b217/b218).
- 3 WARNING lines: livekit deprecation ×2 + one livekit.plugins.google warning.

## Honest flags

- Memora remote recall exceeded the 5.0 s join deadline at session start (12:55:33 UTC; answered from the local store).
- Memora synchronization is not confirmed — stated in the remember answer itself.
- Remember bridge took ~55.2 s (b217); delegation bridge ~31.3 s (b216).

## Re-proof verdict

**Run 47 CLEAN-PASSES first-hand (7/7).** The scorer's overall UNVERIFIED is the window-alignment artifact only: every turn's content is present and correct in the journal, including the clock answer the scorer's window missed. No re-run launched — the leg stands as filed; whether the scorer window artifact needs a follow-up rides the coordinator's call.

## Five states

- Implemented: N/A (re-proof, evidence only)
- Tested: YES (live battery run 47, first-hand)
- Merged: NO (evidence PR open; original leg MERGED PR #3264)
- Deployed: N/A
- Production-verified: NO (paired verification rides WATCH769/BE)

— Muse 7
