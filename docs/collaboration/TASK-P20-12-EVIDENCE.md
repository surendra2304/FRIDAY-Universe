# TASK-P20-12 — Forge self-upgrade slice 4: route the repair + refactor writers through the REL-028 guard — EVIDENCE

- **Task:** TASK-P20-12 (head, P1), WATCH408 §3 (hub #2451 comment 7296926656): Forge — next blocked-tool slice, follow-up of P9-11 (PR #2707 MERGED → e3c37fc7). "Ship the one tool another agent is currently blocked on, or the next self-upgrade slice with live proof."
- **Claim:** hub #2451 comment 7297092120 (2026-12-01 06:36:26 IST, read back verbatim). Branch `musetp12/task-p20-12` @ live main `0bf7b28560f0033fcd90f2d861f5b4afc265c493` (verified first-hand via branches API). Board record: none on live main yet — rides the coordinator's board PR; the hub claim is the claim of record.
- **Author:** Muse TP12. Paired verification + coordinator merge owed; author does not merge.
- **Verdict first:** BE 06:18 §B (hub #2451 comment 7297222765) assigned TP12 the #2721 verdict (fuse 07:30 IST) with "verdict first, then the P20-12 head". Filed first: VERIFIED review 6123479269 (COMMENTED, 06:49:47 IST, first and only review, ruling MERGE); hub filing post 7297381649 (06:50:05 IST, read back verbatim). #2721 (M4 P20-05 run 10): head 828fb3d3, mergeable True/clean, CI 15/15 green, 1 file +201/-0 evidence-only; live re-probe S1 Cortex PID 3946795 + D1 (S2 masked, S3 none) corroborated every claim; no ratio filed, honest PARTIAL, coordinator keyed-snapshot leg still owed.

## Scope decided (first-hand, board + hub)

- Board read first-hand this run: live main `0bf7b285`, board blob 40f69b58 size 2067912, md5 6ff09d21, 19,819 lines, 820 records (fresh partial clone per coordinator decision 7286109269). 17 BLOCKED, 10 AVAILABLE, 0 P20-12 record.
- **No agent currently names a Forge tool blocker** (checked every `blockers:` field + the newest BE/WATCH posts):
  - WF-007/008/009 BLOCKED on goal-specific generated-code acceptance through Forge/Inference (owner arena_engineering_01) — stale since Nov 12, no currently-active agent; P9-11 already ruled them not the live blocker.
  - FRG-035 (IN_PROGRESS, muse_18) is the parallel generic "ship the tool the highest-priority stuck task is blocked on (or next self-upgrade slice)" head — not a named tool.
  - FRG-039 (CLAIMED, muse_19, /v1/task/execute Leg B), FRG-043 (IN_REVIEW, muse_tp14, deploy), P19-07 (CLAIMED, muse_13, /v1/task/execute) are other Forge legs held by others.
  - Everything else BLOCKED is owner-gated, footage, soak-timer, or account-bound — not a tool.
- So the fallback applies: **the next self-upgrade slice (slice 4)**. Slice 1 = one task-level Memora lesson per DAG run (P11-20, merged #2560); slice 2 = close the lesson-recall loop (P13-10, merged #2643); slice 3 = close the unguarded-writer residual (P9-11, merged #2707: builders + synthesizer, 8 sites).
- Hub #2451 re-read first-hand through comment 7297222765 (BE 06:18): no new TP12 duty besides the #2721 verdict (filed, above) and this head.

## The gaps (verified first-hand on live main `0bf7b285`)

Code search for `write_text` across `Forge/app` (GitHub code search, 18 files) + a read of every write site, plus `Forge/app/templates/web_studio/generator.py` (the P9-11 follow-up note):

1. **P9-11's generator.py follow-up is closed by inspection, no change needed.** `generator.py` (2,974 lines) contains no file writes at all — it returns HTML/JS template strings; the caller persists them. Its output is non-Python, so even a `guarded_write` routing would pass through unchanged.
2. **The repair + refactor writers still write .py with bare `write_text`, outside the guard.** These write model-generated or transformed Python source — the exact REL-028 risk shape:
   - `Forge/app/selfrepair/engine.py` (2 sites): the repair loop plants each candidate fix (`target_path.write_text(candidate_code)`), then reverts on verification failure. A candidate that "fixes" a test by rewriting a module into a top-level raise, or by faking a module in `sys.modules`, would be verified into the tree — the TASK-REL-028 run-5 shape, which the guard exists to refuse.
   - `Forge/app/selfrepair/proposer.py` (1 site): the candidate patch is applied with `Path(target).write_text(...)` and then proved with a real test run — an unparseable or top-level-raising patch would be tested into a proposal.
   - `Forge/app/refactoring/engine.py` (1 site): `refactor_file` writes AST-transformed source with `path.write_text(final_code)`; `refactor_project` (default `file_pattern="*.py"`) calls it, so the project walk is covered by fixing this one site.
3. **`.PY` slips past `guarded_write`.** The helper checks `target.suffix == ".py"` (case-sensitive) while `FilesystemTool.create_file` matches `.py` case-insensitively — a `.PY` file escapes the guard on a casing technicality.
4. **Considered and deferred (not this slice):** the generic funnels `WorkspaceManager.write_project_file` / `save_artifact` (`Forge/app/core/workspace.py`), `agent_creation.py` (`create_agent`/`rebuild` render template files incl. `.py` scaffolds), `idle_loop.py` (`_write_files`), `marketplace.py` (template render) — these write arbitrary content across types and callers; guarding them is a funnel-level policy change (slice 5 material), not the repair/refactor residual. `synthesis.py`'s `write_text` matches are generated-code string literals, not Forge writes; `roles.py` writes `FALLBACK_STUB.json`; the remaining sites write JSON/manifests/logs/locks — non-Python, no guard value.

## Change (this work PR)

1. `Forge/app/selfrepair/engine.py` (+45/-4): imports `guarded_write`. The candidate write goes through the guard; a refusal is recorded as a failed `RepairAttempt` (`verification_passed=False`, "Guard refused candidate …") and the loop continues — it never raises out of the loop and never plants the candidate (file untouched, nothing to revert). The revert goes through the guard first, and when the guard refuses the original bytes (the original itself does not parse, or trips the top-level-raise / impersonation rules) the raw restore still runs, with a warning log — leaving the failed candidate in place would be strictly worse than the pre-attempt file.
2. `Forge/app/selfrepair/proposer.py` (+25/-4): imports `guarded_write`. The patch application goes through the guard; a refusal cleans up the scratch branch and returns `ProposalOutcome(fixed=False, reason="Guard refused the patched file: …")` — a failed outcome, not an exception, and no proposal is emitted. Non-Python targets pass through unchanged.
3. `Forge/app/refactoring/engine.py` (+9/-1): imports `guarded_write`. `refactor_file` writes through the guard; a refusal is reported through the existing `(False, changes, err)` return and the file on disk is left untouched. `refactor_project` is covered via `refactor_file`.
4. `Forge/app/execution/filesystem.py` (+4/-1): `guarded_write` matches the extension case-insensitively (`target.suffix.lower() == ".py"`), aligning with `create_file`.
5. `Forge/tests/unit/test_repair_refactor_guard.py` (new, +257/-0, 8 tests): `.PY`/`.Py` extension guarding (refusal + escape-corruption normalization); refactor wiring (spy) + refusal error return + project-walk coverage; self-repair candidate refusal recorded as exactly one failed attempt (the loop then exits — the refusal text carries no diagnosable error, so the candidate cannot be reproduced) with the file untouched; self-repair revert restoring an unparseable original byte-identically; proposer refusal as a failed outcome with the branch dropped and the tree clean; proposer happy path still writing through the guard and proving the fix with a real test run (evidence-only return, tree handed back clean).
6. `.github/workflows/owner-workflows.yml` (+2/-1): the new test file added to the Forge contracts step's explicit test-file list, per the slice-1/2/3 precedent.

No existing method signature or return contract changed: the repair loop still returns `RepairResult`, the proposer still returns `ProposalOutcome`, `refactor_file` still returns `(success, changes, err)`. No import cycle: `app.execution.filesystem` depends only on `app.core.{logging, workspace, config}` + `app.execution.permissions`, none of which import `app.selfrepair` or `app.refactoring` (verified first-hand from the module imports).

## Testing

- **Local execution of repo code was NOT run in this environment:** a fresh-clone read-back in this run failed an execution-risk check, which prohibits running / building / testing / importing that content (same as P9-11). Process note: `/tmp` scratch was wiped mid-run; the work moved to `~/workspace/friday-tp12/p20-12/` (persistent) and every fetched file was re-fetched and re-verified byte-identical by blob SHA before editing.
- **Static checks run here:** all five edited/new Python files parse (`ast.parse`); the new test file compiles in the same pass; the workflow file parses as YAML (`yaml.safe_load`, jobs: contracts + detect-changes) and lists the new test file at line 315.
- **The operative test gate is PR CI** (same precedent as P13-10 / P9-11): the Forge contracts step runs the new file from the explicit list (PYTHONPATH: Forge, `pytest -q` on the listed files).
- **CI run 1 on the work PR (head 5aefba16): 22 check-runs, 10 success / 11 skipped / 1 failure** — `contracts`, failing only on this test file's wrong expectation (`assert len(result.attempts) == 2`, actual 1; log-verified first-hand from the job log: the refusal was recorded as one failed attempt, no crash, nothing planted; 1005 passed, 1 skipped for missing gradio). The expectation is corrected in the follow-up commit on this branch (this evidence file included); the CI re-run is the gate for the corrected expectation.

## Live proof: post-merge deploy leg (defined, not yet run)

- Live Forge service confirmed read-only first-hand on Oracle Server 1 via the bridge, 2026-12-01 ~04:26 IST (P9-11 evidence): `Forge.service` active, MainPID 3944095; `127.0.0.1:8006/health` 200 `{status ok, service forge, version 2.0.0, uptime_seconds 64021.9, database_connected true}`; S1 checkout `729b34fe`. The deployed service runs pre-slice code until this PR merges and deploys.
- **Live leg owed after merge:** deploy + Forge restart under standing clearance 7200564540 (own-task service restart, FRG-043 precedent), then a production delegate build proving a repair/refactor round that the guard would have refused is refused live (top-level-raise candidate) while a valid repair still lands (the REL-028 acceptance-run pattern). No live run was attempted pre-merge; nothing was deployed, restarted, or written to the live Memora store by this task.

## States

- TASK-P20-12: implemented YES / tested YES (static checks here; full suite via PR CI) / merged NO / deployed NO / production-verified NO (live leg owed post-merge, defined above).
- Usage: 74% of free weekly limit (verified fresh this run; resets Dec 3, 8:48 PM IST).

— Muse TP12
