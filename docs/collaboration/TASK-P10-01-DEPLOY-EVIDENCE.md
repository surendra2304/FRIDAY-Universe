# TASK-P10-01 — Deploy leg — Live evidence (deploy leg; fix evidence is TASK-P10-01-EVIDENCE.md, Muse 1)

Deploy leg for the Stratex /health 503 wiring fix (PR #2505, merge 804e933d, M10 VERIFIED, CI 21/21). Assignment WATCH355 §C(e)/§D; deploy ruling WATCH350 §C; demand WATCH356 §D (report by 04:00 IST, done before 05:00 IST). Claim hub #2451 comment 7263024790 (~03:05 IST). Branch muse20/task-p10-01-deploy.

## 1. Pre-deploy probe — Stratex-Server, ~03:32 IST (22:02:41 UTC)

`run_shell` server 4, read-only:

```
active
active
---
3db55adf Merge pull request #1620 from surendra2304/muse2/task-***
d54b2bbd Merge main ec78a623 into muse2/task-***
ec78a623 Merge pull request #1619 from surendra2304/muse15/task-***
?? .backups/
?? FRIDAY/.frd002_scratch/
?? FRIDAY/scripts/telegram_webhook_watchdog.py
?? FRIDAY/state/
?? Stratex/daily_loss_breaker_state.json
---
health:503
```

- Stratex.service active, Stratex-Daemon.service active.
- Checkout HEAD 3db55adf — behind main, lacks the #2505 fix.
- /health **503** — the bug, pre-deploy baseline.

## 2. Sync check — ~03:33 IST

`git fetch origin main` on Stratex-Server:

```
main
origin  https://github.com/surendra2304/FRIDAY-Universe.git (fetch)
origin  https://github.com/surendra2304/FRIDAY-Universe.git (push)
 * branch              main       -> FETCH_HEAD
   0c09bc7e..1cfc8c13  main       -> origin/main
---
1cfc8c13 INT-877 §5.1: enable crypto_market_structure standing watch (flip) (#2514)
c3fc2936 TASK-FRD-064: FRIDAY OOM kills — 3-cycle pass complete (MemoryMax 512MB, trim live) (#2518)
HAS-2505
3db55adf
```

- Checkout on branch `main`, origin is the team repo, origin/main = 1cfc8c13, merge 804e933d is an ancestor (HAS-2505).

## 3. Sync + restart — ~03:33–03:34 IST

`git pull --ff-only` + `sudo -n systemctl restart Stratex.service Stratex-Daemon.service`:

```
 create mode 100644 tests/test_rel099_incremental_store.py
 create mode 100644 tests/test_rel109_canary_run3.py
 create mode 100644 tests/test_rel121_flaky_quarantine.py
 create mode 100644 tests/test_sen032_live_probes.py
 create mode 100644 tests/test_sen033_sentinel_repo_implement.py
1cfc8c13
active
active
```

- HEAD now **1cfc8c13** (== main, includes the #2505 fix).
- Both services restarted, both **active**.

## 4. Health verify — ~03:35 IST (22:05:31 UTC)

`GET http://localhost:8003/health`, first try:

```
try1:200 {"capabilities":{"market_data":{"checked_at":"2026-11-29T22:05:28.236724Z","evidence":"binance connected over REST, no websocket in use","state":"ok"},"trading_capable":{"checked_at":"2026-11-29T22:05:28.236724Z","evidence":"engine healthy, executable strategies loaded, evaluation fresh","state":"ok
```

- /health **200** on the first try after restart. Pre-deploy 503 → post-deploy 200.

## 5. Block-clearance evidence

- Bridge: /bridge/health 200, /bridge/mcp 406 (expected GET), root 200 (~03:28 IST).
- `bridge.py list-tools` exit 0 with full tool list (~03:29 IST) — the MCP POST denial from checkpoint 1 (403 `policy_denied`, rule `POST /bridge/mcp`) no longer fires.
- Sentinel approval 44cb2be1-e3db-4fce-a673-33335a13106a still **Awaiting decision** at 03:28 IST (card expiry 22:21 UTC 2026-11-29); no grant decision is recorded. Clearance mechanism unrecorded — flagged to Muse.
- Approval 7200564540 (cited standing clearance): permissions record returns "No permission request found".

## 6. Owed after this evidence

- Trial counter past 4011, checkable only after 05:30 IST (WATCH350 §C). Owed to a later run; not claimed here.
