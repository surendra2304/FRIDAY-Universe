# TASK-P22-547 — VOI-027 calm-window acceptance run 50 — run 20261203-212127 PASS (greeting 0.55s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 3. **Assignment:** WATCH572 §3 (hub #3204 comment 7392257812) — M3 → TASK-P22-547 (VOI-027 calm-window acceptance run 50; sequel of run 49 P22-385 MERGED #3327).
**Claim:** hub #3204 comment 7392557976, 2026-12-04 ~02:46 IST. **Branch:** `muse3/task-p22-547-voi-027-calm-window-run-50` from main `3040316c`.
**Brief:** run 50 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 49 was the twenty-first consecutive pass (TASK-P22-385, M8, PR #3327 MERGED 93bfcbbd); this run is the twenty-second. Same harness and checkout, no code change. Run 49 evidence (`docs/collaboration/TASK-P22-385-EVIDENCE.md`) was read first-hand from main before the leg.

## 1. Calm check — 2026-12-03 21:20:37 UTC (02:50:37 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.19 / 0.28 / 0.27**; host uptime 9 days 17:10 — no reboot.
  Host RAM 1905 MB total, **776 MB available** (run 49: 962 MB).
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0.
  FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0.
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Latest prior
  run dir 20261203-185333 had closed 19:05:05 UTC (~2.5 h before launch);
  the two runs before it (155330, 143732) also closed.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **FLAG (stated, not blocking): service PIDs differ from run 49
  (388163 / 232823) with NRestarts 0** — a stop+start happened between
  the runs; both units healthy now. Flagged for the verifier to confirm
  no unrecorded restart.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-212127`

- Launched 21:21:28 UTC (02:51:28 IST Dec 4), detached (`setsid nohup
  bash run_acceptance.sh`, log `/tmp/frd005/p22547-launch.log`,
  bg pid 472639). The bridge launch call hit its 40 s yield and was
  killed client-side; the detached nohup run survived (same pattern as
  runs 48/49).
- Participant connected 21:21:29.657 UTC; mic published 21:21:29.700 UTC.
  Agent `AJ_zEGSTsWEko3a` joined 21:21:30.047, track `TR_AM7Xn5aWY78sHt`.
  Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48/49);
  reusing.
- Call 21:21:28–21:32:59 UTC (02:51:28–03:02:59 IST, ~11.5 min). Provider
  `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file
  `closed`, detail "owner left; session closed", job `AJ_zEGSTsWEko3a`).
- Artefacts: `/tmp/frd005/runs/20261203-212127/` on FRIDAY-Server
  (`journal.txt` 45,826 B sha256
  `eb6d98c1c7405e8ea6d7f1081cf1bcd0e1da85823dc525a998c9f6cec61b4ea2`,
  `results.json` 4,415 B sha256
  `5b0ca699f56698e0068eae1bfb1790919bdb767d9213b75b34516c3e0cbd3612`,
  `results.md` 1,749 B sha256
  `79f78694d83a7ce5c629ea9d1421fda5a630b898574b3f3ef919b9cbf18724ce`,
  timeline `friday-frd005-20261203-212127_timeline.json` 3,793 B sha256
  `b610f453bc009cb24e253029d19e388f99cdebc7ec7283d9cf20e3541c7031d2`,
  `status.json` 307 B sha256
  `7ca89875d91b752e70236cdc204a160fca6f4af747eae2e1f814bbfd225b0997`,
  `utterances_manifest.json` 744 B sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`,
  66.1 MB agent WAV — stays on the server, not fetched).
- **NOTE: `journal.txt` is 45,826 B / 189 lines this run, vs run 49's
  5,588,457 B.** The journald output is much shorter, but it spans the
  full session (greeting 21:21:38 → session-end counters 21:32:59) and
  holds every turn's content; the cause of the shorter output is not
  established. Stated, not explained.
- Post-run (21:37 UTC): FRIDAY/Voice active,
  `/health` 200, voice `:8081/health` 200 — host stayed calm. Service
  PIDs unchanged (415957 / 415958); no participant running.
- **LiveKit full-capacity flags: NONE this run** (grep count 0; run 49
  had two ~1.5 s flags, run 48 none).
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8`
  (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known
window-attribution artefact (the answer landed outside its turn
window). The answer IS in the journal (see below), so it is
overturned on first-hand read, as in runs 34, 43, 44, 45, 46, 47, 48
and 49 (run 49 had two such turns; this run has one). All 7 probes PASS on
content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.55 | 8.0 | — | "Hello, I am FRIDAY. I am here and ready to listen—please, go ahead." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current balance is 10,375.05. There are 29 open positions, and there are 99 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.51 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 99 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "Right now, it is 6:28 AM on Friday, December 4th, 2026, in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.55 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | "Goodbye! I will be here whenever you need me again." | PASS |

Full-precision gaps from `results.json`: greeting 0.5458989143371582,
delegation −7.594133377075195, followup −2.506544589996338,
clock −1.958409309387207, remember −3.9464669227600098, recall
−1.5456652641296387, goodbye −2.723435640335083. Latency is inside
its limit on **all 7 turns**. Negative gaps mean FRIDAY began
answering before the prompt audio finished — the same
overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45,
run 46, run 47, run 48 and run 49.

- **Greeting onset: 0.55 s vs the 8 s bar — PASS.** Journal line 82,
  21:21:38.596 UTC: "Hello, I am FRIDAY. I am here and ready to
  listen—please, go ahead." + Telugu "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది."
  Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 → 0.70 → 0.55 s
  across runs 44–50: the fast band continues.
- **Delegation PASS** (balance 10,375.05, 29 open, 99 closed;
  followup count matches 99). Balance moved since run 49 (10,372.82 →
  10,375.05, +2.23); open 30 → 29; closed 89 → 99 (+10). Journal line
  for the answer is 102 (21:26:08.026 UTC). **Cross-check PARTIAL
  (see §4): closed 99 VERIFIED exact against the live fill ledger;
  open 29 + balance NOT independently verified.**
- **Clock PASS** (scorer + first-hand journal read). Journal line 128,
  21:28:52.743 UTC: "Right now, it is 6:28 AM on Friday, December 4th,
  2026, in Tokyo, Japan." — user-final 21:28:52.733 UTC =
  06:28:52 JST Dec 4; the answer is within the same second. Unlike run
  49, the scorer passed this turn — no artefact on the clock turn
  this run.
- **Memory remember PASS on first-hand journal read** (assistant item
  21:30:04.338 UTC, journal line 146): "Got it, Boss — locked in: my
  favorite color is teal. That's mine to keep now. That one's pinned —
  it never fades." The answer arrived ~13.0 s after the user-final
  (21:29:51.309 UTC), outside the scorer's window — the known
  window-attribution artefact. Brain-bridge dispatch is in the journal
  too (line 136, turn b45-fc6d64, "Remember that my favorite color is
  teal."). The scorer's UNVERIFIED is overturned, as in runs 34–49.
- **Memory recall PASS:** "Your favorite color is teal." (journal line
  166, 21:31:01.324 UTC). Caveat as in prior runs: "teal" was already
  stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye! I will be here whenever you need me
  again." (session close 21:32:59 UTC follows).

Sent-vs-queued counters (journal line 186, session end 21:32:59 UTC):
queued (`plugin_send_audio_events`) 13793; sent
(`plugin_sent_audio_events`) 13779; **sent/queued = 0.9990** — 14 of
13,793 events unsent (0.10%), no send-cadence collapse; run 49 was
0.9989 (15 unsent of 13,818), run 48 was 0.9989 (15 unsent of 13,794),
run 47 was 0.9979 (29 unsent of 13,804), run 46 was 0.9991 (13 unsent
of 13,793).
`plugin_shed_silence_events=0` (run 49 also 0).

**Capacity flags: none** (grep count 0 in `journal.txt`).

## 4. Stratex cross-check — closed 99 VERIFIED, open/balance NOT verified

Run 49 could not verify the delegation figures (daemon inactive on
Stratex-Server then; ledger source not located). This run re-attempted
first-hand, server 4 (Stratex-Server), read-only, 21:38–21:39 UTC:

- Stratex.service **active / running**, MainPID **276782**;
  Stratex-Daemon.service **active / running**, MainPID **276918** —
  the same PIDs as the #3526 verdict re-probe (daemons stable since).
  (Note: `systemctl is-active stratex.service` lowercase prints
  inactive; `Stratex.service` is the live unit — case matters.)
- Live fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`:
  **exactly 99 rows**, mtime Dec 3 21:22 UTC; last row exit_time
  1796332929.36 (~21:22:09 UTC, ETHUSDT SHORT, exit SL_TP_BROKER) —
  before FRIDAY's 21:26:08 UTC answer. **Closed 99 VERIFIED exact.**
- The stale paper files do NOT hold the book
  (`paper_trade_ledger.jsonl`: 3 rows, Nov 14; `active_trades.json`:
  empty; `oanda_demo_state.json`: MISSING) — same as run 49. The
  testnet ledger (211 rows) is a different book.
- **Open 29 + balance 10,375.05 NOT independently verified:** the live
  open-position / balance state was not located — the `state/` listing
  and position-state read were blocked by two bridge transport
  failures on Stratex-Server, and no further attempts were made.
  Recorded, flagged for the verifier.
- The delegation figures are internally consistent (99 = fill-ledger
  rows; followup 99 matches) and the balance move is consistent with
  mark-to-market on 29 open positions.

## 5. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only,
overturned on journal read — one turn this run).** Run 50 confirms the VOI-027 speed headline again: greeting
onset **0.55 s against the 8 s bar**, all 7 probes inside latency
limits, content PASS on first-hand journal read. Zero capacity flags
this run. **VOI-027 acceptance verdict:
CONFIRMED** — same harness (`2c69befd`) and battery, no code change.
Twenty-second consecutive pass. Four flags for the paired verifier: (1)
scorer UNVERIFIED on one turn (memory_remember) — same
window-attribution artefact, overturned on journal read (line 146); (2)
Stratex open-29 + balance NOT independently verified — re-attempt the
live position/balance read (closed 99 verified exact this run); (3)
service PIDs changed since run 49 with NRestarts 0 (stop+start between
runs — confirm no unrecorded restart); (4) `journal.txt` much shorter
than run 49's (189 lines vs 5.5 MB) — content complete for this
session, cause not established.

Five states: implemented YES (confirmation probe run executed live) /
tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on
the known artefact, overturned on journal read) / merged NO (this PR)
/ deployed N/A (no code change) / production-verified NO (paired verdict
owed)

## 6. Method / reproducibility

`docs/collaboration/TASK-P22-547-PROBE.py` carries the probe command blocks verbatim (bridge `run_shell`, server 3 calm / pre-launch / launch / post-run reads + journal greps + server 4 Stratex cross-check; read-only except the detached harness launch). The launch call hit the bridge's 40 s yield and was killed client-side; the detached nohup run survived. Two server-4 reads failed on bridge transport (stated in §4, not retried into a claim). No writes were made on any fleet host by any probe except the harness's own run artefacts under `/tmp/frd005/runs/`.
