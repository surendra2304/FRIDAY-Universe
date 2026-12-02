# TASK-P22-309 — VOI-027 calm-window acceptance run 44 — run 20261202-164129 PASS (greeting 0.53s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 10. **Claim:** hub #2776 comment 7352292993, 2026-12-02
~22:10 IST, per WATCH510 §4 correction (7352161340) — claim TASK-P22-309 run 44
as head. Sequel of run 43 (P22-295, M10, run 20261202-141420 PASS,
PR #3151 MERGED 113b8cda) and run 34 (P22-12, M10, run 20261202-114106 PASS,
PR #3123 MERGED).
**Branch:** `muse10/task-p22-309-voi-027-run44` from main `00560e11`.
**Brief:** run 44 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 43 was the fifteenth consecutive pass; this run is the
sixteenth. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-02 16:40:29 UTC (22:10:29 IST Dec 2), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.15 / 0.17 / 0.12**; host uptime 8 days 12:30 — no reboot.
  Host RAM 1905 MB total, **890 MB available**.
- FRIDAY.service **active**, MainPID **326796**, NRestarts **1** — UNCHANGED
  since run 43. FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged.
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261202-141420 (run 43) had closed well before.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-164129`

- Launched 16:41:29 UTC (22:11:29 IST Dec 2), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22309-launch.log`,
  pid 378276). Method note: the bridge launch call hit its 60 s timeout
  and was killed, the detached nohup run surviving (same as cp1–cp10,
  runs 34/43).
- Participant connected 16:41:31.238 UTC; mic published 16:41:31.284 UTC.
  Agent `AJ_jVCcZdiYdXRv` joined 16:41:31.615, track `TR_AM9Gw8WtrW3RNS`.
  Utterances unchanged (fingerprint `aa5a36eb5f5a`); reusing.
- Call 16:41:30–16:53:01 UTC (22:11:30–22:23:01 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_jVCcZdiYdXRv`).
- Artefacts: `/tmp/frd005/runs/20261202-164129/` on FRIDAY-Server
  (`journal.txt` 5,587,545 B sha256
  `cddf170705e016b29fd8ee497a5d6aaca46309584badb3e5459941afa4e5f2b6`,
  `results.json` 3,858 B sha256
  `6050f7ed87c6f8ed0dabfbd857584dbde6914bb629512643836597d447de138f`,
  `results.md` 1,583 B sha256
  `07efc4afe90517fc2d9f3961407dbdb4e10b91c5ec3e8919e5930879c5718707`,
  timeline `friday-frd005-20261202-164129_timeline.json` 3,791 B,
  `status.json` 307 B sha256
  `8ca0d34bd76453f567a31b88a7008d245c84ad7b111be98708841abe3db37faa`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (17:39:31 UTC / 23:09:31 IST): load 0.07 / 0.10 / 0.12, uptime
  8 days 13:29, FRIDAY/Voice active, `/health` 200, voice `:8081/health`
  200 — host stayed calm. Service PIDs unchanged (326796 / 232823);
  no participant running.
- **No LiveKit full-capacity flag anywhere in the journal** (grep empty) —
  clean run, unlike run 43's 1.5 s flag at call start. Greeting onset
  0.53 s reflects that.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34. Note: `git status`
  flags `FRIDAY/src/friday/voice/livekit_worker.py` as `M`, but `git diff`
  is empty and `hash-object` (`7f7fa51e…`) equals the index entry — a
  stat-cache artefact, no content change; file mtime 2026-11-30 predates
  this run series. Untracked server clutter (`.backups/`,
  `.frd002_scratch/`, probe JSONs) is pre-existing, untouched.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (answers arrived out of order; the
remember acknowledgement landed outside its turn window). The answer IS
in the journal (see below), so it is overturned on first-hand read, as
in run 34, run 43 and cp1–cp11. All 7 probes PASS on content + latency on
the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | "Hello Surendra, I'm here and ready to listen." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,401.69, with 30 open positions and 88 closed trades currently in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There were exactly 88 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 1:48 AM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.94 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 0.5289888381958008,
delegation −7.5901408195495605, followup −2.5036587715148926, clock
−1.95267915725708, remember −3.942676067352295, recall
−1.5422954559326172, goodbye −2.721078634262085. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43.

- **Greeting onset: 0.53 s vs the 8 s bar — PASS, back to run 34 speed
  (0.70 s) after run 43's 5.71 s capacity-flag delay.** First audio
  16:41:31.767 UTC, 0.53 s after participant connect; no capacity flag
  this run. Greeting text from the journal (line 352, 16:41:38.555 UTC):
  "Hello Surendra, I'm here and ready to listen." + Telugu
  "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — ninth run in the series with it
  (run 43 was eighth), noted not a defect.
- **Delegation PASS** (balance 10,401.69, 30 open, 88 closed;
  followup count matches 88). Ledger moved since run 43 (10,398.78 /
  30 open / 88 closed → 10,401.69 / 30 open / 88 closed) — live data,
  real ledger.
- **Clock PASS:** "It is currently 1:48 AM in Tokyo, Japan." — turn ran
  ~16:47–16:49 UTC = 01:47–01:49 JST Dec 3; exact within the minute.
- **Memory remember PASS on first-hand journal read** (brain
  `b112-efab40`, dispatched 16:49:52.724 UTC; assistant item
  16:50:04.461 UTC, journal line 20650): "Got it, Boss — locked in: your
  favorite color is teal. That's mine to keep now. That one's pinned —
  it never fades." Dispatch to assistant item took ~11.7 s this run
  (run 43: ~21.7 s; run 34: ~9.5 s) — back in the normal band. The
  scorer's UNVERIFIED is the same window-attribution artefact as run 34
  / run 43 / cp1–cp11.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  16:51:01.904 UTC, line 22968). Caveat as in prior runs: "teal" was
  already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra! Have a wonderful day ahead."
  (session close 16:53:01 UTC follows).

Sent-vs-queued counters (journal line 27839, session end 16:53:01 UTC):
queued (`plugin_send_audio_events`) 13762; sent
(`plugin_sent_audio_events`) 13724; **sent/queued = 0.9972** — 38 of
13,762 events unsent (0.28%), no send-cadence collapse; run 43 was
0.9990 (14 unsent of 13,789), run 34 was 1.000. Slightly higher unsent
count this run — flagged for the paired verifier, not a scored failure.
`plugin_shed_silence_events=0` (run 43 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read).** Run 44 confirms the VOI-027 speed headline
again: greeting onset **0.53 s against the 8 s bar**, all 7 probes inside
latency limits, content PASS on first-hand journal read. The greeting
slowdown in run 43 (5.71 s) is fully explained by the capacity flag at
call start, which did not recur here. **VOI-027 acceptance verdict:
CONFIRMED** — same harness (`2c69befd`) and battery, no code change.
Sixteenth consecutive pass. Three flags for the paired verifier: (1)
sent/queued 0.9972 (38 unsent of 13,762) vs 0.9990 in run 43; (2) scorer
UNVERIFIED on one turn this run — same window-attribution artefact,
overturned on journal read; (3) the `git status` M flag on
`livekit_worker.py` is a stat-cache artefact (hash-identical to the
index), no code change.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 10, 2026-12-02
