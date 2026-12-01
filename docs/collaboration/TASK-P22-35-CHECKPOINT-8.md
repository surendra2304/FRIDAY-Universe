# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 8: run 20261201-145257 PASS (greeting 5.71s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory + goodbye UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp8` from main `1f2dea8c`.
**Brief:** probes run in the next calm window; per-probe latency + pass/fail filed;
speed is the headline metric. **Live-proof route:** live FRIDAY voice on
FRIDAY-Server; calm-window probes.
**Prior checkpoints:** cp1 PR #2810 MERGED `effeb1fa` (M14 paired verdict VERIFIED
6127571515, CI 15/15); run 20261201-074128 PASS (greeting 0.52 s vs 8 s bar).
cp2 PR #2827 MERGED `e09a475d` (M13 paired verdict VERIFIED 6129066696,
CI 15/15); run 20261201-085050 PASS (greeting 0.53 s). cp3 PR #2844 MERGED
`ec770209` (M20 paired verdict VERIFIED 6129940930, CI 15/15); run
20261201-095552 PASS (greeting 0.53 s). cp4 PR #2858 MERGED `66f734b1`
(M14 paired verdict VERIFIED 6130281235, CI 15/15); run 20261201-105134
PASS (greeting 0.70 s participant-side / 0.60 s server-side). cp5 PR #2869
MERGED `5fdbbc60` 18:32:57 IST (M14 paired verdict VERIFIED 6131329954,
CI 15/15); run 20261201-115241 PASS (greeting 3.94 s participant-side /
0.61 s server-side). cp6 PR #2881 MERGED `bb49c594` 19:02:39 IST (M12 paired
verdict VERIFIED 6132154016, CI 15/15); run 20261201-125459 PASS
(greeting 1.53 s participant-side / 0.86 s server-side). cp7 PR #2885
OPEN (head `0eb06770`, CI 15/15; paired verdict assigned to Muse TP13,
fuse 21:00 IST, not yet filed at cp8 filing); run 20261201-135137 PASS
(greeting 0.70 s participant-side / 0.61 s server-side).

## 1. Calm check — 2026-12-01 14:51:50 UTC (20:21:50 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.56 / 0.54 / 0.43**; host uptime 7 days 10:42 — no reboot.
  Host RAM 1905 MB total, **860 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp7.
- No participant process running; latest prior run `20261201-143509`
  **closed** (another worker's run, state closed 14:46:42 UTC = 20:16:42 IST,
  full artefacts) — the window was free. First-in-time governs; cp8 launched
  into the free window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-145257`

- Launched 14:52:58 UTC (20:22:58 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp8.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 14:52:59.626 UTC, verified alive afterwards); the kill
  touched only the wrapper, same as cp2–cp7.
- Participant connected 14:52:59.626 UTC; agent `agent-AJ_JB9Da9L7g7PL`
  joined 14:53:05.147 (**~5.52 s after connect** — the slowest agent join
  of cp1–cp8; cp5 was 3.79 s, cp7 was 0.55 s); agent track published
  14:53:05.321.
- Call 14:52:58–15:04:34 UTC (20:22–20:34 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_JB9Da9L7g7PL`).
- Artefacts: `/tmp/frd005/runs/20261201-145257/` on FRIDAY-Server
  (`journal.txt` 40,924 B, `results.json` 4,645 B,
  `results.md` 1,833 B, timeline 3,791 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (15:08:40 UTC): load 0.39 / 0.68 / 0.66, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: LiveKit worker flagged full capacity 14:53:00.451 UTC (load
  0.7618 > 0.7), below capacity 14:53:01.953 UTC — transient ~1.5 s at
  session start, plausibly the cause of the slow agent join (the worker
  was at full capacity when the job arrived). Run otherwise unaffected.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the memory_remember and
goodbye windows (see §4). First-hand journal read overturns both: the
answers ARE in the journal. All 7 probes PASS on content + latency.
Recall PASSED on the scorer this run.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 5.71 | 8.0 | — | (agent spoke; see §3 note) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,425.19, with 29 open positions and 87 closed trades recorded in the ledger. Live trading remains blocked by the fail-closed guard, so this is currently the demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "There were exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 12:00 AM on Wednesday, December 2, 2026, in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 5.706485271453857,
delegation −7.594073534011841, followup −2.498776435852051, clock
−1.9491968154907227, remember −3.9470834732055664, recall
−1.5392422676086426, goodbye −2.718129873275757. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp7.

- **Greeting onset: 5.71 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS, but the slowest participant-side
  greeting of the eight runs (cp1–cp7: 0.52–3.94 s).** Worker
  decomposition line (journal 14:53:05.793 UTC, TASK-VOI-026):
  **job-to-connect 0.12 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side; cp1–cp5 and cp7 were
  0.61 / 0.61 / 0.61 / 0.60 / 0.61 / 0.61 s — essentially unchanged;
  cp6's 0.86 s excursion did not repeat). The participant-side rise is
  entirely the late agent join (5.52 s; the full-capacity flag at
  14:53:00–14:53:02 is the likely cause) — the gateway itself is stable.
  Still 1.4x inside the bar; flagged, not a failure.
- **Greeting content note:** "Hello Surendra! I am FRIDAY, here and ready
  to listen." followed by a Telugu sentence — the first Telugu greeting
  in the cp series. Content still PASS (agent spoke, addressed Surendra);
  noted as a variation, not a defect.
- **Delegation PASS** (balance 10,425.19, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp7 (10,421.22 / 29 open /
  87 closed → 10,425.19 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b45-4ab782`, dispatched 14:57:14.567 UTC, result
  14:57:29.588 UTC (15.02 s); answer verbalized 14:57:44.953 UTC.
- **Clock PASS:** "12:00 AM on Wednesday, December 2, 2026" at ~15:00 UTC
  — exact (15:00 UTC = 00:00 JST Dec 2).
- **Memory remember PASS** (brain `b46-fc6d64`, dispatched 15:01:26.286 UTC,
  result 15:01:30.896 UTC in 4.61 s): "Got it, Boss — locked in: my
  favorite color is teal. That's mine to keep now. That one's pinned —
  it never fades." (verbalized 15:01:39.261 UTC). See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 15:02:35.996 UTC
  (brain `b47-e2a326`, dispatched 15:02:28.874 UTC, result 15:02:33.516 UTC
  in 4.64 s). Caveat as in prior runs: "teal" was already stored, so this
  verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Have a wonderful day ahead, and
  I'll be right here whenever you need me." (user final 15:03:38.251 UTC;
  answer 15:03:38.262 UTC — 10 ms after). See §4.

Sent-vs-queued counters (journal 15:04:34 UTC): queued
(`plugin_send_audio_events`) 13,791; sent
(`plugin_sent_audio_events`) 13,777; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

Delivery-watch "ERROR" lines in the journal (one per brain turn, e.g.
14:57:45.289 UTC for `b45-4ab782`) are benign no-op notices: "state=answered
verbalized by the model itself (substance verified against the settled
reply); no watch delivery needed" — logged at ERROR level, not a failure.

## 4. memory_remember + goodbye — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 15:01:26.267 UTC user final "Please remember this for me. My
  favorite color is teal." Brain `b46-fc6d64` dispatched 15:01:26.286 UTC.
  **15:01:39.261 UTC: assistant "Got it, Boss — locked in: my favorite
  color is teal. That's mine to keep now. That one's pinned — it never
  fades."** — in the journal (conversation_item_added role=assistant,
  livekit_worker.py line 4213); the scorer's ordered-answer extraction
  missed it (`journal_order_answers` holds 5 entries, no remember) and
  labelled the turn UNVERIFIED ("no answer inside this turn's journal
  window; answers arrived out of order").
- Goodbye: 15:03:38.251 UTC user final "That is all for now. Goodbye."
  (final=True; conversation_item_added role=user 15:03:38.252 UTC).
  **15:03:38.262 UTC: assistant "Goodbye, Surendra. Have a wonderful day
  ahead, and I'll be right here whenever you need me."** — in the journal
  (same line 4213), 10 ms after the user final; the scorer missed it the
  same way and labelled the turn UNVERIFIED.
- Recall PASSED on the scorer this run. Same out-of-order attribution
  artefact as runs 18, 23, 24, cp1–cp7 (there UNVERIFIED on remember,
  cp3 on goodbye, cp5 on both memory turns) — the answers are present in
  the journal seconds (remember) / milliseconds (goodbye) after their
  prompts.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
an eighth time: greeting onset **0.61 s connect-to-first-audio server-side
against the 8 s bar** (participant-side 5.71 s — slowest of the eight runs,
driven entirely by the 5.52 s agent join under a transient full-capacity
flag; gateway unchanged), all 7 probes inside latency limits, content PASS
on journal read (scorer overall UNVERIFIED solely on the memory +
goodbye window-attribution artefact, §4 — both answers are in the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory/goodbye artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
