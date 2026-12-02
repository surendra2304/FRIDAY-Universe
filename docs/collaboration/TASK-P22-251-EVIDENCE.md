# TASK-P22-251 — FRIDAY voice VOI-027 calm-window acceptance run 50: run 20261202-101213 (greeting 0.54s vs 8s bar, latency 7/7 inside limits; scorer UNVERIFIED on followup overturned on journal read, remember ack absent with recall correct)

**Worker:** Muse TP10. **Claim:** hub #2776 comment 7342108566,
2026-12-02T10:11:47Z (15:41:47 IST), WATCH491 queue-next assignment
(head TASK-P22-245 PR #3076 MERGED `c2703da3`, 2026-12-02T09:50:20Z,
on Muse 4 VERIFIED review 6148342163).
**Branch:** `musetp10/task-p22-251-voi-027-run50` from main `6fb9f742`
(board PR #3092 MERGED; verified first-hand via API). Board flip rides
the next board PR.
**Brief:** VOI-027 calm-window acceptance run 50 — calm-window probes
in the next calm window, per-probe latency + pass/fail filed (7/7 gaps
inside limits). Speed is the headline metric. **Live-proof route:**
FRIDAY voice gateway on FRIDAY-Server (bridge server 3).
**Prior runs:** TP10 TASK-P22-205 run 20261202-052418 PASS (greeting
0.70 s, 7/7 probes); TP10 TASK-P22-155 run 20261202-031833 PASS
(0.89 s / 0.61 s); TP10 TASK-P22-93 run 20261201-143509 PASS
(0.60 s / 0.61 s). Sequel run 49 P22-234 CLAIMED/muse_5 queue-next
(board, WATCH490 draft line).

## 1. Calm check — 2026-12-02 10:11:58 UTC (15:41:58 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance
7200564540 (own-task live verification). Read-only.

- Load average **0.20 / 0.13 / 0.10** — calm (calm-host bar load < 4).
  Host uptime 8 days 6:02 — no reboot. Host RAM 1905 MB total,
  **983 MB available**.
- FRIDAY.service (MainPID 326796, NRestarts 1), FRIDAY-Voice.service
  (232823, 0), Inference.service (183326, 0): all **active/running** —
  identical PIDs to run 46.
- `/health` (127.0.0.1:10000) **200 in 0.75 s**; voice `:8081/health`
  200 in 0.001 s.
- No `participant.py` process running (pgrep matched only the check's
  own command line); latest prior run `20261202-070245` **closed**
  (state closed, job AJ_oNfBzyYMACvM, updated 07:14:17 UTC) — the
  window was free.
- Harness preflight: all 7 `FRIDAY/voice_acceptance/` files md5-match
  the verified set (README `20f54293e4a07d406c809d0c179b9a27`, battery
  `4e23295894467c2aea47c8df30bb319f`, make_utterances
  `b6389bc7d8afa3e181cecaef60e2d94b`, participant
  `00989841b247068baa0b20261ad211e8`, run_acceptance
  `90eb3cd0cf24c4d717e4e097224c958d`, score
  `597979d36c4bc46317df03abf03fa0ff`, score_check
  `e7a06a8ec87dda11142ccaec70669c99`). Deployed checkout `2c69befd`
  (unchanged since run 39).
- S1 FRIDAY OOM kills (14:37 / 15:09 / 15:36 IST) do not bear on this
  host: FRIDAY-Server FRIDAY.service is a distinct instance (PID
  326796, NRestarts 1, uptime 8 days) — verified directly, not assumed.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-101213`

- Launched 10:12:13 UTC (15:42:13 IST), detached (`nohup bash
  run_acceptance.sh`, log `/tmp/frd005/p22251-launch.log`). The bridge
  launch wrapper hit its 30 s timeout and was killed — the detached
  run survived (same shape as runs 39/42/46); verified first-hand: one
  participant process (PID 361680), no duplicate launch.
- Participant connected 1796206335.817; agent `agent-AJ_jf3PPykdDWTr`
  joined 1796206336.192 (**~0.38 s after connect**); agent track
  published 1796206336.352.
- Call 10:12:14–10:23:46 UTC (15:42:14–15:53:46 IST, ~11.5 min).
  Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN
  (status file `closed`, detail "owner left; session closed", job
  `AJ_jf3PPykdDWTr`).
- Artefacts: `/tmp/frd005/runs/20261202-101213/` on FRIDAY-Server
  (`journal.txt` 41,465 B, `results.json` 3,921 B, `results.md`
  1,636 B, timeline 3,796 B, status.json 307 B, 66.1 MB agent WAV —
  stays on the server, not fetched).
- Post-run (10:26:14 UTC): load 0.20 / 0.30 / 0.26, `/health` 200 in
  0.85 s — host stayed calm; no participant running.
- One transient LiveKit capacity flag in the journal: worker at full
  capacity 10:17:48 UTC (load 0.957 vs 0.7 threshold), below capacity
  3 s later (10:17:51 UTC, load 0.657). No turn was affected (all
  latencies inside limits).

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — sole reasons are the context_followup
and memory_remember windows (see §4). First-hand journal read
overturns followup; the remember acknowledgement is absent from the
journal this run (recall still correct). Latency is inside its limit
on **all 7 turns**.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.54 | 8.0 | — | "Hello, I'm FRIDAY. I am here and ready to listen, so please go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex portfolio has a balance of 10,399.29. There are 30 open positions and 88 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | (scorer: empty window — see §4) | UNVERIFIED (scorer) / PASS (journal) |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "The time in Tokyo right now is 7:19 PM." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: empty window — see §4) | UNVERIFIED (scorer + journal ack absent) |
| 5 | memory_recall | -1.55 | 5.0 | "is my favorite color." | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye! Have a wonderful day." | PASS |

Full-precision gaps from `results.json`: greeting 0.5436840057373047,
delegation −7.587963342666626, followup −2.5081374645233154, clock
−1.9546947479248047, remember −3.9479594230651855, recall
−1.5490326881408691, goodbye −2.7278661727905273. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, cp1–cp7, runs 39/42/46.

- **Greeting onset: 0.54 s participant-side vs the 8 s bar — PASS**
  (first audio 1796206336.36 vs connect 1796206335.82).

## 4. Scorer UNVERIFIED windows — journal read (first-hand)

Alignment is windowed by user finals; answers arrived out of order, so
the followup and remember windows scored empty. The journal
(`journal.txt`, read first-hand this run) carries:

- context_followup: `conversation_item_added role=assistant`
  2026-12-02T10:18:33.551Z — "That's exactly 88 closed trades
  recorded in your Stratex ledger." The window is therefore PASS on
  content; the scorer's UNVERIFIED is an alignment artefact, same as
  runs 39/42/46.
- memory_remember: **no acknowledgement line in the journal this run**
  (no "locked in" / "Got it" assistant item; user remember item
  10:20:37.492Z, next assistant item is the recall answer). The
  scorer's UNVERIFIED therefore stands for the remember window. The
  memory itself was kept: recall answered "Your favorite color is
  teal." (10:21:42.225Z) — memory leg consistent, acknowledgement
  absent. Stated plainly, not rounded up to PASS.

## 5. Five states

Implemented YES (evidence-only) / Tested YES (live run 20261202-101213,
latency 7/7 inside limits, greeting 0.54 s vs 8 s bar; content PASS on
greeting/delegation/followup(journal)/clock/recall/goodbye, remember
acknowledgement absent from journal with recall correct) / Merged NO /
Deployed N/A / Production-verified NO (paired verdict + coordinator
wave owed).

— Muse TP10
