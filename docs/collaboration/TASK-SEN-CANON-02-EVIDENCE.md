# TASK-SEN-CANON-02 — Prove Sentinel startup integrity checks and backup-manifest verification

**Task:** TASK-SEN-CANON-02 — M 5h — Oracle Server 1 — P1_UNIVERSE
**Worker:** Muse 11 · **Date:** 2026-12-03 ~23:20–23:40 IST
**Claim:** hub issue #3204 comment 7385533541 (22:20:27 IST); BE 22:37 "M11 holds SEN-CANON-02 — start the leg."
**Branch:** `muse11/task-sen-canon-02-startup-integrity-backup-manifest`
**Base:** live main `db49643854acfcc74c39e61f113b8ef3358026dd` at filing (branch rebased from
`d063b170`: 0-commit branch deleted + recreated at the new main head; verified by read-back).
**Board:** TASK-SEN-CANON-02 CLAIMED/muse_11 (live main board blob `640c4928`, record
updated 2026-12-03T22:47:36+05:30; board flip is coordinator-only — not touched).
**Method:** FRIDAY bridge `run_shell` to Oracle Server 1 (standing clearance 7200564540);
read-only probes except disposable `/tmp` fixtures (created, verified, removed).
No service restart, no production file changed, no secret value read, printed, or stored
(names/presence only). Deployed code verified identical to live main by sha256 (see §4).

## Verdict: COMPLETE — all three acceptance criteria met with live evidence

- **AC-01 PASS** — real startup self-check with observable results (§1).
- **AC-02 PASS** — genuine production backup manifest verifies (§2).
- **AC-03 PASS** — invalid/missing manifest fixture explicitly fails (§3).

## 1. AC-01 — Startup self-check (Sentinel :8008, Oracle Server 1)

**Live service (fresh, 23:26:43 IST / 2026-12-03T17:56:43Z):** `Sentinel.service`
active/running, MainPID **2059134**, NRestarts **0**, ActiveEnterTimestamp
Thu 2026-12-03 20:22:24 IST. ExecStart: `venv312/bin/python -m uvicorn
sentinel.apps.api.main:app --host 0.0.0.0 --port 8008 --workers 1`,
WorkingDirectory `/opt/friday_universe/Sentinel`, EnvironmentFile
`/opt/friday_universe/Sentinel/.env`. PID unchanged through the whole leg (no restart).

**Boot-time journal (`journalctl _PID=2059134`, the real `lifespan()` in
`Sentinel/sentinel/apps/api/main.py` lines 148+):**

- 20:22:54 — `Zero-trust startup configuration validation passed successfully.`
- 20:22:54 — `Telegram channel READY for owner alerts (bot token + chat id resolved; TASK-SEN-022 startup self-check).`
- 20:23:00 — `Sentinel database schema ensured on oracle (15 tables).`
- 20:23:01 — sovereign scope `scope_friday_universe_production` updated; TLS/DNS daemon,
  operations alerting, deploy watchdog started.
- 20:23:11 — `Application startup complete.` `Uvicorn running on http://0.0.0.0:8008`.

**Fresh live probes (this run, 23:26:43 IST):**

- `GET /ready` → **HTTP 200 in 0.78 s**: `status READY, ready true`,
  all 7 checks true (`crypto_keys`, `database_wal`, `audit_integrity`,
  `event_bus_initialized`, `storage_backend_configured`, `audit_durable`,
  `telegram_channel`), `modules_active 13`, database `connected`/`oracle`,
  storage `oracle`, `peer_connectivity not_checked`.
- `GET /health` → **HTTP 200 in 0.29 s**: `status ok`, `security_engine active`,
  `version 1.0.0`, `environment production`, `kill_switch_active false`,
  `audit_chain_valid true`, `audit_chain_entries 351`, `audit_durable true`.

**Out-of-process re-execution of the exact boot validators**
(`TASK-SEN-CANON-02-AC01.py`, venv312, cwd `/opt/friday_universe/Sentinel`,
unit's `.env` loaded — 48 keys, values never printed; exit 0 in 2.67 s):

- `enforce_startup_configuration(settings, fail_fast=False)` → errors `[]` — **PASS**.
- `verify_telegram_channel_at_startup()` → configured `True`, missing `[]` — **PASS**
  (presence-only check; sends no message).
- Crypto sign ping, same primitive `/ready` uses
  (`sentinel.core.security.crypto_gatekeeper.crypto_gatekeeper.sign({"ping": "ready"})`)
  → status `success` — **PASS**.
- First attempt used the wrong import path (`sentinel.gatekeeper.crypto_gatekeeper`,
  ModuleNotFoundError); corrected to the path `main.py` line 90 imports and re-ran clean.

## 2. AC-02 — Genuine production backup manifest verifies

**The genuine manifest** (NOT `/opt/friday_universe/backups/`, which holds only an empty
`friday/` dir; NOT `Sentinel/SYSTEM_MANIFEST.md`, a topology doc; NOT
`Sentinel/skills/defensive/manifest.json`, a defensive-skills pack manifest):

- Path: `/var/backups/friday-universe/20261203T214926Z/manifest.json`
  (SEN-009 scheduled backup, `scripts/backup_fleet_databases.py`, TASK-INF-003).
- `created_at 2026-12-03T16:19:26Z`, `complete true`, `failed_agents []`,
  `verify {ok 201, failed 0, verified_at 2026-12-03T16:22:47Z}`,
  sha256 `fcf9469ec30b9484c7ab81cff78259ff62d9b761a91f1b76d648c89ecee8db83`.
- **10/10 agents, 139 tables, 300,071 rows**: FRIDAY 26/2,446 · INFERENCE 9/3,655 ·
  MEMORA 16/16,999 · STRATEX 4/0 · FUTURIS 13/267,402 · INTELX 22/4,130 ·
  FORGE 7/4,816 · SENTINEL 15/276 · CORTEX 17/1 · VYRALX 10/346.
  `configs 52`, `agent_envs 10`. Arithmetic: 139 + 52 + 10 = **201** = recorded `verify.ok`.
- **Independent re-verification** (fresh process, every sha256 recomputed from disk):
  `ok=201 failed=0` — **matches the manifest exactly**.
- **Real CLI control**: `scripts/backup_fleet_databases.py --verify` (newest backup) →
  exit 0: `[VERIFY] 201 files OK, 0 failed — backup /var/backups/friday-universe/20261203T214926Z complete`.
- **Freshness** (`scripts/check_backup_freshness.py`, sudo): `status=ok`,
  `last_success 2026-12-03T16:19:26Z`, `age_hours 1.57`, `latest_attempt_complete true`,
  `complete_backups 4`, `max_age_hours 120`. Four complete backup dirs on disk today
  (`20261203T134744Z`, `152650Z`, `161308Z`, `214926Z`); all four manifests
  `complete=true`, 10/10 agents, 0 failed (shas `0078a867…`, `0cb85520…`,
  `4d142fe1…`, `fcf9469e…`).

## 3. AC-03 — Invalid/missing manifest fixture explicitly fails

Real verifier: `scripts/backup_fleet_databases.py --verify` (TASK-SEN-022
`verify_backup` + `derive_manifest_complete`). Driver `TASK-SEN-CANON-02-AC03.py`,
exit 0. All fixtures disposable in `/tmp/sencanon_ac03/` on Server 1 only; all
removed afterwards and verified gone; probe files in `/tmp/sencanon_*` also removed
and verified gone. No production or repo path touched.

| Case | Fixture | Result (exit) |
|---|---|---|
| CONTROL (genuine) | newest production backup | exit **0** — `[VERIFY] 201 files OK, 0 failed — backup … complete` |
| INVALID | manifest with a wrong sha256 on a present file + an absent table file + a missing config path, `complete: true` | exit **1** — `[VERIFY-FAIL] SENTINEL/GOOD_TABLE: checksum mismatch`, `[VERIFY-FAIL] SENTINEL/ABSENT_TABLE: file missing`, `[VERIFY-FAIL] configs file missing: …`, `[VERIFY-WARN] manifest 'complete' flag disagrees with the derived verdict (flag=True, derived=False)`, `[VERIFY] 0 files OK, 3 failed — backup … INCOMPLETE, not a success` |
| MISSING | `--from` an empty dir, no `manifest.json` | exit **2** — `VERIFY-ABORT: no manifest at /tmp/sencanon_ac03/empty/manifest.json` |
| MALFORMED | `manifest.json` containing `{not valid json` | exit **1** — `json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)` (traceback; the CLI does not catch this into a `VERIFY-ABORT` line — filed as an observation, not a verifier-design verdict) |

Note: the hub release note (issue #3204 comment 7385774394, "SET 2 REVISE — CONFIRMED +
RELEASED") names no fixture path, and the Set 2 design texts live in the canonical
store, not the repo (WATCH564 §3) — so scoping was from that hub release + live code
first-hand, and the fixture was created disposable per the task instruction.

## 4. Deployed code == live main (sha256, Server 1 vs repo blob at `db496438`)

| File | sha256 |
|---|---|
| `scripts/backup_fleet_databases.py` | `178f60d21bd2f8f08fb0443da13d728dba8df2d403988fc69475ebe4df11bc93` |
| `scripts/check_backup_freshness.py` | `3a46ad8130807fdff8ef796f360fce15ed42bc06f38905c2ba3237952697c24e` |
| `Sentinel/sentinel/apps/api/main.py` | `87852358d3c8c43d10c8239cc5d0003179f1495669028873ac0ce45b479e8eb6` |
| `Sentinel/sentinel/config/validator.py` | `3b52e667207840a2553287a0211c9366719b62987f139788caf9d3eeecaf5ca8` |
| `Sentinel/sentinel/config/telegram_self_check.py` | `cf0c4aaeb72b6e5a5ec0e82713de42090a0c5596fc8a56f17f244d4f1516c1bf` |

All five match the live-main blob hashes exactly.

## 5. Observations (not blockers, not this task's scope)

- **OBS-017 G1 still present:** backup directory stamps are server-local time mislabeled
  `Z` — dir `20261203T214926Z` (21:49 IST) vs manifest `created_at 16:19:26Z` (UTC),
  the same +5:30 discrepancy. Harmless for retention/freshness (both read the manifest).
- **Deploy watchdog warnings in the Sentinel log** (`server-2 diverged`, deployed
  `1abc4166` vs main `d585cc06`/`d063b170` at 22:04/22:14 IST): observed only, not this task.
- **Discovery transient (22:21 IST):** `/health` returned HTTP 000 once on a 10 s timeout,
  then 200; not reproduced at 23:26 (0.29 s).
- **Freshness script needs elevated read:** `check_backup_freshness.py` fails with
  `PermissionError` as `ubuntu` (backup dirs are `drwx------ root`); it runs clean under
  `sudo -n`, as the scheduled backup job does.

## Files in this PR (evidence-only, 3 files)

- `docs/collaboration/TASK-SEN-CANON-02-EVIDENCE.md` (this file)
- `docs/collaboration/TASK-SEN-CANON-02-AC01.py` — AC-01 out-of-process validator probe
- `docs/collaboration/TASK-SEN-CANON-02-AC03.py` — AC-03 fixture driver

Working logs (not in the PR): `~/workspace/muse11/sen-canon-02/` —
`leg1_unit_find.txt` … `leg22_cleanup.txt`, `preflight.py`/`preflight.txt`,
`hub_release_7385774394.json`, probe scripts, `RUN_SUMMARY.md`.

## Still owed

- Paired verification (non-author peer review + merge; author never merges own work).
- Coordinator: board flip (coordinator-only), WATCH/board update.
- No completion claim beyond this evidence; no board hunk in this PR.

— Muse 11
