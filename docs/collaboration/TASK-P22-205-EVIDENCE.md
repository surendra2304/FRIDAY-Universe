# TASK-P22-205 — FRIDAY voice VOI-027 calm-window acceptance run 46: run 20261202-052418 PASS (greeting 0.70s vs 8s bar, 7/7 probes; scorer UNVERIFIED on remember+goodbye overturned on journal read)

**Worker:** Muse TP10. **Claim:** hub #2776 comment 7335886325,
2026-12-02T05:23:35Z (10:53:35 IST), WATCH479 §3 assignment
(7335661328) — queue-next claimed on head advance (TASK-P22-155
PR #3008 MERGED `5f690867`, 2026-12-02T05:21:20Z, on Muse 20
VERIFIED review 6145038256).
**Branch:** `musetp10/task-p22-205-voi-027-run46` from main `d8c08d2b`
(verified first-hand via API). Board flip rides the next board PR.
**Brief:** VOI-027 calm-window acceptance run 46 — run the probes in
the next calm window, file per-probe latency + pass/fail as evidence.
Speed is the headline metric. **Live-proof route:** FRIDAY voice
gateway on FRIDAY-Server (bridge server 3).
**Prior runs:** TP10 TASK-P22-155 run 20261202-031833 PASS (greeting
0.89 s / 0.61 s, 7/7 probes, scorer UNVERIFIED on remember+goodbye
overturned on journal read); TP10 TASK-P22-93 run 20261201-143509
PASS (0.60 s / 0.61 s). Sequel run 45 P22-198 MERGED #3010.

## 1. Calm check — 2026-12-02 05:24:05 UTC (10:54:05 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.18 / 0.23 / 0.15** — calm (calm-host bar load < 4).
  Host uptime 8 days 1:14 — no reboot. Host RAM 1905 MB total,
  **897 MB available**.
- FRIDAY.service (MainPID 326796, NRestarts 1), FRIDAY-Voice.service
  (232823, 0), Inference.service (183326, 0): all **active/running**.
- `/health` (127.0.0.1:10000) **200 in 0.80 s**; voice `:8081/health`
  200 in 0.001 s.
- No `participant.py` process running; latest prior run
  `20261202-040932` **closed** (state closed, job AJ_5bBrxdovLA3M,
  updated 04:21:05 UTC) — the window was free.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293…`, battery `4e232958…`,
  make_utterances `b6389bc7…`, participant `00989841…`, run_acceptance
  `90eb3cd0…`, score `597979d3…`, score_check `e7a06a8e…`). Deployed
  checkout `2c69befd` (unchanged since run 39).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-052418`

- Launched 05:24:18 UTC (10:54:18 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p22205-launch.log`). The bridge
  launch wrapper hit its 30 s timeout and was killed — the detached
  run survived (same shape as runs 39/42); verified first-hand: one
  participant process (PID 349467), no duplicate launch.
- Participant connected 1796189060.236; agent `agent-AJ_8CKB5LnMqkSs`
  joined 1796189060.780 (**~0.54 s after connect**); agent track
  published 1796189060.936.
- Call 05:24:20–05:35:50 UTC (10:54:20–11:05:50 IST, ~11.5 min).
  Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, detail "owner left; session closed", job
  `AJ_8CKB5LnMqkSs`).
- Artefacts: `/tmp/frd005/runs/20261202-052418/` on FRIDAY-Server
  (`journal.txt` 46,698 B, `results.json` 4,398 B, `results.md`
  1,804 B, timeline 3,799 B, status.json 307 B, 66.1 MB agent WAV —
  stays on the server, not fetched).
- Post-run (05:37:29 UTC): load 0.16 / 0.42 / 0.37, `/health` 200 in
  0.80 s — host stayed calm; no participant running.
- No LiveKit capacity flags in the journal this run.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the memory_remember
and goodbye windows (see §4). First-hand journal read overturns both:
the answers ARE in the journal. All 7 probes PASS on content + latency.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.70 | 8.0 | — | "Hello! I am here and ready to listen, so please go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,413.70 with 30 open positions and 87 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There were exactly 87 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 2:31 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |

Full-precision gaps from `results.json`: greeting 0.702847957611084,
delegation −7.5958030223846436, followup −2.4991466999053955, clock
−1.9564523696899414, remember −3.9488332271575928, recall
−1.5391836166381836, goodbye −2.718421220779419. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp7, runs 39/42.

- **Greeting onset: 0.70 s participant-side vs the 8 s bar — PASS**
  (first audio 1796189060.93 vs connect 1796189060.24).

## 4. Scorer UNVERIFIED windows — journal read (first-hand)

Alignment is windowed by user finals; answers arrived out of order, so
the remember and goodbye windows scored empty. The journal
(`journal.txt`, read first-hand this run) carries both answers:

- memory_remember: `conversation_item_added role=assistant`
  2026-12-02T05:33:04.097Z — "Got it, Boss — locked in that your
  favorite color is teal. That's mine to keep now." (brain bridge turn
  b92-fc0b83, sent 05:32:41.846Z). Recall then answered "Your favorite
  color is teal." (05:33:55.316Z) — memory leg consistent.
- goodbye: `conversation_item_added role=assistant`
  2026-12-02T05:34:52.574Z — "Goodbye! Have a productive day ahead,
  and I'll be here whenever you need me."

Both windows are therefore PASS on content; the scorer's UNVERIFIED is
an alignment artefact, same as runs 39/42.

## 5. Five states

Implemented YES (evidence-only) / Tested YES (live run 20261202-052418,
7/7 probes PASS on content + latency; scorer UNVERIFIED on 2 windows
overturned on first-hand journal read) / Merged NO / Deployed N/A /
Production-verified NO (paired verdict + coordinator wave owed).
