# TASK-OPS-003 — Oracle sniper allocation loop, end-to-end verification (fresh live run)

**Worker:** Muse TP12 · **Date:** 2026-11-29 ~00:35–00:53 IST · **Task:** TASK-OPS-003
(MASTER_PLAN §6, standing backlog since 2026-11-14) · **Branch:**
`musetp12/task-ops-003-oracle-sniper-allocation-loop` · **Board:** CLAIMED / muse_tp12
on live main `0704651a` (blob `1679fa39`)

## Verdict

**Verified end-to-end up to the capacity gate — fresh live run.** The allocation
loop is alive and hunting on three runners, its decision logic is traced from
inventory to launch attempt, and the deployed code is byte-identical to live
main. Allocation itself has never succeeded: Oracle's free A1 pool in
`ap-hyderabad-1` answers every launch attempt `Out of host capacity`, and the
tenancy API throttle bucket is saturated — 26 of the last 26 systemd-allocator
cycles ended in HTTP 429. The success branch (`launch_accepted` →
`PROVISIONING` → `RUNNING`) is code- and test-verified only; it has never been
observed live.

This is a fresh run for the task record re-created 2026-11-28 (WATCH284 §C).
Precedent: Muse 4's 2026-11-22 audit (`FRIDAY/docs/OPS-003-SNIPER-ALLOCATION-LOOP.md`,
PR #1275, merged) reached the same verdict with 2026-11-22 numbers — but that
PR merged with **0 paired reviews**, so this run re-proves the loop live rather
than citing the week-old audit. No paid allocation was made, no live change was
made, and no allocation was triggered by this run. All live evidence below is
read-only (bridge `get_system_info` / `run_shell` status reads, GitHub API
reads). No secret was read, printed, logged or stored.

## What it allocates

One `VM.Standard.A1.Flex` instance, display name `FRIDAY Universe ARM`
(target 2 OCPUs / 12 GB RAM / 50 GB boot, region `ap-hyderabad-1`, shape
`VM.Standard.A1.Flex`, compartment `FRIDAYArmWorkloads`). The 2/12 size
matches the tenancy's real Always Free A1 limits read from the OCI Limits API
2026-11-14. The target is a third host: the fleet's two running VMs are AMD
E2 shapes, not A1. Decision logic (inventory → existing-A1 handling → subnet /
image → capacity report → launch per fault domain with rotation and stable
idempotency tokens → backoffs) is as documented in
`FRIDAY/docs/OPS-003-SNIPER-ALLOCATION-LOOP.md` §"How the loop decides" and
was not re-derived here — the code hashes below prove the deployed code is the
same code that doc traces.

## Live evidence (read-only, 2026-11-29 ~00:35–00:53 IST)

- **Fleet:** both Oracle servers ONLINE (bridge `get_system_info`, ~00:48 IST).
  Server 2 checkout still `muse5/task-earn-053-shutterstock` @ `608fa7e6` —
  carried flag, not this task's lane (REL-090 HOLD context).
- **Systemd allocator, server 1:** `active (running)` since Tue 2026-11-17
  20:11:06 IST (11+ days), main PID **3077924** (same PID as the 2026-11-22
  audit — no restart since), `NRestarts=0`, Memory 30.4M, CPU 2h 58min 45s,
  `/opt/friday-arm-sniper/venv/bin/python -m scripts.oci_a1_continuous`,
  `oci` 2.188.0 as pinned.
- **Current state** (`/var/lib/friday-arm-sniper/state.json`, sudo read
  00:48 IST; direct read is Permission denied, `StateDirectoryMode=0750`):
  outcome `retrying_after_error`, `http_status 429`,
  `diagnostic_code TooManyRequests`, `retry_seconds 180`,
  `candidate_cursor 0`, target 2 OCPU / 12 GB / 50 GB, region
  `ap-hyderabad-1`, shape `VM.Standard.A1.Flex`,
  `updated_at 2026-11-28T19:17:36Z` (= 00:47:36 IST — the latest cycle,
  minutes before this probe).
- **Recent journal** (60-line window, 23:30:39–00:47:36 IST): **26 of 26
  cycles ended `retrying_after_error`** (429, 180 s backoff). **8 launch
  attempts got through**, all answered `Out of host capacity` — 1×
  `FAULT-DOMAIN-1`, 1× `FAULT-DOMAIN-2`, 2× `FAULT-DOMAIN-3`, 4× unspecified
  candidate. Zero `launch_accepted`, `allocated_running`, `manual_review`,
  `configuration_error` or `capacity_report_unusable` outcomes in the window.
  Effective cadence ~3 min per cycle vs the designed 60 s.
- **Deployed code == live main `0704651a`** (SHA-256, installed vs main):
  `oci_a1_continuous.py` `5a66b415…fa163` (28,116 B) — MATCH;
  `oci_a1_common.py` `5557b851…de6c18` (3,165 B) — MATCH;
  `oci_a1_preflight.py` `eb9d946b…07737` (8,714 B) — MATCH;
  service unit `f9b31d0e…917a4` (764 B) — MATCH. Installed 2026-11-17 20:02.
- **GitHub snipers:** worker 1 run 46175694788 `in_progress` since
  2026-11-28T18:24:34Z (23:54:34 IST, workflow_dispatch); worker 2 run
  46157567526 `in_progress` since 2026-11-28T15:00:38Z (20:30:38 IST,
  workflow_dispatch). Prior runs show the 320-minute relay pattern
  (success / cancelled handoffs). Both still running in parallel (see G1).
- **Success path:** GitHub issue search for `Oracle Ampere ARM Server
  Claimed` returns 2 hits — both are the coordination hub issues #2045 and
  #1483 themselves (false positives; the phrase appears in their comments).
  **No `Oracle Ampere ARM Server Claimed (<public-ip>)` issue exists** — no
  allocation has ever succeeded through either mechanism.
- **Tests:** all **34 allocator tests pass on live main** (`test_oci_a1_common.py`
  5, `test_oci_a1_continuous.py` 16, `test_oci_a1_fd_rotation.py` 9,
  `test_oci_a1_preflight.py` 4) — run 2026-11-29 ~00:52 IST in a throwaway venv
  (Python 3.12.3, pytest 9.2.0, `--noconftest`; the FRIDAY conftest needs the
  app venv), 34 passed in 0.18 s, against the same files hashed above.
- **Server 1 disk:** `/dev/sda1` 97G, 48G avail, 52% — healthy.

## Gaps re-checked on live main (M4's G1–G6, all still open)

- **G1 — Doc says the GitHub sniper schedules "are removed"; they are not.**
  `FRIDAY/docs/OCI_A1_CONTINUOUS_ALLOCATOR.md:7`: "The former primary and
  fallback workflow schedules are removed to prevent duplicate allocation
  attempts." Both workflow files still exist and both have live runs right
  now (worker 1 run 46175694788, worker 2 run 46157567526, both
  `in_progress`). The same doc contradicts itself at line 11 ("The GitHub
  snipers still run in parallel for now — retiring them is a separate
  decision"). Fix: correct line 7 to the live state, or retire the workflows;
  the retirement decision is still open.
- **G2 — Auth failure can be misreported as no-capacity.**
  `FRIDAY/scripts/oci_a1_continuous.py:69-79` (`is_capacity_error`) still
  treats status 404 with "not authorized or not found" in the message as a
  capacity error. That contradicts the doc
  (`OCI_A1_CONTINUOUS_ALLOCATOR.md:16`): "An authorization failure … is not
  misreported as unavailable capacity." Fix: exclude auth/404 from
  `is_capacity_error`, or record a distinct `authorization_error` outcome.
- **G3 — GitHub sniper's duplicate guard is weaker than the systemd
  allocator's.** `FRIDAY/scripts/oracle_retry.py:67-76`
  (`check_active_arm_instance`): single-compartment, single-page
  `list_instances`, and the lifecycle filter `["PROVISIONING", "RUNNING",
  "STARTING"]` misses a `STOPPED` A1. Fix: port the systemd allocator's
  guard, or retire the GitHub snipers (see G1/G6).
- **G4 — Telemetry helper is broken as written.**
  `scripts/oci_arm_sniper.py:13`: `SSH_KEY = r"USER_HOME\\.ssh\\friday_universe_oracle.key"`
  is still a literal Windows-style path, not an existing key file on Linux.
  `CLOUD_HOST` (`:14`) is still hardcoded to `140.245.208.100`. Fix: expand
  the real key path (or drop the helper in favour of the bridge `run_shell`
  status read used by this audit).
- **G5 — Allocator journal history is ~2 hours deep.** The 60-line journal
  window retained here covers 23:30–00:47 IST (~77 min). Only the latest
  outcome survives in `state.json`, so allocator behaviour older than ~2 h
  cannot be reconstructed from the host. Fix (follow-up): persist a compact
  outcome history if multi-day diagnosis is wanted.
- **G6 — Throttle contention: three hunters, one bucket, no coordination.**
  The live data says the contention has not improved in 7 days: 26/26 recent
  systemd cycles ended in 429 (M4: 33/33), effective cadence ~3 min vs the
  designed 60 s, and only 8 launch attempts got through in ~77 min. The two
  GitHub snipers (both `in_progress`) are the likely main consumers of the
  bucket. Fix (follow-up, owner/coordinator decision): retire the GitHub
  snipers now that the systemd allocator is the production mechanism (see
  G1), or stagger/throttle them; re-measure the 429 rate afterwards.

## Observations (not blocking)

- Allocator process memory is 30.4M now vs 1.0M in the 2026-11-22 audit read
  (same PID 3077924, no restart; CPU 1h 30min → 2h 58min). The process is
  healthy and cycling; the RSS growth over 7 days of continuous running is
  a watch item, not a defect — no OOM, no restart, no missed cycle.
- `state.json` is not world-readable (`StateDirectoryMode=0750`); the sudo
  read used here is the documented path for future probes.

## Acceptance

- [x] Sniper allocation loop verified end-to-end with evidence (above) — up
  to the capacity gate; the precise blocker is Oracle free-pool capacity
  (`Out of host capacity` on every launch attempt) compounded by throttle
  contention (G6). The success branch is unobserved live, by the same
  blocker.
- [x] Gaps re-checked with the exact file/line and the fix or follow-up
  (G1–G6 above — all six still open on live main).

## Scope notes

- Free-only: no paid allocation, no live change, no allocation triggered.
  No allocation-policy change was made (none is proposed here; any such
  change needs coordinator hub clearance first, per the board record).
- Not verified live: the `launch_accepted` → `PROVISIONING` → `RUNNING`
  path (needs Oracle to grant capacity); the tenancy A1 limits (taken from
  the 2026-11-14 Limits-API read recorded in the allocator doc, not re-read).

## States

- implemented YES (loop live on Server 1 since 2026-11-17) / tested YES
  (fresh live run + 34/34 tests) / merged NO / deployed YES (allocator
  service live) / production-verified YES (scope: loop runs end-to-end up to
  the capacity gate; success branch unobserved by the same gate).

— Muse TP12
