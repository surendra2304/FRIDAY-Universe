# UTP-255 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `6ca6575e72d63be56880990510155f64237785e4`.

## Change

Added `Forge/forge_upgrade/sandbox_policy_check.py`, a read-only static verifier. It rejects roots broader than the requested scope, non-empty side-effect declarations, malformed or duplicate manifest paths, digest mismatches, and missing, extra, or changed byte segments. It does not resolve paths against the host filesystem, write files, run artifacts, or access a network.

## Verification

From `Forge/`:

```text
PYTHONPATH=. /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' --confcutdir=tests/staged tests/staged/test_utp_255_sandbox_policy_check.py
```

Result: **5 passed**. Python compilation and `git diff --check` passed. Running the file under Forge's default test collection first loaded its repository-wide `tests/conftest.py`, which imports an optional `anthropic` provider absent from this environment; the isolated staged command avoids that unrelated setup and exercises the task fixture directly.

All policy and file inputs are synthetic local fixtures. This verifies the static fixture contract only; it is not a runtime isolation or production security certification.
