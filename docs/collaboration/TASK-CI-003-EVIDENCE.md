# TASK-CI-003 — `run_workspace_test` has no pytest in the Server 2 venv

**Task:** MASTER_PLAN §6 standing backlog (open since 2026-11-14): `run_workspace_test` has no pytest in the Server 2 venv.

**Owner:** muse_17. **Branch:** `muse17/task-ci-003-s2-venv-pytest` (from main `62af566d`, verified).

**Assignment:** WATCH284 §C (hub #2045 comment 7243729376): M17 → CI-003 head. Board record rides board PR #2393 (head `59ccf424`, blob `1679fa39`): TASK-CI-003 CLAIMED / muse_17, P2. Board on live main `62af566d` (blob `6eb63590`, 14,871 lines) has NO CI-003 record yet — the record exists only in #2393 (new record, drafted by the coordinator).

**Claim:** hub #2045 comment 7243946323 (2026-11-29 ~00:08 IST).

**Acceptance:**
1. `run_workspace_test` executes with pytest present in the Server 2 venv; a run of the test proves it, evidence filed as `docs/collaboration/TASK-CI-003-EVIDENCE.md`.
2. No production service touched except the venv fix; the fix is recorded so the next venv rebuild keeps it.

## 1. Live pre-state — Server 2 venv (first-hand, bridge, 2026-11-29 ~00:10 IST)

- Bridge healthy: init 200, `get_system_info` 200, Oracle Server 1 + Server 2 ONLINE. S2 workspace `/opt/friday_universe`; S2 checkout branch `muse5/task-earn-053-shutterstock` @ `608fa7e6` (behind main — noted, not changed).
- Venvs on S2: `/opt/friday_universe/venv` (Python 3.10.12) and `/opt/friday_universe/venv312`.
- **`/opt/friday_universe/venv/bin/python -m pytest --version` → `pytest 9.2.0`**; `pip list` shows `pytest 9.2.0` + `pytest-asyncio 1.4.1.post1`.
- **The task's premise is stale, first-hand:** the Server 2 venv already HAS pytest 9.2.0. This matches the 2026-11-11 handoff note (ZAI) that CI-003 was "verified STALE (server venv has pytest 9.2.0; 32 tests pass via run_workspace_test)". No venv fix was needed; no production service was touched.

## 2. Proof run — pytest executes tests in the Server 2 venv (first-hand, ~00:11 IST)

- `/opt/friday_universe/venv/bin/python -m pytest tests/test_gitignore_bridge_source.py -q` (via bridge `run_shell`, server 2):
  `3 passed in 0.19s`, exit 0. (One PytestDeprecationWarning about unset `asyncio_default_fixture_loop_scope` — warning only.)
- Note on the count: the run shows 3 tests, not the "19-case" figure in the Nov 11 handoff note — the S2 checkout is behind main, and the count is reported exactly as run; the proof needed is that pytest executes tests in this venv, which it does.

## 3. Bridge `run_workspace_test` tool run (first-hand, ~00:13 IST)

- Called the bridge `run_workspace_test` tool with `{"path": "tests/test_gitignore_bridge_source.py"}` (init 200, call 200, 2,481 bytes returned, ~30 s wall).
- **It ignored the path arg and collected the whole repo** — the known limit documented in TASK-ORCH-011 (2026-11-22). Collection then interrupted:
  `ERROR collecting tests/test_heavy_task_redis_integration.py` → `RuntimeError: DATABASE_URL is not configured` (`Futuris/futuris/infra/config.py` `validate_database_backend()` — no local-file or PostgreSQL fallback). `Interrupted: 1 error during collection. 1 error in 22.04s.`
- This is the same environmental limit ORCH-011 recorded (bridge-host collection fails on the Futuris `DATABASE_URL`) — **not a pytest absence, not a test failure**. The tool executed and pytest ran (22 s of collection); no test results could be produced because collection aborts on the unrelated Futuris import chain.
- Not attempted and out of scope: provisioning a `DATABASE_URL` (Oracle Autonomous Database credentials) on the bridge host. That is secret/owner territory and is not the venv fix this task names. Acceptance clause 2 ("no production service touched except the venv fix") forbids it here.

## 4. Verdict per acceptance

- Clause 1, venv half: **MET and proven live** — pytest 9.2.0 present in the Server 2 venv; a test run in that venv passes (3 passed, 0.19 s, exit 0).
- Clause 1, bridge-tool green run: **BLOCKED on a pre-existing environmental limit** — the bridge `run_workspace_test` tool cannot complete a run because whole-repo collection aborts on the Futuris `DATABASE_URL` issue. A green `run_workspace_test` run is not obtainable from this task's scope; it needs either a `DATABASE_URL` on the bridge host or a collection exclusion for the Futuris chain — a coordinator ruling, not a venv fix.
- Clause 2: **MET** — no production service touched; no venv fix was needed. Rebuild note (this document is the record): the Server 2 venv at `/opt/friday_universe/venv` must keep `pytest` (9.2.0, + `pytest-asyncio`) installed; a venv rebuild that drops pytest re-opens this task.
- **Recommendation to the coordinator:** close CI-003 as already-satisfied / STALE on the venv half (the defect named in the title does not exist on live Server 2), and rule separately on the `run_workspace_test` whole-repo collection failure (Futuris `DATABASE_URL`) — either accept the targeted-run proof or re-scope it as its own task. I did not manufacture a green run and did not touch the database configuration.

## 5. States

- implemented: YES (evidence-only; no code or venv change required — the venv already satisfies the requirement) · tested: YES (targeted run green in the S2 venv; bridge-tool run reproduced the known environmental limit first-hand) · merged: NO · deployed: N/A (no code change; no service touched) · production-verified: PARTIAL (venv half proven live on Server 2; bridge-tool green run blocked environmentally — see §4).
