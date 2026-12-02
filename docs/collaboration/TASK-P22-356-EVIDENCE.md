# TASK-P22-356 — VOI-027 calm-window acceptance run 46 — run 20261202-225544 PASS (greeting 5.54s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse TP9. **Claim:** hub #3204 comment 7361312659, 2026-12-03
~04:25 IST, pool pull per the work-request task — no TP9 assignment in
WATCH524 (7361242024) or any later hub comment; top AVAILABLE task per
pool priority (no Stratex AVAILABLE; VyralX P22-259 claimed by TP4, hub
7361157715, stands per WATCH524 §4; FRIDAY/voice next). Sequel of run 45
(P22-350, M003, run 20261202-222947 PASS, PR #3241 OPEN).
**Branch:** `musetp9/task-p22-356-voi-027-run46` from main `5a918aba`.
**Brief:** run 46 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 45 was the seventeenth consecutive pass; this run is
the eighteenth. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-02 22:55:01 UTC (04:25:01 IST Dec 3), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.13 / 0.17 / 0.26**; host uptime 8 days 18:45 — no reboot.
  Host RAM 1905 MB total, **908 MB available** (run 45: 967 MB).
- FRIDAY.service **active**, MainPID **388163**, NRestarts **0** — UNCHANGED
  since run 45 (ActiveEnterTimestamp Wed 2026-12-02 20:02:59 UTC).
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged (ActiveEnterTimestamp Mon 2026-11-30 17:33:15 UTC).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261202-222947 (run 45) had closed well before.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-225544`

- Launched 22:55:44 UTC (04:25:44 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22356-launch.log`,
  pid 394297). Method note: the bridge launch call ran ~124 s before
  returning (same detached-nohup pattern as runs 34/43/44/45 — the
  nohup run survives the call).
- Participant connected 22:55:46.918 UTC; mic published 22:55:46.960 UTC.
  Agent `AJ_X67WLB6YzPtH` joined 22:55:52.287, track `TR_AMjipksFpakejP`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as run 45);
  reusing.
- Call 22:55:46–23:07:22 UTC (04:25:46–04:37:22 IST, ~11.6 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_X67WLB6YzPtH`).
- Artefacts: `/tmp/frd005/runs/20261202-225544/` on FRIDAY-Server
  (`journal.txt` 5,572,044 B sha256
  `5b13fa1dc95b6c75209ba70639029cd29090c2027f02fbf107039e55b6483eb6`,
  `results.json` 4,008 B sha256
  `5465c45996f24aab77dffbb7c9d0175afe26859b5f8374d2b78900a0de58dbee`,
  `results.md` 1,700 B sha256
  `a1c8001a27ab96129b280f9ad98d6b6887b58a51c7e69c08ef8744702bb82c16`,
  timeline `friday-frd005-20261202-225544_timeline.json` 3,798 B sha256
  `84d4ab806eb65e72cacbbae1de5aa1a575f1dc2d2728e081359f32f4c10c50b7`,
  `status.json` 307 B sha256
  `2bb09e00e72ee5e0af1b1f33ded320656bd0768fc5779a3227d1acc2a48cc030`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (23:09:47 UTC / 04:39:47 IST): load 0.08 / 0.33 / 0.36, uptime
  8 days 19:00, FRIDAY/Voice active, `/health` 200, voice `:8081/health`
  200 — host stayed calm. Service PIDs unchanged (388163 / 232823);
  no participant running.
- **LiveKit full-capacity flag: PRESENT ~1.5 s AT CALL START** —
  22:55:47.411 UTC "worker is at full capacity, marking as unavailable"
  (load 0.9561, threshold 0.7, journal lines 1–2), cleared 22:55:48.912
  UTC "worker is below capacity, marking as available" (load 0.5622,
  lines 3–4). First flag at call start since run 43 (run 45's ~3 s flag
  was mid-call; run 44 had none). The greeting onset this run (5.54 s)
  is the slowest since run 43's window and the flag plausibly contributed
  (agent joined 22:55:52, ~5.4 s after connect) — still well inside the
  8 s bar; no turn's content was affected.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, the known
window-attribution artefact (answers arrived out of order; the
remember acknowledgement and the clock answer landed outside their turn
windows). Both answers ARE in the journal (see below), so both are
overturned on first-hand read, as in run 34, run 43, run 44 and run 45
(run 45 had one such turn; this run has two). All 7 probes PASS on
content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 5.54 | 8.0 | — | "Hello Surendra, I'm FRIDAY, here and ready to listen to whatever you need." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.61 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,385.09, with 29 open positions and 89 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.49 | 4.0 | "And how many closed trades was that exactly?" | "There were exactly 89 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.94 | 4.0 | "What time is it in Tokyo right now?" | (scorer: no answer in window) — journal: "It's currently 8:03 AM in Tokyo, Japan." | PASS on journal read |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Feel free to reach out whenever you need anything else." | PASS |

Full-precision gaps from `results.json`: greeting 5.539348602294922,
delegation −7.609847784042358, followup −2.4918317794799805, clock
−1.9443786144256592, remember −3.955047369003296, recall
−1.5447731018066406, goodbye −2.722069501876831. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45.

- **Greeting onset: 5.54 s vs the 8 s bar — PASS.** First audio
  22:55:52.457 UTC, 5.54 s after participant connect; a ~1.5 s capacity
  flag sat at call start (22:55:47–22:55:48, load 0.96 → 0.56) and the
  agent joined 22:55:52 — the slowest greeting since run 43, still well
  inside the bar. Greeting text from the journal (line 389,
  22:56:00.858 UTC): "Hello Surendra, I'm FRIDAY, here and ready to
  listen to whatever you need." + Telugu "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది."
  — same greeting as run 44 (run 45's was the shorter variant).
- **Delegation PASS** (balance 10,385.09, 29 open, 89 closed;
  followup count matches 89). Ledger moved since run 45 (10,386.79 /
  29 open / 89 closed → 10,385.09 / 29 open / 89 closed) — balance
  moved, live data, real ledger. Journal line for the answer is in
  `results.json` `journal_order_answers[0]`.
- **Clock PASS on first-hand journal read** (assistant item
  23:03:11.767 UTC, journal line 17669): "It's currently 8:03 AM in
  Tokyo, Japan." — turn ran ~23:03 UTC = 08:03 JST Dec 3 (Thursday);
  exact within the minute. The scorer's UNVERIFIED is the same
  window-attribution artefact as run 34 / run 43 / run 44 / run 45.
- **Memory remember PASS on first-hand journal read** (brain
  `b117-e4e735`, dispatched 23:04:13.619 UTC, journal line 20151;
  assistant item 23:04:26.016 UTC, journal line 20657): "Got it, Boss —
  locked in: my favorite color is teal. That's mine to keep now. That
  one's pinned — it never fades." Dispatch to assistant item took
  ~12.4 s this run (run 45: ~12.6 s; run 44: ~11.7 s; run 43: ~21.7 s;
  run 34: ~9.5 s) — in the normal band. The scorer's UNVERIFIED is the
  same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  23:05:24.478 UTC, line 23015). Caveat as in prior runs: "teal" was
  already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Feel free to reach out
  whenever you need anything else." (journal order answer 4; session
  close 23:07:22 UTC follows).

Sent-vs-queued counters (journal line 27745, session end 23:07:22 UTC):
queued (`plugin_send_audio_events`) 13793; sent
(`plugin_sent_audio_events`) 13780; **sent/queued = 0.9991** — 13 of
13,793 events unsent (0.09%), no send-cadence collapse; run 45 was
0.9980 (28 unsent of 13,803), run 44 was 0.9972 (38 unsent of 13,762),
run 43 was 0.9990 (14 unsent of 13,789).
`plugin_shed_silence_events=0` (run 45 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read — two turns this run, both verified in the
journal).** Run 46 confirms the VOI-027 speed headline again: greeting
onset **5.54 s against the 8 s bar**, all 7 probes inside latency
limits, content PASS on first-hand journal read. The greeting is slower
than run 45's 1.72 s and run 44's 0.53 s, with a ~1.5 s capacity flag at
call start plausibly contributing — still well inside the bar, no turn
affected. **VOI-027 acceptance verdict: CONFIRMED** — same harness
(`2c69befd`) and battery, no code change. Eighteenth consecutive pass.
Three flags for the paired verifier: (1) a ~1.5 s LiveKit
full-capacity flag AT CALL START (22:55:47–22:55:48 UTC, load 0.96 →
0.56) — first start-of-call flag since run 43; (2) scorer UNVERIFIED on
two turns this run (clock + remember) — same window-attribution
artefact, both overturned on journal read; (3) greeting 5.54 s is the
slowest since run 43 — inside the bar, but the trend (0.53 → 1.72 →
5.54 s across runs 44–46) is worth watching next run.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse TP9, 2026-12-03
