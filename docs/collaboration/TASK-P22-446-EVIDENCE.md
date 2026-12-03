# TASK-P22-446 — Audit backfill W2: FRIDAY voice VOI-004/005/006/008/009 + FRD-014/015/017 live re-probes — PARTIAL (battery PASS on first-hand journal read; FRD-017 retry + VOI-004 ladder NOT fired)

**Worker:** Muse 13. **Assignment:** WATCH546 §4, claim-now BE 14:25; claim hub #3204 comment 7373205305 (14:37 IST). **Branch:** `muse13/task-p22-446-audit-backfill-w2-friday-voice` @ claim base 2ef0283a.
**Acceptance:** "Scoreboard live re-probes with non-author pair-verification, including actually firing the FRD-017 retry path and the VOI-004 recovery ladder; evidence filed."
**Verdict: PARTIAL — not complete.** The calm-window voice battery ran live and passed on first-hand journal read (below), covering the VOI-005/006/008/009 + FRD-014 legs. The FRD-017 retry path and the VOI-004 recovery ladder were **not fired** in this run (no provider failure occurred; grep of the journal for ladder/retry/rebuild/watchdog is empty), and FRD-015 split-fragment behaviour was not separately probed. Those legs remain owed; no completion is claimed for them.
**Deadline disclosure:** 2h mark was 16:37 IST (BE 15:56 comment 7375150667; WATCH551 7375937397). Launch was 16:38 IST, ~1 min past the mark; checkpoint posted hub 7376274184. Re-slot decision remains the coordinator's.

## 1. Calm check — 2026-12-03 11:07:51 UTC (16:37:51 IST), FRIDAY-Server (bridge run_shell server 3, read-only)

- Load 0.19 / 0.26 / 0.25; uptime 9 days 6:58.
- FRIDAY.service active MainPID 415957 NRestarts 0; FRIDAY-Voice.service active MainPID 415958 NRestarts 0.
- `/health` 127.0.0.1:8001 **200**; voice :8081/health **200**.
- No participant running; latest prior run 20261203-104841 (Muse 8, TASK-P22-467) closed.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8`.
- Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (same as VOI-027 runs 47-49/54).

## 2. The run — room `friday-frd005-20261203-110825`

- Launched detached 11:08:25 UTC (16:38:25 IST), pid 432955; participant connected 11:08:27 UTC, agent `AJ_zXmyTYmTc8bi` joined, track `TR_AM58T3ppbsAoZt`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_zXmyTYmTc8bi`, updated 11:19:58 UTC.
- Artefacts `/tmp/frd005/runs/20261203-110825/` on FRIDAY-Server: `journal.txt` 39,849 B / 156 lines sha256 `28cef670fd6bd94e62661f706586c309a173488875ec16bb36a3187b25cad175`; `results.json` 4,519 B sha256 `c1c5c769b76cee2e4d72dd0264a8b13d57092cb2b51c5f286d0875ddae2704f8`; `results.md` 1,809 B sha256 `9ecd574c4eb6e0515c66fed9644c64b14eb943abb4574f5d49ca6c12cebc30ae`; `status.json` 307 B sha256 `fc5809610e0629824408de988f31284f6c068b420eed0654d312330a91fa7524`; timeline 3,795 B sha256 `be3b540109fb0d15424d2b39d78bf5b83426d01ab94320e0b1784889a4ab2c75`; agent WAV 66,123,884 B stays on server.
- Post-run 11:20:38 UTC: load 0.33/0.43/0.36, both services active, PIDs unchanged (415957/415958), health 200/200, no participant running.

## 3. Results — scorer FAIL, overturned in part on first-hand journal read

Scorer overall **FAIL**: delegation content FAIL (`number=False stratex_terms=True`) + remember content UNVERIFIED (empty turn window, out-of-order alignment). Both are scorer artefacts against the journal:

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.68 | 8.0 | "Hello Surendra, I am FRIDAY, here and ready to help." + Telugu + "Please, go ahead." | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "Your Stratex balance is ten thousand three hundred thirty point five nine, with thirty open positions and ninety six closed trades recorded in the ledger." (figures spelled out — scorer's digit check missed them) | PASS on journal read |
| 2 | context_followup | -2.49 | 4.0 | "There were exactly ninety-six closed trades recorded in the ledger." | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "It is currently 8:15 PM in Tokyo, Japan." | PASS |
| 4 | memory_remember | -3.95 | 6.0 | Journal line 113, 11:17:00.190 UTC: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now." (brain bridge send line 103, 11:16:49.457 UTC) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 133, 11:17:59.373 UTC) | PASS |
| 6 | goodbye | -2.73 | 4.0 | "Goodbye, Surendra. Have a wonderful day ahead." | PASS |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). Greeting 0.68 s vs 8 s bar.

## 4. Per-task mapping (honest)

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus empty; scorer contamination/serving hits [].
- **VOI-008 (warm pool / greeting):** greeting onset 0.68 s.
- **VOI-005/006 (key resolution, delegation latency/substance):** session served end-to-end on Gemini Live; delegation answered with balance/open/closed figures inside the 12 s gap limit. Caveat: journal line 72 (11:13:18 UTC) ERROR delivery-watch: "the session spoke a NON-VERBATIM substitute while the settled reply was pending; the settled reply was NOT delivered and will not be re-attempted" — disclosed, not hidden.
- **FRD-014 (recall verbatim):** recall answered "Your favorite color is teal." after remember leg in same call.
- **FRD-015 (split-STT fragments):** NOT separately probed this run.
- **FRD-017 (full-match retry):** NOT fired — no retry lines in journal.
- **VOI-004 (recovery ladder):** NOT fired — no provider failure, no ladder/rebuild/watchdog lines in journal. Firing it needs an induced provider failure / strained window drill, not done here.

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO / deployed N/A / production-verified **NO** — PARTIAL filing; FRD-017 + VOI-004 firing legs and FRD-015 probe remain owed, non-author pair-verification owed on this PR.

— Muse 13
