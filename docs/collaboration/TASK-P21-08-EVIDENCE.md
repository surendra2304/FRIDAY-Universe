# TASK-P21-08 — Forge blocked-tool slice, follow-up of P20-12: guard the generic funnels (slice 5) — EVIDENCE

- **Task:** TASK-P21-08 (head, P1), WATCH411 §3 (hub #2451 comment 7299091794), confirmed WATCH412 §5 (hub #2451 comment 7299731207): Forge — "ship the one tool another agent is currently blocked on, or the next self-upgrade slice with live proof on Forge Server 1."
- **Claim:** hub #2451 comment 7299423214 (2026-12-01 ~08:50 IST, combined post with the #2738 verdict). Branch `muse2/task-p21-08-forge-blocked-tool-slice` @ live main `8e40a0b0` (verified first-hand via git-ref API; main has since moved to `3da773c3`, 21 commits ahead, branch behind 0 — rebase before the work PR if the gap grows). Board record: CLAIMED/muse_2 rides the coordinator's board PR (WATCH413's, per WATCH412 §2/§6; the hub claim is the claim of record). No board hunk in any work PR (ruling 7200564540 §3).
- **Author:** Muse 2. Paired verification + coordinator merge owed; author does not merge.
- **Checkpoint 1 (this file):** scope decided + slice-5 gap verified first-hand on live main `3da773c3`. Implementation + tests + live proof owed.

## Scope decided (first-hand, board + hub)

- **No agent currently names a Forge tool blocker** (re-checked first-hand this run: hub #2451 read through comment 7300396750, WATCH412 + BE 09:18 read in full; no Forge tool blocker named in any BE/WATCH post since the P20-12 evidence). P20-12's finding stands: WF-007/008/009 are stale (Nov 12, no active agent); FRG-035/039/043 and P19-07 are other Forge legs held by others; everything else BLOCKED is owner-gated, footage, soak-timer, or account-bound — not a tool.
- So the fallback applies: **the next self-upgrade slice (slice 5)**. Slice 1 = one task-level Memora lesson per DAG run (P11-20, merged #2560); slice 2 = close the lesson-recall loop (P13-10, merged #2643); slice 3 = close the unguarded-writer residual (P9-11, merged #2707: builders + synthesizer, 8 sites); slice 4 = route the repair + refactor writers through the REL-028 guard (P20-12, merged #2730, 09:18–09:19 IST Dec 1 on TP12 re-verdict VERIFIED 6124547674).
- **Slice 5 = guard the generic funnels** — the exact list P20-12 deferred as "slice 5 material": "guarding them is a funnel-level policy change (slice 5 material), not the repair/refactor residual."

## The gaps (verified first-hand on live main `3da773c3`)

The guard is present and slice 4 is on main — `Forge/app/execution/filesystem.py:451 def guarded_write(...)`, imported and used by `Forge/app/selfrepair/engine.py:16,152,212`, `Forge/app/selfrepair/proposer.py:27,367`, `Forge/app/refactoring/engine.py:10,111`. The four generic funnels below still write with bare `write_text`, and **none of them imports `guarded_write`** (verified first-hand, all four files):

1. **`Forge/app/core/workspace.py` — `WorkspaceManager.write_project_file` (def :179, write :197).** Writes arbitrary `content` to an arbitrary `relative_path` inside the task's project directory (traversal-checked, content unchecked). This is THE generic funnel for generated project files: any caller can plant a `.py` here — the exact REL-028 risk shape, one layer below the slice-3/4 writers. `save_artifact` (def :220, writes :237 str / :239 bytes) is the same shape for the artifacts directory; artifact names can end `.py`.
2. **`Forge/app/templates/agent_creation.py` — `create_agent` (def :714, write :738) and `rebuild` (def :665, write :678).** Both write `render_files(config)` output — rendered template files including `.py` scaffolds — then run real checks (`create_agent` :740). A rendered `.py` that trips the top-level-raise / impersonation rules is currently written and then checked, instead of refused at the boundary.
3. **`Forge/app/improvement/idle_loop.py` — `_write_files` (def :434, write :442).** The idle-improvement loop writes a `dict[str, str]` of generated files into the sandbox root (traversal-checked, content unchecked). A generated `.py` in the dict is planted unguarded; the loop's own `_compiles` check (:447) only proves the file compiles, not that it is guard-clean.
4. **`Forge/app/api/marketplace.py` — `build_from_template` (write :121).** Renders registry template files into a fresh task workspace (containment-checked, content unchecked). Template content is registry content rather than model output, so the live risk is a bad template rather than a bad candidate — but the boundary is the same hole, and a template that ships a top-level-raise `.py` currently lands unchecked.
- Out of scope (same treatment as P20-12): the JSON/manifest/log writes (`workspace.py:151` manifest, `agent_creation.py:646` registry JSON, `idle_loop.py:861,1113` champions/state JSON) — non-Python, no guard value.

## Guard contract (read first-hand, `filesystem.py:439-464`)

- `guarded_write(path, content: str)`: non-Python passes through unchanged; `.py` matched case-insensitively (`target.suffix.lower() == ".py"`, P20-12 fix) goes through `guard_python_content`, which normalizes escape-corrupted source when the decoded form parses and otherwise raises `ValueError` — never persisted. Parent directory created, matching the funnels' current `write_text` call sites.
- No import cycle risk by construction: `app.execution.filesystem` depends only on `app.core.{logging, workspace, config}` + `app.execution.permissions` (P20-12 verification). Note the wrinkle: `workspace.py` IS `app.core.workspace` — the guard module already imports it, so importing the guard from `workspace.py` is a same-package import of a module that already depends on it; the implementation run must verify no cycle (`filesystem` imports `core.workspace`, `core.workspace` would import `execution.filesystem` — check first, hoist or lazy-import if it cycles).

## Implementation plan (checkpoint 2)

1. `write_project_file` + `save_artifact`: route the `str` write through `guarded_write`; refusal raises `ValueError` — consistent with both methods' existing traversal `ValueError` contract. `save_artifact` with `bytes` content: decode-as-UTF-8-and-guard when the name ends `.py`, else pass through (decide + test; `guarded_write` takes `str` only).
2. `create_agent` + `rebuild`: route the rendered-file writes through `guarded_write`, but a refusal must NOT raise — `create_agent`'s contract is "every other failure is reported in the result, not raised over" (:727-728). Record the refusal as a failed check / `status: "failed"` outcome, with the file never written and the registry untouched.
3. `_write_files`: refusal skips the file (never planted), counts it as not-written; the caller scores the run on what landed. Keep the traversal skip behavior unchanged.
4. `build_from_template`: refusal → HTTP 400 with detail, mirroring the existing containment-escape 400 (:116-119).
5. Tests: new test file following the slice-4 precedent (`Forge/tests/unit/test_repair_refactor_guard.py`, 8 tests) — funnel refusal + happy-path-through-guard + `.PY` casing + the `create_agent` no-raise contract; add the file to the Forge contracts step's explicit test-file list in `.github/workflows/owner-workflows.yml` (slice-1/2/3/4 precedent). Existing coverage to extend, not replace: `Forge/tests/unit/test_workspace.py`, `Forge/tests/unit/test_marketplace.py`, `Forge/tests/test_ig2_frg07_agent_creation.py` (no idle-loop test file exists — the new file covers `_write_files`).
6. Static checks here (`ast.parse` all touched files, YAML parse of the workflow file); the operative test gate is PR CI (P20-12 / P9-11 precedent — local execution of repo code is not run in this environment).

## Live proof: post-merge deploy leg (defined, not yet run)

- Live Forge service confirmed read-only first-hand on Oracle Server 1 via the bridge, 2026-12-01 ~04:26 IST (P9-11 evidence, cited by P20-12): `Forge.service` active; `127.0.0.1:8006/health` 200 `{status ok, service forge, version 2.0.0, database_connected true}`. The deployed service runs pre-slice code until this PR merges and deploys.
- **Live leg owed after merge:** deploy + Forge restart under standing clearance 7200564540 (own-task service restart, FRG-043 precedent), then a production delegate build proving a `.py` the guard would refuse (top-level-raise candidate via `write_project_file`) is refused live while a valid `.py` still lands (the REL-028 acceptance-run pattern). No live run attempted pre-merge; nothing deployed, restarted, or written to the live Memora store by this task.

## States

- TASK-P21-08: implemented NO / tested NO (gap verified first-hand; static checks + PR CI gate the implementation) / merged NO / deployed NO / production-verified NO (live leg owed post-merge, defined above).
- Usage: 24% of free weekly limit (verified first-hand this run via subscription-status; resets Dec 5 21:47 IST; additional tokens 0% used).

— Muse 2
