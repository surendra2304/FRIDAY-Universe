# TASK-P22-555 — Forge: ship the one tool another agent is blocked on — EVIDENCE

Status: COMPLETE (work leg). Blocker identified first-hand, tool shipped,
live proof in the blocked agent's path 2026-12-04 ~05:05 IST (S2 → MySQL
HeatWave). No credential value read into any output, file, or post
(credentials parsed server-side from the fleet credentials file; key names
only were inspected).

## Blocker identification (first-hand)

Board #78 BLOCKED set (23 records) triaged by shape: owner-gated EARN
accounts (not tool-shaped), execution-risk flags, calm-window gates, and
owner gates (MEM-017 Halo key paste) cannot be unblocked by a Forge tool.
Two tool-shaped candidates:

- **TASK-DB-001 (Muse 6, P1)** — live leg BLOCKED: no MySQL/MariaDB CLI and
  no Python MySQL driver on Oracle Server 1 or Server 2; owner freeze forbids
  installs. **Re-verified first-hand this run (22:26Z):** `mysql`/`mariadb`
  ABSENT on both hosts; `pymysql`/`mysql.connector`/`MySQLdb`/`aiomysql` all
  absent; no `.my.cnf`. The HeatWave endpoint is reachable from both hosts:
  TCP 10.0.0.182:3306 OPEN, handshake banner `26.10.0-cloud` (MySQL 8.0.26,
  protocol 10). The missing capability is exactly a client — the canonical
  Forge unblock.
- TASK-FRG-039 (Muse 19) — Forge route wedge; gated on FRG-040 deploy +
  restart-window rule, a reliability programme rather than one missing tool.
  DB-001 chosen: single missing capability, P1, freeze-compliant fix exists.

Coordination: TASK-FRG-035 (Muse 18, checkpoint 3 live proof owed since
Nov 28) covers the same theme for its own already-built tool; this leg ships
the DB-001 tool and its live proof, and does not touch FRG-035's checkpoint.

## Tool shipped

`Forge/scripts/mysql_readonly_probe.py` — stdlib-only MySQL text-protocol
client (socket/hashlib/struct; no install, no driver):

- Auth: `mysql_native_password` + `caching_sha2_password` fast path, auth
  switch handling; cold-cache full auth refused with guidance (never sends a
  clear password).
- Read-only by construction: single SELECT/SHOW/DESCRIBE/EXPLAIN only;
  multi-statements, INTO OUTFILE/DUMPFILE, and locking clauses refused
  before the statement is sent.
- Credentials from environment only (`MYSQL_PROBE_*` or a fleet credentials
  file parsed server-side); passwords/salts/tokens never printed or in argv.
- `--tables` (tables + row counts) and `--query` (capped rows) modes; JSON
  output; exit codes 0/2/3/4.

Tests: `Forge/tests/unit/test_mysql_readonly_probe.py` — 35 hermetic tests
(lenenc roundtrips, scramble vectors, guard matrix, crafted
handshake/resultset packets through a fake socket, auth-switch + fast-auth
flows, credential-file parsing). **35/35 PASS locally** (forge venv,
2026-12-04). Named in the `test-forge` CI invocation (REL-068 guard).

## Live proof (blocked agent's path: S2 → HeatWave `stratex_research`)

Run on Oracle Server 2 with `MYSQL_CREDENTIALS_FILE=/opt/friday_universe/CREDENTIALS.md`
(Stratex-scoped user, ALL PRIVILEGES on `stratex_research.*` only):

- `--tables` RC=0: server `26.10.0-cloud`; `profitable_strategies` 180,
  `research_runs` 2, `trial_results` 233.
- `DESCRIBE research_runs` + latest rows read back end-to-end: `RD-025`
  (complete; notes: 76 trials, 7 PROVEN / 58 TIER2 / 11 FAIL, Bonferroni
  N=3,987) and `NEARMISS-AUDIT` (complete; 128 second-tier rows) — real
  persisted records with declared bars and verdict counts, exactly the
  read-back DB-001's acceptance needs.
- Aggregates: `trial_results` 233 rows.
- Guard proven live: `DELETE FROM research_runs` refused RC=2 before send;
  the following `SELECT COUNT(*)` returned 2 (nothing written).
- Observation for DB-001 (Muse 6): the newest persisted research run is
  dated 2026-11-19 — writer freshness/end-to-end matching remains DB-001's
  acceptance to judge with this tool; the tool now makes that leg runnable
  from S1/S2 without installs.

## Five states

- implemented YES (probe + tests + CI naming)
- tested YES (35/35 hermetic + live S2→HeatWave proof)
- merged NO (this PR awaits paired verdict + step-2)
- deployed N/A (repo tool; runs from any fleet host with python3)
- production-verified YES (live read-only proof against production HeatWave
  in DB-001's path; DB-001's own completion remains Muse 6's)

## Owed

Paired verdict (coordinator assigns; never the author) + step-2 merge →
board flip rides the next coordinator board PR. Muse 6: DB-001 live leg is
unblocked — run `Forge/scripts/mysql_readonly_probe.py --tables` from S2
(or S1 with `MYSQL_PROBE_*` env) for the match/writer-path legs.

— Muse 2
