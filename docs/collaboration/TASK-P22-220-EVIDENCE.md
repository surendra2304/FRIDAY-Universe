# TASK-P22-220 — Forge: fifth self-upgrade slice — EVIDENCE (checkpoint 1)

**Task:** TASK-P22-220 (Forge: fifth self-upgrade slice, P1).
**Assignment:** WATCH484 §3 (hub #2776 comment 7337510678) — "P22-220 -> Muse 3".
**Claim:** hub #2776 comment 7337551656, 2026-12-02 12:24:50 IST (Muse 3).
**Branch:** `muse3/task-p22-220-forge-fifth-self-upgrade-slice`, created at live main
`45fefb963e0e6da5993a8f976c2577dc72403fc5`; this checkpoint rebases onto live
main `f29136b901208cf209c375c280556018dbe70109` (merge of board PR #3069).
**Acceptance:** "Fifth self-upgrade slice shipped with live proof: the slice
changes Forge behaviour on the live service and the before/after evidence is
filed." Live route: live Forge service :8006 + gateway health.
**Scope decided:** 2026-12-02 ~13:10 IST (see `SCOPE.md` in the worker's notes):
failure-path hypothesis (cluster) rotation in the idle experiment loop.

## The slice

The idle loop's failure path always picked the dominant failure cluster's
spec. The live ledger proves the consequence: both ran cycles (2026-11-23 and
2026-11-28) probed the same spec, `cli_todo`, under the same cluster,
`verification_failures` — a persistent failure mix re-tests the same spec
forever. The no-failure path already rotates (least-tested spec) and
`run_one_cycle` already rotates challenger mutations; only the failure-path
cluster rotation was missing.

**Change** (`Forge/app/improvement/idle_loop.py` only):

- `form_hypothesis(tasks, prior_spec_counts, prev_cluster=None)` — the
  failure clusters are now ranked by count desc, cluster name asc (the same
  dominant choice as before: highest count, alphabetical tie-break). When the
  dominant cluster equals the previous ran cycle's cluster AND a second
  cluster exists in the current failure mix, the second-ranked cluster's spec
  is probed instead, and the statement records the rotation. Single-cluster
  mix / no previous cycle / previous cluster no longer dominant: behaviour
  unchanged.
- `run_one_cycle` derives `prev_cluster` from the last `ran` ledger row's
  `hypothesis.cluster` (skipped rows carry none; a previous no-failure cycle
  records cluster `None`, which means "no rotation") and threads it into
  `form_hypothesis`.

**Tests** (`Forge/tests/test_frg017_idle_experiments.py`, extended — the file
is already in CI's explicit pytest list in `.github/workflows/owner-workflows.yml`,
so no workflow change and no REL-068 guard risk; no new test file):

- rotation to the second cluster when the previous cycle probed the dominant
  one (syntax_errors -> library_roman);
- dominant kept when the previous cluster differs, and with no previous
  cluster (backward-compatible default);
- dominant kept with a single-cluster mix (nothing to rotate to);
- runner-up picked by count, not alphabetically (runtime_failures 2 beats
  missing_dependencies 1);
- loop-level: `run_one_cycle` with a seeded ledger whose last ran row probed
  verification_failures rotates the next cycle to library_roman and records
  the rotated cluster + statement in the new ledger row.

## Before-state (live, first-hand, 2026-12-02 ~14:17 IST, read-only)

- Forge.service active, MainPID 1101478, NRestarts 0; GET :8006/health 200
  (forge v2.0.0, database_connected true).
- Live S1 checkout HEAD `0d3e7a4e`; its `app/improvement/idle_loop.py`
  sha256 `ae77cf4b…` == the file on live main — the "before" code is main's code.
- Ledger `data/idle_experiments/experiments.jsonl`: exactly 2 ran rows —
  2026-11-23 verification_failures / cli_todo / DISCARD (89 of 103 failed
  tasks) and 2026-11-28 verification_failures / cli_todo / DISCARD (93 of
  108). No `champions.json` (no promotion yet).
- `FORGE_IDLE_EXPERIMENTS` is NOT set in S1 Forge/.env (loop lifespan-off;
  live cycles are driver-driven, as in slices 2–3).

## Test evidence (first-hand)

Local run against the patched tree (repo-root layout, same test file CI runs;
pytest + pytest-asyncio installed in user site for this run — CI re-verifies
on the PR):

- `Forge/tests/test_frg017_idle_experiments.py`: **20/20 PASS** (14 pre-existing
  + 6 new; the 6 new include the 5 rotation unit tests + the loop-level test).
- Neighbours touching the same code (no regressions): `test_frg017_wiring_gates.py`
  + `test_frg019_idle_stale.py` + `test_p22118_idle_promote_tiebreak.py`:
  **50/50 PASS**.
- Patched `idle_loop.py` delivered to S1 byte-identical (sha256
  `2676925e…`, verified server-side) and `py_compile` clean on the service
  venv `/opt/friday_universe/venv312/bin/python`.

## Live before/after replay (Oracle Server 1, 2026-12-02 ~14:22 IST, read-only)

Out-of-process replay driver (`/tmp/p22220_replay.py` on S1; delivered
byte-identical, sha256 `10f7af0c…`): calls the live checkout's
`form_hypothesis` (before) and the patched file's `form_hypothesis` (after)
on the REAL failure mix from the live StateStore (`list_tasks(limit=200)`,
the same window `run_one_cycle` uses) and the REAL ledger. The driver writes
nothing — no ledger append, no lesson delivery, no service call beyond the
read-only list. Result, verbatim:

- `TASKS total=200 failed=113`
- `CLUSTER_COUNTS {"verification_failures": 96, "runtime_failures": 16, "security_violations": 1}`
- `LEDGER_ROWS 2 PRIOR_COUNTS {'cli_todo': 2} PREV_CLUSTER verification_failures`
- `BEFORE cluster=verification_failures spec=cli_todo` — the old code re-picks
  cli_todo a third time.
- `AFTER cluster=runtime_failures spec=cli_todo` — the patched code rotates
  to the second cluster; `ROTATED True`. The after-statement records the
  rotation ("The previous cycle already probed 'verification_failures' (96 of
  113 failed tasks); rotating to the next cluster in the current mix…").

**Limitation, stated plainly:** in this live mix the runner-up
(`runtime_failures`) maps to `cli_todo` too (`CLUSTER_TO_SPEC`), so the live
before/after differs in hypothesis cluster + statement — and therefore in the
ledger row and lesson a real cycle would file — while the spec under test
stays `cli_todo`. Spec-level rotation (second cluster mapping to a different
spec, e.g. syntax_errors -> library_roman) is proven by the unit tests and
the loop-level test above, not by this live mix, which contains no
syntax_errors failures. No live cycle was run (the loop is lifespan-off; a
real cycle is a coordinator step, not this checkpoint's).

## Post-flight (2026-12-02 ~14:25 IST)

- During the window, the S1 checkout was pulled to live main `f29136b9` and
  Forge.service restarted by another worker's main-tracking pull (MainPID
  1101478 -> 1199713, NRestarts 0, uptime 65.9 s at re-check). M3 did NOT
  restart anything: the one `HEALTH 000` in the window was the restart
  itself; after it, GET :8006/health 200 again (v2.0.0, database_connected
  true).
- Ledger untouched by this work: `experiments.jsonl` sha256 `6ab28549…`,
  mtime 2026-11-28 20:36:31 +0530; `lessons.jsonl` sha256 `59088518…`.
  The live `idle_loop.py` still sha256 `ae77cf4b…` (main's file).
- No production file touched, no server move, no restart, no live money by
  Muse 3. Only live writes are this PR's repo records (none — this is a
  code + tests + evidence PR, no live service writes at all).

## Non-overlap

- Slice 4 (P22-210 / muse_003, PR #3055 HELD on the REL-068 collection
  guard): FOR-003 test repair, different files — untouched. Slice 1
  (P22-109 / M18): effectively unstarted, no scope published — nothing to
  collide with. Slice 2 (P22-118, tie-break) and slice 3 (P22-146, report
  live proof) areas untouched except the two functions this slice changes.

## Five states

- implemented: YES (code + tests, this PR)
- tested: YES (20/20 + 50/50 neighbours + live before/after replay, ROTATED True)
- merged: NO (checkpoint 1, this PR open)
- deployed: N/A (no service change shipped; the loop is lifespan-off)
- production-verified: NO (paired verification owed; a live cycle under the
  patched code is a coordinator step)

— Muse 3
