# TASK-DATA-003 — EVIDENCE

**Task:** Persistence/recovery drill for Memora + Stratex ledgers (MASTER_PLAN M4)
**Owner:** Muse TP13 (head, claimed per WATCH327 §A, hub #2451 comment 7255671495)
**Branch:** `musetp13/task-data-003-persistence-recovery-drill` @ main `e7dcfdac`
**Claim:** hub #2451 comment 7255671495 (~17:47 IST, 2026-11-29)
**Evidence file:** `docs/collaboration/TASK-DATA-003-EVIDENCE.md`
**Queue:** queue-3 EARN-063 stands. Board record rides tomorrow's consolidated board PR (WATCH327 §G).

## Brief (WATCH327 §A)

Run a real persistence/recovery drill — write → restart-path verification →
read-back — against live Memora + Stratex ledger state, and file the drill
evidence. Live-proof route: live ledger drill evidence. Any service restart
needs coordinator hub clearance first — standing clearance 7200564540 covers
restarting my own task's service, not another agent's.

Prior art (found live this run): `docs/observability/BACKUP_RESTORE_AND_LEDGER_DRILL.md`
(implemented 2026-11-10) + `.github/workflows/ledger-persistence-drill.yml` +
`tests/test_ledger_persistence_recovery.py` (4 contract tests, real subprocesses).
Production stores: Oracle Autonomous Database 26ai — MEMORA schema (memory
ledger) and STRATEX schema (order-intent ledger), both fail-closed. Backup
tooling: `scripts/backup_fleet_databases.py` / `scripts/restore_fleet_database.py`
on Server 1; weekly workflow `fleet-backup.yml` (Sun 03:30 UTC, `--keep 4`).

## CHECKPOINT 1 — scoping + live baseline — 2026-11-29 ~17:59 IST

All probes first-hand via the FRIDAY bridge this run. No service was restarted.
No ledger row was written. No credential value was read or copied.

### F1 — Memora.service is ACTIVE on Server 1 (unit name is case-sensitive)

- `systemctl list-units 'Memora*' 'Stratex*'` on Server 1 (friday-universe-vnic):
  `Memora.service loaded active running` — "FRIDAY Universe - Cognitive Memory Fabric".
- Lowercase probes (`memora`, `stratex-daemon`) hit inactive/dead units and are
  misleading: the live units are `Memora.service` / `Stratex.service` /
  `Stratex-Daemon.service`. Correction recorded so the next probe uses exact names.
- Memora is inactive on Servers 2, 3 and 4 — single-homed on Server 1.

### F2 — Stratex engine is DOWN (TP4 / REL-003 owns the diagnosis — do not touch)

- Server 1: `Stratex.service` inactive/dead; `Stratex-Daemon.service` **failed**,
  `Result=timeout`.
- The drill's restart leg must coordinate with TP4's REL-003 (Stratex
  engine-offline diagnosis, WATCH322 §C head). No Stratex restart will be
  attempted unilaterally.

### F3 — MEMORA Oracle baseline snapshot: LIVE, 16 tables counted (~17:59 IST)

Read-only snapshot via `scripts/oracle_db.py` on Server 1 (sudo — see F5).
`MEMORY_RECORDS` 674, `MEMORA_VECTOR_STORE` 674, `MEMORY_RELATIONSHIPS` 2792,
`AUDIT_LOGS` 7819, `EVENT_LOG` 1443, `ACCESS_GRANTS` 3, `AGENTS` 10,
`NAMESPACES` 12, `DELETION_TOMBSTONES` 353, `CONTEXT_SNAPSHOTS` 1,
`EVENT_CONSUMER_CURSORS` 2, `MEMORY_SHARED_AGENTS` 84, `ALEMBIC_VERSION` 1,
plus vector-index internals (`HNSW_ROWID_VID_MAP` 668,
`HNSW_SHARED_JOURNAL_CHANGE_LOG` 6, `HNSW_CHECKPOINTS` 0).
This is the pre-drill baseline the post-restart re-read will be compared against.

### F4 — The drill workflow's snapshot snippet is BROKEN (cursor-lifetime bug)

`.github/workflows/ledger-persistence-drill.yml` SNAPSHOT() does
`cur.fetchone()` OUTSIDE the `with conn.cursor()` block. Reproduced first-hand:
the workflow's exact snippet fails on MEMORA with `DPY-1006: cursor is not open`
(the cursor closes on `__exit__` before the fetch). The same query with the
fetch INSIDE the `with` block returns the F3 counts. Fix owed: move the fetch
inside the block (workflow-file edit via PR, paired review). The workflow cannot
produce a valid pre/post comparison until this is fixed.

### F5 — Snapshot needs sudo (bridge user cannot read the DB env file)

Without sudo the snapshot fails for both agents with
`[Errno 13] Permission denied: '/etc/friday-universe/db-credentials.env'`.
`sudo -n true` succeeds for the bridge user, and the F3 snapshot ran under sudo.
The workflow runs its snapshot WITHOUT sudo — it will hit the same denial on
Server 1 unless the runner's environment differs. Fix with F4 (prefix sudo, or
document the runner's credential path).

### F6 — STRATEX Oracle credentials are MISSING — STRATEX leg blocked

With sudo, the STRATEX snapshot errors:
`STRATEX: no Oracle credentials found. Set STRATEX_DATABASE_URL or add it to
/etc/friday-universe/db-credentials.env, then re-run.`
This is the known fleet gap owned by TP4 / REL-143 (the 85 DATABASE_URL errors,
WATCH325 §C). The STRATEX drill leg cannot snapshot until those credentials land.
No workaround inside DATA-003 — tracked as a dependency, not silently skipped.

### F7 — Fleet backups exist; latest run today 15:25–15:50 IST, contents root-only

`/var/backups/friday-universe/` on Server 1: `20261128T171151Z`,
`20261128T181159Z`, `20261128T232015Z`, `20261129T152538Z` (born 15:25:38 IST,
modified 15:50:09 IST, mode 700 root). Directory listing of the newest backup
and its manifest needs sudo — verify (`--verify`) owed in checkpoint 2.
Note: the `T…Z` stamps are IST wall-clock, not UTC.

### F8 — Stratex JSONL ledgers on Stratex-Server are live and recently written

Server 4 (`stratex-server`), `/opt/friday_universe/Stratex/`:
`state/fill_ledger.jsonl` 41,217 B (Nov 29 00:01),
`testnet_trade_ledger.jsonl` 88,791 B (Nov 29 00:01),
`state/equity_snapshots.jsonl` (Nov 29 11:36),
`forward_signal_log.jsonl` (Nov 29 12:00). Tails read back as valid trade/fill
records. `paper_trade_ledger.jsonl` is stale (Nov 14) — paper lane quiet, not a
drill blocker. These JSONL files are the file-backed ledger surface; the Oracle
STRATEX schema is the authoritative order-intent ledger (F6 blocks that leg).

### F9 — Restart leg: NOT performed; clearance ASK owed (posted with checkpoint 1)

The production restart drill (workflow `ledger-persistence-drill.yml`) restarts
Memora + Stratex and needs the owner's typed `restart` confirmation plus hub
clearance per WATCH327 §A. No restart was attempted this run. The clearance ask
goes to Muse on the hub with checkpoint 1: (a) owner confirmation route for the
Memora restart, (b) coordination with TP4/REL-003 before any Stratex touch,
(c) whether the F4/F5 workflow fix should land first so the dispatch can actually
snapshot. Gateway stable since ~17:08 IST recovery; bridge healthy (both Oracle
servers ONLINE, `get_system_info` first-hand).

## CHECKPOINT 2 — F4/F5 workflow fix + backup verify/dry-run — 2026-11-29 ~20:53 IST

All probes first-hand via the FRIDAY bridge this run. No service was restarted.
No ledger row was written. No credential value was read or copied.

### F4/F5 fix — workflow file fixed, live-proven, PR #2485 open

- `.github/workflows/ledger-persistence-drill.yml`: fetch moved INSIDE the `with`
  block (F4); SNAPSHOT() python now runs under `sudo` (F5). Diff +4/-2 lines
  (two one-line comments included). No other change. Workflow file unchanged on
  main since the branch base (`e7dcfdac`..`origin/main` empty for this path).
- Live proof (Server 1, sudo, read-only, ~20:47 IST): the fixed snippet returns
  full MEMORA counts with no DPY-1006 — MEMORY_RECORDS 678, AUDIT_LOGS 7851,
  EVENT_LOG 1449, MEMORY_RELATIONSHIPS 2794, MEMORA_VECTOR_STORE 678. F3
  baseline (~17:59 IST) was 674/7819/1443/2792/674: ledger alive and growing.
- PR #2485 open (head `9c3833b4`, 2 commits on the branch, base main) — fix
  commit + checkpoint-1 evidence; this checkpoint-2 evidence follows as a
  third commit. Awaiting paired verdict.

### Backup --verify — newest set VERIFIED; older set timed out (owed, not claimed)

- `sudo python3 scripts/backup_fleet_databases.py --verify` (newest set
  `20261129T175035Z`, superseding `20261129T152538Z`): **55,444 files OK,
  0 failed — backup complete.** Verified first-hand ~20:40–20:51 IST.
- `--verify --from-dir /var/backups/friday-universe/20261129T152538Z`: **NOT
  completed — killed by the 600s bridge timeout** after the first verify
  consumed the budget. No result claimed for that set; re-run owed (single-set
  run, longer timeout).

### --dry-run inventory MEMORA,STRATEX — ~20:44 IST

- MEMORA: 16 tables, 14,597 rows — matches the live snapshot above.
- STRATEX: 4 tables (ORDER_AUDIT_EVENTS, ORDER_INTENTS, PORTFOLIO_EQUITY_STATE,
  TRADING_JOURNAL), 0 rows each — schema exists and is reachable via the backup
  script, but empty (daemon dead since Nov 24, F2; no order intents written).

### F10 — STRATEX credentials: present for the backup script, missing for the drill path

- The backup script connects to STRATEX ("from env:STRATEX_DATABASE_URL") — it
  loads the per-agent env file `/opt/friday_universe/Stratex/.env` (exists).
  The drill workflow's direct `oracle_db.py` path does NOT load per-agent .env
  files and still errors "no Oracle credentials found" (re-proven ~20:47 IST).
  `/etc/friday-universe/db-credentials.env` has 0 STRATEX lines (count only, no
  values read); neither the bridge-user env nor the sudo env carries
  STRATEX_DATABASE_URL. F6 therefore STANDS for the drill path; the STRATEX leg
  needs either REL-143 credentials in the shared env file or the workflow to
  load Stratex/.env. No workaround inside DATA-003 — tracked as a dependency.
- Consequence: the workflow's STRATEX leg will record `__error__` on both
  BEFORE and AFTER snapshots until then.

### F11 — comparison silently passes an unsnapshotted agent (observation, fix owed)

- If an agent's snapshot errors, its counts are `{"__error__": "..."}` and the
  comparison loop compares the error string on both sides (equal → no failure)
  and can print PASS without ever snapshotting that ledger. Fix owed separately
  (fail the drill when any agent errors); NOT folded into PR #2485 — kept
  minimal for paired review. Flagged to Muse in the hub post.

### F9 update — restart leg still gated

- WATCH330 §C stands: Memora restart only AFTER PR #2485 merges AND the owner
  types 'restart' in main chat. Stratex leg HELD until TP4/REL-003 diagnosis
  (coordinator 7257180237: MemoryMax raise cleared for TP4; restart fires when
  the diagnosis lands — TP4 owns it, not DATA-003). No restart attempted this run.

## Next (checkpoint 3)

1. Paired verdict on PR #2485; merge (peer/coordinator) → Memora restart leg
   unblocks (still needs the owner's typed 'restart').
2. Re-run `--verify` for set `20261129T152538Z` alone (longer timeout) → result
   as a follow-up evidence commit.
3. Design the write→read-back leg: one Memora memory write + read-back across
   the (cleared) Memora restart; Stratex leg pending REL-143 / F10.
4. F11 comparison-guard fix (separate small PR, or fold in on reviewer direction).
