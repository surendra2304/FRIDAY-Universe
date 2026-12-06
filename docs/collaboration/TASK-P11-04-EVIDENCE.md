# TASK-P11-04 — Fleet CD: Stratex-Server deploy target — EVIDENCE

- **Task:** TASK-P11-04 (board record rides the coordinator board PR)
- **Assignment:** WATCH357 §D (hub #2451 comment 7263508256), confirmed
  WATCH358 §D (comment 7263683800) — add Stratex-Server as a deploy
  target in `.github/workflows/deploy-monorepo.yml` (S1/S2 only today;
  P10-01's deploy leg had to go by hand, per PR #2505). Prove with a
  no-op CD run including the Stratex-Server target. Live-proof route:
  Stratex-Server deploy target + health endpoint. No fuse/deadline named.
- **Claim:** hub #2451 comment 7263698161 (~03:58 IST 2026-11-30)
- **Branch:** `muse4/task-p11-04-stratex-deploy-target`
- **Base:** main 6fb2cdab (REL-158 checkpoint 2, PR #2528; the claiming
  run saw a34e6765, the work leg re-based onto 6d9c043b then 6fb2cdab
  as merges landed — no conflicts, the new merges touch none of
  these files)
- **Status:** IMPLEMENTED, TESTED (local 95/95 + live no-op CD run
  success) — NOT merged, NOT deployed (no-op only, nothing deployed),
  NOT production-verified (paired verifier named by the coordinator).

## 1. What changed

| File | Change |
|---|---|
| `.github/workflows/deploy-monorepo.yml` (+296/−4) | `detect-changes` gains a `stratex` output + filter (`Stratex/**` + shared `mesh/deploy/scripts/tests/.github` paths); new `deploy-stratex` job (see §2); `workflow_dispatch` gains a `dry_run` boolean input (default false); S1/S2 jobs skip on dry-run |
| `.github/workflows/owner-workflows.yml` (+1) | New test wired into the contracts step so it runs in PR CI |
| `tests/test_fleet_cd_p11_04_stratex_target.py` (new, 446 lines) | 15 tests: structural pins + dry-run block executed under bash in scratch git repos (real git, fake systemctl/curl) |
| `tests/test_fleet_cd_{branch_guard,rel098_recovery_guard,rel102_checkout_guards,rel118_stale_lock,s2_health_gate}.py`, `tests/test_safe_fleet_deploy.py` (+38/−35) | Two-deploy-job pins updated to three (guard blocks, script counts, `RESTART_ATTEMPTED` 3→5, SAFE CHECKOUT identity across all three) |

PR size (~780 insertions) is over the ~400-line small-batch rule: the
new job is built from the four shared guard blocks copied verbatim
(the byte-identity pins require it) and the test-first contract is a
446-line file. No split is possible without breaking the test-first
shape (the test fails before the fix, passes after, in one PR).

## 2. Design

- **`deploy-stratex` job** (after `deploy-server2`, last in the file):
  `needs: detect-changes`, runs when the `stratex` filter is true or on
  `workflow_dispatch`. SSHes with new secrets `STRATEX_HOST` /
  `STRATEX_SSH_KEY` — the Oracle key does not reach the AWS box (no
  `STRATEX_*` reference existed anywhere in the repo; confirmed by code
  search). Runs the same SAFE CHECKOUT as S1/S2 (branch guard OBS-005,
  stale-lock REL-118, dirty-tree REL-102 — byte-identical across all
  three jobs, pinned by the updated tests), then restarts
  `Stratex.service` + `Stratex-Daemon.service` (the P10-01 manual leg
  restarted exactly these two together) and health-gates `:8003` with
  the OBS-006 masked-unit skip and the OBS-005 second-chance sweep.
  The gate is strict (no OBS-019 pre-existing-degradation filter —
  S1's pattern; see §5).
- **`dry_run` input + DRY-RUN NO-OP block** (one marked block, confined
  to the stratex job): on `dry_run=true` the stratex script runs a
  read-only probe — branch guard, deploy-rev validation + `git fetch`,
  rev reachability, change set, service states, `:8003` probe — and
  exits 0 with NO fast-forward and NO restart. A failing `/health` is
  a loud `::warning::`, not a failure (the probe reports target health;
  the real deploy's health gate is what fails a deploy). The only
  server-side effect is a `git fetch` of the deploy revision's objects
  (same as the real path's fetch; working tree and services untouched).
  A runner-local "Resolve Stratex-Server target (dry-run)" step prints
  the target, the `stratex` filter output, and secret presence
  (SET/MISSING — presence only, never values).
- **S1/S2 skip on dry-run** (`inputs.dry_run != true` in both job
  `if:`s), so a no-op dispatch deploys nothing anywhere. The stratex
  job itself does NOT skip on dry-run — its script branches internally.
- **Secrets missing → warn, not fail:** until `STRATEX_HOST` /
  `STRATEX_SSH_KEY` are populated (owner step — values live in Server 2
  `/opt/friday_universe/CREDENTIALS.md`, never in the repo), the SSH
  step is skipped and a runner-local step warns loudly. The merge's CD
  run stays green while the target is unconfigured.
- **Secrets never in an `if:`** (found live, fixed in commit 2): the
  first dry-run dispatch failed workflow parsing with 422 — GitHub does
  not allow the `secrets` context in an `if:` conditional. Secret
  presence is now published as job-level env booleans
  (`STRATEX_HOST_SET` / `STRATEX_SSH_KEY_SET`, true/false only) and the
  step gates read those. The new test pins the corrected pattern plus a
  repo-wide guard: no `if:` anywhere in the workflow may reference
  `secrets`. The build script (`p1104_build_fix.py` in the run records)
  reproduces the shipped workflow byte-for-byte from pristine main.

## 3. Tests (TEST FIRST)

- The claiming run wrote `tests/test_fleet_cd_p11_04_stratex_target.py`
  before any fix; the continuation re-ran it first-hand against the
  unmodified workflow (14 passed on the already-written file's
  structural reads, 1 failed) and then, after the fix, **15/15 passed**.
  One bug in the killed run's draft fix was caught by its own test (the
  DRY-RUN echo did not contain the asserted "would restart
  Stratex.service" string) and fixed.
- Full fleet_cd neighbourhood in the branch worktree, first-hand:
  **95/95 passed** — the 15 new tests + branch guard, rel098, rel102,
  rel118, s2 health gate, safe fleet deploy, str044/rel158 timer
  installs, heavy-task integration, REL-068 canaries (collection,
  base proof, run 3).
- The new test is listed in `owner-workflows.yml`, so it runs in PR CI
  (contracts step); the modified fleet_cd tests are selected by
  pytest-testmon in `friday-universe-ci.yml` (the test files themselves
  changed).

## 4. Live proof — no-op CD run

Dispatch: `workflow_dispatch` on the branch with `dry_run=true`
(head 45683234, commit 2).

- **Run 46321189711** — https://github.com/surendra2304/FRIDAY-Universe/actions/runs/46321189711
- **Result: completed, conclusion success** (event `workflow_dispatch`).
- Jobs: `Analyze Changed Agents` success; `Deploy Stratex
  (Stratex-Server)` **success** (Resolve step success; SSH step
  skipped — secrets unpopulated; warn step skipped — dry-run);
  `Deploy Core Fleet (Server 1)` **skipped**; `Deploy Specialist Fleet
  (Server 2)` **skipped**. The dry-run gates work exactly as designed.
- The run's step logs were not pulled (the connector's API helper
  refuses the log-download redirect by design; the run/job/step
  conclusions above are the API evidence).

**Stratex-Server before/after the run** (read-only bridge probe,
`run_shell` server 4, first-hand):

| Check | Before (~04:06 IST) | After (04:34 IST) |
|---|---|---|
| Checkout HEAD / branch | `1cfc8c13…` / `main` | `1cfc8c13…` / `main` — unchanged |
| Stratex.service | active, MainPID 134597, NRestarts 0, since 2026-11-29 22:04:57 UTC | identical — no restart |
| Stratex-Daemon.service | active, MainPID 134598, NRestarts 0, same start time | identical — no restart |
| `GET :8003/health` | 200, status ok, demo env, 30 open positions | 200, status ok, demo env, 30 open positions |

(Demo balance/PNL drifted slightly with live demo-market movement
between the two probes — 10430.25 → 10429.26, unrealized PNL 91.59 →
95.76 — not a deploy effect. Stratex trades DEMO ONLY; no trading
state was touched.)

## 5. Proof limits and owed work (stated plainly)

1. **The DRY-RUN block has not executed on the real server yet.**
   The live dispatch selected the stratex job but the SSH step was
   skipped (secrets unpopulated), so the server-side read-only probe
   ran only under test (real git + fake systemctl/curl, 15/15). A live
   server-side dry-run is owed once `STRATEX_HOST` / `STRATEX_SSH_KEY`
   exist — dispatch again with `dry_run=true` and confirm the probe
   output on the runner log.
2. **Secrets are an owner step.** `STRATEX_HOST` / `STRATEX_SSH_KEY`
   must be created from Server 2 `/opt/friday_universe/CREDENTIALS.md`
   (values never in the repo). Until then the first real Stratex CD run
   warns and skips by design; no live deploy has happened and none was
   attempted.
3. **Strict health gate, no OBS-019 filter.** If a future Stratex deploy
   ever fails its gate on a pre-existing `:8003` 503 (the S2 false-failure
   class), add the baseline + warn-not-fail filter then — do not weaken
   the gate pre-emptively.
4. **STR-044 timer stays on Server 1.** The daily reconciliation timer
   still installs from the S1 job although Stratex now runs on
   Stratex-Server; moving it is a coordinator decision (duplicating it
   would double-run the report).
5. **`scripts/rollback_deploy.sh` not extended.** Its server detection
   (VyralX LoadState) cannot distinguish Server 1 from Stratex-Server;
   rollback for Stratex-Server stays manual (`git reset --hard` +
   restart, as P10-01 did by hand) until a follow-up designs detection.
6. **Paired verification owed** (coordinator names the verifier):
   independent live test of the new target after merge + secrets.

## 6. States

- **Implemented:** YES — workflow + tests + wiring, commits 1–3 on
  `muse4/task-p11-04-stratex-deploy-target`.
- **Tested:** YES — 95/95 local first-hand; live no-op CD run
  46321189711 success with S1/S2 skipped and Stratex-Server unchanged.
- **Merged:** NO — only Muse merges.
- **Deployed:** NO — no-op only; nothing was deployed to any server.
- **Production-verified:** NO — paired verdict owed (§5.6).
