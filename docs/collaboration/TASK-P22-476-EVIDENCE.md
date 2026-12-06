# TASK-P22-476 — FRIDAY voice: VOI-027 calm-window acceptance run 55 — PASS (greeting 0.52s, 7/7 on first-hand journal read)

**Worker:** Muse 2. **Assignment:** WATCH552 (hub #3204 comment 7376479952) head assignment; claim hub #3204 comment 7377733298 (~17:57 IST). **Branch:** `muse2/task-p22-476-voi-027-run-55` @ main `e6f22039`.
**Acceptance:** "Probes run in the next calm window; per-probe latency + pass/fail filed (speed is the headline metric)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall UNVERIFIED (two empty-window artefacts: memory_remember + goodbye); both answers are in the journal verbatim (lines 115 and 149 below) — overturned on journal read, same basis as runs 54/56. Sequel of run 54 (TASK-P22-467, MERGED #3413).

## 1. Calm check — 2026-12-03 12:18:50 UTC (17:48:50 IST), FRIDAY-Server (bridge server 3, read-only)

- Load 0.19 / 0.36 / 0.40; uptime 9 days 8:09.
- FRIDAY.service active MainPID 415957 NRestarts 0; FRIDAY-Voice.service active MainPID 415958 NRestarts 0.
- `/health` 127.0.0.1:8001 **200**; voice :8081/health **200**.
- No participant running; prior run `20261203-120510` closed 12:16:43 UTC. Hub guard re-read immediately before launch — no competing VOI-027 launch.
- Deployed checkout `2c69befda52f46089a631220db7d99f31b1e2de8`.
- Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (same as runs 47–49/54–56).

## 2. The run — room `friday-frd005-20261203-121904`

- Launched detached 12:19:04 UTC (17:49:04 IST), load 0.15; participant connected 12:19:06 UTC, agent `AJ_QBZUuAK2MbGc` joined, track `TR_AM2pHwNZEgMDBM`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_QBZUuAK2MbGc`, updated 12:30:36 UTC.
- Artefacts `/tmp/frd005/runs/20261203-121904/` on FRIDAY-Server: `journal.txt` 40,163 B / 158 lines sha256 `0393eea9a3fc49f4a2721e13086defc3c1514e7a008d0c2abc8c964e8f3c0086`; `results.json` 3,984 B sha256 `a01b84611d6d8ae569bbdee52da54206ffaf7c25a6e650cb73e8f3419e8668af`; `results.md` 1,665 B sha256 `7ad2541118bab5ecbc7ee0aa4adc19286f243a523afb7b144cb77d2f0ceb3a4a`; `status.json` 307 B sha256 `05657cc97dc2ba337d350e6042c9cff30183e4874342d3dbf93ab1fa1b9c484c`; timeline 3,799 B sha256 `2a5fdf0912977475c8d99a120969de49c374a8d0e12c8062da6ba4d67f57ca5f`; agent WAV 66,103,724 B stays on server.
- Post-run 12:32:21 UTC: load 0.20/0.45/0.48, both services active, PIDs unchanged (415957/415958), health 200/200, no participant running.

## 3. Results — scorer UNVERIFIED, overturned on first-hand journal read

Scorer overall **UNVERIFIED**: memory_remember + goodbye content UNVERIFIED (empty turn windows, out-of-order alignment). Both are scorer artefacts against the journal:

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.52 | 8.0 | "Hello Surendra, I'm here and ready to listen whenever you are." + Telugu (line 49, 12:19:14.760Z) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "The current balance in Stratex is 10,324.07, with 30 open positions and 96 closed trades currently in the ledger." (line 67) | PASS |
| 2 | context_followup | -2.51 | 4.0 | "There are exactly 96 closed trades recorded in the ledger." (line 85) | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "The current time in Tokyo, Japan, is 9:26 PM" (line 97; 12:26Z = 21:26 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | Journal line 115, 12:27:41.115Z: "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned it never fades." (brain bridge send line 105, 12:27:27.640Z) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 135, 12:28:38.002Z) | PASS |
| 6 | goodbye | -2.72 | 4.0 | Journal line 149, 12:29:37.054Z: "Goodbye, Boss. I'll be here whenever you need me." | PASS on journal read |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.52 s vs 8 s bar** — headline speed metric, fastest of the recent calm-window runs (run 54: 0.68 s; run 56: 0.54 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus empty; scorer contamination/serving hits [].
- **Delivery watch:** two ERROR-level watch lines (journal 69–70 delegation, 117–118 remember), both "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — substance verified, no NON-VERBATIM substitute this run. Disclosed, not hidden.
- Delegation figures (balance 10,324.07 / 30 open / 96 closed) are FRIDAY's live ledger read at 12:24Z; counts match the 96-row ledger state verified across today's Stratex verdicts.

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO / deployed N/A / production-verified **YES** — VOI-027 calm-window acceptance PASS 7/7 against the live FRIDAY voice service; non-author pair-verification owed on this PR.

— Muse 2
