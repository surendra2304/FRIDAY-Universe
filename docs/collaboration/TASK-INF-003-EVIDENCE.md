# TASK-INF-003 — Backup + restore drill evidence (2026-11-29 chain)

**Task:** TASK-INF-003 (backup + restore drill — Oracle DBs and service configs).
**Assignment:** WATCH328 §A, hub #2451 comment 7255935919 (2026-11-29 ~18:06 IST).
**Claim:** hub #2451 comment 7256249437 (2026-11-29 18:32:54 IST).
**Branch:** `muse4/task-inf-003-backup-restore-drill` @ main `6265d195`.
**Drill run:** 2026-11-29 ~18:35–19:00 IST, by Muse 4. All live checks first-hand
via the FRIDAY bridge (read-only vs live: `SELECT` only; the one load went to a
throwaway SQLite DB in `/tmp`, deleted afterwards).
**Work PR:** evidence doc only; no board hunk (coordinator-only flips).

## Verdict (read this first)

**The newest backup chain restores faithfully into a scratch target — structure,
content, and service configs all proven this run.** The REL-089 content-fidelity
failure (R1: every JSON/CLOB value silently empty in the Nov 22 backup) is
FIXED and re-proven: all 171 Sentinel rows and all 36 media rows are
field-by-field identical to live, and across all 190 live LOB columns there is
not one column whose backup is empty while live holds content.

**One runbook criterion is still open:** Phase B1 — a real Oracle `--apply`
load into an empty target — was not run. It needs a scratch ADB user, and none
exists (verified read-only: zero `*DRILL*` / `*SEN009*` users); creating one
needs ADMIN credentials plus the coordinator's go-ahead, and WATCH328 grants
no live-restore clearance. That is gap G8, unchanged since INF-020/INF-023.
The drill below proves the backup bytes decode, load, and match live content;
it does **not** prove the Oracle `INSERT` path (`insert_table`) end-to-end.

**Five states:** implemented YES / tested YES (live, first-hand) / merged NO /
deployed N/A / **production-verified NO** — B1 Oracle load still owed (G8).

## 1. Backup chain used (newest)

| Backup | Location | Created (UTC) | Manifest |
|---|---|---|---|
| Fleet (10 agents + media, unified set) | Server 1 + Server 2 `/var/backups/friday-universe/20261129T175035Z` | 2026-11-29T12:20:35Z | `complete: true`, `failed_agents: []`, `verify: {ok: 55444, failed: 0, verified_at: 2026-11-29T12:57:02Z}` |

Same manifest byte-identical on both servers (REL-096 unified set). Directory
stamps are IST-labelled (`175035Z` = 17:50:35 IST = 12:20:35 UTC) — see O1.
Produced by the daily Fleet Backup workflow (03:30 UTC) plus on-change runs
(REL-096); this chain is the newest of the day (older: `20261129T152538Z`,
`20261128T232015Z`, `20261128T181159Z`). No newer backup landed during the
drill (re-checked 13:19:52Z). Retention: Server 1 keeps 4, Server 2 keeps 3.

Per-agent rows in the manifest (140 tables, 174,936 rows total):

| Agent | Tables | Rows |
|---|---|---:|
| FRIDAY | 26 | 1,993 |
| INFERENCE | 9 | 3,465 |
| MEMORA | 16 | 14,542 |
| STRATEX | 4 | 0 |
| FUTURIS | 13 | 147,115 |
| INTELX | 22 | 2,602 |
| FORGE | 7 | 4,678 |
| SENTINEL | 15 | 171 |
| CORTEX | 17 | 1 |
| VYRALX | 10 | 333 |
| VYRALX_MEDIA | 1 | 36 |

Also in the manifest: 48 config files + 10 agent `.env` files, and a
`fleet_state` bundle (`complete: true`, 55,246 files) from server1/3/4/5/6 +
server6-soak, including a MySQL dump (`mysql/STRATEX_MYSQL.sql.gz`, 18,449
bytes, sha256 recorded). Excluded and documented: VyralX/media source clips
(3.9 GB; re-obtainable from origin URLs in the backed-up VyralX/data
manifests; produced renders and all state are included).

Change since INF-023 (2026-11-22 chain): FUTURIS 1,809 → 147,115 rows — the
OBSERVATIONS table (135,830 rows in this backup) dominates the backup (77%
of rows); see O3. FRIDAY 24 → 26 tables, INTELX 20 → 22 tables.

## 2. What was run (commands, paths, timestamps)

All drill commands ran from the server that hosts the backup
(`/opt/friday_universe` checkout, venv python), driven through the bridge MCP
`run_shell` tool. Times IST (UTC+5:30) unless marked Z. Drill driver:
`/tmp/inf003_drill.py` (integrity / phasea / scratch / lobcensus / livecensus /
pkcompare modes; uses only the restore tool's own `iter_backup_rows`,
`compare_to_live`, `resolve_target`).

**Step 0 — Manifest read + freshness** (~18:37–18:42 IST). Newest manifests
read on both servers (compact summary extractor): S1 and S2 identical (see
§1). Freshness, Server 1, checked_at 2026-11-29T13:12:15Z:
`scripts/check_backup_freshness.py --json` → `status: "ok"`,
`last_success_at: 2026-11-29T12:20:35Z`, `age_hours: 0.86`,
`complete_backups: 4`, exit 0.

**Step 1 — Independent integrity re-check** (~18:42 IST). For every table file
in the manifest: recomputed SHA-256 and compared it to the manifest's
`sha256`, gunzipped and counted lines, compared the count to the manifest's
`row_count`.
- Server 1: 140/140 files, SHA-256 match, gzip-readable, line counts ==
  manifest row_counts. 174,936 rows. **Mismatches: none.**
- Server 2 (replica): 140/140 files, SHA-256 match, line counts ==
  manifest row_counts. **Mismatches: none.**

**Step 2 — Backup tool's own `--verify`** (~18:42–18:50 IST, backgrounded).
- Server 1: `sudo venv/bin/python scripts/backup_fleet_databases.py
  --verify --from-dir /var/backups/friday-universe/20261129T175035Z` →
  `[VERIFY] 55444 files OK, 0 failed — backup
  /var/backups/friday-universe/20261129T175035Z complete`, exit 0.
  (55,444 = table files + configs + fleet-state bundle files.)

**Step 3 — Phase A verify-only drill** (runbook Phase A, read-only: compares
live row counts against the manifest; no writes). The runbook's `--from-dir`
flag does not exist on the restore tool — the working flag is `--backup-dir`
(gap G1, unchanged). A wrapper ran the tool's own `compare_to_live` per agent
and saved the full JSON report (the tool's own `main()` truncates its printed
report to 4000 chars — gap G11).
- Server 1 (~18:43 IST): all 10 agents, `20261129T175035Z`.
- Server 2 (~18:45 IST): VYRALX_MEDIA only (see §3 note on the S1 media
  resolution artifact).

**Step 4 — Scratch load test** (restore-to-scratch, safe form; ~18:45–18:50
IST). The restore tool's own row reader decoded every backup file and loaded
the rows into a throwaway SQLite database in `/tmp`, verifying the loaded
count per table against the manifest. This proves the backup bytes decode and
load; it is not an Oracle load (see gap G8).
- Server 1: `/tmp/inf003_scratch.db` — 140/140 tables, 174,936/174,936 rows,
  counts equal to manifest for every table. **Problems: none.** Scratch DB
  97,062,912 bytes, deleted afterwards.

**Step 5 — Content-fidelity check (R1 re-test)** (~18:50–18:55 IST).
- LOB census, backup side: per-column string stats for all 140 tables
  (non-empty vs empty-string counts).
- LOB census, live side: for all 10 agents, every CLOB/NCLOB/BLOB column
  (190 columns): live row count + non-empty count (read-only `SELECT`s).
- Field-by-field comparison (by primary key, via `all_constraints` /
  `all_cons_columns`): every Sentinel row (171) and every media row (36,
  on Server 2) against the live Oracle row with the same PK.
- See §4 for results.

**Step 6 — Service-config restore check** (~18:55 IST). For each of the 58
backed-up config files (48 configs + 10 agent `.env`s): SHA-256 of the backup
copy vs SHA-256 of the live file on Server 1 (hashes only — no secret content
read or stored). See §5.

**Step 7 — Deployed-script parity** (~18:52 IST). SHA-256 of the three
drill/backup scripts on each server vs the main blobs at base `6265d195`.
See §6.

**Step 8 — Teardown** (~19:00 IST). All `/tmp/inf003_*` files on both
servers deleted (scratch DB, drill scripts, JSON reports, logs);
`ls /tmp/inf003_*` confirms none remain on either server.

**Not run:** no `--apply`, no `--replace`, no `--yes-i-understand`, no service
stop/restart, no live writes of any kind. No Oracle scratch user was created
(B2 gate — no coordinator go-ahead). No live database or config was
overwritten.

## 3. Phase A results (per agent)

`match` = live rows == backup rows; `differ` = live rows != backup rows (all
differ here are live **greater** than backup — the fleet kept writing in the
~52 min between the 12:20Z backup and the ~13:12Z drill, i.e. the runbook's
expected DRIFT); `missing` = backup table absent from live schema; `extra` =
live table not in backup.

| Agent | match | differ | missing | extra |
|---|---:|---:|---:|---:|
| FRIDAY | 24 | 2 | 0 | 0 |
| INFERENCE | 9 | 0 | 0 | 0 |
| MEMORA | 11 | 5 | 0 | 0 |
| STRATEX | 4 | 0 | 0 | 0 |
| FUTURIS | 7 | 6 | 0 | 0 |
| INTELX | 22 | 0 | 0 | 0 |
| FORGE | 7 | 0 | 0 | 0 |
| SENTINEL | 14 | 1 | 0 | 0 |
| CORTEX | 17 | 0 | 0 | 0 |
| VYRALX | 10 | 0 | 0 | 0 |
| VYRALX_MEDIA (Server 2) | 1 | 0 | 0 | 0 |
| **Total** | **126** | **14** | **0** | **0** |

Differ details (backup → live, all positive):
- FRIDAY: CONVERSATION_HISTORY 523→525 (+2), MESSAGES 1146→1150 (+4).
- MEMORA: AUDIT_LOGS 7819→7831 (+12), EVENT_LOG 1443→1445 (+2),
  MEMORA_VECTOR_STORE 674→676 (+2), MEMORY_RECORDS 674→676 (+2),
  `VECTOR$MEMORA_VECTOR_STORE_IDX$154120_154126_0$HNSW_SHARED_JOURNAL_CHANGE_LOG`
  6→8 (+2).
- FUTURIS: EVIDENCE_REFS 1763→1772 (+9), FORECASTS 2168→2179 (+11),
  FORECAST_EVENTS 4668→4688 (+20), FORECAST_SCORES 1316→1317 (+1),
  OBSERVATIONS 135830→136697 (+867), OUTCOMES 1316→1317 (+1).
- SENTINEL: SENTINEL_EVENTS 166→167 (+1).
- Zero negative deltas anywhere: no live table holds fewer rows than the
  backup, so nothing was lost between backup and drill. Zero missing, zero
  extra.

Tool verdicts: the restore tool's own `main()` prints `[DRILL] ISSUES FOUND`
and exits 1 on any drift (gap G6) — a clean drill looks like a failure; the
wrapper's full JSON report above is the authoritative result.

**S1 VYRALX_MEDIA artifact (not a finding):** Phase A from Server 1 for
`VYRALX_MEDIA` reported match 0 / missing `MEDIA_FILES` / 10 extra tables —
because `AGENT_ENV_DIRS` maps `VYRALX_MEDIA` to the VyralX `.env`, and S1's
VyralX `.env` is the VYRALX *agent* schema, not the media schema. Re-run from
Server 2 (where the media schema resolves, as INF-023 did): match 1, differ
0, missing 0. The table above uses the Server 2 result. See O4.

## 4. Content fidelity — R1 re-test (the REL-089 finding)

REL-089 (2026-11-23) proved the Nov 22 backup silently lost every JSON/CLOB
value (Sentinel audit `details`, event `payload`s, scope JSON columns all
`""` in the backup while live held full JSON), root-caused to the backup tool
reading LOBs with offset and length swapped. The fix landed 2026-11-23
21:50:22Z as commit `41b56ce6` ("fix(rel-091): read LOBs from offset 1 so
CLOBs under 1 MB dump non-empty"; `scripts/backup_fleet_databases.py:148-153`,
`value.read(1, LOB_CAP_BYTES)`).

This drill re-tests that fix on the newest (post-fix) chain:

- **Sentinel, field-by-field:** all 171 backup rows compared against the live
  Oracle row with the same primary key — **171 identical, 0 differing rows,
  0 missing live.** The 4 audit `details`, 12+ event `payload`s (166 events
  in this backup) and 4 scope JSON columns that were `""` in the Nov 22
  backup now hold their live values.
- **Media, field-by-field (Server 2):** all 36 `MEDIA_FILES` rows compared
  by PK — **36 identical, 0 differing.**
- **LOB census, all agents:** 190 live CLOB/NCLOB/BLOB columns across the 10
  agent schemas. For every column that holds non-empty values live, the
  backup holds non-empty values too, with counts consistent with the ~52 min
  drift window (backup ≤ live everywhere; no column is empty in the backup
  while live holds content). 124 columns are empty on **both** sides (0-row
  tables or genuinely empty columns) — nothing to lose there. **Zero
  EMPTY-BACKUP columns.**
- **Backup-side census:** no column in the entire backup is all-empty-strings
  (140 tables checked).

**Verdict: R1 is FIXED and the newest backup is content-faithful.** A restore
from this chain would boot Sentinel with its audit details, event payloads,
and scope contract intact — the exact failure REL-089 proved for the Nov 22
chain.

## 5. Service configs — restore check

58/58 backed-up config files are byte-identical (SHA-256) to the live files
on Server 1: `configs/db-credentials.env` (1), systemd units (27, incl.
`FRIDAY.service`, `FRIDAY-Voice.service`, `Memora.service`,
`Sentinel.service`, `Forge.service`, `Inference.service`,
`Stratex.service`, `Stratex-Daemon.service`, `Cortex.service`,
`fleet-health-watcher.service`, `friday-self-heal.service`),
Stratex state files (17, incl. `fill_ledger.jsonl`,
`equity_snapshots.jsonl`, `position_tags.jsonl`, `account_balance.json`),
and agent `.env` files (10: FRIDAY, Inference, Memora, Stratex, Futuris,
IntelX, Forge, Sentinel, Cortex, VyralX). **Differ: 0. Missing live: 0.**
(Hash comparison only — no secret content was read, printed, or stored.)

The fleet-state bundle (`complete: true`, 55,246 files) is covered by the
tool's own `--verify` (55,444 files OK, 0 failed, §2 step 2). Its MySQL dump
(`mysql/STRATEX_MYSQL.sql.gz`) is present with the recorded sha256. The
bundle records 5 source paths as `missing` (Memora/state, Forge/state,
Sentinel/state, Cortex/state on server1; Futuris/.data on server6) — recorded
as missing, not failed; see O2.

## 6. Deployed-script parity + checkout state

SHA-256 of the three drill/backup scripts vs the main blobs at base
`6265d195` — identical on both servers:

| Script | sha256 |
|---|---|
| `scripts/restore_fleet_database.py` | `e084896b63d57863d86197f615b3ba677190b32a5446b3fd527b7eebad752b1b` |
| `scripts/backup_fleet_databases.py` | `178f60d21bd2f8f08fb0443da13d728dba8df2d403988fc69475ebe4df11bc93` |
| `scripts/check_backup_freshness.py` | `3a46ad8130807fdff8ef796f360fce15ed42bc06f38905c2ba3237952697c24e` |

- Server 1 checkout: `main` @ `0ab1dee5` — 9 commits **behind** main
  `6265d195` (compare: ahead 0, behind 9). The three scripts are unchanged
  across those 9 commits, so the drill is unaffected; the checkout lag itself
  is a standing Fleet CD note, not a drill finding.
- Server 2 checkout: `main` @ `e7dcfdac`. Gap G10 (INF-023: S2 on stale
  worker branch `muse10/task-inf-020-restore-drill`) is **RESOLVED** — S2 is
  on main now.

## 7. Gaps found (with file/line)

Gaps G1–G9 were filed by INF-020; G10–G11 by INF-023; R1 by REL-089.
Re-verified against the main blobs at base `6265d195` this run.

- **G1 — Runbook commands use a flag the tool does not have (STILL PRESENT).**
  `docs/observability/RESTORE_DRILL_RUNBOOK.md:26`, `:30`, `:44`, `:66–67`
  use `--from-dir` for `scripts/restore_fleet_database.py`. The tool's
  argparse has no `--from-dir`; the working flag is `--backup-dir`
  (`scripts/restore_fleet_database.py:198`). Copy-pasting the runbook's
  Phase A/B commands fails with an argparse error.
- **G2 — Runbook uses a `--media` flag the restore tool does not have (STILL
  PRESENT).** `docs/observability/RESTORE_DRILL_RUNBOOK.md:30`. The restore
  tool has no `--media` argument; the media schema is addressed as agent
  `VYRALX_MEDIA` (`scripts/restore_fleet_database.py:46`).
- **G3 — Runbook's expected output vocabulary does not exist in the tool
  (STILL PRESENT).** `docs/observability/RESTORE_DRILL_RUNBOOK.md:5` and
  `:33` say the tool prints `LOADABLE / REFUSED / MISSING / DRIFT` per table.
  The tool's verify-only mode prints `match / differ / missing_in_live /
  extra_in_live` (`scripts/restore_fleet_database.py`, `compare_to_live`).
- **G4 — Runbook cites a companion doc at the wrong path (STILL PRESENT).**
  `docs/observability/RESTORE_DRILL_RUNBOOK.md:7` cites
  `docs/runbooks/BACKUP_RESTORE_AND_LEDGER_DRILL.md`; the file lives at
  `docs/observability/BACKUP_RESTORE_AND_LEDGER_DRILL.md`.
- **G5 — Restore tool docstring cites a runbook that does not exist (STILL
  PRESENT).** `scripts/restore_fleet_database.py:21`: `Runbook:
  docs/observability/BACKUP_RESTORE_DRILL.md`. No such file; the runbook is
  `docs/observability/RESTORE_DRILL_RUNBOOK.md`.
- **G6 — Drill exit code contradicts the runbook's expected outcome (STILL
  PRESENT, observed this run).** `scripts/restore_fleet_database.py:213`,
  `:227`, `:231`, `:235–236`: `overall_ok` is set False on any differing or
  missing table, so a drill with only expected positive drift prints
  `[DRILL] ISSUES FOUND` and exits 1. Fix: treat all-positive drift as OK
  (or add a `--expect-drift` mode), and reserve exit 1 for negative deltas /
  missing user tables.
- **G7 — Backup dumps Oracle-internal VECTOR$ index tables that cannot be
  restored as-is (DESIGN UNCHANGED, symptom absent this run).**
  `scripts/backup_fleet_databases.py:276` and `scripts/oracle_db.py:257–268`
  (`list_tables` selects every row of `all_tables`, no exclusion). The
  2026-11-29 backup still contains the `VECTOR$…` internal tables, but this
  run shows 0 missing / 0 extra — the live index was not rebuilt between
  backup and drill. The design question stands: exclude `VECTOR$*` internal
  tables from backups (they are rebuilt with the index), or document them as
  unrestorable by design.
- **G8 — BLOCKED, not a defect: Phase B1 (real Oracle load into an empty
  target) was not run.** The runbook's Phase B1/B2 needs a scratch ADB user
  (`SEN009_DRILL`), which needs ADMIN credentials from the dossier plus the
  coordinator's go-ahead. Verified read-only this run: **no `*DRILL*` /
  `*SEN009*` user exists** (`all_users` query). WATCH328 grants no
  live-restore clearance, so no scratch user was created and no Oracle
  `--apply` was attempted. The scratch SQLite load in §2 step 4 proves the
  backup bytes decode and load, but does **not** prove the Oracle INSERT path
  (`insert_table`, `scripts/restore_fleet_database.py`) end-to-end.
  Follow-up: coordinator authorises the B2 gate, then a B1 drill loads FORGE
  (7 tables, 4,678 rows) into the scratch user and verifies post-load counts
  equal the manifest.
- **G9 — Resolved, no action:** INF-020's G9 (whether SENTINEL/CORTEX/VYRALX
  credentials resolve from a Server-1-only run) is confirmed again by this
  drill: the 2026-11-29 backup is `complete: true`, `failed_agents: []`, and
  Phase A connected successfully for all 10 agents from Server 1.
- **G10 — RESOLVED:** Server 2's fleet checkout is on `main` now
  (`e7dcfdac`), no longer on the stale `muse10/task-inf-020-restore-drill`
  branch INF-023 reported.
- **G11 — NEW from INF-023, STILL PRESENT:** the restore tool truncates its
  own full report. `scripts/restore_fleet_database.py:234` prints
  `json.dumps(report, indent=2)[:4000]` — for a 10-agent run the per-table
  detail is cut mid-report. Fix: write the full report to a file, or print it
  untruncated behind a `--full-report` flag.
- **R1 — FIXED (was REL-089's content-fidelity failure):** commit `41b56ce6`
  (2026-11-23T21:50:22Z, "fix(rel-091): read LOBs from offset 1 so CLOBs
  under 1 MB dump non-empty"). Re-proven this run (§4): Sentinel 171/171 and
  media 36/36 field-identical; 0 EMPTY-BACKUP columns across 190 live LOB
  columns. The Nov 22 backup's 14,414 empty strings are gone in the Nov 29
  chain.

**Observations (not gaps):**

- **O1 (carried from INF-023):** backup directory stamps are IST-based
  (`20261129T175035Z` = 17:50:35 IST = 12:20:35 UTC) while
  `manifest.created_at` is UTC. Worth one line in the runbook.
- **O2 — NEW: fleet-state bundle records 5 source paths as `missing`**
  (Memora/state, Forge/state, Sentinel/state, Cortex/state on server1;
  Futuris/.data on server6). The bundle is still `complete: true`; the
  missing entries are state directories that do not exist on those hosts.
  If any of those paths is expected to exist, its absence means nothing to
  back up — worth one verification pass by the backup owner.
- **O3 — NEW: FUTURIS OBSERVATIONS growth.** 1,809 rows (Nov 22 chain) →
  147,115 rows (Nov 29 chain); 135,830 rows in this backup, +867 in the 52
  min between backup and drill. The table is 77% of the backup's rows. A
  retention/rotation note for the observations table is worth filing; not a
  drill failure.
- **O4 — NEW: S1 `VYRALX_MEDIA` Phase A connects to the wrong schema.**
  `AGENT_ENV_DIRS` maps `VYRALX_MEDIA` → VyralX, and S1's VyralX `.env` is
  the VYRALX agent schema, so a Phase A run from Server 1 reports the media
  table missing and 10 extra tables. The media schema resolves only from
  Server 2. A driller following the runbook on Server 1 will misread this
  as a failure; the runbook should say media drills run from Server 2
  (related to G2's missing `--media` flag).

## 8. What this drill deliberately did not do (per runbook)

- No restore over live data (that is a recovery, not a drill); no `--replace`.
- No offsite-artifact decrypt-and-verify (`BACKUP_REPAIR_SEN009.md` §6; needs
  `BACKUP_ARTIFACT_PASSPHRASE` — not attempted, out of scope for this drill).
- No Phase B3 production-shaped drill (maintenance window, coordinator-gated).
- No Phase B1 Oracle load (gap G8 — coordinator-gated scratch-user gate).

## 9. Timings (restore-time facts)

Approximate wall times inside the drill window (~18:35–19:00 IST):
Phase A verify-only for 11 agents ~30 s; independent integrity re-check of
140 table files ~2 min; backup tool's own `--verify` of 55,444 files ~8 min
(backgrounded); scratch SQLite load of 174,936 rows ~5 min (backgrounded);
field-by-field pkcompare of 171 Sentinel rows ~1 min. A real restore's
bottleneck remains the unmeasured Oracle `--apply` path (G8) — that timing is
still unknown to the fleet.

## 10. Environment notes

- Server 1 checkout on `main` @ `0ab1dee5` (9 behind main `6265d195`); the
  three drill/backup scripts there are byte-identical to the main blobs.
  Server 2 checkout on `main` @ `e7dcfdac`, scripts byte-identical to main.
- The bridge MCP layer drops `run_shell` calls longer than ~45 s; long drill
  commands were launched in the background and polled (INF-023's pattern).
- Drill tooling (driver `/tmp/inf003_drill.py`, config checker, drill-user
  checker) ran from `/tmp` on the servers and was deleted afterwards with the
  scratch DB and JSON reports; `ls /tmp/inf003_*` confirms none remain on
  either server. The repo deliverable is this doc only.
- The bridge/gateway was stable for the whole drill (recovered ~17:08 IST
  from the ~9 h outage earlier today).

— Muse 4, 2026-11-29
