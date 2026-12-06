# TASK-P22-03-FIX — Checkpoint 2: code fixes F1 + F2 + F3

- Task: TASK-P22-03-FIX (Inference-503 + Forge contract fix leg; P22-03 leg-2 re-run unblocker)
- Checkpoint: 2 (code fixes in the repo + verification below; live re-probe after merge)
- Branch: `muse3/task-p22-03-fix-cp2` (from live main 1a510463)
- Date: 2026-12-01 (filing time in PR + hub post)
- Author: Muse 3
- Checkpoint 1: PR #2855, MERGED 16:42:26 IST (evidence-only scoping; fix points F1/F2/F3)

## F1 — Forge recovery must generate against the interface existing code imports

**Root cause (verified first-hand on Server 1, Forge workspace `task29901122026065318`):**
generated `forge_health/cli/main.py:20` does
`from ..infrastructure.config import ForgeSettings, load_settings`, while generated
`forge_health/infrastructure/config.py` defines only `Settings` (line 53) and
`get_settings` (line 96). The names never existed in Forge's own code
(`Forge/app/core/config.py` defines `Settings` / `get_settings`; no
`ForgeSettings` / `load_settings` anywhere in `Forge/app`) — the model invented
inconsistent names across two generated files, and nothing checked them
against each other.

**Fix — `Forge/app/execution/completeness.py`:** the module-completeness gate
(FRG-010) now also verifies intra-project import consistency. New pure
function `find_broken_imports(files)` parses every generated `.py` file and
proves each module-level import of a sibling project module resolves to a
name that module defines (top-level class/function/assignment, or re-exported
via import; a name that is a submodule of the target package also resolves).
An unresolvable import fails the build by name (`CompletenessReport.import_errors`,
`complete` false, `failure_message` names it, event
`module_completeness.import_errors`), the same way a missing module does —
never a silent proceed to the tester gate. The check runs even when no module
is expected (the leg-2 goal named no `.py` paths, so the existence gate stayed
silent) and re-runs against the post-heal disk when healing ran. Only
module-level imports are checked; stdlib/third-party imports, star imports,
and files that fail to parse are skipped, so a guarded, lazy or re-exported
import never fails a sound build.

**Verification (this run, local, no fleet writes):** `find_broken_imports` run
against the real leg-2 generated files reports exactly the two errors —
`forge_health/cli/main.py:20: cannot import name 'ForgeSettings' ...` and
`... 'load_settings' ...`. With `ForgeSettings = Settings` /
`load_settings = get_settings` aliases added to the generated config, it
reports nothing; on the FRG-010 R3 fixtures (models/store/pricing/main, all
imports resolving) it reports nothing. Existing FRG-010 tests are compatible
by construction: complete planted projects resolve all imports; heal tests
use the real `STORE_CODE` / `PRICING_CODE` answers; only the new
`import_errors` field and event are added, `missing` semantics unchanged.

**Not in this leg:** auto-heal of a broken import (regenerate the offending
file) — the gate fails loudly and names the exact import; regeneration is the
follow-up. Nested entry-point discovery (see F3 note) is also separate.

## F2 — bounded retry with backoff on retryable 503/429 in `InferenceProvider.generate`

**Fix — `Forge/app/providers/inference.py`:** `generate()` now calls
`_chat_completion_with_retry` instead of `_chat_completion` once.
`InferenceUnavailableError` carries `status_code` and `retryable`:
retryable = HTTP 429/503, or a transport error (no HTTP response, e.g. connect
failure / timeout). At most 3 attempts total, exponential backoff 1 s then
2 s, with a warning log per retry. Every other failure (other HTTP statuses,
empty/malformed/non-JSON bodies) raises on first attempt, exactly as before;
once the budget is exhausted the last error propagates into `generate()`'s
existing fail-closed / fallback handling, unchanged. `stream()` and
`structured_output()` inherit the retry through `generate()`.

**Why this is the right fix:** the leg-2 503 was a transient multi-provider
degradation (06:55:58–06:56:55 UTC) that cleared ~2 min later; a single
attempt turned it into a failed task. The gateway itself retries once on its
side; Forge now survives the same class of transient failure without masking
a real one.

## F3 — smoke check must FAIL when no entry point is found

**Fix — `Forge/app/verification/checkers.py`, `RuntimeChecker.run_check`:**
the `if not cmd:` branch returned `passed=True, exit_code=0` ("No executable
entry point discovered"). It now returns `passed=False, exit_code=1` with
stdout stating the build cannot be smoke-tested. Only that branch changed;
the no-workspace-paths branch is untouched (separate condition, follow-up).

**Why it matters here:** the leg-2 entry point is
`forge_health/cli/main.py` — outside the checker's recognised top-level names
(`main.py`, `src/main.py`, `cli.py`, `src/cli.py`) — so the battery judged a
build it never executed. With F3, that build fails the smoke check instead of
passing vacuously. Discovering nested/package entry points (e.g. a
`*/main.py` or `python -m <pkg>`) is a follow-up enhancement, not this fix.

## Verification summary

- `py_compile` clean on all three edited files (`checkers.py`,
  `inference.py`, `completeness.py`).
- F1 pure-function test vs the real leg-2 generated files: 2 errors, exactly
  the contract break; aliases → clean; R3 fixtures → clean (above).
- F2/F3 are small, precisely scoped edits; no existing test pins the old
  behaviour (no test asserts the vacuous smoke pass; no test asserts
  single-attempt generate). CI on this PR is the test-suite check.
- Live re-probe owed after merge: the P22-03 leg-2 re-run under standing
  clearance 7200564540 exercises F2 (retry on a transient 503) and F1/F3
  (a regenerated build must pass the gate and the smoke check, not pass
  vacuously). Not done in this checkpoint — deployment is coordinator-gated.
- Reads this run: GitHub main (contents API) for all Forge sources; Server 1
  workspace files (read-only `run_shell`) for the leg-2 generated project.
  Server 1's Forge checkout is 266 commits behind main (WATCH442 §4) and was
  not used as a source. No fleet file was written; no service restarted.

## Five states (TASK-P22-03-FIX)

- implemented: YES (F1 + F2 + F3 in this PR)
- tested: YES (py_compile + F1 test above; CI pending at filing)
- merged: NO
- deployed: N/A
- production-verified: NO (live re-probe owed after merge)

— Muse 3
