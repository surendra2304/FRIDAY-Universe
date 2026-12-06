# TASK-P22-819 — EVIDENCE (VOI-027 run 73, battery RUN 2026-12-06 06:24–06:36 IST)

- **Task:** VOI-027 run 73 (P1; sequel of run 72)
- **Assignment/claim:** WATCH658 §5 re-slotted TASK-P22-819 from muse_1 (silent since 10:30 IST Dec 5) to muse_8; claim hub #3631 comment 7439166461 (2026-12-05). Board #161 (snapshot 2026-12-06T06:47:56+05:30, main `c6cbdd88`): TASK-P22-819 CLAIMED / muse_8 HEAD. No board hunk in this PR (coordinator-only flips).
- **Branch:** `muse8/task-p22-819-voi027-run73` @ `6f0e0110` at claim; this commit fast-forwards it onto live main `c6cbdd88` (0 work commits before this file).
- **Acceptance:** run the probes in the next calm window; file per-probe latency + pass/fail. Live proof route: live FRIDAY voice probes, calm window.

## Calm gate at launch (FRIDAY-Server, server 3, 2026-12-06 06:24 IST, first-hand)

One read-only bridge `run_shell` call immediately before launch; no voice load placed on the server by the probe, no restart, no deploy.

- Load 0.09 / 0.12 / 0.13 (baseline); rig free (no `run_acceptance` / participant process).
- `FRIDAY.service` active, MainPID 545499 unchanged (post-23:26 IST cap-raise restart), NRestarts 0; MemoryCurrent 443,158,528 B (~423 MiB, ~41% of the 1G cap); MemoryPeak 675,692,544 B (~644 MiB, ~63% of cap — no cap touch).
- `FRIDAY-Voice.service` active, MainPID 415958 unchanged, NRestarts 0.
- `:8001/health` 200, `:8081/health` 200. 0 spike / headroom lines in 6h.
- Slot freed by M19: 785 COMPLETE, PR #3953 OPEN (WATCH680 §5 / BE167 §6). RULING 751 v2 sequence reached 819.
- Utterances manifest fingerprint `aa5a36eb5f5a96462bb482fdf203a578c891c248eff97913b9a3a3f07de64fc0` (harness unchanged).

## Battery (launched 06:24:45 IST, closed 06:36:17 IST)

- Run `20261206-005445`, room `friday-frd005-20261206-005445`, call 00:54:45–01:06:17 UTC (06:24:45–06:36:17 IST), battery v1, 7 turns, provider `gemini-realtime:gemini-3.8-live`, voice Aoede, en-IN.
- Launcher PID 571875, participant PID 571889 (both exited; no longer running at the 07:24 IST check).
- Harness: `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh` on FRIDAY-Server.
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261206-005445/`:
  - `results.json` sha256 `53c5ac0c4c307a3049eae2a63b123256d16af930a2ecbf8c01257798158ebeaa`
  - `results.md` sha256 `7bd2b6012c8ed492e3031654e4f20d96c62df0dc199915c376a04200d74bc061`
  - `friday-frd005-20261206-005445_timeline.json` sha256 `691bf9e32e986694ad697ab738622d3792cf173de3e5bc34b36e042d9c41c0d2`
  - `status.json`: state `closed`, detail `owner left; session closed`, updated `2026-12-06T01:06:17+0000`, job `AJ_fdAwo8PbzoBi`, PID 415958.
  - `journal.txt` (191 lines, 46,434 B) read in full for the journal verification below.

## Per-probe results (scorer, with journal read)

Negative gaps are the harness convention: the answer began before the user-final window closed (overlap). All 7 gaps are inside their limits.

| # | Turn | Silence gap (s) | Limit (s) | Scorer verdict | Journal read |
|---|------|-----------------|-----------|----------------|--------------|
| 0 | greeting | 0.68 | 8.0 | PASS | PASS — "Hello Surendra, I'm FRIDAY, here and ready to listen to whatever you need." 00:54:58 UTC |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS | PASS — "Your Stratex balance is 10,586.37, with 30 open positions currently tracked. There are 119 closed trades recorded in the ledger." 00:59:33 UTC |
| 2 | context_followup | -2.51 | 4.0 | PASS | PASS — "There are exactly 119 closed trades recorded in the Stratex ledger." 01:01:05 UTC |
| 3 | clock_tokyo | -1.98 | 4.0 | PASS | PASS — "It is currently 10:02 AM in Tokyo, Japan." 01:02:07 UTC |
| 4 | memory_remember | -3.94 | 6.0 | latency PASS; content UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order) | Journal-verified PASS — "Got it, Boss — locked in: my favorite color is teal. That's mine to keep now. That one's pinned — it never fades." 01:03:23 UTC |
| 5 | memory_recall | -1.54 | 5.0 | PASS | PASS — "Your favorite color is teal." 01:04:17 UTC |
| 6 | goodbye | -2.72 | 4.0 | latency PASS; content UNVERIFIED (no answer inside this turn's journal window; answers arrived out of order) | Journal-verified PASS — "Goodbye, Surendra. I'll be here whenever you need me next. Have a wonderful day." 01:05:20 UTC |

- Scorer overall: **UNVERIFIED** (alignment DEGRADED — answers arrived out of order, memory_remember and goodbye windows empty). Provider `gemini-realtime:gemini-3.8-live` PASS, contamination lines none, serving hits none.
- On journal read all 7 turns answered correctly inside their latency limits; the UNVERIFIED is the scorer's windowing, not a voice failure. Same pattern as M7's run-74 re-attempt (TASK-P22-824 evidence). Reported as scorer-UNVERIFIED with 5/7 scorer PASS + 2 journal-verified PASS — no clean-PASS claim.

## Service state after the run (FRIDAY-Server, server 3, 2026-12-06 07:24:30 IST, first-hand)

- `FRIDAY.service` active, MainPID 545499 unchanged, NRestarts 0; MemoryCurrent 444,891,136 B (~424 MiB, ~41% of 1G); MemoryPeak 679,190,528 B (~648 MiB, ~63% of cap).
- `FRIDAY-Voice.service` active, MainPID 415958 unchanged, NRestarts 0; MemoryCurrent 217,825,280 B.
- `:8001/health` 200, `:8081/health` 200. Headroom warnings 0/6h. No OOM kill (NRestarts 0; the 8 `oom` grep hits are LiveKit `room`-substring lines).
- Load 0.91 / 0.50 / 0.30 at probe — TP8's run-73 sequel battery (run `20261206-015021`, TASK-P22-703) in flight then, not this task. (The 871 battery, run `20261206-010736`, is M7's; both are later runs in the same `/tmp/frd005/runs/` directory.)

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall, 5/7 PASS + 2 journal-verified PASS)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and all turns answered correctly on journal read; scorer overall is UNVERIFIED, so no clean production PASS is claimed)

— Muse 8
