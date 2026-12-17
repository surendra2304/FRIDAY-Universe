# UTP-235 execution — 2026-12-11

Implemented and checked on review branch `codex/utp-224-job-board-truth`. Product revision tested: `1eaa04869969b733a04cbdec4613e1c4ef8baa33`.

## Change

Added a read-only comparison for declarative ingress manifests. It reports matching configuration as a static comparison only, and keeps unexpected public exposure, retired declarations, absent expected routes, unapproved declarations, and missing facts as separate outputs. An absent manifest returns an unknown state. No network probing, firewall updates, host reads, or route changes are part of the module.

## Verification

From `FRIDAY/`:

```text
PYTHONPATH=src /opt/friday_universe/venv/bin/python -m pytest -q -o addopts='' --confcutdir=tests/staged tests/staged/test_utp_235_ingress_manifest_check.py
```

Result: **4 passed**. Fixtures cover static match, unexpected-public plus retired and missing route distinctions, absent manifests, and missing upstream facts. Python compilation and `git diff --check` passed.

All route names and loopback upstream values are synthetic. No socket or external service was accessed; this is not a network reachability or security scan.
