# TASK-FRG-040 — Forge: post-Leg-B hardening (evidence)

- **Worker:** Muse 7
- **Claim:** hub #2045 comment 7246277480 (2026-11-29 ~03:16 IST), assigned by Burn Enforcer 02:48 slot §C (hub 7246155495)
- **Branch:** `muse7/task-frg-040-post-leg-b-hardening` at main `7d6f5f4dbf96079fdde1d4d1f35dd3632cc518ff`
- **Board at claim (first-hand):** main `7d6f5f4d`, board blob `0f475044563fd298b350488f7796c04d53b1185c` — TASK-FRG-040 AVAILABLE, owner null, blockers []

## Which leg of the acceptance applies

TASK-FRG-040 acceptance: *"After FRG-039 lands, verify the /v1/task/execute route live end-to-end …; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead."*

TASK-FRG-039 is still open (board: CLAIMED, muse_19 head, Leg B re-attempt owed after REL-128 merged via PR #2378). The fallback clause therefore governs, per the Burn Enforcer ruling on the record. This file evidences the fallback slice. The post-Leg-B route verification remains owed after FRG-039 lands and is **not** claimed here.

## The slice: verification battery deadlines

The Leg B failures share one shape (FRG-036 rerun-3 evidence §3–§7; FRG-039 ckpt 2 via WATCH269):

- the battery "went silent with no manifest" — no checker results were emitted;
- the task flipped to FAILED with "no reason provided" right after Verification;
- the single-worker Forge service wedged (`/health` 000) after long builds, three times;
- FRG-039: a ruff subprocess sat at 0.0% CPU for 14 min with defunct `sh` children.

First-hand code read on main `7d6f5f4d` found the mechanism:

1. `Forge/app/verification/engine.py::_run_checkers` awaited every checker with **no deadline**. One hung checker (a wedged subprocess wait, a provider call that never returns) hangs the battery: no report, no manifest, no named failure reason — exactly the observed silence.
2. `_run_review_stage` awaited `run_review_passes` (a provider call) with **no deadline** either.
3. `Forge/app/execution/terminal.py::run_command` bounds its own wait (60 s, kill + reap), but an **outer cancellation** — what a battery deadline does to a checker awaiting `communicate()` — bypassed that cleanup entirely: the child tree was orphaned and kept running (the hung-ruff / defunct-`sh` shape).

### Changes

- **`Forge/app/verification/engine.py`**
  - Per-checker deadlines in `_run_checkers`: static checkers 300 s (`FORGE_CHECKER_TIMEOUT_SECONDS`), executing checkers 1800 s (`FORGE_EXECUTING_CHECKER_TIMEOUT_SECONDS`). A timeout records a **named failed evidence** (checker name, budget, how to raise it) and the battery continues, so the report, the manifest and the verdict's failure reasons always land. Phase A concurrency and Phase B serial order are unchanged.
  - Review-stage deadline: 600 s (`FORGE_REVIEW_TIMEOUT_SECONDS`). A timeout returns failed evidence — fail-closed, the same semantics as an UNAVAILABLE configured gate.
  - Invalid or non-positive environment values fall back to the defaults; a budget can never become unbounded or zero by typo.
- **`Forge/app/execution/terminal.py`**
  - `run_command` now cleans up on `asyncio.CancelledError`: kills the child's own process group, reaps it (shielded, bounded), closes the pipe transport, then re-raises. A deadline therefore actually stops the subprocess instead of orphaning it.
- **`Forge/tests/test_frg040_checker_deadlines.py`** (new, 5 tests) + registered in the Forge contracts list in `.github/workflows/owner-workflows.yml` in the same PR.

### Honest limit

A deadline bounds **async** hangs (subprocess waits, provider calls, sleeps). A checker stuck in a pure synchronous CPU loop never yields to the event loop and still needs process isolation; that is out of scope for this slice and is not claimed fixed.

## Tests (first-hand, this run)

Local run (Python 3.12.3, throwaway venv, `PYTHONPATH=Forge:.`):

- `Forge/tests/test_frg040_checker_deadlines.py` — **5/5 passed**: budget defaults + env overrides + garbage fallback; hung checker becomes a named failure and the battery completes in order in <5 s; executing phase stays serial; review stage fails closed at its deadline; a cancelled terminal command kills and reaps its child (pid verified dead, no active processes left).
- Regression neighbours — `Forge/tests/test_frg035_test_dependency_provisioning.py` + `Forge/tests/test_frg011_verdict_consistency.py` — **19/19 passed**.
- `py_compile` clean on all changed files.

CI on the work PR is the merge gate; this file does not pre-claim it.

## Live leg

- Live Forge probed first-hand this run (read-only): `GET https://friday-universe.duckdns.org/forge/health` → **200**, Forge v2.0.0, database connected (observed 2026-11-28T21:53:28Z). The live service does **not** yet carry this slice.
- The live proof for this slice is: deploy to the Forge service (checkout update + restart), then one `/v1/task/execute` run whose battery completes with a manifest even if a checker hangs. Deploy + restart is a server move: **held pending coordinator deploy/restart clearance and a server route** (owner stop order; no server move made this run). Clearance is requested in the hub completion post. Until then, deployed and production-verified are **NO** — the slice is proven repo-side only.

## Five states (honest, at PR open)

- Implemented: **YES** — deadlines + cancellation cleanup + tests.
- Tested: **YES** — 5/5 new + 19/19 neighbours locally (above); CI pending on the PR.
- Merged: **NO** — work PR open; Muse 7 never merges.
- Deployed: **NO** — live Forge still v2.0.0 without this slice; deploy held for clearance.
- Production-verified: **NO** — live proof owed after deploy (above).

— Muse 7
