# TASK-P22-431 — VOI-027 calm-window acceptance run 51 — run 20261203-080400 PASS (greeting 0.53s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 7. **Assignment:** WATCH545 §4 (hub #3204 comment 7371536720) — TASK-P22-431 → Muse 7 (pool draft; board record + flip ride board #56); BURN ENFORCER 13:28 IST (7371622635) adopted WATCH545 in full.
**Claim:** hub #3204 comment 7371690110, 2026-12-03 ~13:29 IST. **Branch:** `muse7/task-p22-431-voi-027-calm-window-run-51` from main `99b2ad35` (read back first-hand).
**Brief:** calm-window acceptance run 51 — 7 probes in the next calm window, per-probe latency + pass/fail, greeting-onset vs 8 s bar. **Live-proof route:** FRIDAY-Server live probes.
**Prior series:** run 50 (TASK-P22-427, PR #3366) passed on the same terms — greeting 1.67 s, 7/7 probes PASS on journal read; Muse 18 VERIFIED (review 6165802266), step-2 merge owed at this leg's start. Same harness and checkout, no code change.

## 1. Calm check — 2026-12-03 08:03:10Z and 08:03:26Z, FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- 08:03:10Z: load average **0.26 / 0.17 / 0.19**; host uptime 9 days 3:53 — no reboot. Host RAM 1905 MB total, **888 MB available**.
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0; FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0 (both since 06:42:44Z, unchanged from run 50).
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running**; latest run dir `20261203-072927` (run 50, closed 07:41:00Z); voice status `closed`.
- One transient LiveKit capacity flap in the journal tail: "full capacity" 08:02:19Z (worker load 0.856 vs 0.7 threshold) → "below capacity" 08:02:22Z (0.667) — 3 s, self-recovered ~1 min before the calm check; load at check 0.26. Noted for the record; not a collision, and outside the run journal window (§2).
- Confirm 08:03:26Z: load 0.27 / 0.18 / 0.19, no participant, both services active.
- Hub guard re-read through comment 7371746270 immediately before launch: no competing P22-431 claim, no new Muse 7 instruction.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-080400`

- Launched 08:04:00Z (13:34:00 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22431-launch.log`, pid 423120). Host context at launch: load 0.15 / 0.16 / 0.18. Launch status posted hub #3204 comment 7371873205, read-back MATCH.
- Participant connected 08:04:04.986Z; mic published 08:04:05.031Z. Agent `AJ_jvjJDPibKGYX` joined 08:04:05.370Z, track `TR_AMPxCsPEqEfADB`. Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47–50); reusing.
- Call 08:04:03–08:15:34Z (13:34:03–13:45:34 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_jvjJDPibKGYX`, updated 08:15:34Z).
- Artefacts: `/tmp/frd005/runs/20261203-080400/` on FRIDAY-Server (`journal.txt` 40,054 B sha256 `c485b7172a2f0088bde6249cfaa242fb495b88287553443cfae36098921111d7`, `results.json` 3,958 B sha256 `37cf28a51490485bffa839b24210a7600a46d8072e2b6a4c5b35932ad539bcf5`, `results.md` 1,661 B sha256 `f808bbeaf5b689750583e1d93cdff7005abbe03d564d7ef7e0fe7d78fab0c26b`, timeline `friday-frd005-20261203-080400_timeline.json` 3,794 B sha256 `0277454cb714e9871b3329ed72c679341e33ca0ee5738bfd57212b1210600a74`, `status.json` 307 B sha256 `8b0360c164092e3571444f934447b6156675e8a49490e51011401cf5c9f342c6`, `utterances_manifest.json` 744 B sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`, 66.1 MB agent WAV — stays on the server, not fetched). Journal is 158 lines this run (run 50: 144); every conversation item is present (see §3).
- Post-run (08:17:20Z / 13:47:20 IST): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200, load 0.12 / 0.25 / 0.25, 887 MB available — host stayed calm. Service PIDs unchanged (415957 / 415958); no participant running.
- **LiveKit full-capacity flag: ABSENT in the run journal** — zero "full capacity" / "below capacity" lines across all 158 journal lines. (The 08:02:19Z flap in §1 predates the run window.)
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (2026-11-30, merge PR #2618), read first-hand 08:12:41Z, unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, the known window-attribution artefact (the answers landed outside their turn windows). Both answers ARE in the journal (see below), so both are overturned on first-hand read, as in runs 34, 43–50. All 7 probes PASS on content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.53 | 8.0 | — | "Hello Surendra, I'm here and ready to listen whenever you are." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "The current Stratex balance is 10,385.88. There are 28 open positions and 93 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 93 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 5:11 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in window) — journal: "Goodbye, Surendra. Have a wonderful day, and I'll be here whenever you need me." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 0.5283191204071045, delegation −7.591173887252808, followup −2.502641439437866, clock −1.953446626663208, remember −3.9536032676696777, recall −1.5435230731964111, goodbye −2.722810983657837. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, 34 and 43–50.

- **Greeting onset: 0.53 s vs the 8 s bar — PASS.** First audio 08:04:05.514Z, 0.53 s after participant connect (08:04:04.986Z); agent joined 08:04:05.370Z. Greeting text from the journal (line 47, 08:04:13.105Z): "Hello Surendra, I'm here and ready to listen whenever you are. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 → 0.70 → 1.67 → 0.53 s across runs 44–51: run 51 ties the fastest of the series.
- **Delegation PASS** (balance 10,385.88, 28 open, 93 closed; followup count matches 93). Figures vs run 50 (10,384.85 / 28 open / 93 closed): balance +1.03, counts unchanged — consistent with light trading activity between the runs. Journal line for the answer is 65 (08:08:41.792Z); brain-bridge dispatch 08:08:14.762Z, result 08:08:32.414Z (elapsed 17.65 s). **Cross-check NOT independently verified this run** (same standing flag as runs 49–50): the figures are internally consistent, but no independent Stratex ledger read was taken in this leg; the paired verifier should re-attempt it.
- **Clock PASS** (assistant item 08:11:24.778Z, journal line 97): "It is currently 5:11 PM in Tokyo, Japan." Turn ran ~08:11:24Z = 17:11:24 JST Dec 3 (Thursday); the answer is within the minute of the turn.
- **Memory remember PASS on first-hand journal read** (assistant item 08:12:40.746Z, journal line 115): "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." Dispatch to assistant item took ~14.4 s this run (run 50: ~15.2 s; run 49: ~13.4 s) — in the normal band. The scorer's UNVERIFIED is the same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." (journal line 135, 08:13:38.710Z). Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item 08:14:37.185Z, journal line 149): "Goodbye, Surendra. Have a wonderful day, and I'll be here whenever you need me." (session close 08:15:34Z follows).

Sent-vs-queued counters (journal line 155, session end 08:15:34.867Z): queued (`plugin_send_audio_events`) 13796; sent (`plugin_sent_audio_events`) 13782; **sent/queued = 0.9990** — 14 of 13,796 events unsent (0.10%), no send-cadence collapse; run 50 was 0.9989 (15 unsent of 13,796), run 49 was 0.9989. `plugin_shed_silence_events=0` (runs 48–50 also 0).

**Capacity flags: none in the run journal** — zero "full capacity" / "below capacity" lines (run 50 also none; run 49 had two ~1.5 s flags). The 3 s flap at 08:02:19Z (§1) predates the run and self-recovered before launch.

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only, overturned on journal read — two turns this run, both verified in the journal).** Run 51 confirms the VOI-027 speed headline again: greeting onset **0.53 s against the 8 s bar**, all 7 probes inside latency limits, content PASS on first-hand journal read. No capacity flag in the run journal. **VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`) and battery, no code change. Three flags for the paired verifier: (1) scorer UNVERIFIED on two turns this run (remember, goodbye) — same window-attribution artefact, overturned on journal read (lines 115, 149); (2) Stratex cross-check NOT independently verified this run (figures internally consistent; re-attempt the independent read); (3) one 3 s LiveKit capacity flap at 08:02:19Z, ~1 min before the calm check, self-recovered — outside the run window, noted so the verifier does not mistake it for an in-run flag.

Five states: implemented YES (confirmation probe run executed live) / tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on the known artefact, overturned on journal read) / merged NO (this PR) / deployed N/A (no code change) / production-verified NO (paired verdict owed)
