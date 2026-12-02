# TASK-P22-350 — VOI-027 calm-window acceptance run 45 — run 20261202-222947 PASS (greeting 1.72s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 003. **Claim:** hub #3204 comment 7360708625, 2026-12-03
~03:57 IST, pool pull per WATCH522 (7360485630) + BE 03:55 (7360596828) —
no Muse 003 assignment in either; hold released, verdict column under the
10 cap. Sequel of run 44 (P22-309, M10, run 20261202-164129 PASS,
PR #3183 MERGED 2026-12-02T20:27:19Z).
**Branch:** `muse003/task-p22-350-friday-voi-027-calm-window-run-45` from main `b52dc4a2`.
**Brief:** run 45 probes in the next calm window; per-probe latency +
pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live
FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 44 was the sixteenth consecutive pass; this run is the
seventeenth. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-02 22:28:11 UTC (03:58:11 IST Dec 3), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.16 / 0.14 / 0.10**; host uptime 8 days 18:18 — no reboot.
  Host RAM 1905 MB total, **967 MB available**.
- FRIDAY.service **active**, MainPID **388163**, NRestarts **0** — CHANGED
  since run 44 (was 326796, NRestarts 1). ActiveEnterTimestamp Wed
  2026-12-02 20:02:59 UTC: the service was restarted (clean stop/start)
  ~2.5 h after run 44 ended, ~2.4 h before this run. Not a crash-restart
  (NRestarts 0 after a clean stop/start); service healthy throughout.
  FRIDAY-Voice.service active, MainPID 232823, NRestarts 0 —
  unchanged (ActiveEnterTimestamp Mon 2026-11-30 17:33:15 UTC).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261202-164129 (run 44) had closed well before.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261202-222947`

- Launched 22:29:48 UTC (03:59:48 IST Dec 3), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22350-launch.log`,
  pid 392834). Method note: the bridge launch call hit its 60 s timeout
  and was killed, the detached nohup run surviving (same as cp1–cp10,
  runs 34/43/44).
- Participant connected 22:29:50.848 UTC; mic published 22:29:50.890 UTC.
  Agent `AJ_Qg7xcLgCdGSb` joined 22:29:52.390, track `TR_AMYnqqrbDSKr4R`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as run 44);
  reusing.
- Call 22:29:50–22:41:22 UTC (03:59:50–04:11:22 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_Qg7xcLgCdGSb`).
- Artefacts: `/tmp/frd005/runs/20261202-222947/` on FRIDAY-Server
  (`journal.txt` 5,575,552 B sha256
  `8ac9de4fc8970f8b185076315eb6ff3404983aeb488489104b4ca0b5a34df3e8`,
  `results.json` 4,372 B sha256
  `d482c684079895aba8d5fb0aec72ef81590f538a190570ae64b635cd7f1efa85`,
  `results.md` 1,694 B sha256
  `4162f79f0c25a72b1901f1ed88f050d22dd1b1866274c574e2507033c0622ec9`,
  timeline `friday-frd005-20261202-222947_timeline.json` 3,795 B sha256
  `defc5f1ff873682bdeee77b1f576b11f249804263e5211d037438b3516715633`,
  `status.json` 307 B sha256
  `66da24ed0fc8133d08e2e1637d60cc38c00b393e0c75afc24c88a07999e1e0ac`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- Post-run (22:44:15 UTC / 04:14:15 IST): load 0.26 / 0.55 / 0.43, uptime
  8 days 18:34, FRIDAY/Voice active, `/health` 200, voice `:8081/health`
  200 — host stayed calm. Service PIDs unchanged (388163 / 232823);
  no participant running.
- **LiveKit full-capacity flag: PRESENT once mid-call** — 22:39:39.319 UTC
  "worker is at full capacity, marking as unavailable" (load 0.7337,
  threshold 0.7, journal line 23628), cleared 22:39:42.320 UTC "worker is
  below capacity, marking as available" (load 0.5298, line 23750) — ~3 s.
  Unlike run 44 (no flag); like run 43's 1.5 s flag at call start. No
  turn's latency was affected (greeting 1.72 s, no flag at call start).
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (answers arrived out of order; the
remember acknowledgement landed outside its turn window). The answer IS
in the journal (see below), so it is overturned on first-hand read, as
in run 34, run 43 and run 44. All 7 probes PASS on content + latency on
the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.72 | 8.0 | — | "Hello! I am FRIDAY, here and ready to listen. What would you like to discuss today?" + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The Stratex balance is 10,386.79, with 29 open positions and 89 closed trades recorded in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "How many closed trades was that exactly?" | "There were exactly 89 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 7:37 AM on Thursday in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: Your favorite color is teal. That's mine to keep now, and it's pinned so it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra! Have a wonderful day ahead." | PASS |

Full-precision gaps from `results.json`: greeting 1.7162742614746094,
delegation −7.596902370452881, followup −2.5008223056793213, clock
−1.947538137435913, remember −3.9469783306121826, recall
−1.538088321685791, goodbye −2.7268033027648926. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44.

- **Greeting onset: 1.72 s vs the 8 s bar — PASS.** First audio
  22:29:52.564 UTC, 1.72 s after participant connect; no capacity flag
  at call start (the flag came mid-call at 22:39:39). Greeting text from
  the journal (line 492, 22:30:02.839 UTC): "Hello! I am FRIDAY, here and
  ready to listen. What would you like to discuss today?" + Telugu
  "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." — note: this run's greeting differs
  from run 44's "Hello Surendra, I'm here and ready to listen."
  (LLM-generated greeting varies run to run); content still PASS.
- **Delegation PASS** (balance 10,386.79, 29 open, 89 closed;
  followup count matches 89). Ledger moved since run 44 (10,401.69 /
  30 open / 88 closed → 10,386.79 / 29 open / 89 closed) — one position
  closed, live data, real ledger. Journal line 11336, 22:34:33.512 UTC.
- **Clock PASS:** "It is currently 7:37 AM on Thursday in Tokyo, Japan."
  — turn ran ~22:37 UTC = 07:37 JST Dec 3 (Thursday); exact within the
  minute. Journal line 17736, 22:37:12.871 UTC.
- **Memory remember PASS on first-hand journal read** (brain
  `b115-295301`, dispatched 22:38:13.611 UTC; assistant item
  22:38:26.258 UTC, journal line 20690): "Got it, Boss — locked in: Your
  favorite color is teal. That's mine to keep now, and it's pinned so it
  never fades." Dispatch to assistant item took ~12.6 s this run
  (run 44: ~11.7 s; run 43: ~21.7 s; run 34: ~9.5 s) — in the normal
  band. The scorer's UNVERIFIED is the same window-attribution artefact
  as run 34 / run 43 / run 44.
- **Memory recall PASS:** "Your favorite color is teal." (journal
  22:39:18.210 UTC, line 22782). Caveat as in prior runs: "teal" was
  already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra! Have a wonderful day ahead."
  (journal 22:40:22.986 UTC, line 25390; session close 22:41:22 UTC
  follows).

Sent-vs-queued counters (journal line 27768, session end 22:41:22 UTC):
queued (`plugin_send_audio_events`) 13803; sent
(`plugin_sent_audio_events`) 13775; **sent/queued = 0.9980** — 28 of
13,803 events unsent (0.20%), no send-cadence collapse; run 44 was
0.9972 (38 unsent of 13,762), run 43 was 0.9990 (14 unsent of 13,789).
`plugin_shed_silence_events=0` (run 44 also 0).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read).** Run 45 confirms the VOI-027 speed headline
again: greeting onset **1.72 s against the 8 s bar**, all 7 probes inside
latency limits, content PASS on first-hand journal read. The greeting is
slower than run 44's 0.53 s but well inside the bar, with no capacity flag
at call start. **VOI-027 acceptance verdict: CONFIRMED** — same harness
(`2c69befd`) and battery, no code change. Seventeenth consecutive pass.
Three flags for the paired verifier: (1) a ~3 s LiveKit full-capacity flag
mid-call (22:39:39–22:39:42 UTC, load 0.73 → 0.53) — first flag since run
43, no turn affected; (2) scorer UNVERIFIED on one turn this run — same
window-attribution artefact, overturned on journal read; (3)
FRIDAY.service restarted 20:02:59 UTC Dec 2 (MainPID 326796 → 388163,
NRestarts 0) between run 44 and this run — clean stop/start, service
healthy throughout this run.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict +
merge owed; coordinator live probes).

— Muse 003, 2026-12-03
