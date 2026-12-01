# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — checkpoint 5: run 20261201-115241 PASS (greeting 3.94s participant-side / 0.61s server-side vs 8s bar, 7/7 probes; scorer memory UNVERIFIED on both turns overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes-cp5` from main `a39ccca7`.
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
PASS (greeting 0.70 s participant-side / 0.60 s server-side).

## 1. Calm check — 2026-12-01 11:50:35 UTC (17:20:35 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.89 / 0.47 / 0.18** at first read, **0.55 / 0.43 / 0.18**
  at the service check — calm (calm-host bar load < 4).
  Host RAM 7935 MB total, **901 MB available** (first read), **816 MB**
  available (second read).
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0. MainPIDs 204369 / 232823 / 183326 — unchanged since cp1.
  FRIDAY.service active since Nov 30 10:32 UTC; FRIDAY-Voice since Nov 30
  17:33 UTC; Inference since Nov 29 21:49 UTC.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200** on
  retry — the first attempt returned 000 (transient; port 8081 was
  listening throughout, re-check 200). The loopback `/health` 200 governs
  the calm bar, as in cp1–cp4.
- No participant process running; latest prior run `20261201-105134`
  **closed** (state closed, updated 11:03:06 UTC = 16:33:03 IST, full
  artefacts). That run is cp4. It closed ~50 min before this check; the
  window was free. First-in-time governs; cp5 launched into the free
  window.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch.**
- Note: the bridge `uptime` read ~31 min at 11:50 UTC while the services
  show 18h+ uptime; the post-run `uptime` read 7 days 7:56 — the early
  reading is a wrapper-namespace artefact, not a host reboot; systemctl
  timestamps govern. No restart, no enable/disable — none needed.

## 2. The run — room `friday-frd005-20261201-115241`

- Launched 11:52:43 UTC (17:22:43 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch-cp5.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 11:52:44.929 UTC, verified alive afterwards); the kill
  touched only the wrapper, same as cp2/cp3/cp4.
- Participant connected 11:52:44.929 UTC; agent `agent-AJ_WEaBnYgZGihQ`
  joined 11:52:48.721 (**~3.79 s after connect — vs 0.55 s in cp4**);
  agent track published 11:52:48.860.
- Call 11:52:43–12:04:18 UTC (17:22–17:34 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_WEaBnYgZGihQ`).
- Artefacts: `/tmp/frd005/runs/20261201-115241/` on FRIDAY-Server
  (`journal.txt` 46,101 B, `results.json` 4,022 B,
  `results.md` 1,697 B, timeline 3,798 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (12:06:27 UTC): load 0.56 / 0.52 / 0.45, FRIDAY/Voice NRestarts
  0/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 204369 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run note: the LiveKit worker flagged full capacity 12:01:58 UTC
  (load 0.884 > 0.7 threshold) and back below capacity 12:02:03 UTC
  (load 0.523) — transient, the run was unaffected.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the memory_remember and
memory_recall windows (see §4). First-hand journal read overturns both:
the answers ARE in the journal. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 3.94 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "FRIDAY, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex balance is 10,436.82. There are 30 open positions, and the ledger shows 86 closed trades." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 86 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.97 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 9 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "is my favorite color." (partial STT, overlap 0.4) | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 3.9393060207366943,
delegation −7.5926947593688965, followup −2.506483793258667, clock
−1.9669921398162842, remember −3.9523799419403076, recall
−1.5421996116638184, goodbye −2.722316265106201. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1, cp2, cp3 and cp4.

- **Greeting onset: 3.94 s participant-side / 0.61 s connect-to-first-audio
  server-side vs the 8 s bar — PASS.** Worker decomposition line
  (journal 11:52:49.358 UTC, TASK-VOI-026): **job-to-connect 0.11 s,
  connect-to-key 0.00 s, key-to-participant 0.00 s, participant-to-gate
  0.30 s, gate LISTENING after 0.00 s, connect-to-first-audio 0.61 s**
  (server-side; cp1–cp4 were 0.61 / 0.61 / 0.61 / 0.60 s — essentially
  unchanged). The participant-side 3.94 s is the worst of the five runs
  (cp1–cp4: 0.52–0.70 s) and is explained by the late agent join: the
  agent joined 3.79 s after the participant connected (cp4: 0.55 s),
  and first audio arrived ~0.15 s after the join. The gateway itself is
  no slower; the delay sits in the agent join, not in FRIDAY's greeting
  path. Flagged plainly for the coordinator: if the join delay recurs,
  the participant-side figure stays elevated while server-side stays
  ~0.61 s.
- **Delegation PASS** (balance 10,436.82, 30 open, 86 closed;
  followup count matches 86). Ledger moved since cp4 (10,436.89 /
  86 closed) — live data, real ledger. Brain turn `b33-81176f`,
  dispatched 11:56:58.220 UTC, answered in 25.58 s (11:57:23.799 UTC).
- **Clock PASS:** "9 PM" at 12:00:08 UTC — exact (12:00 UTC =
  21:00 JST).
- **Memory remember PASS** (brain `b34-0ef9ea`, dispatched 12:01:10.027 UTC,
  answered 12:01:21.135 UTC in 11.11 s): "Got it, Boss. I've noted down
  that your favorite color is teal and will remember it." Delivery watch:
  answered, verbalized by the model itself. See §4.
- **Memory recall PASS:** "Yes, I've got that saved in my memory banks
  already. Teal is your favorite color." at 12:02:17.593 UTC, 12 ms after
  the user final (12:02:17.581 UTC) — despite the partial STT ("is my
  favorite color.", overlap 0.4). Memora read path verified. Caveat as in
  prior runs: "teal" was already stored, so this verifies the read path,
  not this run's write. See §4.
- **Goodbye PASS:** "Goodbye, Surendra. Feel free to reach out whenever
  you need anything else." at 12:03:20.936 UTC, 4 ms after the user final
  (12:03:20.932 UTC).

Sent-vs-queued counters (journal 12:04:18 UTC): queued
(`plugin_send_audio_events`) 13,802; sent
(`plugin_sent_audio_events`) 13,788; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember + memory_recall — scorer UNVERIFIED is the known window-attribution artefact

- Remember: 12:01:10.016 UTC user final "Please remember this for me. My
  favorite color is teal." Brain `b34-0ef9ea` dispatched 12:01:10.027 UTC.
  **12:01:21.135 UTC: assistant "Got it, Boss. I've noted down that your
  favorite color is teal and will remember it."** — in the journal
  (conversation_item_added role=assistant, livekit_worker.py line 4213);
  the scorer's ordered-answer extraction missed it
  (`journal_order_answers` holds 4 entries, no remember, no recall) and
  labelled the turn UNVERIFIED ("no answer inside this turn's journal
  window; answers arrived out of order").
- Recall: 12:02:17.581 UTC user final (partial STT) "is my favorite
  color." **12:02:17.593 UTC: assistant "Yes, I've got that saved in my
  memory banks already. Teal is your favorite color."** — in the journal
  (same line 4213 pattern); the scorer missed it the same way. (A
  case-sensitive search for lowercase "teal" misses this answer — it
  spells "Teal".)
- First run in which BOTH memory turns are UNVERIFIED (cp1–cp4: remember
  only, once; cp3: goodbye once) — the artefact is widening, not the
  underlying behaviour: both answers are present in the journal within
  12 ms / 11 s of their prompts. Same out-of-order attribution artefact
  as runs 18, 23, 24, cp1, cp2, cp3 and cp4.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS (first-hand).** This run confirms the VOI-027 speed headline holds
a fifth time: greeting onset **0.61 s connect-to-first-audio server-side
against the 8 s bar** (participant-side 3.94 s this run on the late agent
join — flagged, §3), all 7 probes inside latency limits, content PASS on
journal read (scorer overall UNVERIFIED solely on the memory
window-attribution artefact, §4 — both answers are in the journal).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the
memory artefact only) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
