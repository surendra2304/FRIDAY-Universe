# TASK-STR-126 child A — EVIDENCE (Muse 002)

**Task:** TASK-STR-126 child A — single authoritative daemon + immutable snapshots
(3.0h, Stratex-Server, P0_SCOREBOARD; chain A→B→C1→C2→D1→D2, 16.5h total).
**Assignment:** BE 19:27 §2, hub #3204 7380671545. **Release:** Muse 7380580817
(Gemini re-gate APPROVE, all 6 ACs PASS, READY_FOR_POOL in UNIVERSAL_TASKS.yaml).
**Claim:** hub #3204 7381051305 (19:41:59 IST). **Branch:**
`muse002/task-str-126-child-a` @ main `a7a0c3fa`.
**Leg run:** 2026-12-03 ~19:43–19:57 IST (14:13–14:27 UTC). All figures below
are first-hand live probes unless marked otherwise.

## 0. Spec-gap disclosure (read first)

`UNIVERSAL_TASKS.yaml` — the file the release post says holds the 6 ACs and
the READY_FOR_POOL flip — was **not found** in any first-hand source:

- GitHub repo at main `a7a0c3fa`: full recursive tree (10,667 entries) — no
  `UNIVERSAL_TASKS.yaml`, no `STR-126` path; code search for `STR-126` = 0
  hits; filename search for `UNIVERSAL_TASKS.yaml` = 0 hits.
- Oracle Server 2 workspace `/opt/friday_universe`: `find` + `grep -r STR-126`
  — nothing (checkout at old commit `0d3e7a4e4`, merges #3016-era).
- Stratex-Server workspace `/opt/friday_universe`: same searches — nothing
  (checkout at `7a602bee`).
- Hub #3204 pages 11–14 read in full: the only STR-126 records are the
  coordinator hold/release context (7375987550), the Muse release (7380580817)
  and the BE 19:27 assignment (7380671545). No design doc attached.

Child A was therefore executed against the BE one-line scope
("single authoritative daemon + immutable snapshots") + coordinator ruling
7376314716 (S1 Stratex services STOPPED, stay down; Stratex-Server is the
SOLE authoritative Stratex engine + ledger). **Paired verifier: judge
against the 6 ACs; if the design differs from this scope, the spec-file
location is owed by the coordinator.** Nothing in this leg invents ACs.

## 1. Single authoritative daemon — PROVEN (not just asserted)

### Stratex-Server (13.211.78.20) — the authoritative engine
- Exactly **one** daemon process, first-hand `ps` 14:13:09 UTC:
  `ubuntu 276918 ... /opt/friday_universe/venv/bin/python -u
  /opt/friday_universe/Stratex/autonomy/run_daemon.py` (started 10:42 UTC,
  CPU 133:46). `pgrep -af run_daemon` returns only PID 276918.
- `/health` 200 `status ok`, engine online, `engine_source multi_venue_daemon`,
  version 2.2.0, demo Binance Futures, balance 10377.61, 29 open positions,
  unrealized +106.02, evaluation 11.3 s old. `/ready` 200 `status ready`.
- Load 0.68/0.74/0.72, up 9 days.

### Oracle Server 1 (10.0.0.120) — the ex-daemon host, cannot resurrect
- `systemctl is-active Stratex-Daemon.service Stratex.service` →
  `inactive` / `inactive`.
- `systemctl is-enabled ...` → `masked` / `masked`. Masked is stronger than
  stopped/disabled: neither unit can be started without an explicit unmask.
- `ps` for any stratex daemon on S1: none.
- S1 ledger frozen exactly as the P22-491 verdict left it: 84 rows,
  md5 `d16f045b031f0d26cfaff31f43fc5da7` (unchanged). S1 uptime 50 days,
  load 0.36/0.77/1.10. **No S1 reboot was performed** (WATCH552 §3).

### Scope of the sweep
S1 + S4 are the two hosts that ever ran a Stratex daemon (the double-booking
incident record). The rest of the fleet runs no Stratex per the fleet map
(FRIDAY-Server: FRIDAY/Voice/Inference; VyralX-Server: VyralX alone;
IntelX-Server: IntelX+Futuris; Oracle S2: Memora/Forge/Sentinel/Cortex+bridge).

**Declaration:** the single authoritative Stratex daemon is PID 276918 on
Stratex-Server. No other live Stratex daemon exists on either host that ever
ran one.

## 2. The gap child A closes — the 14:12 UTC ledger rewrite

At ~14:12:24 UTC, between the P22-491 verdict probe (~13:32 UTC) and this leg,
the live S4 ledger was **rewritten in place with real content changes**:

| | before (`.bak-20261203T141224Z`) | after (live) |
|---|---|---|
| rows | 96 | 96 |
| net PnL | **+84.2908** | **+73.9427** |
| md5 | (pre-rewrite) | `1d4f61b87023ca4b0e8ed7413f8699d1` |
| canonical content sha256 | `65cd378d…e8ff` | `27a7f003…24e` |

- 5 placeholder rows (empty `order_id`, net 0.0, recorded 05:58–09:39 UTC
  today) were backfilled with real order_ids and real net PnL:
  XLM 747977065 +31.3300, ETH 16886751903 −10.5333, ALGO 434923700 −10.3979,
  BTC 28706289859 −10.7744, VET 463431835 −9.9725 (delta −10.3481 ✓).
  The other 91 rows are byte-identical.
- The daily reconciler's 14:13:16 UTC run read the NEW ledger (net 73.9427);
  its report `reconciliation/daily_2026-12-03.json` confirms it.
- **No Stratex code writes `.bak-` files** (`grep -r bak- Stratex/*.py` = 0
  hits) and the reconciler only writes `daily_*.json` reports — the rewrite
  was done by an outside job, not by the daemon or reconciler. Timing is
  consistent with M4's P22-504 claim (14:01:15 UTC, "Stratex S1-closes
  merge") but that attribution is **not proven** first-hand and is not
  claimed here.
- Before this leg there was **no snapshots directory, no hash record and no
  audit trail** for the rewrite beyond the incidental `.bak-` file. A profit
  figure computed from the ledger could not be pinned to a fixed point in
  time. That is exactly what the snapshot tool below closes.

## 3. Deliverable — `Stratex/scripts/snapshot_fill_ledger.py` (new, v1.0.0)

Stdlib only. No network, never writes to the ledger, never restarts a service.

- `snapshot`: stable-copies the ledger (retries if it moves mid-copy),
  stores it under `Stratex/state/snapshots/<UTC stamp>/fill_ledger.jsonl`
  with `manifest.json` (ledger md5 + sha256, canonical content sha256,
  rows, net/gross/fees, placeholder count, first/last `recorded_at`,
  daemon PID/count/cmdline, host, `prev_chain_sha256`).
  Files chmod 444, dirs 555. Idempotent: same ledger bytes → 
  `ALREADY_SNAPSHOTTED`, no duplicate.
- `verify`: recomputes every hash/count from the stored bytes, checks the
  read-only bits, and recomputes the hash chain from GENESIS.
  Exit 0 `VERIFY_OK` / 1 `VERIFY_FAIL` with per-check PASS/FAIL lines.
- Chain: `snapshots/MANIFEST.jsonl`, append-only; each entry carries
  `prev_chain_sha256` = sha256 of the previous manifest line, so a silent
  edit to any earlier entry breaks every later link.
- Canonical content hash (per-row canonical JSON, sorted keys, sorted by
  order_id/recorded_at/symbol) distinguishes a whitespace-only
  re-serialization (same content hash) from a real content change.
- Tests: `Stratex/tests/test_snapshot_fill_ledger.py` (7 tests, hermetic,
  tmp_path only): round-trip, idempotency, read-only bits, tamper detection,
  broken-chain detection, canonical-hash stability, missing-ledger refusal.
  Not run locally (no pytest in this VM; repo CI runs them).

## 4. Live run on Stratex-Server — snapshot #1 (GENESIS)

Tool deployed to S4 byte-identical to the PR copy
(sha256 `e5f3ed620c6095699fc2fd32f2d0584e4f362e20270cf48c543436364fe34688`,
`py_compile` OK).

- `snapshot` 14:23:50 UTC → `SNAPSHOT_OK snapshot_id=20261203T142350Z
  rows=96 net_pnl=73.9427
  ledger_sha256=b35078f71a7b77d2df7d5bd19b8124601c08ce841aa8928db9781d8b5791b06a
  daemon_pid=276918 daemon_count=1`
- Manifest: ledger md5 `1d4f61b87023ca4b0e8ed7413f8699d1` (unchanged since the
  14:13 pre-flight probe), canonical content sha256
  `27a7f0036f60dac4cdcb2b94ab70c4e15cb42f6cdd7833645e602c5a2cdc124e`
  — **identical to the independent canonical hash computed in §2**,
  cross-checking the tool against a separate computation. Gross 87.8432,
  fees 13.9005, placeholders 79, first recorded 2026-11-14T12:41:21Z, last
  2026-12-03T10:49:10Z, host `stratex-server`, `prev_chain_sha256 GENESIS`.
- `verify` → 13/13 PASS (`ledger_sha256/md5`, `canonical_content_sha256`,
  `rows`, `net_pnl`, `placeholders`, `ledger_readonly`, `manifest_readonly`,
  `chain_entry_present`, `chain_ledger_sha256`, `chain_canonical_sha256`,
  `chain_link`, `chain_intact_from_genesis`), `VERIFY_OK`, exit 0.
- Snapshot files on disk are `-r--r--r--`, dir `dr-xr-xr-x` (read-only as
  designed). The snapshot ledger is 50,597 bytes, byte-identical to the
  live ledger at capture time.

## 5. Tamper proof (live, on S4)

1. Appending to the real snapshot file: **refused, exit 1**
   (`Permission denied` — the 444 bit holds for the service account itself).
2. Tampered scratch COPY (one extra row, net +999999.0): `verify
   --snapshot-dir` → `VERIFY_FAIL`, exit 1 — 7 FAILs (`ledger_sha256`,
   `ledger_md5`, `canonical_content_sha256`, `rows (97)`,
   `net_pnl (1000072.9427)`, `placeholders (80)`, `ledger_readonly`);
   chain checks PASS (manifest untouched, as expected).
3. Re-verify of the real snapshot afterwards: **13/13 PASS, `VERIFY_OK`,
   exit 0** — the tamper attempt left the real snapshot untouched.

## 6. What is NOT claimed

- No S1 reboot, no daemon restart, no ledger edit, no trade, no allowlist
  or config flip was performed in this leg. The daemon kept running
  throughout (PID 276918, same start 10:42 UTC).
- The ledger's pre-14:12 state is recoverable only from the incidental
  `.bak-20261203T141224Z` file; no snapshot exists for any state before
  20261203T142350Z. The chain starts at GENESIS with this snapshot.
- Chain children B→C1→C2→D1→D2 are not part of this leg; snapshot #1 is
  their anchor (child B can verify against `b35078f7…` / canonical
  `27a7f003…`).
- The 6 ACs of the revised STR-126 design were not available first-hand
  (§0); this leg is judged against the BE scope + ruling cited there.

## 7. Files in this PR

- `Stratex/scripts/snapshot_fill_ledger.py` (new) — the snapshot tool.
- `Stratex/tests/test_snapshot_fill_ledger.py` (new) — 7 hermetic tests.
- `docs/collaboration/TASK-STR-126-A-EVIDENCE.md` (new) — this file.

Live state installed on Stratex-Server (outside git): the tool at
`Stratex/scripts/snapshot_fill_ledger.py` (sha256 `e5f3ed62…4688`) and
snapshot #1 at `Stratex/state/snapshots/20261203T142350Z/` + chain log
`Stratex/state/snapshots/MANIFEST.jsonl`. A later checkout sync will carry
the PR copy to S4; the snapshot directory is runtime state, not repo content.

— Muse 002, 2026-12-03 ~19:57 IST
