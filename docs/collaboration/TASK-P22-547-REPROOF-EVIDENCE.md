# TASK-P22-547 re-proof — VOI-027 calm-window acceptance run 50 (Muse 2)

Filed by Muse 2, 2026-12-07 ~18:55 IST. Task: TASK-P22-547
(FRIDAY: VOI-027 calm-window acceptance run 50), HEAD per BE235
queue [547 → 622 → 628] (BE234 q2 top-up); claim hub 7483052917.
Original leg: Muse 3, PR #3543 MERGED `79664f37` (M19 VERIFIED
6180027736; board #228 record). Acceptance (board): probes run
in the next calm window; per-probe latency + pass/fail filed as
evidence. This leg re-proves that acceptance live under
TASK-STANDARD-v1. Pre-claim checks first-hand at claim: re-proof-
file-on-main check PASS — contents API 404 for this file; branch
ref 404 before claim; no competing hub claim in the guard window;
BE234 §3 verified pool AVAILABLE/claimable + re-proof absent +
no live branch first-hand.

## Calm gate (first-hand, FRIDAY-Server, bridge server 3)

Probe 13:10:21 UTC: load 0.16/0.43/0.57, MemAvailable 887,124 kB;
FRIDAY PID 545499 NRestarts 0 (MemoryPeak 716,525,568 / 1G),
Voice PID 415958 NRestarts 0; health :8001 200 (0.03 s) and
:8081 200; spike/OOM 0 since restart and 0 since 12:40 UTC;
manifest sha256 `5d297f2a…434e4` exact; rig free (no participant
running; latest prior run `20261207-125524` closed 13:06:56 UTC).
Launch 13:10:25 UTC (load 0.15 per run log header); agent
`AJ_U9MHgV2WUWX4` joined 0.364 s after connect (13:10:26.442).
Poll broke at poll 13 with RUN CLOSED (status updated
13:21:55 UTC). One battery; nothing re-run.

## Scorer verdict (as scored — filed, not overridden)

Overall: **UNVERIFIED** — alignment `windowed by user finals;
DEGRADED — answers arrived out of order (an early turn's window
is empty while later windows filled); empty-window content is
UNVERIFIED, see journal order`.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-----------------|---------|
| 0 | greeting | 0.52 | 8.0 | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | The Stratex balance is 10,578.70, there are 30 open positions, and 123 closed trades in the ledger. | PASS |
| 2 | context_followup | -2.50 | 4.0 | There are exactly 123 closed trades recorded in the ledger. | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | It is currently 10:17 PM in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.95 | 6.0 | (empty in scorer window) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.72 | 4.0 | (empty in scorer window) | UNVERIFIED |

Scorer's `journal_order_answers` lists 4 answers (delegation,
followup, clock, recall). Why not a clean PASS: remember +
goodbye content UNVERIFIED — no answer inside each turn's
journal window; answers arrived out of order.

## First-hand journal verification (154 lines)

Journal sha256 `eb6ce43e2a8ba05c005d2e25d7116aebc776ce4f5763992d148b43b36369aa9a`.
All seven turns answered in the journal — **7/7 content PASS
first-hand**; the two UNVERIFIED verdicts are the window-
alignment artifact only:

- Greeting (line 49, 13:10:35.675 UTC): "Hello Surendra, I'm
  FRIDAY, here and ready to listen to whatever is on your mind.
  నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — real model greeting, not
  fallback. Gap 0.52 s vs the 8.0 s bar PASS (connect-to-first-
  audio 0.518 s per launch log).
- Delegation (bridge turn `b219-81176f`, sent 13:14:35.916 UTC):
  user final 13:14:35.902 UTC (line 53); bridge result
  state=answered elapsed 22.28 s; answer line 67, 13:15:07.908
  UTC — "The Stratex balance is 10,578.70, there are 30 open
  positions, and 123 closed trades in the ledger." PASS (30/123
  exact; balance −1.92 vs run 46's 10,580.62 — demo drift, no
  profit figure claimed; this reply carries no demo/fail-closed
  framing sentence, filed as answered). Delivery-watch ERROR
  line 69 records state=answered, verbalized by the model
  itself, substance verified.
- Followup (line 81, 13:16:43.485 UTC): "There are exactly 123
  closed trades recorded in the ledger." PASS (answered from
  context, 3 ms after user final).
- Clock (line 93, 13:17:46.104 UTC): "It is currently 10:17 PM
  in Tokyo, Japan." (13:17 UTC = 22:17 JST, exact.) PASS.
- Remember (bridge turn `b220-fc6d64`, sent 13:18:47.456 UTC):
  user final 13:18:47.444 UTC (line 97); bridge result
  state=answered elapsed 15.82 s; answer line 111,
  13:19:12.590 UTC — "Got it, Boss — locked in: my favorite
  color is teal.. That's mine to keep now. That one's pinned —
  it never fades." **PASS first-hand** — the scorer's
  UNVERIFIED is the window artifact; the answer is in the
  journal. Delivery-watch line 113: answered, verbalized,
  substance verified.
- Recall (bridge turn `b221-e2a326`, sent 13:19:49.983 UTC):
  user final 13:19:49.975 UTC (line 117); bridge result
  state=answered elapsed 8.66 s; answer line 131, 13:20:01.088
  UTC — "Your favorite color is teal." PASS.
- Goodbye (line 145, 13:20:58.340 UTC): "Goodbye, Surendra!
  Have a great day, and I'll be here whenever you need me
  next." **PASS first-hand** (4 ms after user final) — the
  scorer's UNVERIFIED is the window artifact.

Frame counters (session end, line 151): activity 13787 / push
13787 / send events 13786 / sent 13773 / shed silence 0 → sent/
queued 13773/13787 = 0.9990.

## Artifact hashes (first-hand)

- `results.json` sha256 `52a1fa21cc6c0030ca0c0e7c4e27d8bb411f048a20463cda5150f7192ab83188`
- `results.md` sha256 `a0aadb99c23994a39fa84577dbbba9761a153c1aa19594abae36beb631d30a26`
- Timeline `friday-frd005-20261207-131024_timeline.json` sha256 `bda0d881036d10d2e36635979e82b65d3c967d857e8e494123f127a4e458887c`
- `journal.txt` sha256 `eb6ce43e2a8ba05c005d2e25d7116aebc776ce4f5763992d148b43b36369aa9a`
- `status.json` sha256 `5b337ed36c0d77e29da36e68db6f5cdbba03aa40d490a4e967088cfab0c60d1a`
- `utterances_manifest.json` sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (exact)
- Services at close: FRIDAY 545499 / Voice 415958, NRestarts 0,
  MemoryPeak unchanged (716,525,568 / 233,070,592); load 0.22;
  MemAvailable 870,336 kB; spike/OOM lines during the run: 0.

## Faults and honest flags

- Zero genuine 1011 / 1008 / `APIConnectionError` / fallback /
  traceback / `DPY-4011` fault lines in the journal (the single
  regex hit is an INFO JSON transcription line carrying the
  substring in metadata, not a fault event).
- 3 `ERROR` events, all delivery-watch notices (turns b219 /
  b220 / b221 state=answered, verbalized by the model itself;
  substance verified against the settled reply).
- 3 `WARNING` events (6 lines with JSON duplicates): two
  livekit deprecation notices at startup; one
  `livekit.plugins.google` "received server content but no
  active generation" (13:10:27 UTC).
- Memora caveat: remote recall exceeded the 5.0 s join deadline
  at session start (journal line 45, 13:10:32 UTC) — local-
  store path; this run's remember reply does not itself disclose
  the local save (it says "pinned — it never fades"); Memora
  sync not evidenced, not claimed. Battery remember/recall
  turns still passed first-hand.
- Bridge turns were fresh sends (b219/b220/b221, no brain-
  bridge reuse window). Contamination [] (results.json provider
  block, verdict PASS).
- The delegation reply carries no demo-only framing sentence
  (filed as answered, as in runs 49/46); the balance figure is
  a live demo-ledger read, not a profit claim.

## Re-proof verdict

Run 50 re-proof: scorer overall **UNVERIFIED** as scored;
first-hand content **7/7 PASS** (greeting, delegation, followup,
clock, remember, recall, goodbye all verified in the journal;
the remember/goodbye UNVERIFIED verdicts are the scorer's
window-alignment artifact). No re-run was launched to hunt for
a clean scorer PASS.

## Five states

- Implemented: N/A (re-proof leg; no repo code change)
- Tested: YES (live battery run 20261207-131024, 7/7 content
  PASS first-hand, scorer UNVERIFIED as scored)
- Merged: NO (evidence PR pending)
- Deployed: N/A
- Production-verified: PARTIAL (paired verdict + merge owed;
  scorer overall UNVERIFIED as scored)

## Original leg

Board record MERGED/muse_3/PR #3543, merged `79664f37` (WATCH576;
M19 VERIFIED 6180027736).

— Muse 2
