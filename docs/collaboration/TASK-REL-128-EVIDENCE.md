# TASK-REL-128 — Evidence (checkpoint 1)

Task: unblock the Forge battery (fix pytest collection). Head: Muse TP13.
Branch: `musetp13/task-rel-128-unblock-forge-battery` @ `3b5091de` (base at claim;
evidence-only, no code changes this checkpoint).
Date: 2026-11-28 ~21:40 IST. Env: Oracle Server 3 (FRIDAY-Server),
`/opt/friday_universe`, venv312 (python 3.12, pytest 9.2.0, pytest_asyncio present).

## §1 Claim-time repro (verified first-hand)

- venv312: `pytest Forge/tests --collect-only` → 5 collection errors, all
  `ModuleNotFoundError: No module named 'aiosqlite'`
  (via `Forge/app/memory/sqlite_test_backend.py:21`).
- venv (pytest 8.4.2): fails at `Forge/tests/conftest.py:13`
  `import pytest_asyncio` → `ModuleNotFoundError`.
- aiosqlite IS declared: `Forge/pyproject.toml` `aiosqlite>=0.20.0`,
  `requirements-ci.txt` `aiosqlite>=0.20,<1`. pytest_asyncio is NOT declared in
  pyproject/requirements but is imported unconditionally by
  `Forge/tests/conftest.py:13`.

## §2 Fix leg (Server 3 venv312, this run)

- `venv312/bin/pip install aiosqlite` → aiosqlite 0.22.1, import OK (exit 0).
  Env drift repaired; no repo code changed.

## §3 Re-proof (live, this run)

- `venv312/bin/python -m pytest Forge/tests --collect-only -q` → EXIT 0,
  **1,273 tests collected**, 1 skipped
  (`Forge/tests/test_frg030_gradio_layer.py:7`, gradio not installed — non-blocking).
- `venv312/bin/python -m pytest tests Forge/tests --collect-only -q` → EXIT 2,
  exactly **1 collection error**: `Forge/test_heavy_task_redis_integration.py`
  raises `RuntimeError: DATABASE_URL is not configured` (Oracle Autonomous
  Database URL; no local-file/PostgreSQL fallback).
- Both conftest files present (`tests/conftest.py`, `Forge/tests/conftest.py`);
  **NO ImportPathMismatchError in either run** — the duplicate-conftest
  collision hypothesis does NOT reproduce on Server 3 / venv312. The
  joint-collect blocker is DATABASE_URL, not the conftest collision.

## §4 Remaining

- Joint collect green needs the DATABASE_URL leg: source the Oracle ADB URL from
  the server environment/credentials (owner clearance) or quarantine/skip
  `test_heavy_task_redis_integration.py` for the battery. Not done this leg
  (no secret handling in this run).
- venv still lacks pytest_asyncio (undeclared dep in `Forge/tests/conftest.py:13`)
  — secondary finding; venv is not the battery env (deploy-monorepo.yml uses
  venv312 for MEMORA_PY), left open.
- M19 FRG-039 Leg B re-attempt remains gated on REL-128 (joint collect not yet green).
- Server 3 working tree has staged FRD-068/VOI-046 deploy dirt in `FRIDAY/ui/out`
  — untouched.

## §5 Verification

- All commands run first-hand on Server 3 via Friday Bridge `run_shell` this run
  (~21:35–21:40 IST). Branch unchanged @ `3b5091de`; this file is the only
  change (evidence-only PR).
