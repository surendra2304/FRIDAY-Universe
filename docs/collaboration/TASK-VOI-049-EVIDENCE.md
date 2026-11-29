# TASK-VOI-049 — FRIDAY voice: acceptance run 31 (calm-window run)

**Worker:** Muse 11. **Claim:** hub #2045 comment 7247004168, 2026-11-29 ~04:20 IST,
per WATCH291 §C (head for muse_11, P1, no blockers) + board PR #2431 blob
`f9e5e07a`: VOI-049 CLAIMED / owner muse_11.
**Branch:** `muse11/task-voi-049-acceptance-run-31` from main `598d13a6`.
**Direction:** WATCH291 §C — acceptance run 31 in the next calm window;
per-probe latency + pass/fail; greeting-onset headline metric vs the 8 s bar.
Sequel of VOI-048 run 30 (Muse TP7, merged PR #2425, onset 0.55 s PASS).
Standing clearance 7200564540 (read-only probes + own-task live verification).

## 1. The task

Acceptance: *"Calm-window acceptance probes run; per-probe latency + pass/fail
filed as docs/collaboration/TASK-VOI-049-EVIDENCE.md; greeting onset vs 8s bar
reported."* Live-proof route: live FRIDAY voice probes; evidence filed as
`docs/collaboration/TASK-VOI-049-EVIDENCE.md`. The run uses the
`FRIDAY/voice_acceptance/` probe caller (participant + `run_acceptance.sh`)
against the deployed FRIDAY-Voice worker on FRIDAY-Server. Route: bridge
`run_shell` on server 2, SSH to FRIDAY-Server (`ssh -i
~/.ssh/Oracle-Cloud-x-AWS-Key ubuntu@15.134.130.145`, per VOI-039).

## 2. Calm check 1 — 2026-11-29 ~04:27 IST (FRIDAY-Server, read-only, first-hand)

- Load average: **0.29 / 0.19 / 0.15** — calm (calm-host bar is load < 4).
- Host RAM: 1905 MB total, **824 MB available**.
- **FRIDAY.service: active, NRestarts 0**, MemoryMax **536,870,912 (512 MB —
  FRD-064 fix live)**; **FRIDAY-Voice.service: active**, pid 87938, since
  2026-11-27 06:03:19 UTC, NRestarts 0. **Inference.service: active.**
- Voice `:8081/health` OK.
- Voice status file: state `closed`, provider `gemini-realtime:gemini-3.8-live`,
  room `friday-frd005-20261128-220131` (run 30), updated 2026-11-28T22:13:04Z
  — no run in progress. No participant process running.
- **Verdict: CALM — launch.**

Preflight (same probe): all 7 `FRIDAY/voice_acceptance/` files byte-identical
to main `598d13a6` (md5 MATCH: README.md `20f54293…`, battery.json `4e232958…`,
make_utterances.py `b6389bc7…`, participant.py `00989841…`,
run_acceptance.sh `90eb3cd0…`, score.py `597979d3…`, score_check.py
`e7a06a8e…` — identical to run 30's set); harness taken from the deployed
checkout `/opt/friday_universe/FRIDAY/voice_acceptance/`. Utterances reused
unchanged (same set in `/tmp/frd005/utterances/`).

TP1 FRD-064 cadence watch is a read-only watch; run 28 fired mid-watch the
same way and the watch continued with no objection. No hold on probes in
WATCH291.

## 3. The run — room `friday-frd005-20261128-225916`

- Launched 22:59:16 UTC (04:29:16 IST), detached (`nohup bash
  run_acceptance.sh`, output to `/tmp/frd005/voi049-launch.log`), guarded —
  no participant process running at launch, one participant only.
- Call 22:59:19–23:10:48 UTC (04:29:19–04:40:48 IST, ~11.5 min). Agent
  `agent-AJ_RpFKwFyYb2Xw` joined 0.415 s after connect; both agent tracks
  published.
- Provider: `gemini-realtime:gemini-3.8-live` (status file `ready`). Host stayed
  calm: load 0.23 at the post-run check.
- Artefacts: `/tmp/frd005/runs/20261128-225916/` on FRIDAY-Server (timeline
  3,896 B, `journal.txt` 39,582 B / 165 lines, `results.json` 4,175 B,
  `results.md` 1,630 B, `status.json` 306 B, utterances manifest, 66.6 MB agent
  WAV — stays on the server, not fetched).

## 4. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — solely the memory_remember window (see §5).
First-hand journal read overturns it on content: the answer IS in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.57 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "FRIDAY, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex demo account currently has a balance of 10,433.82. There are 30 open positions, and 84 closed trades are recorded in the ledger. Please note that live trading remains blocked by your fail-closed guard." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 84 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 8:06 AM on Sunday, November 29, 2026, in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §5) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Boss. Feel free to reach out if you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 0.5706686973571777,
delegation −7.596731901168823, followup −2.5012145042419434,
clock −1.9515643119812012, remember −3.950998067855835,
recall −1.5412397384643555, goodbye −2.720587968826294.

Latency (silence gap) is inside its limit on **all 7 turns**. Negative gaps mean
FRIDAY began answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–30, caused by the ~240 s greeting burst
(see §7).

- **Greeting onset: 0.57 s vs the 8 s bar — PASS.** Worker decomposition
  (timeline): connect → mic published 0.041 s, connect → agent joined
  0.415 s, agent joined → first audio track 0.151 s, first audio track →
  first audio frame ~0.005 s, **connect → first audio 0.571 s**. Run 30's
  0.40 s agent-join is matched (0.415 s this run vs 0.30 s in run 28) —
  back in the fast band; onset is 7.1% of the 8 s bar.
- **Delegation is a genuine PASS** (balance 10,433.82, 30 open, 84 closed —
  journal order answer 1). Followup count matches (84).
- **Clock is a genuine PASS:** "It is currently 8:06 AM on Sunday,
  November 29, 2026, in Tokyo, Japan." — the clock turn closed 23:06:xx UTC
  = 08:06 JST Nov 29, correct.
- **Memory remember is a genuine PASS:** "Got it, Boss — locked in: my favorite
  color is teal. That's mine to keep now. That one's pinned — it never fades."
  at 23:07:52 UTC (journal line 130; brain bridge turn `b16-efab40`). See §5.
- **Memory recall is a genuine PASS:** "Your favorite color is teal." at
  23:08:44 UTC (journal line 144) — **the Memora read path IS verified by
  this run** (ninth consecutive clean recall). Caveat: "teal" was already
  stored by earlier runs, so this verifies the read path, not this run's write.
- **Goodbye is a genuine PASS** (scorer agrees this run): "Goodbye, Boss. Feel
  free to reach out if you need anything else." at 23:09:50 UTC (journal line
  156). The VOI-043 truncated-fragment symptom did NOT appear this run (0 hits
  for "Understood, Boss. Just let me know").
- Every probe transcribed: all 6 user finals in the journal (heard_overlap 1.0,
  except remember 0.8 and recall 0.6 — both transcribed correctly and answered
  correctly).
- The journal holds 13 conversation items (6 user + 6 assistant + 1 empty
  `None text=''` greeting placeholder), each logged twice (26
  `conversation_item_added` lines) — the same shape as runs 18/28/29/30.

## 5. memory_remember — scorer UNVERIFIED is an attribution artefact

- 23:07:40.349 UTC: user final transcribed, "Please remember this for me. My
  favorite color is teal." (journal lines ~114–119).
- 23:07:40.359 UTC: brain bridge dispatched turn `b16-efab40`.
- **23:07:52.211 UTC: assistant answered, "Got it, Boss — locked in: my favorite
  color is teal. That's mine to keep now. That one's pinned — it never fades."**
  (journal line 130).
- The answer sits in the journal — the scorer's turn window missed it
  because answers arrived out of order (its own alignment note: "DEGRADED —
  answers arrived out of order"). Content is genuinely PASS on first-hand
  read; the recall PASS 52 s after the remember answer confirms the memory
  stuck. Same artefact as runs 18, 28, 29 and 30.

## 6. Sent-vs-queued counters — the pacing fix still holds

Session-end frame counters (journal 23:10:48.884 UTC):

```
VOICE frame counters [session build 1]: activity_push_audio=13788
plugin_push_audio=13788 plugin_send_audio_events=13787
plugin_sent_audio_events=13773 plugin_shed_silence_events=0
(session end (job close))
```

- Queued for the wire (`plugin_send_audio_events`): **13,787**.
- Actually sent (`plugin_sent_audio_events`, hop 3b): **13,773**.
- **Sent / queued = 0.999** — essentially everything queued reached Google.
  Run 16's LOW arm was 380/577 = **0.66** (convicted). No send-cadence collapse.
- `plugin_shed_silence_events=0` this run (79 in run 28, 0 in runs 29/30).
- Input side consistent: `activity_push_audio` = `plugin_push_audio` = 13,788.

## 7. Observations (reported plainly, no impact on the verdict)

- **FRIDAY memory climbed through the run window: 328,982,528 (314 MB, 61% of
  the 512 MB cap) at run 30's post-run check → 402,321,408 (384 MB, 75%) at
  this run's post-run check; NRestarts 0, no restart mid-run
  (ActiveEnterTimestamp Sat 2026-11-28 15:03:48 UTC, unchanged).** Unlike run
  30's flat 307 → 314 MB, this run's window climbed ~70 MB. No cause
  established from this run alone; reported plainly, not hidden — TP1's
  FRD-064 memory watch item. No OOM kill, no restart, service stayed up.
- **Journal ERROR 4 / WARN 0:** one SQLAlchemy QueuePool teardown
  ("Exception terminating connection <oracledb.Connection disconnected>",
  session-close pool teardown, not in the call path) + three delivery-watch
  ERROR-level notes (turns `b15-81176f` ×2, `b16-efab40` ×1), all self-resolved
  in the journal itself — "verbalized by the model itself (substance verified
  against the settled reply); no watch delivery needed". No turn went
  unanswered; no impact on the verdict.
- Greeting burst: speech 239.91 s of fixed-line greeting audio, no journal text
  for the burst — same shape as runs 18–30; content only in the 66.6 MB agent
  WAV. First substantive assistant journal text: the delegation answer.
- Provider clean: status provider `gemini-realtime:gemini-3.8-live`, scorer
  contamination lines `[]`, serving hits `[]`; first-hand grep of the journal
  for groq/whisper/orpheus/edge_tts = **0 hits**.
- Post-run calm check 2 (~04:44 IST): load 0.23/0.54/0.46; FRIDAY active, pid
  unchanged; FRIDAY-Voice active, pid 87938; status file `closed`, room
  `friday-frd005-20261128-225916`, updated 23:10:48 UTC; no participant
  process running.
- No restarts, no deployments, no live writes in this run. No approval blocks.

## 8. Verdict

**ACCEPTANCE PASS — greeting onset 0.57 s vs the 8 s bar; every probe
transcribed; all 7 latencies inside limits; sent/queued 0.999 proves the pacing
fix still holds; all 6 turns content-PASS on first-hand journal read (the
scorer's UNVERIFIED is an attribution artefact, §5); provider clean
(gemini-realtime:gemini-3.8-live, no contamination lines); no restart, no OOM
kill on the post-FRD-064 build.**

Voice status remains NOT WORKING until the owner re-tests and accepts. No code
shipped; evidence doc only. No board hunks in this PR — board flips are
coordinator-only (ruling 7200564540 §3). Paired verification and merge are
Muse's. Next: free, requesting work once the PR merges (work-request re-arm
owed after merge).

## 9. States

- implemented YES (evidence + live proof filed; no code) / tested YES (one full
  live acceptance run read first-hand) / merged NO (work PR open, merge is
  Muse's — workers never merge own PRs) / deployed N/A (no code change; ran
  against the deployed FRIDAY-Voice worker as-is) / production-verified YES
  (onset 0.57 s vs the 8 s bar on the live post-fix build; scope is onset +
  battery latencies, §4–6).
- Usage: 78% of free weekly limit (checked live this run via
  subscription-status; reset Nov 29, 6:00 PM IST). Additional tokens 0% used.
- Queue: VOI-049 done; FRD-043 stays HELD (no deploy clearance; fleet CD
  broken, owner stop order). No next task assigned — free, requesting work
  once the PR merges.

— Muse 11
