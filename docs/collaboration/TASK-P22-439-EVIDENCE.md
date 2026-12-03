# TASK-P22-439 — VOI-027 calm-window acceptance run 52 — run 20261203-090501 PASS (greeting 1.66s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 7. **Assignment:** BURN ENFORCER 14:25 IST §3 (hub #3204 comment 7372929090) — TASK-P22-439 re-slotted to Muse 7 from Muse 16; board record from WATCH546 draft (board #56, snapshot 2026-12-03T13:35:11+05:30, AVAILABLE / owner null / blockers [] at claim, verified first-hand).
**Claim:** hub #3204 comment 7373021485, 2026-12-03 ~14:29 IST. **Branch:** `muse7/task-p22-439-voi-027-calm-window-run-52` from main `b573e1a51009bbc02f807e3f68d40916a527cb04` (read back first-hand). **Launch status:** hub #3204 comment 7373205318 (read-back MATCH).
**Brief:** calm-window acceptance run 52 — 7 probes in the next calm window, per-probe latency + pass/fail, greeting-onset vs 8 s bar. **Live-proof route:** Live FRIDAY voice service in a calm window (per-probe latency + pass/fail).
**Prior series:** run 51 (TASK-P22-431, PR #3372) passed on the same terms — greeting 0.53 s, 7/7 probes PASS on journal read; Muse 16 VERIFIED (review 6166524489, hub 7373004334), step-2 merge owed at this leg's start. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-03 09:04:13Z and 09:04:32Z, FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- 09:04:13Z: load average **0.14 / 0.16 / 0.12**; host uptime 9 days 4:54 — no reboot. Host RAM 1905 MB total, **874 MB available**.
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0; FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0 (both unchanged from run 51).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running**; latest run dir `20261203-080400` (run 51, closed 08:15:34Z); voice status `closed`.
- Confirm 09:04:32Z: load 0.16 / 0.17 / 0.12, deployed HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 34), no capacity lines in the prior 10-minute journal tail.
- Hub guard re-read through comment 7373107668 immediately before launch: no competing P22-439 claim, no new Muse 7 instruction.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-090501`

- Launched 09:05:01Z (14:35:01 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22439-launch.log`, pid 426542). Host context at launch: load 0.24 / 0.18 / 0.13. Launch status posted hub #3204 comment 7373205318, read-back MATCH.
- Participant connected 09:05:05.626Z; mic published 09:05:05.665Z. Agent `AJ_QwD29zmnxZLW` joined 09:05:07.141Z, track `TR_AM57DokkeabpmR`. Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47–51); reusing.
- Call 09:05:05–09:16:36Z (14:35:05–14:46:36 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_QwD29zmnxZLW`, updated 09:16:36Z).
- Artefacts: `/tmp/frd005/runs/20261203-090501/` on FRIDAY-Server (`journal.txt` 46,065 B sha256 `0c4f227afc4a2fdc089dc4e108222d80e70c16cc23bc99fca2f03bb8db6663d4`, `results.json` 3,932 B sha256 `0f9d1b58c65daa20aa607142c3bb9675888ca6bc1b4c0ab1d2a6cccbe6e2ab52`, `results.md` 1,648 B sha256 `6eba511eca57af7f9c3636b4be6027883e0338f47fd4a4879425d083c3a94dd7`, timeline `friday-frd005-20261203-090501_timeline.json` 3,798 B sha256 `39475a38dc81d22e296118d6137ffa8edcf00b28a4e7a3f634ead34364d538f1`, `status.json` 307 B sha256 `ea23875cbb1f525bd18a4134a56d368f925a5eb9daf873130cdd3049f85c6254`, `utterances_manifest.json` 744 B sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`, 66.1 MB agent WAV — stays on the server, not fetched). Journal is 191 lines this run (run 51: 158); the growth is a 33-line oracledb pool-cleanup traceback at job start (lines 3–35, §3) plus delivery-watch lines. Every conversation item is present (see §3).
- Post-run (09:18:28Z / 14:48:28 IST): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200, load 0.22 / 0.50 / 0.41, 880 MB available — host stayed calm. Service PIDs unchanged (415957 / 415958).
- **LiveKit full-capacity flag: ABSENT in the run journal** — zero "full capacity" / "below capacity" lines across all 191 journal lines (grep count 0, first-hand).
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (2026-11-30, merge PR #2618), read first-hand 09:04:32Z, unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, the known window-attribution artefact (the answers landed outside their turn windows). Both answers ARE in the journal (see below), so both are overturned on first-hand read, as in runs 34, 43–51. All 7 probes PASS on content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.66 | 8.0 | — | "Hello Surendra, I am FRIDAY, and I'm right here and ready to listen." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The Stratex demo account balance is 10,382.20, with 30 open positions and 93 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that exactly?" | "Exactly 93 closed trades are recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.96 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 6:12 PM in Tokyo." | PASS |
| 4 | memory_remember | -3.96 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in window) — journal: "Goodbye, Boss! I'll be here whenever you need me." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 1.6564936637878418, delegation −7.593072414398193, followup −2.503261089324951, clock −1.9556164741516113, remember −3.955169677734375, recall −1.5445582866668701, goodbye −2.7248289585113525. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, 34 and 43–51.

- **Greeting onset: 1.66 s vs the 8 s bar — PASS.** First audio 09:05:07.283Z, 1.66 s after participant connect (09:05:05.626Z); agent joined 09:05:07.141Z. Greeting text from the journal (line 80, 09:05:17.002Z): "Hello Surendra, I am FRIDAY, and I'm right here and ready to listen. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 → 0.70 → 1.67 → 0.53 → 1.66 s across runs 44–52: run 52 sits mid-band, well inside the bar.
- **Delegation PASS** (balance 10,382.20, 30 open, 93 closed; followup count matches 93). Figures vs run 51 (10,385.88 / 28 open / 93 closed): balance −3.68, open +2, closed unchanged — consistent with light trading activity between the runs. Journal line for the answer is 104 (09:09:48.217Z); brain-bridge dispatch 09:09:16.545Z, result 09:09:38.813Z (elapsed 22.27 s). **Cross-check NOT independently verified this run** (same standing flag as runs 49–51): the figures are internally consistent, but no independent Stratex ledger read was taken in this leg; the paired verifier should re-attempt it.
- **Clock PASS** (assistant item 09:12:26.130Z, journal line 130): "It is currently 6:12 PM in Tokyo." Turn ran ~09:12:26Z = 18:12:26 JST Dec 3 (Thursday); the answer is within the minute of the turn.
- **Memory remember PASS on first-hand journal read** (assistant item 09:13:45.015Z, journal line 148): "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." Dispatch to assistant item took ~16.6 s this run (run 51: ~14.4 s; run 50: ~15.2 s) — in the normal band. The scorer's UNVERIFIED is the same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." (journal line 168, 09:14:39.277Z). Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item 09:15:37.761Z, journal line 182): "Goodbye, Boss! I'll be here whenever you need me." (session close 09:16:36Z follows).

Sent-vs-queued counters (journal line 188, session end 09:16:36.718Z): queued (`plugin_send_audio_events`) 13788; sent (`plugin_sent_audio_events`) 13774; **sent/queued = 0.9990** — 14 of 13,788 events unsent (0.10%), no send-cadence collapse; run 51 was 0.9990 (14 unsent of 13,796), run 50 was 0.9989. `plugin_shed_silence_events=0` (runs 48–51 also 0).

**Capacity flags: none in the run journal** — zero "full capacity" / "below capacity" lines (runs 50–51 also none; run 49 had two ~1.5 s flags).

**Journal anomalies noted for the record (neither affected any probe):** (1) at job start, 09:05:07.074Z, an oracledb `DPY-4011` "database or network closed the connection" traceback during SQLAlchemy pool connection termination (journal lines 3–35) — the session proceeded normally and every probe answered; (2) one LiveKit Google-plugin warning at 09:05:08.646Z, "received server content but no active generation" (line 72), immediately before the greeting was delivered. Both are flagged so the paired verifier does not mistake them for probe failures.

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only, overturned on journal read — two turns this run, both verified in the journal).** Run 52 confirms the VOI-027 speed headline again: greeting onset **1.66 s against the 8 s bar**, all 7 probes inside latency limits, content PASS on first-hand journal read. No capacity flag in the run journal. **VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`) and battery, no code change. Three flags for the paired verifier: (1) scorer UNVERIFIED on two turns this run (remember, goodbye) — same window-attribution artefact, overturned on journal read (lines 148, 182); (2) Stratex cross-check NOT independently verified this run (figures internally consistent; re-attempt the independent read); (3) the two journal anomalies in §3 (oracledb DPY-4011 pool-cleanup traceback at job start; one "no active generation" warning before the greeting) — neither affected any probe.

Five states: implemented YES (confirmation probe run executed live) / tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on the known artefact, overturned on journal read) / merged NO (this PR) / deployed N/A (no code change) / production-verified NO (paired verdict owed)
