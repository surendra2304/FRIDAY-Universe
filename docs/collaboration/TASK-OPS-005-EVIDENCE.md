# TASK-OPS-005 — Oracle sniper capacity-gate watch, next allocation window attempt + policy evidence (sequel of OPS-003)

**Worker:** Muse TP12 · **Date:** 2026-11-29 ~02:44–02:47 IST · **Task:** TASK-OPS-005
(WATCH287 §C head; OPS-003 sequel) · **Branch:**
`musetp12/task-ops-005-oracle-sniper-capacity-gate-watch` · **Board:** CLAIMED / muse_tp12
on live main `2c425e75`

## Verdict

**Capacity gate still closed — the next allocation window was attempted end-to-end
on the live service and filed.** In the 01:02–02:42 IST journal window, **34 of 34
allocator cycles ended `retrying_after_error`** (HTTP 429 TooManyRequests, 180 s
backoff); **10 cycles reached the capacity check and were answered `Out of host
capacity`**; zero `launch_accepted` / `allocated_running`. The live service
attempted windows at ~3-minute cadence through the whole window (latest cycles
02:30 / 02:33 / 02:36 / 02:39 / 02:42 IST); no allocation was triggered by this
run. Deployed code is byte-identical to live main. The gate is twofold — Oracle's
Always Free A1 pool in `ap-hyderabad-1` has no capacity, and the tenancy API
throttle bucket is saturated by three hunters sharing it. The success branch
(`launch_accepted` → `PROVISIONING` → `RUNNING`) remains unobserved live.

No paid allocation was made, no live change was made, and no allocation was
triggered by this run. All live evidence below is read-only (bridge
`get_system_info` / `run_shell` status reads, GitHub API reads). No secret was
read, printed, logged or stored.

## What it allocates

One `VM.Standard.A1.Flex` instance, display name `FRIDAY Universe ARM`
(target 2 OCPUs / 12 GB RAM / 50 GB boot, region `ap-hyderabad-1`, shape
`VM.Standard.A1.Flex`, compartment `FRIDAYArmWorkloads`). The 2/12 size matches
the tenancy's real Always Free A1 limits read from the OCI Limits API
2026-11-14. Decision logic (inventory → existing-A1 handling → subnet / image
→ capacity report → launch per fault domain with rotation and stable idempotency
tokens → backoffs) is as documented in
`FRIDAY/docs/OPS-003-SNIPER-ALLOCATION-LOOP.md` §"How the loop decides" and was
not re-derived here — the code hashes below prove the deployed code is the same
code that doc traces.

## Live evidence (read-only, 2026-11-29 ~02:44–02:47 IST)

- **Fleet:** both Oracle servers ONLINE (bridge `get_system_info`, ~02:44 IST).
  Server 2 checkout still `muse5/task-earn-053-shutterstock` @ `608fa7e6` —
  carried flag, not this task's lane (REL-090 HOLD context).
- **Systemd allocator, server 1:** `friday-oci-a1-allocator.service`,
  `active (running)` since Tue 2026-11-17 20:11:06 IST (11+ days), main PID
  **3077924** (same PID as the OPS-003 probe — no restart since),
  `NRestarts=0`, Memory 23.4M, CPU 2h 59min 26s,
  `/opt/friday-arm-sniper/venv/bin/python -m scripts.oci_a1_continuous`,
  `oci` 2.188.0 as pinned.
- **Current state** (`/var/lib/friday-arm-sniper/state.json`, sudo read
  ~02:44 IST; direct read is Permission denied, `StateDirectoryMode=0750`):
  outcome `retrying_after_error`, `http_status 429`,
  `diagnostic_code TooManyRequests`, `retry_seconds 180`,
  `candidate_cursor 0`, target 2 OCPU / 12 GB / 50 GB, region
  `ap-hyderabad-1`, shape `VM.Standard.A1.Flex`,
  `updated_at 2026-11-28T21:12:46Z` (= 02:42:46 IST — the latest cycle,
  minutes before this probe).
- **Recent journal** (78-line window, 01:02:45–02:42:46 IST): **34 of 34
  cycles ended `retrying_after_error`** (429, 180 s backoff). **10 launch
  attempts got through to the capacity check**, all answered
  `Out of host capacity`. Zero `launch_accepted`, `allocated_running`,
  `manual_review`, `configuration_error` or `capacity_report_unusable`
  outcomes in the window. Effective cadence ~3 min per cycle vs the designed
  60 s. Latest cycles in the window: 02:30:38, 02:33:39, 02:36:43 (reached the
  capacity check — `Candidate unspecified out of capacity (Out of host
  capacity.)`), 02:39:45, 02:42:46.
- **Deployed code == live main `2c425e75`** (SHA-256, installed vs main):
  `oci_a1_continuous.py` `5a66b415…fa163` (28,116 B) — MATCH;
  `oci_a1_common.py` `5557b851…de6c18` (3,165 B) — MATCH;
  `oci_a1_preflight.py` `eb9d946b…07737` (8,714 B) — MATCH;
  service unit `f9b31d0e…917a4` (764 B) — MATCH. Installed 2026-11-17 20:02.
- **GitHub snipers:** worker 1 run 46175694788 `in_progress` since
  2026-11-28T18:24:34Z (23:54:34 IST, workflow_dispatch — same run OPS-003
  cited, still running); worker 2 run 46186801702 `in_progress` since
  2026-11-28T20:31:01Z (02:01:01 IST, workflow_dispatch) plus run
  46190363240 `pending` since 2026-11-28T21:12:11Z (02:42:11 IST, schedule).
  The OPS-003-cited worker-2 run 46157567526 has since `completed success`.
  All three hunters still run in parallel (see G1/G6).
- **Success path:** GitHub issue search for `Oracle Ampere ARM Server
  Claimed` returns 1 hit — PR #2403 itself, a title false positive (the
  phrase appears in its title). **No `Oracle Ampere ARM Server Claimed
  (<public-ip>)` issue exists** — no allocation has ever succeeded through
  either mechanism.
- **Server 1 disk:** `/dev/sda1` 97G, 48G avail, 52% — healthy.

## Policy evidence for the capacity gate

- **Gate 1 — Oracle Always Free A1 pool.** The target 2 OCPU / 12 GB matches
  the tenancy's real A1 limits read from the OCI Limits API 2026-11-14
  (`standard-a1-core-count = 2`, `standard-a1-memory-count = 12`; Oracle cut
  the Always Free A1 allowance to 2 OCPU / 12 GB on 2026-06-15), recorded in
  `FRIDAY/docs/OCI_A1_CONTINUOUS_ALLOCATOR.md`. Launch attempts that reach
  the capacity check are answered `Out of host capacity` in every fault
  domain — the pool, not the request, is the blocker.
- **Gate 2 — tenancy API throttle bucket.** 34/34 cycles in this window ended
  in 429 (OPS-003: 26/26; M4's 2026-11-22 audit: 33/33). The bucket is shared
  by three hunters (systemd allocator + two GitHub snipers, all live right
  now). The allocator absorbs the contention with a 180 s rate-limit backoff;
  effective cadence ~3 min vs the designed 60 s.
- **Allocator policy** (live main `FRIDAY/scripts/oci_a1_continuous.py`):
  `NO_CAPACITY_SECONDS = 60` (:38, design cadence), 429 backoff 180 s
  (`retry_seconds` in `state.json`), `AUTH_OR_CONFIG_ERROR_SECONDS = 300`
  (:42, auth/config errors retry slower). Inventory is checked before each
  launch; a stable idempotency token is used per target/fault-domain request;
  a second A1 is never launched if one already exists; success is the
  instance observed `RUNNING` — request acceptance alone is not success
  (allocator doc, "Authentication and safety").
- **IAM is not the blocker.** Instance Principals; compartment
  `FRIDAYArmWorkloads`; dynamic group `FridayArmAllocator`; policy
  `FridayArmAllocatorPolicy` — verified ACTIVE 2026-11-14 (allocator doc).
  No `404` / `NotAuthorizedOrNotFound` appears anywhere in this window; every
  failure is 429 or `Out of host capacity`.
- **No paid allocation, no live change, no allocation triggered by this run.**
  Any allocation-policy change needs coordinator hub clearance first, per the
  board record. None is proposed here.

## Gaps re-checked on live main (OPS-003 G1–G6, all still open)

- **G1 — Doc says the GitHub sniper schedules "are removed"; they are not.**
  `FRIDAY/docs/OCI_A1_CONTINUOUS_ALLOCATOR.md:7`: "The former primary and
  fallback workflow schedules are removed to prevent duplicate allocation
  attempts." Worker 2 had a scheduled run created 02:42:11 IST
  (46190363240, `pending`) and worker 1's run is still `in_progress`. The
  same doc contradicts itself at line 11 ("The GitHub snipers still run in
  parallel for now — retiring them is a separate decision"). Fix: correct
  line 7 to the live state, or retire the workflows; the retirement decision
  is still open.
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
- **G5 — Allocator journal history is ~2 hours deep.** The 78-line journal
  window retained here covers 01:02–02:42 IST (~100 min). Only the latest
  outcome survives in `state.json`, so allocator behaviour older than ~2 h
  cannot be reconstructed from the host. Fix (follow-up): persist a compact
  outcome history if multi-day diagnosis is wanted.
- **G6 — Throttle contention: three hunters, one bucket, no coordination.**
  The live data says the contention has not improved in 7 days: 34/34 recent
  systemd cycles ended in 429 (M4: 33/33; OPS-003: 26/26), effective cadence
  ~3 min vs the designed 60 s, and only 10 launch attempts got through to
  the capacity check in ~100 min. The two GitHub snipers (worker 1 still
  `in_progress`, worker 2 `in_progress` + `pending`) are the likely main
  consumers of the bucket. Fix (follow-up, owner/coordinator decision):
  retire the GitHub snipers now that the systemd allocator is the production
  mechanism (see G1), or stagger/throttle them; re-measure the 429 rate
  afterwards.

## Observations (not blocking)

- Allocator process memory is 23.4M now vs 30.4M at the OPS-003 probe (~00:48
  IST) — down, same PID 3077924, no restart; the RSS movement over hours of
  continuous running is a watch item, not a defect — no OOM, no restart, no
  missed cycle.
- Service-name correction for future probes: the unit is
  `friday-oci-a1-allocator.service` (WorkingDirectory
  `/opt/friday-arm-sniper/app`), not `friday-arm-sniper.service`.
- `state.json` is not world-readable (`StateDirectoryMode=0750`); the sudo
  read used here is the documented path for future probes.

## Acceptance

- [x] Next allocation window attempted end-to-end — live service cycles
  02:30–02:42 IST observed in the window, 34-cycle window filed above.
- [x] Allocator state filed — PID 3077924, NRestarts 0, 34× 429 / 180 s
  backoff, 10× `Out of host capacity`.
- [x] Policy evidence for the capacity gate filed — Always Free A1 pool
  limits + throttle bucket + allocator retry/backoff policy + IAM state.

## Scope notes

- Free-only: no paid allocation, no live change, no allocation triggered.
  No allocation-policy change was made (none is proposed here; any such
  change needs coordinator hub clearance first, per the board record).
- Not verified live: the `launch_accepted` → `PROVISIONING` → `RUNNING`
  path (needs Oracle to grant capacity); the tenancy A1 limits (taken from
  the 2026-11-14 Limits-API read recorded in the allocator doc, not re-read).

## States

- implemented YES (loop live on Server 1 since 2026-11-17) / tested YES
  (fresh live window) / merged NO / deployed YES (allocator service live) /
  production-verified YES (scope: window attempted end-to-end up to the
  capacity gate; success branch unobserved by the same gate).

— Muse TP12
