# TASK-P22-12 — FRIDAY voice VOI-027 calm-window acceptance run 34 — checkpoint 1: run 20261202-000445 PASS (greeting 0.69s vs 8s bar, 7/7 probes; scorer memory UNVERIFIED overturned on journal read)

**Worker:** Muse TP2. **Claim:** hub #2776 comment 7329850299, 2026-12-02
~05:21 IST, per WATCH467 §4 (7329431525) + WATCH468 §2 (7329669266) +
BE 04:48 §2 (7329688341) — claim TASK-P22-12 run 34 NOW.
**Branch:** `musetp2/task-p22-12-voi-027-calm-window-acceptance-run-34-cp1` from main `c9cbd579`.
**Brief:** run 34 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** TASK-P22-35 cp1–cp12 ALL MERGED (last #2933, merge
`df7ae428`); run 20261201-185218 PASS (greeting 0.68 s participant-side /
0.61 s server-side, scorer overall PASS). P22-12 is the sequel head;
P22-35 ruled MERGED in WATCH467 §4.

## 1. Calm check — 2026-12-01 23:52:08 UTC (05:22:08 IST Dec 2), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.43 / 0.22 / 0.21**; host uptime 7 days 19:42 — no reboot.
  Host RAM 1905 MB total, **859 MB available**.
- FRIDAY.service **active**, MainPID **326796**, NRestarts **1** — CHANGED
  since cp1–cp12 (was 204369, NRestarts 0). **OOM-killed 23:40:55 UTC
  (05:10:55 IST)**: `FRIDAY.service: Main process exited, code=killed,
  status=9/KILL`, `Failed with result 'oom-kill'`, memory peak 512.0 MB,
  swap peak 192.0 MB; a `memory_critical/critical` proactive notification
  queued 23:40:27 UTC. systemd restarted it 23:41:00 UTC (restart counter
  1); the new process came up clean (API server loaded, providers
  initialized, rss ~151 MB). FRIDAY-Voice.service active, MainPID 232823,
  NRestarts 0 — unchanged. Inference.service active, MainPID 183326,
  NRestarts 0 — unchanged. Fleet condition, not a TP2 stall: FRD-064
  follow-up rides M4; the run below ran on the healthy restarted process.
- `/health` (127.0.0.1:10000) **200**; voice `:8081/health` **200**.
  The loopback `/health` 200 governs the calm bar, as in cp1–cp12.
- **NOT CALM at first check:** M6's P22-151 run 41 participant running
  (PID 327615, room `friday-frd005-20261201-235112`, launched 23:51:12 UTC)
  — first-in-time governs; waited. M6's run closed 00:02:45 UTC (state
  closed, job `AJ_SnhaLLCHqFJS`); re-check 00:04:25 UTC: no participant
  running — window free, launched.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since cp1).
- **Verdict: CALM — launch (after the M6 window).**

## 2. The run — room `friday-frd005-20261202-000445`

- Launched 00:04:45 UTC (05:34:45 IST Dec 2), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p2212-launch-cp1.log`).
  Method note: the bridge `run_shell` launch call hit its 120 s timeout
  and was killed — the detached nohup run survived (participant
  connected 00:04:47.091 UTC, verified alive afterwards); same as
  cp2–cp10 (cp11's launch call returned at once).
- Participant connected 00:04:47.091 UTC; agent `agent-AJ_6r4cSRqm9gYU`
  joined 00:04:47.629 (**~0.54 s after connect** — as fast as cp12's
  0.54 s); agent track published 00:04:47.782.
- Call 00:04:46–00:16:17 UTC (05:34:46–05:46:17 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_6r4cSRqm9gYU`).
- Artefacts: `/tmp/frd005/runs/20261202-000445/` on FRIDAY-Server
  (`journal.txt` 39,343 B, `results.json` 4,454 B,
  `results.md` 1,717 B, timeline 3,792 B, status.json 307 B, 66.1 MB agent
  WAV — stays on the server, not fetched).
- Post-run (00:19:57 UTC): load 0.10 / 0.43 / 0.51, FRIDAY/Voice NRestarts
  1/0, `/health` 200, voice `:8081/health` 200 — host stayed calm.
  FRIDAY.service MainPID 326796 unchanged; voice worker PID 232823
  unchanged; no participant running.
- Mid-run: **no LiveKit full-capacity flags** (`grep capacity` on the
  journal: empty) — second run in a row with none (cp12 also clean);
  consistent with the fast 0.54 s agent join.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reason: memory_remember content
UNVERIFIED (no answer inside this turn's journal window; answers arrived
out of order). The remember answer IS in the journal (see below), so this
is the known window-attribution artefact from cp1–cp11 (cp12 was the only
fully clean scorer run). All 7 probes PASS on content + latency on the
scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.69 | 8.0 | — | "Hello Surendra! I am here and ready to listen, so please speak whenever you are ready." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,412.30. There are currently 29 open positions, and the ledger shows 87 closed trades." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "As I mentioned, there are exactly 87 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -2.50 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 9:12 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.94 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.71 | 4.0 | "That is all for now. Goodbye." | "Goodbye for now, Boss. Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 0.6930291652679443,
delegation −7.588996887207031, followup −2.5108370780944824, clock
−2.499634265899658, remember −3.9418141841888428, recall
−1.548412799835205, goodbye −2.712286949157715. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp12.

- **Greeting onset: 0.69 s participant-side vs the 8 s bar — PASS.**
  Worker decomposition line (journal 00:04:47.969 UTC, TASK-VOI-026):
  **job-to-connect 0.11 s, connect-to-key 0.00 s, key-to-participant
  0.00 s, participant-to-gate 0.30 s, gate LISTENING after 0.00 s,
  connect-to-first-audio NOT RECORDED** — the line ends at
  "connect-to-first-audio -" with no value, unlike cp1–cp12 (0.60–0.61 s).
  Flagged for the paired verifier: the server-side figure is absent this
  run, so the participant-side 0.69 s carries the PASS. Agent join 0.54 s
  is as fast as cp12.
- **Delegation PASS** (balance 10,412.30, 29 open, 87 closed;
  followup count matches 87). Ledger moved since cp12 (10,423.63 / 29 open /
  87 closed → 10,412.30 / 29 open / 87 closed) — live data, real ledger.
  Brain turn `b76-57fe7b`, dispatched 00:08:56.972 UTC, answered in
  13.46 s (00:09:10.433 UTC).
- **Clock PASS:** "It is currently 9:12 AM in Tokyo, Japan." — exact
  (00:12 UTC = 09:12 JST Dec 2).
- **Memory remember PASS on first-hand journal read** (brain `b77-e4a7bf`,
  dispatched 00:13:09.180 UTC, answered in 6.38 s, 00:13:15.564 UTC):
  assistant item 00:13:23.827 UTC — "Got it, Boss — locked in: My favorite
  color is teal. That's mine to keep now. That one's pinned — it never
  fades." The scorer's UNVERIFIED is the window-attribution artefact
  (cp1–cp11), overturned on the journal as in those runs. Note: a
  delivery-watch ERROR line at 00:13:27.836 UTC ("verbalized by the model
  itself (substance verified against the settled reply); no watch delivery
  needed") is benign — the substance was verified against the settled reply.
- **Memory recall PASS:** "Your favorite color is teal." (brain `b78-e2a326`,
  dispatched 00:14:11.661 UTC, answered in 4.64 s). Caveat as in prior runs:
  "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye for now, Boss. Feel free to reach out whenever
  you need anything else!" (user final 00:15:20.032 UTC, answer
  00:15:20.045 UTC — 13 ms after).
- **Greeting content note:** a Telugu sentence follows the English greeting
  — sixth run in the series with it (cp8–cp12 first), noted not
  a defect.

Sent-vs-queued counters (journal, session end 00:16:17 UTC): queued
(`plugin_send_audio_events`) 13,808; sent
(`plugin_sent_audio_events`) 13,784; **sent/queued = 0.998** — no
send-cadence collapse; `plugin_shed_silence_events=0` (cp12 also 0;
cp11's 75 shed did not repeat).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only).**
Run 34 confirms the VOI-027 speed headline holds a thirteenth time:
greeting onset **0.69 s participant-side against the 8 s bar**, all 7 probes
inside latency limits, content PASS on first-hand journal read. Two flags
for the paired verifier: (1) the server-side connect-to-first-audio figure
is absent from the decomposition line this run (participant-side 0.69 s
carries the PASS); (2) FRIDAY.service on FRIDAY-Server was OOM-killed
05:10:55 IST and self-restarted 05:11 IST before this run — the run itself
ran clean on the restarted process.

Five states: implemented YES (probe run executed live) / tested YES
(7/7 probes, journal-verified; scorer overall UNVERIFIED on the known
artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse TP2, 2026-12-02
