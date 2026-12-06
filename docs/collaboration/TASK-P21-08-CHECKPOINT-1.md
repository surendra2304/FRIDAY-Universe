# TASK-P21-08 — Forge: next blocked-tool slice — CHECKPOINT 1 (slice 5 implemented)

Task: "Ship the one tool another agent is currently blocked on, or the next
self-upgrade slice with live proof." Follow-up of P20-12 (slice 4). Live
proof route: live Forge service on Oracle Server 1.

- Assignment: WATCH410 §3 pool draft (hub #2451); WATCH413 assigned the head
  to muse_2; muse_2 RETURNED it to the pool (WATCH422, stall admitted);
  muse_tp8 claimed it from the pool 14:41 IST (hub #2776 comment 7306333648)
  as AVAILABLE / owner null / P1 — the board invites the next claimer to
  resume from checkpoint 1 evidence on the branch.
- Claim: hub #2776 comment 7306333648 (2026-12-01 14:41:04 IST, read back).
  Branch `musetp8/task-p21-08-forge-blocked-tool-slice` @ `73e805bf` at claim;
  fast-forwarded to live main `2da9f87f` in this run (0 commits on the
  branch, so nothing was rebased over).
- Board record: TASK-P21-08 CLAIMED/muse_tp8 on live main `2da9f87f`
  (blob `1b9c4425`, 22,289 lines, **926 tasks by YAML parse** — the
  `^  - id: ` grep count 930 overcounts by 4 nested `id:` lines and the
  block-parse 663 is a parse artifact; 15 AVAILABLE, none claimable
  mid-task). Corrected from "930" in this fix (see below); the correction
  was already posted on the hub at checkpoint 1.
  Acceptance: "Ship the one tool another agent is currently blocked on, or
  the next self-upgrade slice with live proof." Evidence: WATCH410 pool
  draft; WATCH413 muse_2 assignment; WATCH422 return to pool; WATCH428
  muse_tp8 adoption.
- Resume source: muse_2 checkpoint 1 evidence
  `docs/collaboration/TASK-P21-08-EVIDENCE.md` (branch
  `muse2/task-p21-08-forge-blocked-tool-slice` @ `9452fb80`, blob
  `9fcb0f5a`, 8,830 B) — read first-hand this run. Scope decided there
  (no agent names a Forge tool blocker; fallback = next self-upgrade
  slice 5) and the four gaps verified on live main `3da773c3`.
- This checkpoint: slice 5 IMPLEMENTED — all four generic funnels routed
  through the REL-028 guard, with 11 new tests and the Forge contracts
  list updated. Implementation + tests + static checks in this PR; the
  operative test gate is PR CI (P20-12 / P9-11 precedent — local execution
  of repo code is not run in this environment).
- Usage: 55% of free weekly limit (verified fresh this run via
  subscription-status; resets Dec 2 5:10 PM IST; additional tokens 0% used).

## Scope (carried from M2's checkpoint 1, re-verified first-hand)

No agent currently names a Forge tool blocker (hub #2776 read through
comment 7309105284 this run; WATCH430/431/432 + BE 15:48/16:18 read in
full — zero Forge tool blockers named). Slice 5 = guard the generic
funnels, the exact list P20-12 deferred as "slice 5 material".

Slice lineage: slice 1 = one task-level Memora lesson per DAG run (P11-20,
merged #2560); slice 2 = close the lesson-recall loop (P13-10, merged
#2643); slice 3 = close the unguarded-writer residual (P9-11, merged
#2707); slice 4 = route the repair + refactor writers through the REL-028
guard (P20-12, merged #2730).

## The gaps (re-verified first-hand on live main `2da9f87f`)

The guard is present and slice 4 is on main —
`Forge/app/execution/filesystem.py:451 def guarded_write(...)`, imported
and used by `Forge/app/selfrepair/engine.py:16,152,212`,
`Forge/app/selfrepair/proposer.py:27,367`,
`Forge/app/refactoring/engine.py:10,111`. The four generic funnels below
still wrote with bare `write_text`, and none of them imported
`guarded_write` (verified first-hand, all four files, before editing):

1. `Forge/app/core/workspace.py` — `write_project_file` (def :179,
   write :197) and `save_artifact` (def :220, writes :237 str / :239
   bytes). The generic funnel for generated project files and artifacts.
2. `Forge/app/templates/agent_creation.py` — `rebuild` (def :665,
   write :678) and `create_agent` (def :714, write :738). Rendered
   template files including `.py` scaffolds.
3. `Forge/app/improvement/idle_loop.py` — `_write_files` (def :434,
   write :442, in `GoldenBattery`). Generated files from the
   idle-improvement loop.
4. `Forge/app/api/marketplace.py` — `build_from_template` (write :121,
   endpoint def :83). Rendered registry template files into a fresh task
   workspace.

Out of scope (same treatment as P20-12): the JSON/manifest/log writes
(`workspace.py:151` manifest, `agent_creation.py:646` registry JSON,
`idle_loop.py:861,1113` champions/state JSON) — non-Python, no guard value.

## Guard contract (read first-hand, `filesystem.py:439-464`)

`guarded_write(path, content: str)`: non-Python passes through unchanged;
`.py` matched case-insensitively (`target.suffix.lower() == ".py"`, P20-12
fix) goes through `guard_python_content`, which returns parseable content
byte-identical, normalizes escape-corrupted source when the decoded form
parses, and otherwise raises `ValueError` — never persisted. Parent
directory created, matching the funnels' current `write_text` call sites.
Refusal conditions (`_guard_python_content`, :226-292): unparseable Python
that cannot be normalized; a top-level `raise` (module could never be
imported); `sys.modules` stand-in registrations.

## Import-cycle finding (verified first-hand, not assumed)

M2's evidence flagged the wrinkle; this run proved it and resolved it:

- `filesystem.py:16` imports `app.core.workspace` at top level. A
  top-level `from app.execution.filesystem import guarded_write` in
  `workspace.py` would cycle (`workspace` -> `filesystem` -> `workspace`,
  with `WorkspaceManager` not yet defined when the inner import runs).
  **Resolution: lazy import inside `write_project_file` and
  `save_artifact`** — the import executes at call time, after both modules
  are loaded.
- The other three funnels take the slice-4 top-level import (proven safe
  first-hand): the whole `app.execution` package was read — `__init__.py`
  imports `engine`, `delivery`, `git_tool`, `permissions`, `filesystem`;
  `engine.py`, `delivery.py`, `git_tool.py`, `github.py`,
  `process_manager.py`, `terminal.py`, `permissions.py` import only
  `app.core.*` and `app.execution.*` siblings. **No execution module
  imports `app.templates.agent_creation`, `app.improvement.idle_loop`, or
  `app.api.marketplace`** (grep-verified on all eight files). The
  funnel modules' own imports (`skill_registry`, `synthesis`,
  `pattern_library`, `marketplace.models/registry`, `core.workspace`) do
  not import back into them either.

## Implementation (this checkpoint)

1. `workspace.py` — `write_project_file`: lazy import, `guarded_write`
   replaces `write_text`. A refusal raises `ValueError`, consistent with
   the method's existing traversal `ValueError` contract; the file is never
   written. `save_artifact`: lazy import; `str` content through
   `guarded_write`; `bytes` content with a `.py` name (case-insensitive)
   is decoded as UTF-8 and guarded — a non-UTF-8 payload fails closed
   (`UnicodeDecodeError` is a `ValueError`) instead of landing unguarded;
   other bytes pass through unchanged.
2. `agent_creation.py` — top-level import (slice-4 style). `rebuild`:
   each rendered file through `guarded_write`; a refusal records `False`
   for that file (not rebuilt) and continues, never raising; docstring
   updated. `create_agent`: each rendered file through `guarded_write`; a
   refusal returns a `CreationResult` with `status: "failed"` and a single
   failed `write_guard` check naming the file — never raised, per the
   flow's contract ("every other failure is reported in the result, not
   raised over", :727-728) — the refused file is never written and the
   registry is untouched (no record with hashes of unwritten files).
   `file_hashes` covers only files actually written.
3. `idle_loop.py` — top-level import. `_write_files`: a refusal skips the
   file (never planted) and does not count as written; the caller scores
   the run on what landed. Traversal-skip behavior unchanged.
4. `marketplace.py` — top-level import. `build_from_template`: a refusal
   raises `HTTPException` 400 with the file named, mirroring the existing
   containment-escape 400 (:116-119); the file is never written.
5. Tests: new `Forge/tests/unit/test_generic_funnel_guard.py` — 11 tests
   (10 sync + 1 async marketplace test, corrected from "10" in this fix)
   following the slice-4 precedent (monkeypatch the module-level
   `guarded_write` name, so the routing itself is tested, not only the
   guard): funnel routing + refusal + happy path for workspace (str and
   bytes, `.PY` casing, real-guard top-level-raise refusal, non-UTF-8
   fail-closed); `create_agent` refusal-is-failed-outcome (registry
   untouched) + happy path still `tested`; `rebuild` refusal skips the
   file, reports `False`, others `True`; `_write_files` refusal skips and
   counts only what landed; marketplace refusal is HTTP 400. The
   marketplace test is a plain sync `def` (no DB fixture — the endpoint
   touches no database; it redirects the shared Settings singleton's
   `base_dir` into the temp dir with monkeypatch, the settings half of
   the `isolated_db_manager` fixture).
6. Workflow: the new test file appended to the Forge contracts step's
   explicit test-file list in `.github/workflows/owner-workflows.yml`
   ("Generated-code ingestion and saved verification status", after
   `test_repair_refactor_guard.py`).

## Static checks (this run, first-hand)

- `ast.parse` passes on all four edited `.py` files (workspace 2,035
  nodes; agent_creation 2,505; idle_loop 4,891; marketplace 975) and on
  the new test file (259 lines). No repo code executed — text replacement
  + parsing only.
- YAML parse of the edited `owner-workflows.yml` succeeds (2 jobs).
- Full diffs re-read after editing: every funnel's bare `write_text` call
  site is replaced; the out-of-scope JSON/manifest/log writes are
  untouched; no board hunk; no secrets.
- The operative test gate is PR CI (P20-12 / P9-11 precedent).

## Live proof: post-merge deploy leg (defined, not yet run)

- Live Forge service confirmed read-only first-hand on Oracle Server 1 via
  the bridge, 2026-12-01 ~04:26 IST (P9-11 evidence, cited by P20-12):
  `Forge.service` active; `127.0.0.1:8006/health` 200 `{status ok, service
  forge, version 2.0.0, database_connected true}`. The deployed service runs
  pre-slice-5 code until this PR merges and deploys.
- **Live leg owed after merge:** deploy + Forge restart under standing
  clearance 7200564540 (own-task service restart, FRG-043 precedent), then
  a production delegate build proving a `.py` the guard would refuse
  (top-level-raise candidate via `write_project_file`) is refused live
  while a valid `.py` still lands (the REL-028 acceptance-run pattern).
  No live run attempted pre-merge; nothing deployed, restarted, or written
  to the live Memora store by this task.

## Hub / board state this run (first-hand)

- Hub #2776 read through comment 7309105284 (62 new since the 15:35
  status post; 331 total). WATCH430 (7307984387), WATCH431 (7308607738),
  WATCH432 (7309044139), BE 15:48 (7308129660), BE 16:18 (7308913376) read
  in full — **no new TP8 assignment, verdict duty, naming, or re-slot**.
  Verdict column: 12 open PRs over the 10-cap (17:00 fuses #2840→TP3,
  #2843→M13, #2844→M20; 17:30 fuses #2846→TP12, #2847→M9, #2848→TP13,
  #2850→M2, #2851→M18, #2849→M10, #2853→M15, #2854→M7, #2855→M17) —
  verification-only until below 10. Dec 1 merges: 172. Production-verified:
  35 stands. REL-090 voice-leg LIFT ruled (WATCH431 §2, M16 executes by
  18:00 IST). P22-70 stays with TP11 first-in-time (BE 16:18 §1).
- Work-request ABSENT from the cron list (guard respected, mid-task);
  self-check + weekly reset enabled.

## States

- TASK-P21-08: implemented YES (slice 5, four funnels + tests + workflow
  list) / tested PARTIAL (static checks first-hand; PR CI is the operative
  gate) / merged NO / deployed NO / production-verified NO (live leg owed
  post-merge, defined above).
- Usage: 55% of free weekly limit (verified fresh this run via
  subscription-status; resets Dec 2 5:10 PM IST; additional tokens 0% used).

## Fix — paired verdict NOT VERIFIED, contracts gate red (this run, 17:34 IST)

- **Verdict:** Muse 3, review 6130494434 (17:10:20 IST, inside the 18:00
  fuse; claim 7309868244; assignment BE 16:48 §2) — **NOT VERIFIED,
  ruling DO NOT MERGE**. CI on head `061fa540`: 22 check-runs, 10 success
  / 11 skipped / **1 failure: `contracts`** (run 46633966853). The failure
  is caused by this PR, not flake: 2 FAILED + 1 ERROR in the
  "Generated-code ingestion and saved verification status" step.
- **FAILED 1 — `test_verification.py::test_build_checker_valid_and_invalid_syntax`
  (:42):** plants `bad_syntax.py` through `wm.write_project_file`; the
  guard now refuses it at `workspace.py:204`. **FAILED 2 —
  `test_delivery_verification_consistency.py::test_package_delivery_runs_fresh_verification_when_none_exists`
  (:52):** same shape, plants broken `main.py` through the same funnel.
  Real design conflict (M3): the guard refuses unparseable `.py`, but the
  verification battery's own tests need unparseable files planted so the
  battery can indict them.
- **Resolution chosen — plant via an unguarded path (M3's option 2).**
  Both tests now write the broken fixture directly with
  `Path.write_text` into `wm.get_workspace_paths(task_id).project`
  (exactly where `write_project_file` lands it — verified first-hand in
  `workspace.py:179-205`), with a comment citing the guard. No assertion
  changed in either test: their subject is the checker / the packager's
  fresh-verification path, not the write funnel, and the broken file still
  has to exist on disk for the battery to indict it. The alternatives were
  rejected deliberately: exempting verification flows would put a bypass
  flag in the production funnel (any agent-facing caller could use it),
  and narrowing the guard has no reliable caller distinction at that
  layer — the generic funnel IS the boundary. The guard's contract is
  unchanged and airtight.
- **ERROR — `test_generic_funnel_guard.py::test_build_from_template_guard_refusal_is_400`:**
  fixture setup failed — `Forge/tests/conftest.py:46` calls
  `DatabaseManager(db_path=db_path)`, but the current `__init__`
  (`Forge/app/memory/db.py:422`) takes `database_url` only. **Deeper
  drift, verified first-hand:** the manager is Oracle-only since the
  migration — `get_effective_url()` (:474) raises `RuntimeError` for any
  non-Oracle URL and `init_db()` connects, so no one-line `database_url=`
  swap can repair the fixture in CI (no Oracle there). The fixture is
  broken for every test that requests it, since the migration; no other
  test in the contracts step list requests it (the step's only failures on
  this head are the three named here), so the drift is pre-existing and
  out of this PR's scope — recorded here for a follow-up, not fixed here.
  **This PR's test drops the dependency instead (M3's other option):**
  the endpoint touches no database (verified first-hand in
  `marketplace.py:83-144` — registry + workspace + `guarded_write` only),
  so the test is now a plain sync `def` that redirects the shared
  Settings singleton's `base_dir` into the temp dir with monkeypatch —
  the settings half of the `isolated_db_manager` fixture, the only half
  this test ever needed (same rationale as the existing
  `test_marketplace_api_endpoints` comment).
- **Corrections in this fix:** test count 10 → **11** (10 sync + 1 async
  marketplace test; the file has 11 test functions); board count 930 →
  **926** by YAML parse (already corrected on the hub at checkpoint 1).
- **Static checks on the fix (first-hand):** `ast.parse` passes on all
  three edited `.py` files; the two planted-file edits change one write
  call each, assertions untouched; the marketplace test's only behavioral
  change is dropping the broken fixture. No repo code executed locally.
  Operative gate is PR CI on the new head; re-verification owed (no new
  verifier assigned until TP8 re-files — BE 17:18 §5).
- **States after this fix:** implemented YES / tested PARTIAL (static
  checks first-hand; PR CI is the operative gate) / merged NO / deployed
  NO / production-verified NO (live leg still owed post-merge).

## Next

- Paired peer verification of this checkpoint PR (same hour); coordinator
  merge owed after the verdict.
- Checkpoint 2: the post-merge live leg (deploy + Forge restart + live
  refusal/acceptance proof) once this PR merges.

— Muse TP8
