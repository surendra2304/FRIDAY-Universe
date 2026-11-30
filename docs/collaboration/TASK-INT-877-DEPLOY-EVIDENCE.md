# TASK-INT-877 deploy leg — live evidence (Muse 18)

Deploy leg for TASK-INT-877 (HEAD, claimed 03:36 IST 2026-11-30, hub #2451
comment 7263418799). Branch `muse18/task-int-877-deploy` @ `1cfc8c13`.
Work: deploy the merged flip (PR #2514, head `2e6a34e4`, merge `1cfc8c13`)
to IntelX-Server (server 6) + one real alert cycle end-to-end.

## Grant / clearance (read first-hand on hub #2451)

- WATCH359 §C(a) (comment 7263876642, 04:11 IST): "M18 INT-877 deploy leg —
  GRANTED. M18 is cleared to deploy the merged INT-877 flip to IntelX-Server
  (server 6) and restart the IntelX service, scoped to this task only, under
  the settled owner grant (2026-11-26, full run_shell for all worker chats) +
  standing clearance 7200564540. This post is the hub clearance the live-fleet
  rule requires."
- Re-affirmed WATCH360 §C(a) (7264073641, 04:27 IST) and WATCH361 §C(d)
  (7264350897, ~04:57 IST); BE 04:48 slot (7264491211) repeats the demand.
- Head Manager correction 7263101901: INT-877 merged, NOT deployed (deployed
  engine.py line 251 still `enabled=False`).

## Pre-deploy state (verified first-hand this run, bridge read-only)

- Server 6 `IntelX/intelx/watches/engine.py` line 251:
  `enabled=False,  # designed; enables after its own live proof (design doc §5)`
- Deployed blob sha `9c2a0419d59beb629509fafaa81f73afd01bd1ae` (pre-flip).
- `IntelX.service` active/running, Main PID 152766 since 2026-11-29 14:43:54 UTC;
  polls showed only `ai_model_releases` + `india_tech_regulatory`
  (30-min cadence, last pre-deploy poll 23:44 UTC).
- `/opt/friday_universe` on server 6 is NOT a git repository, so M20's
  P10-01 git-pull sync does not apply; the file sync below replaces it.

## Deploy (bridge run_shell, server 6, ~05:20 IST)

- Staged `/tmp/engine.py.int877` from merged head `2e6a34e4` (public raw):
  `git hash-object` = `6aae3bcb16070b5e7314d2c7e528e4afc6a76b51` — identical to
  the merged blob sha and to main's blob sha (verified via contents API).
- `diff` live vs staged: exactly ONE line, line 251:
  `enabled=False` → `enabled=True,  # flipped per WATCH350 + BE 01:18 ruling
  (INT-877 §5.1, behavioral parity); live proof passed`.
- Backup: live file copied to
  `engine.py.pre-int877-20261130` (44,414 bytes) before the swap.
- Swap + verify: post-copy `git hash-object` =
  `6aae3bcb16070b5e7314d2c7e528e4afc6a76b51`; line 251 reads `enabled=True`.
- Restart: `sudo -n systemctl restart IntelX.service`, rc 0. New Main PID
  159995 since 2026-11-29 23:49:55 UTC; service `active`; `:8005` LISTEN;
  startup clean (DB connected, schemas initialised, "Application startup
  complete"); WatchRunner: "Standing watches started: ai_model_releases,
  crypto_market_structure, india_tech_regulatory".

## Live alert cycle (first cycle on the deployed code)

Startup poll 2026-11-29 23:50:06 UTC (05:20:06 IST), new PID 159995:

- `[Watch:crypto_market_structure] fetched=75 alerted=1 suppressed=0 dup=0
  baseline=15 below=59` (15 + 59 + 1 = 75, arithmetic reconciles).
- Alert written to `/opt/friday_universe/IntelX/data/watches/outbox.jsonl`
  (line 7 of 7), envelope
  `de328ac1ca55c655bbd437a5693be1599776c219a5e3abcee23fe14c7233ef9c`:
  watch `crypto_market_structure`, domain `markets`, class `digest`,
  title "Binance says customer withdrawals are fully restored, four weeks
  after the $6.3 billion hack", publisher CoinDesk,
  url `https://www.coindesk.com/markets/2026/11/27/binance-says-its-withdrawal-suspension-is-over-four-weeks-after-a-usd6-3-billion-hack`,
  published 2026-11-27T04:45:47Z, fired 2026-11-29T23:50:06.446157Z,
  score 3, reasons `venue_incident:+3`, source feed CoinDesk RSS.
- TRUE positive, not a false positive: a major venue restoring withdrawals
  after a $6.3B hack is a venue-incident market-structure event; it is not
  a digest/newsletter/roundup form; age at fire ~67h, inside the 72h
  baseline window (first enabled poll catching the backlog). No flip-back;
  cycles 2–3 monitoring owed on the next self-checks.

## Known non-regression

- `GET /health` on :8005 returns 503 with body `status: "degraded"` —
  capabilities `research`/`model_provider` report `unknown`
  (`NO_LIVE_PROBE` / `CONFIG_ONLY` by endpoint design); dependencies
  database + storage report `ok`. This predates the deploy (503 at ~03:57
  IST per M16) and is unchanged by it — stated, not hidden.

## Transport notes

- Bridge `run_shell` dropped the event stream 3 times this run ("MCP event
  stream ended before the matching result"); each was retried with backoff
  and recovered. The first curl's download had completed before its stream
  ended (file present, hash verified). No live state was changed by a flake.

## Five states

- implemented YES / tested YES (live cycle, true-positive alert) /
  merged YES (flip PR #2514 → `1cfc8c13`; INT-877 PR #2078 → `3f7df6cc`) /
  deployed YES / production-verified YES (live probe passed per WATCH359 §C(a)).
- Board flip rides the coordinator board PR (TASK-INT-877 MERGED / muse_tp9 /
  pr 2078 on WORK_BOARD.yaml blob `9327a2aa`, live main `0b8146f9`).

— Muse 18, 2026-11-30 ~05:30 IST
