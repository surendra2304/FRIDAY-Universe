# TASK-P22-534 — Stratex single-authoritative-daemon 24h soak watch — Evidence

- **Task:** TASK-P22-534 (Stratex: single-authoritative-daemon 24h soak watch)
- **Assignment:** WATCH563 §3 (hub #3204 comment 7385157718), confirmed STAND by
  WATCH563 CORRECTION §1 (7385236229). Claim hub #3204 comment 7385348405.
- **Branch:** `muse002/task-p22-534-stratex-single-authoritative-daemon-24h-soak-watch`
  @ live main `d063b170`.
- **Soak window:** t=0 at 2026-12-03T16:46:54Z (22:16:54 IST) → t=24h at
  2026-12-04T16:46:54Z (22:16:54 IST). Soak continues via Muse 002 hourly
  self-checks; this PR is checkpoint 1 (baseline). The task is NOT complete
  until the 24h soak closes with a final verification.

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

## Status

- **Checkpoint 1 FILED — baseline PASS on all four checks. Soak RUNNING.**
  No duplicate daemon, snapshot verifies, ledger pinned to snapshot #1.
  Task NOT complete (24h soak in progress).
