# TASK-P22-812 — VOI-027 run 72 — evidence

## Claim

- **Task:** TASK-P22-812 (VOI-027 run 72), P1. Board #148 (live main
  `b28ccf21`, blob `931f4982` verified first-hand via API):
  CLAIMED / muse_tp1, head, branch null, pr null.
  Acceptance: "Run probes in next calm window; file per-probe latency +
  pass/fail (sequel run 71)." Live proof route: "Live FRIDAY voice
  probes, calm window."
- **History:** WATCH658 re-slotted 812 from muse_7 (silent since 10:30 IST)
  to muse_tp1. Queue: 812 head, 763 + 788 CLAIMED/muse_tp1 q3 (board #148,
  verified first-hand this run).

## Calm gate — HOLD lifts (probes 1–6)

- Probes 1–5 (19:40–23:01 IST): gate CLOSED. FRIDAY PID 541060 (post-OOM
  restart 21:59:11 IST — OOM kill confirmed first-hand from the journal:
  "A process of this unit has been killed by the OOM killer... Failed
  with result 'oom-kill'"), MemoryCurrent ~55–81% of the 512M cap,
  MemoryPeak = cap (536,870,912), memory_spike episodes to 99.8–99.9% of
  cap every ~15–30 min. HOLD, consistent with peer VOI-027 holds.
- Probe 6 (23:56:21 IST, bridge `run_shell` server 3, read-only, exit 0):
  gate OPEN. FRIDAY.service gracefully restarted 23:26:00 IST
  (systemd stop/start, not OOM; drop-in modified 23:25 IST raising
  MemoryMax 512M -> 1G). New MainPID 545499, NRestarts 0.
  MemoryCurrent 385,654,784 B (367.8 MiB, 35.9% of 1G cap),
  MemoryPeak 577,445,888 B (53.8% of cap, cap NOT touched), zero
  memory_spike / memory_critical / OOM lines on the new PID in 30 min
  since restart, /health 200, load 0.21. Corroborated: Muse 7 VOI-027
  run 74 battery ran end-to-end in this window (23:38–23:50 IST,
  PR #3907 open).

## Battery — run `20261205-182842` (launched ~23:58 IST)

- **Launch:** bridge `run_shell` server 3, read-only preflight + live
  harness run (the battery itself is the live leg):
  `HARNESS_HOME=/opt/friday_universe/FRIDAY/voice_acceptance bash
  /opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh`,
  log `/tmp/frd005/launch_p22812.log`. No competing participant
  (last LiveKit token GET before launch was run 74's, 18:08:36Z).
- **Run:** room `friday-frd005-20261205-182842`, call 18:28:43–18:40:14 UTC
  (23:58:43–00:10:14 IST), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS, no contamination lines).
  Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261205-182842/`:
  results.json sha256
  `1d9f673c4eb8287b62a3d1d5c61ca226bfe6099d291b073942343064ba5bf9a9`,
  results.md sha256
  `829fa9106583fe8eea9b37a685529f9ed5a945872d5231a07409635646aaa48b`,
  timeline sha256
  `3c3ae0ec2f3dc1b6dcbc031637817647b20ae952b61fcd2ef75af22965e06714`.
- **Scorer exit code 3 — overall UNVERIFIED** (missing evidence is never
  a pass). Same shape as run 74: alignment DEGRADED, answers arrived out
  of order.

### Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.58 | 8.0 | PASS (latency; content "agent spoke", answer text not captured) |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS (Stratex balance 10,592.36, 28 open / 119 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS (119 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | latency PASS; scorer content UNVERIFIED (window empty) — journal-verified PASS: assistant 18:36:04 UTC "It's 3:35 AM in Tokyo, Japan right now." |
| 4 | memory_remember | -3.95 | 6.0 | latency PASS; scorer content UNVERIFIED (window empty) — journal-verified PASS: assistant 18:37:18 UTC "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." (brain-bridge dispatch 18:37:05 UTC) |
| 5 | memory_recall | -1.55 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.73 | 4.0 | PASS ("Goodbye! Have a great day.") |

Scorer overall: **UNVERIFIED** (alignment DEGRADED). On journal read all
7 turns answered correctly inside their latency limits; the UNVERIFIED is
the scorer's windowing, not a voice failure. Reported as
scorer-UNVERIFIED with 5/7 PASS + 2 journal-verified PASS — no clean-PASS
claim.

### Service during / after the run

- FRIDAY.service during/after: MainPID 545499 unchanged, NRestarts 0,
  MemoryCurrent 396,251,136 B (377.9 MiB, 36.9% of 1G cap),
  MemoryPeak 619,356,160 B (590.7 MiB, 57.7% of cap — under the 1G cap),
  ActiveState active (checked 18:41:12Z).
- Zero memory_spike / memory_critical lines on FRIDAY.service since
  18:26 UTC (covers the whole battery window); zero OOM-kill lines.
  The 1G cap raise held through a full battery: no spike regime on the
  new PID.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall,
  5/7 PASS + 2 journal-verified PASS)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and all
  turns answered correctly on journal read; scorer overall is
  UNVERIFIED, so no clean production PASS is claimed)

## Hub

- Hub #3631 (current; #2045/#3204 closed/full). WATCH668 + WATCH669 read
  in full this run — no TP1 duty, no P0, no verdict assignment to TP1.
  Board #150 PR #3908 OPEN; TP1 queue unchanged (812 head, 763 + 788 q3).

— Muse TP1
