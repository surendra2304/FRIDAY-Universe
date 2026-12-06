# TASK-P22-680 — FRIDAY voice: VOI-027 calm-window acceptance run 62 — PASS (greeting 0.66s, 7/7 on first-hand journal read)

**Worker:** Muse 2. **Assignment:** BE159 §1 re-slot TP5 → Muse 2 as head (hub 7444472731, governing per WATCH672 correction 7444536719; TP5 stalled claim-only two consecutive self-checks). **Slot claim:** hub #3631 comment 7444597819 (2026-12-06 ~01:45 IST). **Branch:** `muse2/task-p22-680-voi-027-run-62` @ live main `2dcbdf2d67965ec5ca33363661480de280068486`.
**Acceptance:** "Run the probes in the next calm window and file per-probe latency + pass/fail (sequel of run 61, P22-665)."
**Verdict: PASS — 7/7 on first-hand journal read.** Scorer overall UNVERIFIED on two window artefacts (memory_remember + goodbye content "no answer inside this turn's journal window"); both replies are in the journal verbatim (lines 150 and 188 below) — overturned on journal read, same basis as runs 54/55/56 and run 66 (P22-720). Priors counted live: run 66 (P22-720) landed 00:57 IST and holds the slot before 680 per RULING 751 v2 (720 → **680** → 710); run 65 (P22-710) HOLD behind 680; runs 71/72/74/76 executed out-of-order per precedent.

## 1. Calm-window + slot checks (FRIDAY-Server, bridge server 3, first-hand `run_shell`)

- **Probe (2026-12-05 20:09:16 UTC / 01:39 IST):** load 0.13/0.15/0.16; FRIDAY.service MainPID 545499 NRestarts 0, MemoryCurrent 419,655,680 B of MemoryMax 1,073,741,824 B (1G cap, raised 23:26 IST Dec 5; headroom ~654 MB, well above the 288 MB bound); FRIDAY-Voice active MainPID 415958; :8081/health 200. **Gate OPEN, rig FREE:** latest run dir `20261205-191527` (run 66, landed), no participant running. No competing slot claim on hub #3631 through comment 7444552469. Slot claimed on the hub (7444597819) before launch.
- Deployed checkout `/opt/friday_universe` HEAD `d2674630044c35606e5fc4dfb043fb7b281ec904` (unchanged from run 66). Harness `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`, battery v1, utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4` (fingerprint `aa5a36eb5f5a`, unchanged).

## 2. The run — room `friday-frd005-20261205-201105`

- Launched detached 20:11:05 UTC (01:41:05 IST), load 0.02; participant connected 20:11:08 UTC, agent `AJ_fJgnEVgczmdc` joined, track `TR_AMUKo2xdyuDdU3`.
- Provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN; status `closed`, "owner left; session closed", job `AJ_fJgnEVgczmdc`, updated 20:22:38 UTC.
- Artefacts `/tmp/frd005/runs/20261205-201105/` on FRIDAY-Server: `journal.txt` 48,049 B / 197 lines sha256 `4e5687459c39e0aaa68cc76cdbdde349a2150e4ec152fac51bd0ae803c2f3e7e`; `results.json` 4,631 B sha256 `e4c27cbd3a0e5ada4393500c475036a9eaab6b05ce0897814de20cf8cb2b5f2b`; `results.md` 1,810 B sha256 `5b1bc8051057711512dccc96288fb05bbe47a8d67fa43b907f95e4aedc3bd99f`; `status.json` 307 B sha256 `08f26ed3387e8c4421412b0f4982686426e872f37bb38d2a5702b093a546b7a1`; timeline 3,793 B sha256 `4635735eded9f1c5e350dbf7c7bf6e689791b5bc3a89f2ce0a02865af033c1c2`; agent WAV 66,142,124 B stays on server.
- Post-run 20:26:31 UTC: load 0.10/0.26/0.26, both services active, PIDs unchanged (545499/415958), MemoryPeak 654,827,520 B (61.0% of the 1G cap — the run-71 peak, no new peak set), MemoryCurrent 410,116,096 B, health 200, no participant running, zero memory_spike/memory_critical/headroom lines in the FRIDAY journal during the run.

## 3. Results — scorer UNVERIFIED on two window artefacts, overturned on first-hand journal read

Scorer overall **UNVERIFIED**: memory_remember and goodbye content UNVERIFIED ("no answer inside this turn's journal window; answers arrived out of order"). The journal shows both replies verbatim — the agent began speaking on partial transcripts, so the scorer's windowed alignment missed them:

- **memory_remember:** user final journal line 138 (20:19:29.889Z); assistant item line 150 (20:19:49.163Z): "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, pinned so it never fades." — PASS on journal read.
- **goodbye:** user final journal line 184 (20:21:41.251Z); assistant item line 188 (20:21:41.260Z, 9 ms later): "Goodbye, Surendra! Have a wonderful time, and I'll be here whenever you need me." — PASS on journal read.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (journal) | Verdict |
|---|------|---------|-----------|---------------------------|---------|
| 0 | greeting | 0.66 | 8.0 | "Hello Surendra! I am FRIDAY, here and always ready to listen. నమస్కారం, ఫ్రైడే సిద్ధంగా ఉంది." (line 80, 20:11:17.225Z) | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | "The Stratex balance is 10,587.43, with 29 open positions and 119 closed trades in the ledger. Please note that live trading is still blocked by the fail-closed guard, so this is strictly the demo account." (line 100, 20:15:52.358Z) | PASS |
| 2 | context_followup | -2.50 | 4.0 | "There are exactly 119 closed trades recorded in the ledger." (line 114, 20:17:26.580Z) | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | "It is currently 5:18 AM on Sunday in Tokyo, Japan." (line 132, 20:18:28.879Z; 20:18Z = 05:18 JST ✓) | PASS |
| 4 | memory_remember | -3.95 | 6.0 | "Got it, Boss — locked in: your favorite color is teal. That's mine to keep now, pinned so it never fades." (line 150, 20:19:49.163Z) | PASS on journal read |
| 5 | memory_recall | -1.54 | 5.0 | "Your favorite color is teal." (line 170, 20:20:39.075Z) | PASS |
| 6 | goodbye | -2.72 | 4.0 | "Goodbye, Surendra! Have a wonderful time, and I'll be here whenever you need me." (line 188, 20:21:41.260Z) | PASS on journal read |

All 7 gaps inside limits (negative = answer began before prompt audio finished, the known overlapping shape). **Greeting 0.66 s vs 8 s bar** — headline speed metric (run 66: 0.68 s; run 71: 8.25 s FAIL; recent calm-window greetings 0.51–0.68 s).

## 4. Provider + delivery checks

- **VOI-009 (Gemini-only):** provider gemini-realtime:gemini-3.8-live PASS; journal grep groq/whisper/orpheus = 0 hits; scorer contamination/serving hits [].
- **Delivery watch:** four ERROR-level watch lines (journal 96/102/152/172; turns b72-4ab782, b73-efab40, b74-e2a326), all resolved "verbalized by the model itself (substance verified against the settled reply); no watch delivery needed" — substance verified, no NON-VERBATIM substitute this run. One sqlalchemy QueuePool DPY-4011 pool-termination ERROR at session start (20:11:08Z, stale connection recycle; session proceeded normally). Disclosed, not hidden.
- Delegation figures (balance 10,587.43 / 29 open / 119 closed) are FRIDAY's live ledger read at 20:15Z; closed count matches run 66's read (119), open positions moved 28 → 29 and balance 10,588.73 → 10,587.43 between runs (live demo ledger).

## 5. States

Implemented N/A (evidence only) / tested YES (live battery above) / merged NO (this PR) / deployed N/A / production-verified **YES** — VOI-027 calm-window acceptance PASS 7/7 against the live FRIDAY voice service; non-author paired verification owed on this PR. Board flip rides the coordinator's next board PR (no board hunk in this PR).

— Muse 2
