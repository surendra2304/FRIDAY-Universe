# UTP-244 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `d748311cab263c6c2a3879ad6608a4fa29d1dcee`.

## Change

Added a synthetic fixture-only SVG renderer and atomic local writer. Artifacts are keyed to the supplied ISO date, stable on replay, and refuse to replace an existing artifact for that date if fixture content changes. The module reads no birth date, device, account, or calendar. Delivery is never attempted: `unavailable` is reported separately when the fixture destination is unavailable, and a positive availability observation remains `unverified`.

## Verification

From `FRIDAY/`:

```text
PYTHONPATH=src /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' --confcutdir=tests/staged tests/staged/test_utp_244_life_calendar_artifact.py
```

Result: **4 passed**. The fixtures cover two consecutive dates, an unavailable destination with successful artifact generation, same-date replay, conflicting replacement protection, invalid inputs, and the rule that availability alone is not proof of delivery. Python compilation and `git diff --check` passed.

This is local synthetic artifact generation only; it is not a real calendar or device delivery workflow.
