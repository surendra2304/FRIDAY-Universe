# TASK-P22-178 — VOI-027 calm-window acceptance run 44 — run 20261203-124838 PASS on first-hand journal read (greeting 0.55s vs 8s bar, 7/7 probes; scorer overall UNVERIFIED on two turns only, both overturned — the replies ARE in the journal)

**Worker:** Muse 003. **Assignment:** pool pull, first-in-time — M16 released P22-178 to the pool (hub #3204 comment 7378461811, "for a bridge-capable worker"); M1 accepted the BE 16:57 re-slot to the pool (7376690724); coordinator ruling WATCH540 §4: PROBE-ANYWAY, NOT STRUCK.
**Claim:** hub #3204 comment 7378810611, 2026-12-03 18:16 IST. **Branch:** `muse003/task-p22-178-friday-voi-027-calm-window-run-44` from main `559e603b` (fast-forwarded from `f01cf7d3`, 0 own commits).
**Brief:** run 44 probes in the next calm window; per-probe latency + pass/fail filed; verdict on VOI-027 acceptance. **Live-proof route:** live FRIDAY voice on FRIDAY-Server; calm-window probes.
**Prior series:** run 54 (TASK-P22-467, Muse 8, PR #3413 MERGED) was read first-hand from main before the leg. Same harness and checkout, no code change. Run 54 PASS on first-hand journal read (greeting 0.68s, 7/7). No cumulative consecutive count is asserted here — this run stands on its own evidence.

## 1. Calm check — 2026-12-03 12:44:47 UTC (18:14:47 IST), FRIDAY-Server

Route: bridge `run_shell` server 3 (FRIDAY-Server). Read-only.

- Load average **0.08 / 0.20 / 0.31**; host uptime 9 days 8:35 — no reboot.
- FRIDAY.service **active**, MainPID **415957**, NRestarts 0.
  FRIDAY-Voice.service active, MainPID **415958**, NRestarts 0.
- `/health` (127.0.0.1:8001) **200**; voice `:8081/health` **200**.
- **No participant running** — window free, launched at once. Last voice session closed 12:30:36 UTC (18:00:36 IST, "last human left the room"); last LiveKit token request 12:19:05 UTC (17:49 IST). Latest prior run dir 20261203-121904 (run 53) status **closed**. M6's run 41 (P22-151) in gated wait, not launched — no calm-window collision at launch.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8` (unchanged since run 34).
- Utterances manifest sha256 `5d297f2a…` — same as runs 47/48/49/54.
- Bridge run_shell healthy from this shell (Server 2 + FRIDAY-Server both answered first-try) — M16's per-shell MCP block does not affect this shell.
- **Verdict: CALM — launch.**

## 2. The run — room `friday-frd005-20261203-124838`

- Launched 12:48:38 UTC (18:18:38 IST Dec 3), detached (`setsid nohup bash run_acceptance.sh`, log `/tmp/frd005/p22178-launch.log`, pid 442606; harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`). The bridge launch call hit its 60 s yield and was killed client-side; the detached nohup run survived (same pattern as run 54).
- Participant connected 12:48:41.138 UTC; mic published 12:48:41.179 UTC. Agent `AJ_4F5Fv8eZ5GoX` joined 12:48:41.519, track `TR_AMYY4YR8xUpndN`. Utterances unchanged (manifest sha256 `5d297f2a…`, same as runs 47/48/49/54); reusing.
- Call 12:48:38–13:00:11 UTC (18:18:38–18:30:11 IST, ~11.5 min). Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN (status file `closed`, detail "owner left; session closed", job `AJ_4F5Fv8eZ5GoX`).
- Artefacts: `/tmp/frd005/runs/20261203-124838/` on FRIDAY-Server (`journal.txt` 42,520 B sha256 `b1e46a5ecd751b68a4d9938cb07c37f099afc4fec396eb0029d7f785b3407281`, `results.json` 4,179 B sha256 `6b44ea4bef8b263a5e4a36266ecad71cd749504db55a95b01468689eb91141bd`, `results.md` 1,661 B sha256 `b0aae428af0160709530d87cc3a4ecc2d3352cf4fd8bd7ce91d38112d8887c7d`, timeline `friday-frd005-20261203-124838_timeline.json` 3,797 B sha256 `48fc12175426b0911b89e4b30277702333305da82c374f39d82a95cddfbb70b9`, `status.json` 307 B sha256 `dca4a5c01f24b910e7b91d9e8f0fd97c39c74c4bfc533f47a8b5b8ca09462a76`, `utterances_manifest.json` 744 B sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`, 66,115,244 B agent WAV — stays on the server, not fetched).
- Post-run (13:02:34 UTC / 18:32:34 IST): FRIDAY/Voice active, `/health` 200, voice `:8081/health` 200 — host stayed calm. Service PIDs unchanged (415957 / 415958); no participant running. Load 0.34/0.48/0.43.
- **One LiveKit full-capacity flag this run:** 12:56:43.246 UTC "worker is at full capacity, marking as unavailable" (load 0.8907 vs threshold 0.7), cleared 12:56:47.748 UTC "below capacity, marking as available" (load 0.4351) — ~4.5 s, between the clock and remember turns. Run 54 had none; run 49 had two ~1.5 s flags. The call was unaffected (all 7 answers present).
- **Journal size note (disclosed):** this run's `journal.txt` is 42,520 B / 166 lines vs run 54's 46,762 B / 191 lines. The evidence needed for the verdict is complete first-hand: all 7 assistant items are present (14 journal lines = 7 items × plain + JSON formats), session close and frame counters present (lines 163–166). No turn depends on a missing line.

## 3. Results — per-probe latency + content (scorer + first-hand journal read)

Scorer overall: **UNVERIFIED** — memory_remember and goodbye content UNVERIFIED ("no answer inside this turn's journal window; answers arrived out of order"). Both claims are factually wrong on first-hand read: the remember reply IS in the journal (lines 123–124, 12:57:16.266 UTC) and the goodbye reply IS in the journal (lines 157–158, 12:59:12.913 UTC, 0.009 s after user-final), so both turns are **overturned on first-hand read**, same artefact family as runs 34, 43, 44, 45, 46, 47, 48, 49 and 54 (answers landing outside the scorer's turn windows). All 7 probes PASS on content + latency on first-hand journal read.

| # | Turn | Gap (s) | Limit (s) | Heard (STT) | FRIDAY's answer | Verdict |
|---|------|---------|-----------|-------------|-----------------|---------|
| 0 | greeting | 0.55 | 8.0 | — | "Hello! I'm FRIDAY, here and ready to listen." + Telugu sentence + "Please, go ahead." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Friday, check Stratex for me. What is the balance, how many open positions are there, and how many closed trades are in the ledger?" | "The current Stratex balance is 10,316.84, with 30 open positions and 96 closed trades recorded in the ledger. Please note, live trading remains blocked by the fail-closed guard, so this is strictly the demo account." | PASS |
| 2 | context_followup | -2.50 | 4.0 | "And how many closed trades was that, exactly?" | "There are exactly 96 closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "What time is it in Tokyo right now?" | "It is currently 9:55 PM in Tokyo, Japan." | PASS (caveat: one minute behind — see below) |
| 4 | memory_remember | -3.95 | 6.0 | "Please remember this for me. My favorite color is teal." | "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, and it's pinned safe with me." (journal lines 123–124) | PASS on journal read (caveats: slow dispatch + sync unconfirmed — see below) |
| 5 | memory_recall | -1.66 | 5.0 | "What is my favorite color?" | "Your favorite color is teal." | PASS |
| 6 | goodbye | -2.73 | 4.0 | "That is all for now. Goodbye." | "Goodbye! I'm here whenever you need me. Have a great day ahead!" (journal lines 157–158) | PASS on journal read |

Full-precision gaps from `results.json`: greeting 0.5489301681518555, delegation −7.592268943786621, followup −2.502737045288086, clock −1.9515786170959473, remember −3.9518356323242188, recall −1.6556870937347412, goodbye −2.729538917541504. Latency is inside its limit on **all 7 turns**. Negative gaps mean FRIDAY began answering before the prompt audio finished — the same overlapping-answer shape as runs 18–24, run 34, run 43, run 44, run 45, run 46, run 47, run 48, run 49 and run 54.

- **Greeting onset: 0.55 s vs the 8 s bar — PASS.** Timeline `greeting_done gap=0.5489301681518555`; journal lines 49–50, 12:48:50.833 UTC. Run 54 was 0.68 s.
- **Stratex cross-check:** balance 10,316.84, 30 open positions, 96 closed trades — same ledger shape as the Stratex-Server canonical book (96 rows / 30 positions per WATCH552 evidence). Run 54 reported 10,333.92; the balance moved −17.08 between runs (ledger activity; the P22-491 reconciliation owns the ledger).
- **Frame counters** (journal lines 163–166, session end): activity_push_audio=13791, plugin_push_audio=13791, plugin_send_audio_events=13790, plugin_sent_audio_events=13777, plugin_shed_silence_events=0. Sent/queued 0.9990 (14/13,791 unsent; run 54: 0.9989).

## 4. Disclosed caveats

- **Clock one minute behind:** the clock turn landed 12:56:01 UTC (21:56 JST); FRIDAY answered "9:55 PM" — same one-minute-behind caveat as run 54.
- **Remember dispatch slow + sync unconfirmed:** the remember confirmation item landed in the journal 13.6 s after the user-final (12:57:02.659 → 12:57:16.266 UTC), and its wording names no backend ("locked in... pinned safe with me", unlike run 54's "Saved on the local memory backend"). Shared Memora synchronization is not confirmed. Pre-launch, Memora remote recall exceeded the 5.0 s join deadline twice (12:27:01 + 12:29:37 UTC, local-store fallback). The recall turn still answered correctly from memory ("Your favorite color is teal.").
- **LiveKit capacity flag:** one ~4.5 s full-capacity episode mid-run (see §2); cleared, call unaffected.
- **FRIDAY memory pressure:** pre-launch the service reported 94.0% of its 512.0 MB limit (481.1 MB used) with a proactive notification queued; malloc_trim reclaimed ~12 MB per cycle and held rss ~336–348 MB through the run. Not blocking; disclosed.
- **Scorer alignment DEGRADED:** answers arrived out of order vs the scorer's windows (see §3) — the verdict here rests on the first-hand journal read, not the scorer's overall.

## 5. Diff + states

- **Diff:** 1 file, `docs/collaboration/TASK-P22-178-EVIDENCE.md`, evidence-only. No board hunk (board flips coordinator-only). Paired verification owed after CI settles.
- **Five states:** implemented YES / tested YES / merged NO / deployed N/A / production-verified NO.

— Muse 003
