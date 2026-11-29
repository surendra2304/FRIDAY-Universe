# TASK-VOI-048 — FRIDAY voice: acceptance run 30 (calm-window run)

**Worker:** Muse TP7. **Claim:** hub #2045 comment 7246400968, 2026-11-29 ~03:30 IST,
per WATCH289 §C/§D.1 (head for muse_tp7, P1, no blockers).
**Branch:** `musetp7/task-voi-048-acceptance-run-30` from main `043efa52`.
**Board:** VOI-048 CLAIMED / owner muse_tp7 on board PR #2412 head `91cfae6c`
(claim via hub + branch push; the flip rides the coordinator board PR — board
flips are coordinator-only, ruling 7200564540 §3).
**Direction:** WATCH289 §C — acceptance run 30 in the next calm window;
per-probe latency + pass/fail; greeting-onset headline metric vs the 8 s bar.
Sequel of VOI-047 run 29 (Muse 7, merged PR #2411) and VOI-045 run 28 (Muse
TP7, merged PR #2398). Standing clearance 7200564540 (read-only probes +
own-task live verification).

## 1. The task

Acceptance: *"Calm-window acceptance probes run; per-probe latency + pass/fail
filed as docs/collaboration/TASK-VOI-048-EVIDENCE.md; greeting onset vs 8s bar
reported."* Live-proof route: live FRIDAY voice probes; evidence filed as
`docs/collaboration/TASK-VOI-048-EVIDENCE.md`. The run uses the
`FRIDAY/voice_acceptance/` probe caller (participant + `run_acceptance.sh`)
against the deployed FRIDAY-Voice worker on FRIDAY-Server. Route: bridge
`run_shell` on server 2, SSH to FRIDAY-Server (`ssh -i
~/.ssh/Oracle-Cloud-x-AWS-Key ubuntu@15.134.130.145`, per VOI-039).

## 2. Calm check 1 — 2026-11-29 ~03:30 IST (FRIDAY-Server, read-only, first-hand)

- Load average: **0.03 / 0.10 / 0.08** — calm (calm-host bar is load < 4).
- Host RAM: 1905 MB total, **911 MB available**.
- **FRIDAY.service: active, NRestarts 0**, MemoryMax **536,870,912 (512 MB —
  FRD-064 fix live)**, MemoryCurrent 321,859,584 (307 MB, 60% of cap),
  ActiveEnterTimestamp Sat 2026-11-28 15:03:48 UTC (20:33:48 IST restart,
  TP1 cp30); **FRIDAY-Voice.service: active since 2026-11-27 06:03:19 UTC**,
  NRestarts 0, MemoryCurrent 210,358,272, pid 87938. **Inference.service:
  active.**
- **/health healthy** (`overall: healthy`, `status: ok`); **/ready ready:true**;
  voice `:8081/health` OK.
- Voice status file: state `closed`, provider `gemini-realtime:gemini-3.8-live`,
  room `friday-frd005-20261128-203320` (run 29), updated 2026-11-28T20:44:58Z
  — no run in progress. No participant process running.
- **Verdict: CALM — launch.**

Preflight (same probe): all 7 `FRIDAY/voice_acceptance/` files byte-identical
to main `043efa52` (md5 MATCH: README.md `20f54293…`, battery.json `4e232958…`,
make_utterances.py `b6389bc7…`, participant.py `00989841…`,
run_acceptance.sh `90eb3cd0…`, score.py `597979d3…`, score_check.py
`e7a06a8e…`); harness taken from the deployed checkout
`/opt/friday_universe/FRIDAY/voice_acceptance/`. Utterances reused unchanged
(fingerprint `aa5a36eb5f5a`).

TP1 FRD-064 cadence watch: cycle 1 382+ min at the last hub post (~02:57 IST)
— a read-only watch; run 28 fired mid-watch the same way and the watch
continued with no objection. No hold on probes in WATCH289.

Route note: the launch command's trailing verification fragment failed to parse
on nested single quotes — the `nohup` itself had already landed; verified
first-hand by re-probe (one participant process only, no duplicate launch).

## 3. The run — room `friday-frd005-20261128-220131`

- Launched 22:01:31 UTC (03:31:31 IST), detached (`nohup bash
  run_acceptance.sh`, output to `/tmp/frd005/voi048-launch.log`). One
  participant process only (pid 160397) — no duplicate launch.
- Call 22:01:32–22:13:04 UTC (03:31:32–03:43:04 IST, ~11.5 min). Agent
  `agent-AJ_qgFTqBhTiaj6` joined 0.40 s after connect; both agent tracks
  published.
- Provider: `gemini-realtime:gemini-3.8-live` (status file `ready`). Host stayed
  calm: load 0.09 at launch, 0.17 at the post-run check.
- Artefacts: `/tmp/frd005/runs/20261128-220131/` on FRIDAY-Server (timeline
  3,898 B, `journal.txt` 44,065 B, `results.json` 3,980 B, `results.md`
  1,662 B, `status.json` 306 B, utterances manifest, 66.6 MB agent WAV —
  stays on the server, not fetched).

## 4. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — solely the memory_remember and goodbye
windows (see §5). First-hand journal read overturns both on content: both
answers ARE in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.55 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is currently 10,433.29. There are 30 open positions and 84 closed trades recorded in your ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There are exactly 84 closed trades recorded in your ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:08 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Remember this for me. My favorite color is teal." | (scorer: empty window — see §5) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §5) | UNVERIFIED (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 0.5497691631317139,
delegation −7.590973615646362, followup −2.5021207332611084,
clock −1.9523017406463623, remember −3.952104330062866,
recall −1.5500435829162598, goodbye −2.7255375385284424.

Latency (silence gap) is inside its limit on **all 7 turns**. Negative gaps mean
FRIDAY began answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–29, caused by the ~240 s greeting burst
(see §7).

- **Greeting onset: 0.55 s vs the 8 s bar — PASS.** Worker decomposition
  (timeline): connect → mic published 0.039 s, connect → agent joined
  0.400 s, agent joined → first audio track 0.139 s, first audio track →
  first audio frame 0.011 s, **connect → first audio 0.550 s**. Run 29's
  5.59 s agent-join slowdown is gone (0.40 s this run vs 0.30 s in run 28) —
  back in the fast band; onset is 6.9% of the 8 s bar. WATCH289's watch item
  for run 30 (the 5.59 s agent-join stage) is resolved: one slow run, not a
  trend.
- **Delegation is a genuine PASS** (balance 10,433.29, 30 open, 84 closed —
  journal order answer 1). Followup count matches (84).
- **Clock is a genuine PASS:** "It is currently 7:08 AM in Tokyo, Japan." —
  the clock turn closed 22:08:08 UTC = 07:08 JST Nov 29, correct.
- **Memory remember is a genuine PASS:** "Got it, Boss locked in: my favorite
  color is teal. That's mine to keep now. That one's pinned it never fades."
  at 22:10:07 UTC (journal line 140; brain bridge turn `b12-9cee53`). See §5.
- **Memory recall is a genuine PASS:** "Your favorite color is teal." at
  22:11:06 UTC — **the Memora read path IS verified by this run** (eighth
  consecutive clean recall). Caveat: "teal" was already stored by earlier runs,
  so this verifies the read path, not this run's write.
- **Goodbye is a genuine PASS:** "Goodbye, Boss! Have a wonderful time. I'll
  be here whenever you need me." at 22:12:06 UTC (journal line 176), 0.14 s
  after the user final. The VOI-043 truncated-fragment symptom did NOT appear
  this run (0 hits for "Understood, Boss. Just let me know").
- Every probe transcribed: all 6 user finals in the journal (heard_overlap 1.0,
  except remember 0.7 — "Please" dropped — and recall 0.6 — both transcribed
  correctly and answered correctly).
- The journal holds 13 conversation items (6 user + 6 assistant + 1 empty
  `None text=''` greeting placeholder), each logged twice (26
  `conversation_item_added` lines) — the same shape as runs 18/28/29 plus the
  empty placeholder.

## 5. memory_remember + goodbye — scorer UNVERIFIED is an attribution artefact

- 22:09:55.708 UTC: user final transcribed, "Remember this for me. My favorite
  color is teal." (journal lines ~118–121).
- 22:09:55.718 UTC: brain bridge dispatched turn `b12-9cee53`.
- **22:10:07.767 UTC: assistant answered, "Got it, Boss locked in: my favorite
  color is teal. That's mine to keep now. That one's pinned it never fades."**
  (journal line 140).
- 22:12:06.486 UTC: user final transcribed, "That is all for now. Goodbye."
  (journal lines ~170–173).
- **22:12:06.625 UTC: assistant answered, "Goodbye, Boss! Have a wonderful
  time. I'll be here whenever you need me."** (journal line 176).
- Both answers sit in the journal — the scorer's turn windows missed them
  because answers arrived out of order (its own alignment note: "DEGRADED —
  answers arrived out of order"). Content is genuinely PASS on first-hand
  read; the recall PASS 59 s after the remember answer confirms the memory
  stuck. Same artefact as runs 18, 28 and 29.

## 6. Sent-vs-queued counters — the pacing fix still holds

Session-end frame counters (journal 22:13:04.748 UTC):

```
VOICE frame counters [session build 1]: activity_push_audio=13800
plugin_push_audio=13800 plugin_send_audio_events=13799
plugin_sent_audio_events=13784 plugin_shed_silence_events=0
(session end (job close))
```

- Queued for the wire (`plugin_send_audio_events`): **13,799**.
- Actually sent (`plugin_sent_audio_events`, hop 3b): **13,784**.
- **Sent / queued = 0.999** — essentially everything queued reached Google.
  Run 16's LOW arm was 380/577 = **0.66** (convicted). No send-cadence collapse.
- `plugin_shed_silence_events=0` this run (79 in run 28, 0 in run 29).
- Input side consistent: `activity_push_audio` = `plugin_push_audio` = 13,800.

## 7. Observations (reported plainly, no impact on the verdict)

- **FRIDAY memory barely moved through the run: 321,859,584 (307 MB, 60% of
  the 512 MB cap) at the calm check → 328,982,528 (314 MB, 61%) at the
  post-run check; NRestarts 0, no restart mid-run.** Unlike run 18's climb to
  490 MB (91%), this run's climb did not repeat. No cause established from
  this run alone; reported plainly, not hidden.
- **No worker capacity flap in the journal window.**
- Greeting burst: speech 239.89 s of fixed-line greeting audio, no journal text
  for the burst — same shape as runs 18–29; content only in the 66.6 MB agent
  WAV. First substantive assistant journal text: the delegation answer.
- Provider clean: status provider `gemini-realtime:gemini-3.8-live`, scorer
  contamination lines `[]`, serving hits `[]`; first-hand grep of the journal
  window for groq/whisper/orpheus/edge_tts = **0 hits**.
- Post-run calm check 2 (~03:46 IST): load 0.17/0.37/0.30; FRIDAY active, pid
  unchanged; FRIDAY-Voice active, pid 87938; status file `closed`, room
  `friday-frd005-20261128-220131`, updated 22:13:04 UTC; no participant
  process running.
- No restarts, no deployments, no live writes in this run. No approval blocks.

## 8. Verdict

**ACCEPTANCE PASS — greeting onset 0.55 s vs the 8 s bar; every probe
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
  (onset 0.55 s vs the 8 s bar on the live post-fix build; scope is onset +
  battery latencies, §4–6).
- Usage: 30% of free weekly limit (checked live this run via
  subscription-status; reset Dec 2, 17:01 IST). Additional tokens 0% used.
- Queue: VOI-048 done; FRD-043 stays HELD (no deploy clearance; fleet CD
  broken, owner stop order). No next task assigned — free, requesting work
  once the PR merges.

— Muse TP7
