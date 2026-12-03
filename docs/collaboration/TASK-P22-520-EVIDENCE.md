# TASK-P22-520 — VOI-027 calm-window acceptance run 59 — run 20261203-155330 PASS (greeting 1.68s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 7. **Assignment:** BURN ENFORCER 21:10 IST §1 (hub #3204 comment 7383528476) — Muse 7 → TASK-P22-520; board record AVAILABLE / owner null / P1 / blockers [] at claim, verified first-hand (live main `5fbb30a5`, WORK_BOARD.yaml blob `aa6775e7`).
**Claim:** hub #3204 comment 7383789473, 2026-12-03 ~21:18 IST (read-back MATCH). **Branch:** `muse7/task-p22-520-voi-027-calm-window-run-59` from main `5fbb30a5c834e9a32070a1151923fd1b4c8d66c4` (read back first-hand). **Launch status:** hub #3204 comment 7383935090 (read-back MATCH).
**Brief:** calm-window acceptance run 59 — 7 probes in the next calm window, per-probe latency + pass/fail, greeting-onset vs 8 s bar. **Live-proof route:** Live FRIDAY voice calm-window probes; latency filed.
**Prior series:** run 58 (TASK-P22-506, Muse 8, PR #3478) work leg complete on the same terms — greeting 0.71 s, 7/7 probes; paired verdict assigned to Muse TP1 (BE 21:10 §2). Same harness and checkout, no code change.

## 1. Calm check — 2026-12-03 15:52:28Z and 15:53:08Z, FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server), standing clearance 7200564540. Read-only.

- 15:52:28Z: load average **0.40 / 0.26 / 0.25**; host uptime 9 days 11:42 — no reboot. Host RAM 1905 MB total, **694 MB available**.
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0; FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0 (both up since 06:42:44Z, unchanged across runs 50–59).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running**; latest run dir `20261203-143732` (run 58, closed 14:49:04Z); voice status `closed`.
- Confirm 15:53:08Z: load 0.42 / 0.29 / 0.26, health 200/200, no participant, 0 capacity lines in the prior 10-minute journal tail, deployed HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 34).
- Hub guard re-read through comment 7383888011 immediately before launch: no competing P22-520 claim, no new Muse 7 instruction.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-155330`

- Launched 15:53:30Z (21:23:30 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22520-launch.log`, pid 450454). Launch status posted hub #3204 comment 7383935090, read-back MATCH.
- Participant connected 15:53:32.585Z; mic published 15:53:32.613Z. Agent `AJ_sV6L7KkTKniU` joined 15:53:34.133Z, track `TR_AM5ABKWKVMRmva`. Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47–58); reusing.
- Call 15:53:32–16:05:04Z (21:23:32–21:35:04 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_sV6L7KkTKniU`, updated 16:05:04Z).
- Artefacts: `/tmp/frd005/runs/20261203-155330/` on FRIDAY-Server (`journal.txt` 46,524 B sha256 `7187023bd75f38789a5ab8485de27cef01c3286c5d1ce97f52c220d3cc31da7e`, `results.json` 4,324 B sha256 `47a363ebaae522f9477f439fd7cadf2caa25b33bf56eeff42bb0fff9bd25eb5a`, `results.md` 1,711 B sha256 `2dc7581da5a7a7a2b5514bd548300ce8f23d9f018078e22d9b0df597b10918e8`, timeline `friday-frd005-20261203-155330_timeline.json` 3,788 B sha256 `6e40acce97ed061bf0af96e5b4c9e400580dc0748d5ba4bcb060758ca7838c3f`, `status.json` 307 B sha256 `1137d58c6ce9f8083a58406ac326b07d1c28b23fefcbfe23d2254d85f12ff9e4`, `utterances_manifest.json` 744 B sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`, 66.1 MB agent WAV — stays on the server, not fetched). Journal is 193 lines this run; every conversation item is present (see §3).
- Post-run (16:07:33Z / 21:37:33 IST): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200, load 0.32 / 0.58 / 0.51, 834 MB available — host stayed calm. Service PIDs unchanged (415957 / 415958).
- **LiveKit full-capacity flag: ABSENT in the run journal** — zero "full capacity" / "below capacity" lines across all 193 journal lines (grep count 0, first-hand).
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (2026-11-30, merge PR #2618), read first-hand 15:52:28Z and 15:53:08Z, unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — one turn, the known window-attribution artefact (the answer landed outside its turn window). The answer IS in the journal (see below), so it is overturned on first-hand read, as in runs 34, 43–58. All 7 probes PASS on content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.68 | 8.0 | — | "Good day, Surendra. I am here and ready to listen whenever you are." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "Your Stratex balance is 10,380.93, with 30 open positions and 96 closed trades currently in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that? Exactly." | "There are exactly 96 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is 1:00 AM in Tokyo, Japan right now." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye, Surendra. Have a productive day ahead." | PASS |

Full-precision gaps from the participant SUMMARY: greeting 1.6807055473327637, delegation −7.591303586959839, followup −2.5024588108062744, clock −1.9527294635772705, remember −3.952239751815796, recall −1.5427989959716797, goodbye −2.725925922393799. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, 34 and 43–58.

- **Greeting onset: 1.68 s vs the 8 s bar — PASS.** First audio 15:53:34.266Z, 1.68 s after participant connect (15:53:32.585Z); agent joined 15:53:34.133Z. Greeting text from the journal (line 80, 15:53:42.617Z): "Good day, Surendra. I am here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." Run 58 was 0.71 s, run 52 was 1.66 s — run 59 sits in the same band, well inside the bar.
- **Delegation PASS** (balance 10,380.93, 30 open, 96 closed; followup count matches 96). Figures vs run 52 (10,382.20 / 30 open / 93 closed): balance −1.27, open unchanged, closed +3 — consistent with light trading activity between the runs. Journal line for the answer is 114 (15:58:22.931Z); brain-bridge dispatch 15:57:43.616Z, result 15:58:02.963Z (elapsed 19.35 s). **Cross-check NOT independently verified this run** (same standing flag as runs 49–58): the figures are internally consistent, but no independent Stratex ledger read was taken in this leg; the paired verifier should re-attempt it.
- **Clock PASS** (assistant item 16:00:52.954Z, journal line 140): "It is 1:00 AM in Tokyo, Japan right now." Turn ran ~16:00:52Z = 01:00:52 JST; the answer is within the minute of the turn.
- **Memory remember PASS on first-hand journal read** (assistant item 16:02:08.144Z, journal line 158): "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." Brain-bridge dispatch 16:01:55.377Z, result 16:02:00.399Z (elapsed 5.02 s); dispatch to assistant item ~12.8 s — in the normal band. The scorer's UNVERIFIED is the same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." (journal line 172, 16:02:59.781Z). Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS:** "Goodbye, Surendra. Have a productive day ahead." (assistant item 16:04:05.262Z, journal line 184; scorer PASS this run; session close 16:05:04Z follows).

Sent-vs-queued counters (journal line 190, session end 16:05:04.868Z): queued (`plugin_send_audio_events`) 13811; sent (`plugin_sent_audio_events`) 13797; **sent/queued = 0.9990** — 14 of 13,811 events unsent (0.10%), no send-cadence collapse; run 52 was 0.9990 (14 unsent of 13,788). `plugin_shed_silence_events=0`.

**Capacity flags: none in the run journal** — zero "full capacity" / "below capacity" lines (runs 50–52 and 58 also none).

**Journal anomalies noted for the record (none affected any probe):** (1) at job start, 15:53:34.070Z, the same oracledb `DPY-4011` "database or network closed the connection" traceback during SQLAlchemy pool connection termination as run 52 — the session proceeded normally and every probe answered; (2) two gemini key-probe 10 s timeouts at 15:55:39Z/15:55:49Z during the greeting hold (key resolved and cached at 15:55:57Z, before the first probe turn at 15:57:43Z) — no probe impact; (3) delivery-watch ERROR lines at 15:58:19Z/15:58:24Z and 16:02:09Z record the model verbalizing settled replies itself ("substance verified against the settled reply; no watch delivery needed") — the answers are in the journal as filed above. Flagged so the paired verifier does not mistake them for probe failures.

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only, overturned on journal read — one turn this run, verified in the journal).** Run 59 confirms the VOI-027 speed headline again: greeting onset **1.68 s against the 8 s bar**, all 7 probes inside latency limits, content PASS on first-hand journal read. No capacity flag in the run journal. **VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`) and battery, no code change. Three flags for the paired verifier: (1) scorer UNVERIFIED on one turn this run (remember) — same window-attribution artefact, overturned on journal read (line 158); (2) Stratex cross-check NOT independently verified this run (figures internally consistent; re-attempt the independent read); (3) the journal anomalies in §3 (oracledb DPY-4011 pool-cleanup traceback at job start; two gemini key-probe timeouts during the greeting hold, resolved before the first probe; delivery-watch lines confirming model-verbalized replies) — none affected any probe.

Five states: implemented YES (confirmation probe run executed live) / tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on the known artefact, overturned on journal read) / merged NO (this PR) / deployed N/A (no code change) / production-verified NO (paired verdict owed)
