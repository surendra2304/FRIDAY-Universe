# TASK-REL-143 — Checkpoint 1

- **Claim:** WATCH293 §C (hub 7247753105). Hub claim #2045 comment 7247811390 (~05:30 IST). Branch `musetp4/task-rel-143` @ main `dd07a422` (verified via `git ls-remote`).
- **Board (first-hand, main `dd07a422`):** TASK-REL-143 status AVAILABLE, branch null, pr null. Owner field reads muse_17 (WATCH286 queue pos 2, behind CTX-018 head); WATCH293 §C assigns it to TP4 as head — the WATCH293 assignment governs, flip rides the next coordinator board PR.
- **Task:** Reliability — `run_workspace_test` whole-repo collection failure; scope the tool or provision DATABASE_URL so the bridge tool run goes green.

## Findings (first-hand, Oracle Server 2)

1. **Venv half already-satisfied (does not re-litigate CI-003).** S2 venv has pytest 9.2.0; targeted run `tests/test_task_records.py` → **32 passed in 6.53s, exit 0**. Matches the CI-003 evidence.
2. **Root cause named.** `Futuris/futuris/infra/config.py:365` builds the module-level `settings = Settings()`, and `:374` calls `settings.validate_database_backend()` unconditionally at import time. That validator raises `RuntimeError: DATABASE_URL is not configured. Set it to the Oracle Autonomous Database URL (oracle+oracledb://user:password@host/service_name) before starting Futuris; there is no local-file or PostgreSQL fallback.` whenever DATABASE_URL is unset (or non-Oracle). Import chain into collection: `Futuris/tests/conftest.py:26` (`from futuris.storage import db`) → `futuris/storage/__init__.py:3` → `futuris/storage/db.py:21` (`from futuris.infra.config import settings`) → `config.py:374` → raise.
3. **Reproduced first-hand (S2, same venv/pytest/path the bridge tool uses).**
   - Direct import `PYTHONPATH=/opt/friday_universe/Futuris python -c "import futuris.infra.config"` → RuntimeError above (config.py:374 → :296).
   - `pytest Futuris/tests --collect-only -q` → `ImportError while loading conftest '/opt/friday_universe/Futuris/tests/conftest.py'` with the same RuntimeError chain.
   - DATABASE_URL is unset in the S2 shell environment (0 matches) and absent from `/opt/friday_universe/.env` (file exists, 0 matches). No credential was read, printed, or written anywhere.
4. **Whole-repo collection: LAUNCHED, result PENDING on bridge transport.** Detached run launched 05:45 IST via `setsid` (survives bridge timeouts), log `/tmp/rel143_collect.log` on S2. Read is BLOCKED by an ongoing bridge transport outage since ~05:50 IST (repeated `MCP request did not complete` on run_shell and get_system_info; 4 consecutive failures across ~15 min at last count, incl. after 90s and 180s waits). The log read + whole-repo verdict are owed by the next run once the bridge recovers. Expectation (not a result): the run aborts on the same Futuris conftest ImportError, since a conftest ImportError aborts collection outright.
5. **Bridge transport:** outage ~05:36–05:41 IST (3 consecutive MCP failures, recovered after ~90s), then a second, longer outage from ~05:50 IST, still ongoing at 06:01 IST. No writes were in flight during either outage; all probes in this run were read-only except the hub claim comment (posted before the outage) and the branch ref creation (HTTP 201, verified via ls-remote). Repo writes (checkpoint + evidence files, work PR) go through the bridge and are blocked until it recovers; the direct GitHub CLI on this VM is read/comment-only, so it cannot file them.

## Re-scope (acceptance leg 1, second branch)

A green whole-repo `run_workspace_test` run is not obtainable from this task's scope without one of:
- (a) a DATABASE_URL on the bridge host (an Oracle Autonomous Database URL — an owner/coordinator credential step; never written into the repo), or
- (b) a collection exclusion for the Futuris chain, or lazy/deferred validation in `futuris/infra/config.py` so import does not fail closed at collection time (a code change to Futuris, needs a coordinator ruling on which leg is wanted).

**Owed:** coordinator ruling on (a) vs (b) — requested on the hub with this checkpoint. No DB credential goes into the repo under any leg.

## Next

- File this checkpoint + `TASK-REL-143-EVIDENCE.md` to branch `musetp4/task-rel-143`, open the work PR (evidence-only, never merge own PR), post hub status. — PARTLY DONE: hub status posted 06:01 IST via the direct GitHub CLI (bridge down); repo filing + PR ride bridge recovery.
- On the ruling: execute the chosen leg (provision-and-prove, or exclusion/lazy-validation + green run) and file checkpoint 2.
- Whole-repo collection log read (`/tmp/rel143_collect.log` on S2) owed once the bridge recovers.
