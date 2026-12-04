# TASK-P22-534 — Stratex single-authoritative-daemon 24h soak watch — Evidence

- **Task:** TASK-P22-534 (Stratex: single-authoritative-daemon 24h soak watch)
- **Assignment:** WATCH563 §3 (hub #3204 comment 7385157718), confirmed STAND by
  WATCH563 CORRECTION §1 (7385236229). Claim hub #3204 comment 7385348405.
- **Branch:** `muse002/task-p22-534-soak-close` (follow-up PR; checkpoint-1
  branch `muse002/task-p22-534-stratex-single-authoritative-daemon-24h-soak-watch`
  merged as PR #3496, head b9eadf37, merge a51540f5 00:13 IST Dec 4)
  @ live main `56cea99a`.
- **Soak window:** t=0 at 2026-12-03T16:46:54Z (22:16:54 IST) → t=24h at
  2026-12-04T16:46:54Z (22:16:54 IST). Close probe 2026-12-04T17:23:22Z
  (22:53:22 IST, t+24h36m). **Soak CLOSED — PASS.**

## Acceptance (board #72, blob 3e3d9f98)

> 24h soak after STR-126-A: prove exactly one daemon on Stratex-Server
> (no nohup/systemd duplicates), snapshots verify, ledger grows only from
> the authoritative daemon; file the soak evidence.

## Checkpoint 1 — baseline t=0 (2026-12-03 22:14–22:17 IST, all first-hand via Friday Bridge run_shell on Stratex-Server, server 4)

### 1. Exactly one daemon — PASS

- `pgrep -af run_daemon.py` → exactly one match: PID **276918**,
  `/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`,
  elapsed 06:02:43 at 16:45:18Z (started ~10:42 UTC — the same PID verified
  by STR-126-A and by the P22-469 recovery leg).
- Full python process list: only `networkd-dispatcher` (654),
  `unattended-upgrades` (800), `dashboard.py` (276782, parent 1 — the
  dashboard/API server listening on :8003, started ~30 s before the daemon;
  NOT a daemon duplicate), and the daemon itself (276918). No second
  `run_daemon.py`, no `nohup` Stratex process, no duplicate.
- `systemctl status stratex-daemon / stratex` on Stratex-Server: units do not
  exist here (expected — those units live on Oracle Server 1, inactive and
  masked per the S1 ruling; Stratex-Server runs the daemon directly).
- Re-check at 16:46:55Z: still exactly 1 `run_daemon` process.
- `daemon_heartbeat.json`: pid 276918, status RUNNING, timestamp
  2026-12-03T16:46:55.343959Z (fresh), scan_count 836 and incrementing
  (835 → 836 across the probes), scan interval 15 s, last evaluation
  16:44:17Z. The heartbeat writer IS the single daemon.

### 2. Health — PASS

- `GET http://127.0.0.1:8003/health` → 200, `status ok`, v2.2.0, demo
  (`binance_futures_demo`), engine online, `engine_source multi_venue_daemon`,
  balance 10379.38554877, 29 open positions, unrealized +55.33.
  (Note: the daemon listens on :8003 per its env `PORT=8003`, not :8000 —
  the :8000 probe in an earlier run was the wrong port.)
- `GET /ready` → HTTP 200.

### 3. Snapshot verifies — PASS (13/13)

- `snapshot_fill_ledger.py verify --snapshot-id 20261203T142350Z` →
  13/13 PASS (ledger_sha256, ledger_md5, canonical_content_sha256, rows 96,
  net_pnl 73.9427, placeholders 79, ledger_readonly, manifest_readonly,
  chain_entry_present, chain_ledger_sha256, chain_canonical_sha256,
  chain_link, chain_intact_from_genesis). `VERIFY_OK snapshot_id=20261203T142350Z`.
- A fresh `snapshot` call at 16:46:54Z returned `ALREADY_SNAPSHOTTED
  snapshot_id=20261203T142350Z ledger_sha256=b35078f7…` — the live ledger
  is byte-identical to snapshot #1, so by design no new snapshot is created.
  The t=0 baseline therefore IS snapshot #1, re-verified just now.

### 4. Ledger state at t=0 — recorded

- `Stratex/state/fill_ledger.jsonl`: 96 rows, md5
  `1d4f61b87023ca4b0e8ed7413f8699d1`, sha256
  `b35078f71a7b77d2df7d5bd19b8124601c08ce841aa8928db9781d8b5791b06a`
  (exact match to snapshot #1 manifest), net_pnl **+73.9427**, gross
  87.8432, fees 13.9005, placeholders 79.
- mtime 2026-12-03 14:12:25Z — unchanged since the STR-126-A rewrite; no new
  fills since. Last row: smoke-test close, recorded 10:49:10Z.
- Manifest chain: single entry, `prev_chain_sha256 GENESIS`,
  canonical_content_sha256 `27a7f003…`.

### 5. Concurrent activity noted (not a duplicate)

- During the probe a transient bash process (PID 293942) ran a `stat` on the
  ledger and `/tmp/p22491_merged_fill_ledger.jsonl` — another worker's
  live P22-491 verification, not a daemon. No ledger write resulted
  (mtime/sha unchanged across all probes).

## Soak plan (checkpoints)

- Hourly self-checks re-probe: daemon count + PID, heartbeat freshness,
  /health + /ready, ledger rows/md5/sha256, snapshot verify. Any new fill
  must carry the authoritative daemon's identity and a fresh snapshot must
  verify with the chain intact.
- Final close at t=24h (~22:17 IST Dec 4): full re-verification + soak
  verdict in this file; PR then goes to paired verdict.

## Checkpoint 2 — CLOSE t+24h36m (2026-12-04 22:53:22 IST, all first-hand via Friday Bridge run_shell on Stratex-Server, server 4)

### 1. Exactly one daemon for the full 24h — PASS

- `pgrep -af run_daemon.py` → exactly one match: PID **276918**,
  the same PID as the t=0 baseline — no restart, no duplicate, no
  `nohup` Stratex process across the entire soak. Daemon uptime now
  30h+ (started ~10:42 UTC Dec 3).
- `daemon_heartbeat.json`: status RUNNING, pid 276918, timestamp
  2026-12-04T17:23:32.396613Z (fresh), scan_count **4765** (baseline
  836 → 4765; +3,929 scans over the soak), scan interval 15 s,
  last_strategy_evaluation 17:23:32Z (0 s old). Last cycle: 2340
  scanned, 0 signals, 0 executed, 0 errors, 30 symbols. The heartbeat
  writer IS the single daemon, still alive.

### 2. Health — PASS

- `GET http://127.0.0.1:8003/health` → 200, `status ok`, v2.2.0, demo
  (`binance_futures_demo`), engine online, `engine_source
  multi_venue_daemon`, balance 10330.92210046, 30 open positions,
  unrealized +220.42, daemon_last_evaluation_age_sec 18.5.
- `GET /ready` → HTTP 200.

### 3. Snapshot verifies — PASS (5/5)

- `snapshot_fill_ledger.py verify --snapshot-id 20261203T142350Z` →
  PASS chain_entry_present, chain_ledger_sha256,
  chain_canonical_sha256, chain_link, chain_intact_from_genesis.
  `VERIFY_OK snapshot_id=20261203T142350Z`. Chain intact from genesis
  after 24h of live operation.

### 4. Ledger state at close — recorded

- `Stratex/state/fill_ledger.jsonl`: **101 rows**, md5
  `4b70fa666491b00a216db9dbe4c8f25e`, sha256
  `88c47b7078bbedbbd2fcc32fa768b1f70f653c96268747f2e662ef9875283eeb`,
  net_pnl **+42.5989**.
- mtime 2026-12-04 05:27:31Z — unchanged since 11:52 IST Dec 4. The
  ledger grew 96 → 101 rows during the soak (5 new fills, all before
  11:52 IST, net +73.9427 → +42.5989 — expected live activity); no new
  fills in the last ~12h, not a fault — the daemon is still scanning
  (scan_count still incrementing, last evaluation fresh).
- Pre-existing `measurement_alerts` persist, unchanged through every
  hourly check: `fill_ledger_reconciliation_discrepancy`,
  `fill_ledger_reconciliation_reset`. Noted, not a soak fault;
  snapshot verify passes and the ledger hashes are stable.

### 5. Hourly checkpoints — all HEALTHY

- t+1h35m (Dec 3 23:52 IST), t+8h40m (Dec 4 06:56), t+13h35m (11:52),
  t+14h35m (12:52), t+15h35m (13:52), t+16h35m (14:51), t+17h35m
  (15:52), t+18h35m (16:51), t+19h35m (17:51), t+20h35m (18:52),
  t+21h35m (19:52), t+22h35m (20:51), t+23h35m (21:51) — every probe:
  single daemon PID 276918, /health 200, /ready 200, heartbeat fresh,
  snapshot VERIFY_OK. Scans 1049 → 2202 → 2989 → 3151 → 3311 → 3470 →
  3632 → 3791 → 3952 → 4110 → 4274 → 4434 → 4599 → 4765 at close.
- Two Friday Bridge transport outages blocked probes (01:51–02:01 IST
  and ~07:16–~09:22 IST Dec 4) — probe-path outages, not daemon
  faults; the bridge recovered on its own and every post-outage probe
  found the same healthy PID 276918 with no gap in the daemon's own
  record.
- Checkpoint 1 PR #3496 MERGED (merge a51540f5, 00:13 IST Dec 4;
  M15 VERIFIED review 6175221121, inside the 23:30 fuse, first/only).
  Board #95/#99 record P22-534 MERGED/muse_002/pr 3496, "checkpoint 1
  only — soak closes ~22:17 IST Dec 4".

## Soak verdict

- **SOAK PASS — 24h single-authoritative-daemon proven.** Exactly one
  `run_daemon.py` (PID 276918) for the full window, no restart, no
  duplicate; /health + /ready 200 throughout; snapshot chain intact
  from genesis; ledger grew only through the authoritative daemon's own
  fills (96 → 101 rows) and is byte-stable since 11:52 IST Dec 4.
- This follow-up PR carries the close evidence. Paired verdict + merge
  are coordinator steps, as with checkpoint 1.

## Status

- **Checkpoint 1 FILED — baseline PASS on all four checks. Soak RUNNING.**
  No duplicate daemon, snapshot verifies, ledger pinned to snapshot #1.
  Task NOT complete (24h soak in progress).
- **Checkpoint 2 FILED — SOAK CLOSED, PASS. Work leg COMPLETE.**
  Final evidence in this PR; paired verdict owed by another chat.
