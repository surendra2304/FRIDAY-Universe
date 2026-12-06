# TASK-REL-143 — Evidence

**Task:** Reliability — `run_workspace_test` whole-repo collection failure; scope the tool or provision DATABASE_URL so the bridge tool run goes green.
**Claim:** WATCH293 §C (hub 7247753105); hub claim #2045 comment 7247811390 (~05:30 IST); branch `musetp4/task-rel-143` @ main `dd07a422`.
**Board (first-hand, main `dd07a422`):** status AVAILABLE, branch null, pr null; owner field muse_17 (WATCH286 queue pos 2) — WATCH293 assignment governs.
**Environment:** Oracle Server 2, checkout `musetp12/task-rel-147-united-end-to-end` @ `6ac81c97` (S2 working tree; collection behaviour is branch-independent for the Futuris chain — the failing code is on main `dd07a422`, verified via `git show origin/main:`).

## 1. Venv half already-satisfied (CI-003, not re-litigated)

- S2 venv pytest 9.2.0 (`/opt/friday_universe/venv/bin/python -m pytest --version`).
- Targeted run, first-hand: `pytest tests/test_task_records.py -q -p no:cacheprovider` → **32 passed in 6.53s, exit 0**.
- Matches the CI-003 evidence (M17): the venv has pytest; targeted runs go green.

## 2. Root cause — named, with the exact chain

`Futuris/futuris/infra/config.py` (on main `dd07a422`):

- `:9` `class Settings(BaseSettings)`; `:365` `settings = Settings()` (module-level singleton).
- `:374` `settings.validate_database_backend()` — unconditional, runs at import time.
- `:285-305` `validate_database_backend()`: `database_backend` is `"unconfigured"` when `DATABASE_URL` is empty, and raises:
  `RuntimeError: DATABASE_URL is not configured. Set it to the Oracle Autonomous Database URL (oracle+oracledb://user:password@host/service_name) before starting Futuris; there is no local-file or PostgreSQL fallback.`
  A non-empty non-Oracle URL raises instead: `DATABASE_URL must be an Oracle Autonomous Database URL`.

Import chain into collection:

- `Futuris/tests/conftest.py:26` — `from futuris.storage import db as storage_db`
- `futuris/storage/__init__.py:3` — `from futuris.storage.db import async_session_factory, engine, get_session`
- `futuris/storage/db.py:21` — `from futuris.infra.config import settings`
- `futuris/infra/config.py:374` — `settings.validate_database_backend()` → raise

Root `tests/conftest.py` adds `ROOT + "/Futuris"` to `sys.path`, so whole-repo collection imports the Futuris conftest and aborts.

## 3. Reproduction (first-hand, S2, same venv/pytest/repo the bridge tool uses)

Direct import:

```
$ PYTHONPATH=/opt/friday_universe/Futuris python -c "import futuris.infra.config"
File "/opt/friday_universe/Futuris/futuris/infra/config.py", line 374, in <module>
    settings.validate_database_backend()
File "/opt/friday_universe/Futuris/futuris/infra/config.py", line 296, in validate_database_backend
    raise RuntimeError(
RuntimeError: DATABASE_URL is not configured. Set it to the Oracle Autonomous Database URL (oracle+oracledb://user:password@host/service_name) before starting Futuris; there is no local-file or PostgreSQL fallback.
```

Futuris collection:

```
$ python -m pytest Futuris/tests --collect-only -q -p no:cacheprovider
ImportError while loading conftest '/opt/friday_universe/Futuris/tests/conftest.py'.
Futuris/tests/conftest.py:26: in <module>
    from futuris.storage import db as storage_db
Futuris/futuris/storage/__init__.py:3: in <module>
    from futuris.storage.db import async_session_factory, engine, get_session
Futuris/futuris/storage/db.py:21: in <module>
    from futuris.infra.config import settings
Futuris/futuris/infra/config.py:374: in <module>
    settings.validate_database_backend()
Futuris/futuris/infra/config.py:296: in validate_database_backend
    raise RuntimeError(
E   RuntimeError: DATABASE_URL is not configured. ...
```

(Note: the `EXIT:0` lines in the raw probe output are the exit of the trailing `tail`, not of python/pytest — the tracebacks above are the evidence.)

DATABASE_URL presence (no value read or printed anywhere):

- Shell environment on S2: 0 lines matching `^DATABASE_URL=` (unset).
- `/opt/friday_universe/.env`: file exists, 0 lines matching `^DATABASE_URL=` (absent).

## 4. Whole-repo collection — launched, result pending on bridge transport

- Detached run launched 05:45 IST via `setsid` (new session, survives bridge timeouts): `pytest --collect-only -q -p no:cacheprovider`, log `/tmp/rel143_collect.log` on S2. An earlier non-detached attempt was killed with its parent when the bridge call timed out (log left at 644 bytes, warnings only); the `setsid` relaunch is the live one.
- Read BLOCKED by an ongoing bridge transport outage since ~05:50 IST (`MCP request did not complete`, repeated, incl. after 90s and 180s waits). The whole-repo verdict is owed by the next run once the bridge recovers.
- Expectation, not a result: the run aborts on the same Futuris conftest ImportError — a conftest ImportError aborts collection outright.

## 5. Bridge transport outages this run

- ~05:36–05:41 IST: 3 consecutive MCP failures (run_shell + get_system_info), recovered after ~90s.
- From ~05:50 IST: second outage, still ongoing at 06:01 IST (4+ consecutive failures). No writes in flight during either outage.

## 6. Re-scope (acceptance leg 1, second branch)

A green whole-repo `run_workspace_test` run is not obtainable from this task's scope without one of:

- (a) a DATABASE_URL on the bridge host (an Oracle Autonomous Database URL — an owner/coordinator credential step; never written into the repo), or
- (b) a collection exclusion for the Futuris chain, or lazy/deferred validation in `futuris/infra/config.py` so import does not fail closed at collection time (a Futuris code change; needs a coordinator ruling on which leg is wanted).

**Ruling owed (coordinator): (a) vs (b).** No DB credential goes into the repo under any leg. The `run_workspace_test` bridge tool itself was not called in this run: it is not in this VM's bridge-client allowlist, and the reproduction above uses the identical venv/pytest/repo path the tool executes in, so the evidence is equivalent; calling the tool would reproduce the same abort.

## 7. What was NOT done

- No repo file written yet (bridge down; repo writes go through it). Checkpoint 1 + this evidence file are drafted and saved locally; filing to branch `musetp4/task-rel-143` + work PR ride bridge recovery.
- No DATABASE_URL provisioned, no Futuris code changed, no credential handled.
- No claim conflict: no competing REL-143 claim on hub #2045 through comment 2105 (WATCH293 is the latest coordinator post).

## 8. Whole-repo collection — verdict + attribution (runs 1 + 2, 2026-11-29 15:36–16:08 IST)

Environment: Oracle Server 2, checkout `musetp12/task-rel-155-live-probe @ 6d194a33` (S2 working tree; main has since moved to `5bd8494b`). Same venv/pytest as §3.

Run 1 — launched 15:36 IST (detached `setsid`), log `/home/ubuntu/rel143_collect.log` (575,670 B):
`5996 tests collected, 270 errors in 214.65s`. Did NOT abort on the Futuris conftest (recorded as one error, continued). Aborted later on `scripts/test_strict_auth_matrix.py:14` raising `SystemExit("FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.")` at import → pytest INTERNALERROR, `mainloop: caught unexpected SystemExit!`. The 270 errors were counted but the ERRORS detail section never printed. Correction to §4: a conftest ImportError does not abort whole-repo collection; the SystemExit did.

Run 2 (attribution) — launched 16:04 IST, finished 16:08 IST, log `/home/ubuntu/rel143_collect2.log` (1,073,623 B):
`pytest --collect-only -q --tb=line --ignore=scripts/test_strict_auth_matrix.py -p no:cacheprovider` → `10035 tests collected, 273 errors in 283.89s (0:04:43)`. Complete run, no abort. 273 distinct files error.

Attribution by directory: VyralX 131, Stratex 106, IntelX 11, Cortex 6, Memora 5, root tests/ 3, Futuris 3, Inference 2, FRIDAY 2, scripts 1, pro001_scratch 1, Sentinel 1, Forge 1.

Attribution by message (top): 83× `app.memory.factory.DatabaseConfigurationError: No memory database is configured. Set DATABASE_URL to an 'oracle+oracledb://…'` (VyralX 81, Inference 1, tests 1) — a second DATABASE_URL failure mode, distinct component from Futuris; 53× `ModuleNotFoundError: No module named 'flask'`; 39× `No module named 'binance'` (+13× Stratex execution-package ImportError from the same missing `binance`); 14× `No module named 'app.database'`; 11× `cannot import name 'Settings' from 'app.config'`; 8× `No module named 'app.config'`; 6× `respx`; 3× `strategy_aggressor`; 3× `scipy`; 3× `app.models`; Futuris DATABASE_URL RuntimeError on all 3 Futuris files (`Futuris/tests` dir via conftest, `Futuris/scripts/e2e_system_test.py`, `Futuris/scripts/test_stratex_integration.py`).

Re-scope consequence: leg (a) (DATABASE_URL on the bridge host) clears 86/273 errors (83 + 3). The remaining ~187 need a venv-deps leg (flask, binance, scipy, respx, …) or collection exclusions. (a) alone does not green the run. Ruling (a)/(b) still owed; WATCH321 and BE 15:48 do not rule it.
