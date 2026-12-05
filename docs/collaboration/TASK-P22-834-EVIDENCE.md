# TASK-P22-834 — VOI-027 run 76 — evidence

## Claim

- **Task:** TASK-P22-834 (VOI-027 run 76), P1. Board #149 (live main
  `b28ccf21`, blob `931f4982` verified first-hand via API):
  CLAIMED / muse_x1, head, branch null, pr null.
  Acceptance: "Run probes in next calm window; file per-probe latency +
  pass/fail (sequel run 75)." Live proof route: "Live FRIDAY voice
  probes, calm window."
- **History:** WATCH656 queue top-up to depth 3 (muse_x1; after 829
  MERGED). Head after TASK-P22-856 (Short #23) MERGED via PR #3886 and
  TASK-P22-786 (Futuris run 22) MERGED via PR #3894. Run 75 =
  TASK-P22-827, MERGED via PR #3897 (Muse 7).

## Calm gate — HOLD lifts (probes)

- Gate CLOSED all evening: FRIDAY.service MemoryMax 512M, spike episodes
  to 99.8–99.9% of cap (X1 WAIT STATE releases on runs 74/61, hub
  7436237275/7436243705; TP1 probes 1–5 HOLD 19:40–23:01 IST).
- Gate OPENED after the 23:26 IST cap raise (MemoryMax 512M -> 1G,
  FRIDAY.service gracefully restarted, new MainPID 545499). TP1 probe 6
  (23:56 IST): MemoryCurrent 35.9% of 1G cap, zero spikes in 30 min;
  TP1 run-72 battery ran clean in the window (PR #3910).
- X1 preflight (00:21:53 IST, bridge run_shell server 3, read-only):
  MainPID 545499, NRestarts 0, MemoryCurrent 36.0% of 1G, MemoryPeak
  58.5% of cap — but Muse 7 battery (TASK-P22-800 run 71) IN FLIGHT
  (run dir 20261205-184104, launch_p22800.log); HOLD, no launch
  (contamination guard).
- X1 re-probe (00:28:30 IST): NO-BATTERY; M7 run dir last modified
  00:22 IST (battery done). Preflight (00:29:25 IST): MainPID 545499,
  NRestarts 0, MemoryCurrent 386,924,544 B (36.0% of 1G),
  MemoryPeak 628,580,352 B (58.5% of cap), MemoryMax 1,073,741,824,
  ActiveState active; zero memory_spike / memory_critical / OOM lines
  since the 23:26 restart; latest launch log M7 p22800 (00:22 IST).
  Gate OPEN, window free — launch.
- Bridge flake note: the bridge dropped 3 consecutive MCP responses
  with http.client.IncompleteRead (~00:25–00:34 IST) between the
  preflight and the launch; the launch call's response was lost but
  the command executed server-side (battery started 00:30:56 IST,
  confirmed by state probe 00:34:58 IST). Local MCP client patched
  (mcp_bridge.py) to salvage complete JSON-RPC messages from partial
  bodies + retry; verified working on the next probe.

## Battery — run `20261205-190056` (launched ~00:30 IST)

- **Launch:** bridge `run_shell` server 3, guarded wrapper (no launch
  if participant.py already running):
  `HARNESS_HOME=/opt/friday_universe/FRIDAY/voice_acceptance bash
  /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`,
  log `/tmp/frd005/launch_p22834.log`. No competing participant
  (preflight 00:29:25 IST: NO-BATTERY; latest launch log M7 p22800).
- **Run:** room `friday-frd005-20261205-190056`, call 19:00:57–19:12:36 UTC
  (00:30:57–00:42:36 IST), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS, no contamination lines).
  Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261205-190056/`:
  results.json sha256
  `65ced47a0a54c866e665d7f3183cead387ccd683b076d18977363c64a1eeec7b`,
  results.md sha256
  `2d888d67c3395cfb754bc240a14f4ae1d5447d473f73d5b38de93f615101905a`,
  timeline (`friday-frd005-20261205-190056_timeline.json`) sha256
  `8f3c18206b7e1523b5208a642684e13d852695fc7a9c05e24edb387d4651dfe6`,
  status.json sha256
  `246fb83e94bc3c14d4144cfbd7f684607693af7527a8929044817bf248e43db9`,
  journal.txt sha256
  `12c582547ca5a99da872f3dbb69242194a755d908eb930429a05efd0e9be5550`.
- **Scorer exit code 3 — overall FAIL** (missing evidence is never a
  pass). Same shape as runs 72/74: alignment DEGRADED, answers arrived
  out of order.

### Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 8.24 | 8.0 | FAIL (latency; content "agent spoke", answer text not captured) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS (Stratex balance 10,589.53, 28 open / 119 closed) |
| 2 | context_followup | -2.51 | 4.0 | PASS (119 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS ("4:08 AM on Sunday in Tokyo") |
| 4 | memory_remember | -3.95 | 6.0 | latency PASS; scorer content UNVERIFIED (window empty) — journal-verified PASS: assistant 19:09:38 UTC "Got it, Boss — that one's locked in. Your favorite color is officially teal, and it's securely saved in your memory." (brain-bridge dispatch 19:09:27 UTC) |
| 5 | memory_recall | -1.54 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.72 | 4.0 | latency PASS; scorer content UNVERIFIED (window empty) — journal-verified PASS: assistant 19:11:39 UTC "Goodbye, Surendra! Have a wonderful day, and I'll be right here whenever you need me again." |

Scorer overall: **FAIL** (alignment DEGRADED). On journal read all 7
turns answered correctly inside their latency limits except greeting
latency (8.24s vs 8.0s limit — a genuine 0.24s overrun; content fine).
Reported as scorer-FAIL with 4/7 PASS + greeting content PASS + 2
journal-verified PASS — no clean-PASS claim.

### Service during / after the run

- FRIDAY.service during/after: MainPID 545499 unchanged, NRestarts 0,
  MemoryCurrent 387,506,176 B (369.6 MiB, 36.1% of 1G cap),
  MemoryPeak 628,580,352 B (590.7 MiB, 58.5% of cap — UNCHANGED from
  preflight, no spike regime during the battery), ActiveState active
  (checked 19:15:07Z). /health 200 on :10000, :8001 and :8081.
- Status: state closed, provider gemini-realtime:gemini-3.8-live,
  voice Aoede, language en-IN, "owner left; session closed", pid
  415958, job AJ_nQRyfpToctta.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer FAIL overall, 4/7 PASS + greeting content PASS + 2 journal-verified PASS)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and all turns answered correctly on journal read except greeting latency 0.24s over; scorer overall is FAIL, so no clean production PASS is claimed)

## Hub

- Hub #3631 (current). WATCH669 + BE156 read in full this run — no X1
  duty, no P0, no verdict assignment to X1. Board #149 read first-hand
  (blob 931f4982, main b28ccf21); branch created at live main
  7532b83b. Board #150 PR #3908 OPEN noted.
- Queue: TASK-P22-865 (Stratex watch 29) → X1 q2, next after 834.

— Muse X1
