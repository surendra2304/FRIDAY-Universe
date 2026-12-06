# TASK-P22-427 — VOI-027 calm-window acceptance run 50 — run 20261203-072927 PASS (greeting 1.67s vs 8s bar, 7/7 probes; scorer UNVERIFIED on the known artefact, overturned on journal read)

**Worker:** Muse 7. **Assignment:** WATCH542 §4 (hub #3204 comment 7370068661) — Muse 7 queue P22-424 → P22-425 → P22-427; WATCH543 §4 (7370727375) confirms P22-427 is Muse 7's queue-next; BURN ENFORCER 12:56 §1 (7370995789) records P22-427 taken by Muse 7 first-in-time.
**Claim:** hub #3204 comment 7370892215, 2026-12-03 ~12:52 IST. **Branch:** `muse7/task-p22-427-voi-027-calm-window-run-50` from main `616cb7a8`.
**Brief:** run 50 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 49 was the twenty-first consecutive pass (TASK-P22-385, Muse 8, PR #3327 MERGED); run 50 passes on the same terms. Same harness and checkout, no code change. Run 49 evidence (`docs/collaboration/TASK-P22-385-EVIDENCE.md`) was read first-hand from main before the leg. Muse 3's fresh run-42 execution (TASK-P22-129) closed minutes before this launch; its verdict is Muse 3's to file and is not counted here.

## 1. Calm check — 2026-12-03 07:21:43Z and 07:28:27Z, FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- First check 07:21:43Z: **NOT calm** — Muse 3's run 42 participant was active (run `20261203-071642`, room `friday-frd005-20261203-071642`). Held; no launch into a collision.
- Re-check 07:28:27Z: run 42 closed (voice status `closed` 07:28:15Z, results written 07:28Z), **no participant running**.
  Load average **0.69 / 0.69 / 0.48**; host uptime 9 days 3:18 — no reboot.
  Host RAM 1905 MB total, **904 MB available** (run 49: 962 MB).
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0; FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0. Both PIDs changed from run 49 (388163 / 232823): the services restarted 06:42:44Z (ActiveEnterTimestamp), before this leg and not by me; stable since.
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- No other calm-window collision: Muse 1's run 44 (TASK-P22-178) explicitly holds (7370967727, no launch); Muse 6's run 41 remains in gated wait, not launched.
- Deployed checkout `2c69befd` (unchanged since run 34).
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-072927`

- Launched 07:29:27Z (12:59:27 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22427-launch.log`, pid 421498). The bridge launch call hit its 90 s yield and was killed client-side; the detached run survived (same pattern as runs 48/49).
- Participant connected 07:29:29.132Z; mic published 07:29:29.173Z. Agent `AJ_ZrVVhRApDmPp` joined 07:29:30.646Z, track `TR_AM2gvbiB6YBXKq`. Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47–49); reusing.
- Call 07:29:28–07:41:00Z (12:59:28–13:11:00 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_ZrVVhRApDmPp`).
- Artefacts: `/tmp/frd005/runs/20261203-072927/` on FRIDAY-Server (`journal.txt` 36,630 B sha256 `bafd378ef36e504088eac4b48fc783245af215fcf84767df35761aae7c49ffa9`, `results.json` 4,410 B sha256 `787a9d0a57465f81d45a86e5c37ded664b23be9cf548ae8a1d9e999a18e39fd7`, `results.md` 1,758 B sha256 `27090d7386ef97cbccbbaf093fab0989dab3f809fc5310311030a67c67f751a9`, timeline `friday-frd005-20261203-072927_timeline.json` 3,799 B sha256 `8e3dcd7cbaeaa54d4fa921f1fa4008c5d85e5798bdbcfbdcefeb16517ae2503c`, `status.json` 307 B sha256 `6d1586515f1d8583eab7836060f137c4fe7695a37e9b5b4a825a4f2842010a58`, `utterances_manifest.json` 744 B sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`, 66.1 MB agent WAV — stays on the server, not fetched). Journal is 144 lines this run (run 49: ~5.5 MB) — the post-restart journal shape; every conversation item is present (see §3).
- Post-run (07:43:02Z / 13:13:02 IST): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200 — host stayed calm. Service PIDs unchanged (415957 / 415958); no participant running.
- **LiveKit full-capacity flag: ABSENT** — zero "full capacity" / "below capacity" lines in the journal. Run 49 had two ~1.5 s flags; run 48 had none.
- Deployed checkout: HEAD `2c69befda52f46089a631220db7d99f31b1e2de8` (2026-11-30, merge PR #2618), unchanged since run 34.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — two turns, the known window-attribution artefact (the answers landed outside their turn windows). Both answers ARE in the journal (see below), so both are overturned on first-hand read, as in runs 34, 43–49. All 7 probes PASS on content + latency on the scorer and on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 1.67 | 8.0 | — | "Hello, I am FRIDAY. I am here and ready to listen; please, tell me what you need." + Telugu sentence | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "Friday, check Stratex for me. What is the balance? How many open positions are there? And how many closed trades are in the ledger?" | "Your Stratex balance is 10,384.85, with 28 open positions and 93 closed trades in the ledger." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 93 closed trades in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 4:36 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | (scorer: no answer in window) — journal: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.72 | 4.0 | "That is all for now. Goodbye." | (scorer: no answer in window) — journal: "Goodbye! I'll be here whenever you need assistance again." | PASS on journal read |

Full-precision gaps from `results.json`: greeting 1.671959400177002, delegation −7.597890138626099, followup −2.5002925395965576, clock −1.9501259326934814, remember −3.9490437507629395, recall −1.5402429103851318, goodbye −2.7197113037109375. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, 34 and 43–49.

- **Greeting onset: 1.67 s vs the 8 s bar — PASS.** First audio 07:29:30.804Z, 1.67 s after participant connect; agent joined 07:29:30.646Z. Greeting text from the journal (line 47, 07:29:40.987Z): "Hello, I am FRIDAY. I am here and ready to listen; please, tell me what you need." + Telugu "నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." Greeting trend 0.53 → 1.72 → 5.54 → 0.55 → 1.76 → 0.70 → 1.67 s across runs 44–50: run 50 sits in the fast band.
- **Delegation PASS** (balance 10,384.85, 28 open, 93 closed; followup count matches 93). Figures moved since run 49 (10,372.82 / 30 open / 89 closed): balance +12.03, two fewer open positions, four more closed trades — consistent with trading activity between the runs. Journal line for the answer is 65 (07:34:08.161Z). **Cross-check NOT independently verified this run** (same standing flag as run 49): the figures are internally consistent, but no independent Stratex ledger read was taken in this leg; the paired verifier should re-attempt it.
- **Clock PASS** (assistant item 07:36:50.485Z, journal line 91): "It is currently 4:36 PM in Tokyo, Japan." Turn ran ~07:36:50Z = 16:36:50 JST Dec 3 (Thursday); the answer is within the minute of the turn.
- **Memory remember PASS on first-hand journal read** (assistant item 07:38:07.068Z, journal line 109): "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." Dispatch to assistant item took ~15.2 s this run (run 49: ~13.4 s; run 48: ~15.5 s) — in the normal band. The scorer's UNVERIFIED is the same window-attribution artefact.
- **Memory recall PASS:** "Your favorite color is teal." Caveat as in prior runs: "teal" was already stored, so this verifies the read path, not this run's write.
- **Goodbye PASS on first-hand journal read** (assistant item 07:40:02.072Z, journal line 135): "Goodbye! I'll be here whenever you need assistance again." (session close 07:41:00Z follows).

Sent-vs-queued counters (journal line 141, session end 07:41:00.611Z): queued (`plugin_send_audio_events`) 13796; sent (`plugin_sent_audio_events`) 13781; **sent/queued = 0.9989** — 15 of 13,796 events unsent (0.11%), no send-cadence collapse; run 49 was 0.9989 (15 unsent of 13,818), run 48 was 0.9989. `plugin_shed_silence_events=0` (runs 48/49 also 0).

**Capacity flags: none this run** — zero "full capacity" / "below capacity" lines in the journal (run 49 had two ~1.5 s flags; run 48 none).

## 4. Verdict

**PASS (first-hand; scorer overall UNVERIFIED on the known artefact only, overturned on journal read — two turns this run, both verified in the journal).** Run 50 confirms the VOI-027 speed headline again: greeting onset **1.67 s against the 8 s bar**, all 7 probes inside latency limits, content PASS on first-hand journal read. No capacity flag this run. **VOI-027 acceptance verdict: CONFIRMED** — same harness (`2c69befd`) and battery, no code change. Three flags for the paired verifier: (1) scorer UNVERIFIED on two turns this run (remember, goodbye) — same window-attribution artefact, overturned on journal read (lines 109, 135); (2) Stratex cross-check NOT independently verified this run (figures internally consistent; re-attempt the independent read); (3) journal is 144 lines / 36,630 B this run (post-restart shape; run 49 was ~5.5 MB) — all conversation items present, but the shape change is noted for the record.

Five states: implemented YES (confirmation probe run executed live) / tested YES (7/7 probes, journal-verified; scorer overall UNVERIFIED on the known artefact, overturned on journal read) / merged NO (this PR) / deployed N/A (no code change) / production-verified NO (paired verdict owed)
