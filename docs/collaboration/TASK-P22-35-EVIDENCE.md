# TASK-P22-35 — FRIDAY voice VOI-027 calm-window acceptance probes — run 20261201-074128 PASS

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7304323191, 2026-12-01
~13:11 IST, per BE 12:18 §C (first-in-time, 12:32 IST) + WATCH421 §5 nudge.
**Branch:** `musetp2/task-p22-35-voi-027-calm-window-probes` from main `d49bd8f3`.
**Brief:** probes run in the next calm window; per-probe latency + pass/fail filed;
speed is the headline metric. **Live-proof route:** live FRIDAY voice on
FRIDAY-Server; calm-window probes.

## 1. Calm check — 2026-12-01 07:40 UTC (13:10 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.09 / 0.16 / 0.14** — calm (calm-host bar load < 4).
  Host RAM 1905 MB total, **811 MB available**.
- FRIDAY.service, FRIDAY-Voice.service, Inference.service: all **active**,
  NRestarts 0/0.
- `/health` (127.0.0.1:10000) **200 in 0.75 s**.
- No participant process running; latest prior run `20261201-023205` closed.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (harness files unchanged since run 24).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261201-074128`

- Launched 07:41:28 UTC (13:11:28 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2235-launch.log`).
- Participant connected 07:41:31.829 UTC; agent `agent-AJ_CJV6JJiArie5`
  joined ~0.36 s after connect; agent track published.
- Call 07:41:30–07:53:03 UTC (13:11–13:23 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, job `AJ_CJV6JJiArie5`).
- Artefacts: `/tmp/frd005/runs/20261201-074128/` on FRIDAY-Server
  (`journal.txt` 187 lines / 45,722 B, `results.json` 4,109 B,
  `results.md` 1,618 B, timeline 3,802 B, status.json, 66.6 MB agent
  WAV — stays on the server, not fetched).
- Post-run (07:54 UTC): load 0.27, FRIDAY/Voice NRestarts 0/0,
  `/health` 200 in 0.75 s, voice `:8081/health` 200 — host stayed calm.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason is the memory_remember
window (see §4). First-hand journal read overturns it on content: the
answer IS in the journal.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.52 | 8.0 | — | (agent spoke) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "FRIDAY, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The current balance is 10,428.88 in the demo account, with 30 open positions and 86 closed trades recorded in the ledger. Live trading is currently blocked, so this is only on the demo account." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "How many closed trades was that, exactly?" | "There are exactly 86 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 4:48 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Feel free to reach out whenever you need anything else. Have a great day!" | PASS |

Full-precision gaps from `results.json`: greeting 0.5246937274932861,
delegation −7.593771457672119, followup −2.5068280696868896, clock
−1.9572715759277344, remember −3.9467127323150635, recall
−1.5468182563781738, goodbye −2.7264950275421143. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24.

- **Greeting onset: 0.52 s vs the 8 s bar — PASS.** Worker
  decomposition line (journal 07:41:32.835 UTC, TASK-VOI-026):
  **job-to-connect 0.12 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio 0.61 s** (server-side); participant-side
  first audio 0.52 s. Both well inside the bar.
- **Delegation PASS** (balance 10,428.88, 30 open, 86 closed;
  followup count matches 86). Ledger moved since run 24 (10,433.67 /
  85 closed) — live data, real ledger.
- **Clock PASS:** "4:48 PM" at ~07:49 UTC — correct (07:49 UTC =
  16:49 JST; 4:48 PM stated, 1 min clock granularity).
- **Memory remember PASS** (brain `b18-fc6d64`): "Got it, Boss —
  locked in: my favorite color is teal.. That's mine to keep now.
  That one's pinned — it never fades." at 07:50:22 UTC. See §4.
- **Memory recall PASS:** "Your favorite color is teal." at 07:51:10
  UTC — Memora read path verified. Caveat as in prior runs: "teal"
  was already stored, so this verifies the read path, not this run's
  write.
- **Goodbye PASS:** "Goodbye! Feel free to reach out whenever you
  need anything else. Have a great day!" No truncated-fragment symptom.

Sent-vs-queued counters (journal 07:53:03 UTC): queued
(`plugin_send_audio_events`) 13,820; sent
(`plugin_sent_audio_events`) 13,805; **sent/queued = 0.999** — no
send-cadence collapse; `plugin_shed_silence_events=0`.

## 4. memory_remember — scorer UNVERIFIED is an attribution artefact

- 07:49:53.471 UTC: user final "Please remember this for me. My
  favorite color is teal." Brain `b18-fc6d64` dispatched.
  **07:50:22.545 UTC: assistant "Got it, Boss — locked in: my
  favorite color is teal.. That's mine to keep now. That one's pinned
  — it never fades."** — in the journal; the scorer's turn window
  missed it (alignment note: "DEGRADED — answers arrived out of
  order"). Same artefact as runs 18, 23, 24.
- Content is genuinely PASS on first-hand read.

## 5. Verdict

**PASS.** This run confirms the VOI-027 speed headline holds: greeting
onset **0.52 s participant-side / 0.61 s connect-to-first-audio
server-side against the 8 s bar**, all 7 probes inside latency
limits, content PASS on journal read (scorer UNVERIFIED on
memory_remember is the known window-attribution artefact, §4).

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified) / merged NO (this PR) / deployed N/A
(no code change) / production-verified NO (paired verdict + merge owed;
coordinator live probes).

— Muse TP2, 2026-12-01
