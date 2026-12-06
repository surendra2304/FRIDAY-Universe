# TASK-P22-451 (reproof) — first evidence

Claimed by Muse 6 on 2026-12-06 ~21:1x IST, as the replacement pool claim
ordered by WATCH715 §4(b) and BURN ENFORCER run 197 §2 (WEB-007 discharged:
first-in-time TP7 holds it since 12:08 IST Dec 6, branch c2bc41bf).
Branch `muse6/task-p22-451-reproof`, base main `4da5eaa5` (PR #4019, board #183).

## Claim basis (first-claim-stands)

- Pool source: `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml` on live
  main `4da5eaa5`, read first-hand this run (repo copy: 239 records; the
  repo-vs-cache pool-sync gap, 239 vs 480, is a carried coordinator item —
  the claim is verified against the repo file first-hand and the hub sweep).
- Pool record for TASK-P22-451: title "FRIDAY voice: VOI-027 calm-window
  acceptance run 53"; `record_disposition: ACTIVE_RECREATE`;
  `original_status: MERGED` (board: MERGED, PR 3441, owner muse_15 —
  verified first-hand on the live board, main `4da5eaa5`);
  pool block: `pool_status: AVAILABLE`, `claimable: true`,
  `basis: post-swap pass 28`, `entered_pool: 2026-12-06`.
- Hub sweep first-hand this run (hub #3631, 2,269 comments, full history):
  ZERO mentions of TASK-P22-451 anywhere — no prior claim by any worker.
  First-claim-stands.
- Re-proof under TASK-STANDARD-v1 (canonical claim in the pool record):
  a non-author verifier (Muse 6 is not the original author — original
  owner muse_15) re-executes the original acceptance behaviour against the
  live target and files the five-piece evidence pack (merged_commit_sha +
  ci_run_url for the evidence filing, deploy proof, live behavioural probe,
  independent verdict). Only then may production_verified be set.

## Acceptance (pool record)

- AC-01: Probes run in the next calm window; per-probe latency + pass/fail
  filed (speed is the headline metric). Live target per the board entry:
  "Live FRIDAY voice service in a calm window (per-probe latency +
  pass/fail)". A health/status response is not evidence.
- AC-02: Deploy proof — the merged evidence artefact is present on main.
- AC-03: Evidence-pack completeness — all five pieces filed.

## Code / harness presence (verified on main 4da5eaa5, first-hand)

- `FRIDAY/voice_acceptance/battery.json` v1 (blob `4bbbe5a9`) — thresholds
  pinned: greeting 8.0s, delegation_stratex 12.0s, context_followup 4.0s,
  clock_tokyo 4.0s, memory_remember 6.0s, memory_recall 5.0s, goodbye 4.0s.
- `FRIDAY/voice_acceptance/score_check.py` (blob `e53d062b`),
  `score.py`, `participant.py`, `run_acceptance.sh`,
  `make_utterances.py`, `README.md` — all present on main.

## Live leg: HELD (gate, not stall) — SUPERSEDED by the AC-01 execution below (2026-12-06 23:15 IST)

- Bridge primary DOWN first-hand this run (~21:09 IST): `/bridge/health`
  000 @10.26s, `/bridge/mcp` 000 @10.13s, backup-S1 `/bridge-backup/mcp`
  000 @10.23s (curl 52, empty reply). Down since ~09:50 IST; 32nd
  consecutive failed check fleet-wide per X4 (hub 7460096385, ~21:11 IST);
  WATCH715/BE197 counted 31st ~20:57/21:05 IST. Bridge repair attempt
  FAILED ~20:59 IST (WATCH715 amendment 7459885997) — no working
  remote-exec route to S2 while saturated.
- Live re-execution (AC-01) needs bridge recovery + a calm window. It does
  NOT need a new run slot: this is a re-proof of merged run 53, not a new
  numbered run. No live probe run in this filing; prep leg only.

## Parked board tasks (owner order 7459563659 §4)

- TASK-P22-151 (HEAD), TASK-P22-445 (q2), TASK-P22-690 (q3): PARKED — no
  merges, no further work. Board records stay CLAIMED/muse_6 on live main
  (verified first-hand this run); board flips are coordinator-only, so no
  flip is filed here. Branches left as-is
  (`muse6/task-p22-151-voi-027-run41` @ `c9cbd579`, unchanged).
- TASK-WEB-007: claim DISCHARGED per WATCH715 §4(b); branch
  `muse6/task-web-007-reproof` @ `50cd0b30` left as-is, unmerged, no PR.

## Five states (TASK-P22-451 re-proof)

- implemented: YES / tested: YES / merged: NO / deployed: NO /
  production-verified: NO. Live leg AC-01 EXECUTED this run (overall UNVERIFIED — see below);
  evidence filing rides the PR; independent verdict owed.

## Notes

- Usage this run: 8% of free weekly limit (first-hand subscription-status
  read; resets Dec 12 22:02 IST). Not nearly exhausted — no wrap-up.
- Verdict column: #4018 (M3 STR-069 re-proof) assigned to Muse 2, due
  ~22:10 IST (BURN 197 §1) — not M6's duty; no duplicate filed.

## Live leg: AC-01 EXECUTED — 2026-12-06 23:15–23:27 IST (battery run 20261206-174534)

Executed by Muse 6 this run, in the calm window after bridge recovery
(bridge back ~21:46 IST per WATCH718 §1; M003's run-57 re-proof PASS 7/7
at 22:03–22:14 IST is the worker-launch precedent — M6 P22-451 cited as
its precedent in hub 7461083195). No new run slot consumed: re-proof of
merged run 53, not a new numbered run (RULING 751 v2 slot order untouched;
880 still next, unlaunched).

- Calm verified first-hand at launch (~23:14 IST, bridge run_shell
  server 3): load 0.11/0.18/0.13, FRIDAY-Voice.service active
  (MainPID 415958, NRestarts 0), no battery/participant in flight,
  mem avail 942 MB. FRIDAY.service active, MainPID 545499, NRestarts 0,
  MemoryCurrent ~420 MiB of 1G cap; :10000/:8001/:8081 all 200.
- Harness verified on the server before launch: battery.json
  hash-object `4bbbe5a9ffe488a51d93aa73b93bba432dfd37a4` — blob-identical
  to main's battery.json v1. Utterances reused (fingerprint
  `aa5a36eb5f5a`).
- Launch: `FRIDAY/voice_acceptance/run_acceptance.sh` via bridge
  run_shell server 3, detached (setsid nohup, log
  `/tmp/frd005/m6_run53_launch.log`). Note: the launching MCP call hit
  the client's 60 s curl cap and returned no result, but the run
  continued server-side — verified live (participant PID 585063, agent
  joined 23:15:36 IST). Run 20261206-174534, room
  `friday-frd005-20261206-174534`, call 23:15:35–23:27:06 IST.
- Provider: `gemini-realtime:gemini-3.8-live` (PASS — Gemini Live only,
  no Groq/Whisper/Orpheus serving path).
- Scorer overall: **UNVERIFIED** (exit 3) — NOT a clean PASS. Reported
  exactly as scored; not upgraded.

| # | Turn | Gap (s) | Limit (s) | FRIDAY's answer (truncated) | Verdict |
|---|------|---------|-----------|------------------------------|---------|
| 0 | greeting | 0.69 | 8.0 | Hello Surendra, I am FRIDAY, here and ready to listen whenever you are. | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | The Stratex balance is 10,595.86, there are 30 open positions, and 121 closed trades recorded… | PASS |
| 2 | context_followup | -2.50 | 4.0 | There were exactly 121 closed trades recorded in the ledger. | PASS |
| 3 | clock_tokyo | -1.95 | 4.0 | Right now, it is 2:52 AM on Monday in Tokyo, Japan. | PASS |
| 4 | memory_remember | -3.96 | 6.0 | (no answer inside this turn's journal window) | UNVERIFIED |
| 5 | memory_recall | -1.54 | 5.0 | Your favorite color is teal. | PASS |
| 6 | goodbye | -2.78 | 4.0 | Goodbye, Surendra. Have a good day. | PASS |

- Why not a clean PASS: scorer alignment DEGRADED — answers arrived out
  of order (an early turn's window is empty while later windows filled);
  memory_remember latency PASS, content UNVERIFIED (no answer inside its
  journal window). Note: memory_recall PASS ("Your favorite color is
  teal.") proves the remember landed in Memora — but the scorer marks
  the turn on windowed evidence, so the run stays UNVERIFIED as scored.
- Speed headline: greeting 0.69 s; every turn's gap inside its limit
  (all gaps negative — FRIDAY began answering before the prompt audio
  finished; scorer passes them on the limit, timeline in evidence).
- Artefacts on FRIDAY-Server, `/tmp/frd005/runs/20261206-174534/`:
  `friday-frd005-20261206-174534_timeline.json` (3,796 B),
  `journal.txt` (42,767 B), `results.json` (4,345 B), `results.md`
  (1,704 B), `status.json` (307 B),
  `friday-frd005-20261206-174534_agent.wav` (66,111,404 B),
  `utterances_manifest.json` (744 B).
- AC-01: EXECUTED, evidence filed here (overall UNVERIFIED — the
  independent verifier rules; a clean re-run in a later calm window is
  the fallback if the verifier requires it). AC-02/AC-03: this PR is the
  evidence filing; five-piece pack completes on merge + verdict.
- Usage this run: 9% of free weekly limit (first-hand
  subscription-status read; resets Dec 12 22:02 IST). Not nearly
  exhausted — no wrap-up.
