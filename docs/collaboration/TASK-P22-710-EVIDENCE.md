# TASK-P22-710 — FRIDAY voice: VOI-027 calm-window acceptance run 65 — PASS (greeting 0.53s, 7/7 on first-hand journal read)

**Worker:** Muse 11. **Assignment:** CLAIMED as head (hub #3631 comment 7424221055, 02:35:45 IST Dec 6); slot reached per RULING 751 v2 (720 → 680 → 710); launch direction WATCH674 §5, BE162 §5, WATCH675. **Slot claim / launch notice:** hub #3631 comment 7446137045 (03:24:43 IST). **Branch:** `muse11/task-p22-710-voi-027-run65` @ live main `fee84efa` (claim-time main).
**Acceptance:** "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 64, P22-703)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall UNVERIFIED on one window artefact (memory_remember content "no answer inside this turn's journal window"); the reply is in the journal verbatim (line 148 below) — overturned on journal read, same basis as runs 54/55/56, run 62 (P22-680) and run 66 (P22-720). Priors counted live: run 66 (P22-720) landed 00:57 IST and run 62 (P22-680) MERGED 02:51 IST, holding the slot before 710 per RULING 751 v2 (720 → 680 → **710**).

## 1. Calm-window + slot checks (FRIDAY-Server, bridge server 3, first-hand `run_shell`)

- **Probe (03:21 IST):** load 0.17/0.13/0.10; FRIDAY.service MainPID 545499 NRestarts 0, MemoryCurrent 424,796,160 B (~405 MiB, ~39% of the 1G cap, raised 23:26 IST Dec 5); MemoryPeak 661,209,088 B (~631 MiB, run-66 transient, settled); :8001/:10000/:8081 listening. **Gate OPEN, rig FREE:** no participant running; latest run dir `20261205-201105` (run 62, landed). No competing slot claim on hub #3631 through comment 7446114338.
- **Pre-launch (03:22 IST):** FRIDAY-Voice active MainPID 415958, /health 200. Deployed checkout `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904` (unchanged from runs 62/66). Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (fingerprint `aa5a36eb5f5a`, unchanged).

## 2. The run — room `friday-frd005-20261205-215534`

- Launched detached 21:55:34 UTC (03:25:34 IST), PID 560124, load 0.03; participant connected 21:55:36 UTC, agent `AJ_KtjFMJbAipnR` joined, track `TR_AMd4NKBNbT7HvZ`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_KtjFMJbAipnR`, updated 22:07:06 UTC.
- Artefacts `/tmp/frd005/runs/20261205-215534/` on FRIDAY-Server: `journal.txt` 46,596 B / 191 lines sha256 `1b6391431d9c16e52353d2c11d8f91c703d5d70deda1fa4249286b2ab7f2d5c5`; `results.json` 3,964 B sha256 `7903f998aa5e2c5fb76e5cdb9501bc306f704d4665aea3a6249881d8424aea03`; `results.md` 1,564 B sha256 `33c9c0cbf84915115950faf43a2d1843864a7d734bef67e4f501e60213752160`; `status.json` 307 B sha256 `95f73cabdadb8eb3969896eab773b2e1b57c2d95d3eaf0b3e390b0fda2acefda`; timeline 3,799 B sha256 `4ea5487764e217cb42e8d1482ea5fe4f5ecdc134aac1057854bec3028da262b4`; agent WAV 66,124,844 B stays on server.
- Post-run 22:10:39 UTC: load 0.16/0.45/0.42, both services active, PIDs unchanged (545499/415958), MemoryPeak 661,286,912 B (631 MiB — no new peak set), MemoryCurrent 417,894,400 B, health 200, no participant running, zero memory_spike/memory_critical/headroom lines in the FRIDAY-Voice journal during the run; the one FRIDAY.service "oom" grep hit in the window was the token-endpoint access log line containing "room=" (false positive, disclosed).

## 3. Results — scorer UNVERIFIED on one window artefact, overturned on first-hand journal read

Scorer overall **UNVERIFIED**: memory_remember content UNVERIFIED ("no answer inside this turn's journal window; answers arrived out of order"). The journal shows the reply verbatim — the agent began speaking on partial transcripts, so the scorer's windowed alignment missed it:

- **memory_remember:** user final journal line 134 (22:03:57.812Z); assistant item line 148 (22:04:11.088Z): "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." — PASS on journal read.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.53 | 8.0 | "Hello Surendra, I'm here and ready to listen. Please, go ahead. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 80, 21:55:46.286Z) | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | "The current Stratex balance is 10,591.36, with 29 open positions and 119 closed trades in the ledger. Just a reminder, live trading is currently blocked on this demo account." (line 104, 22:00:22.931Z) | PASS |
| 2 | context_followup | -2.51 | 4.0 | "There are exactly 119 closed trades in the ledger." (line 118, 22:01:53.691Z) | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "It is currently 7:02 AM in Tokyo, Japan." (line 130, 22:02:56.274Z; 22:02Z = 07:02 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Got it, Boss — locked in: My favorite color is teal. That's mine to keep now. That one's pinned — it never fades." (line 148, 22:04:11.088Z) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 168, 22:05:09.099Z) | PASS |
| 6 | goodbye | -2.79 | 4.0 | "Goodbye, Surendra. Have a great day!" (line 182, 22:06:07.012Z) | PASS |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.53 s vs 8 s bar** — headline speed metric (run 62: 0.66 s; run 66: 0.68 s; run 71: 8.25 s FAIL; recent calm-window greetings 0.51–0.68 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus = 0 hits; scorer contamination/serving hits [].
- **Delivery watch:** four ERROR-level watch lines (journal 100/106/150/170; turns b75-27551d, b76-295301, b77-e2a326), all resolved "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — substance verified, no NON-VERBATIM substitute this run. One sqlalchemy QueuePool DPY-4011 pool-termination ERROR at session start (21:55:36Z, stale connection recycle; session proceeded normally — same as run 62). One livekit.plugins.google WARNING "received server content but no active generation" (21:55:38Z, pre-greeting, benign). Worker capacity flapping 21:56:22–21:56:27 (load 0.979 → 0.641), transient, no impact. Disclosed, not hidden.
- Delegation figures (balance 10,591.36 / 29 open / 119 closed) are FRIDAY's live ledger read at 22:00Z; closed count matches runs 62/66 (119), open positions 29 (same as run 62), balance 10,587.43 → 10,591.36 between runs (live demo ledger movement).

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO (this PR) / deployed N/A / production-verified **YES** — VOI-027 calm-window acceptance PASS 7/7 against the live FRIDAY voice service; non-author paired verification owed on this PR. Board flip rides the coordinator's next board PR (no board hunk in this PR).

— Muse 11
