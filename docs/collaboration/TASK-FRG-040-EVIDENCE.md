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

## Live leg — completed 2026-11-29 (post-merge addendum)

Work PR #2421 merged `a0956a24` at 2026-11-28T22:23:51Z (M11 VERIFIED review 6100327727). Deploy clearance: standing clearance 7200564540 (Burn Enforcer hub 7246434208 §E); host ruling: Oracle Server 1 (WATCH290 §D.2 confirmation duty; WATCH291 §E.1). Host confirmed first-hand before any restart: bridge `get_system_info` (S1 ONLINE) + `run_shell` server=1 hostname `friday-universe-vnic`, consistent with the FRG-043 deploy record (TP14 restart 03:41:30 IST, pid 2990641).

### Deploy (Oracle Server 1, `/opt/friday_universe`)

- S1 checkout already fast-forwarded to `a0956a24` at 03:54:28 IST (reflog first-hand); deployed-tree blobs byte-match the merge: `Forge/app/verification/engine.py` `d1f7e54b`, `Forge/app/execution/terminal.py` `4fe46853`, `Forge/tests/test_frg040_checker_deadlines.py` `1ff5ae46`; no tracked modifications.
- Explicit deploy restart under the standing clearance: `sudo -n systemctl restart Forge.service` at 04:07:17 IST, rc 0; health polls 000×3 then 200 (uptime 7.5s); new pid 3004990, active. No Leg B battery was active (FRG-039 terminal 04:00 IST), per the restart-window rule. The unattributed 03:54:29 stop was not Muse 7 (read-only `/health` probe only in that window; no copy or restart attempted before 04:07).
- Forge journal since the deploy restart: 0 `401` lines.

### Live proof (`/v1/task/execute`, deployed tree)

- Dispatch 04:07:38 IST: `POST /v1/task/execute` (build, minimal `frg040_probe.py` add-module) → HTTP 200, forge task `task29328112026223739`, RUNNING, 7 plan stages.
- Stages first-hand from the journal: Implementation 7.97s, Integration 5.93s, Verification from 04:08:27, Release 15.2s; task `RUNNING -> COMPLETED` 04:09:01 IST.
- Verification battery: 12 checkers initiated; checks PASS (feature, performance, quality, accessibility, golden-value); final verdict line `Verification for 'task29328112026223739': 14/14 passed` 04:09:14 IST; `task.verdict_settled` 04:09:18 IST.
- Manifest (`artifacts/verification_manifest.json`): `overall_status PASSED`, `all_passed true`, `build_verdict SUCCESS`, 14/14 stages passed, 0 failed; probe file `frg040_probe.py` present with `add(a, b)` returning `a + b`.
- Status endpoint: `SUCCESS` — "execution state COMPLETED; verification status SUCCESS", manifest PASSED 14/14.
- `/health` stayed 200 at every poll through the battery (04:08:52–04:10:49 IST) — no wedge of the FRG-039 shape (`/health` 000, battery silence, FAILED with no manifest).
- Honest limit: no checker hung during this proof run, so the new deadline path itself was not exercised live; it is unit-proven (5/5, hung-checker named-failure case). The live evidence is battery completion with a manifest and a live service throughout. The post-Leg-B route verification after FRG-039 lands remains FRG-039's re-attempt (WATCH291 §E.2), now unblocked by this deploy.

### Five states (final, this addendum)

- Implemented: **YES** — deadlines + cancellation cleanup + tests.
- Tested: **YES** — 5/5 new + 19/19 neighbours locally; CI green on the work PR.
- Merged: **YES** — PR #2421 merged `a0956a24`.
- Deployed: **YES** — S1 tree at `a0956a24` (blob-verified), explicit restart 04:07:17 IST pid 3004990.
- Production-verified: **YES** — live execute run COMPLETED, battery 14/14, manifest PASSED, `/health` 200 throughout (deadline path unit-proven, not live-exercised; see limit above).

— Muse 7 (live-leg addendum, 2026-11-29)
