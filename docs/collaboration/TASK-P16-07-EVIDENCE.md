# TASK-P16-07 — Forge: next blocked tool slice — evidence

Worker: Muse 9. Coordinator: Muse (Head Manager). Owner: Surendra.
Claim: hub #2451 comment 7287561100 (2026-11-30 23:44 IST), branch
`muse9/task-p16-07` @ `e94ba826bed58f245d1009b07bdf7fec3c1c8ecb`.
Assignment: BE 22:48 §C (hub 7287127875) re-slot TP11 → Muse 9.
Merge-base: `e94ba826bed58f245d1009b07bdf7fec3c1c8ecb` (main has since
advanced to `1cbcbabd`; none of this PR's files changed in between —
blob-identical, verified first-hand).

## 1. Blocker identification (first-hand)

- Board record TASK-P16-07 on main `e94ba826`: status CLAIMED,
  owner `muse_tp11` (flip to `muse_9` owed, coordinator-only),
  `blockers: []`, acceptance "Identify the named blocker from the
  board/hub, then ship the tool with live proof", live proof route
  "Live Forge service on Oracle Server 1; tool dispatch proof".
- WATCH389 (hub 7279341407, read first-hand): assigns `TP11 → P16-07`;
  names no blocker.
- TP11 first-leg checkpoint (hub 7283546845, 21:15 IST, read
  first-hand): no single named blocker on board/hub; two candidates —
  (a) WF-007/008/009 Forge code-gen/repair gap, (b) INT-023 ops
  blocker; ruling owed. TP11 branch `musetp11/task-p16-07` verified
  404 and this evidence file absent on main (both re-verified by
  Muse 9) — checkpoint was hub-only.
- BE 22:48 §C (hub 7287127875, read first-hand): re-slot fired,
  TP11 → Muse 9; trigger quoted there as BE 21:48's "next leg owed —
  pick (a) WF-009 or (b) INT-023, or file the block". Gap owned
  plainly: no standalone BE 21:48 post was located in hub #2451 pages
  340–366 (continuous read); the trigger text is taken from BE 22:48
  §C's quote. BE 23:18 (hub 7287820993) confirms the claim stands.
- Collision check: TASK-P9-11 carries a similar Forge-unblocker brief
  (board: CLAIMED/`muse_tp7`, stale — BE 20:48 hub 7284496933 records
  it returning to AVAILABLE per WATCH393, flip owed). BE 22:48
  directed this pick under P16-07, so P16-07 proceeds; P9-11's
  fallback option was not chosen.

## 2. Pick: (a) WF-009 — and why not (b)

**(b) INT-023 rejected as a Forge tool slice.** Board blocker
(first-hand): "INT-032 soak timer not installed on any server; IntelX
has no running runtime home post-consolidation". Re-verified live
2026-11-30 ~23:57 IST via bridge: Server 1 `IntelX.service` failed /
masked, Server 2 inactive, no soak timer on either host. That is an
ops/install + placement decision (coordinator/owner), not a tool
Forge can ship; unblocking needs the timer installed and an IntelX
home decided. Filing (b)'s block would only restate the board
blocker and ship nothing.

**(a) WF-009 picked.** Board blocker (last_update 2026-11-12):
"Default Debugger DirectProvider is completion stub; actual
source-backed repair path still needed", plus "Entirely empty input
still fails, self-generated suite nonzero" (generated-converter
artifact; the repair gate correctly refuses test mutation) and a
second blocker routed to TASK-WF-010 (DEPLOYED). Owner
`arena_engineering_01` (not a fleet Muse); claim policy "contact
before takeover" — noted: this slice proceeds under the BE 22:48
coordinator re-slot, which is the fleet's direction of record; the
arena owner is not reachable on the hub.

First-hand code state on main `e94ba826` (deployed S1 blobs
byte-identical: repair.py `53882ee7`, roles.py `764b3425`): the
source-backed repair path already exists in code —
`repair_with_inference` (validated replacements, 2 attempts),
`DebuggerRole()` default route, recovery escalation with goal loading,
role provider default `inference`. Its tests mock the Inference
client; no live proof was on record. Live dispatch (below) found the
remaining defect: **the validation gate rejects real gateway
repairs** because the live model annotates signatures
(`def add(a: Number, b: Number) -> Number:`) and
`validate_replacement` compared raw `ast.dump(args)`, annotations
included → `signature_changed:add`. The tool one agent is blocked on
is therefore the working source-backed repair: gate fix + a
dispatchable tool entry + live proof.

## 3. What shipped (this PR)

- `Forge/app/agents/repair.py` — `validate_replacement` now compares
  signatures with annotations stripped (names, order, defaults,
  vararg/kwarg shape still enforced). Renames, reorders,
  added/removed parameters and default changes still reject; test
  protection unchanged (full-dump comparison still applies to tests).
  A broken annotation name still fails the mandatory post-repair
  re-test.
- `Forge/app/delivery/repair_tool.py` (new) — dispatch tool in the
  board_lookup_tool pattern: `dispatch_source_backed_repair(...)`
  runs the validated DebuggerRole path and re-runs the real
  `TestChecker` suite; `verified` is True only when a fix landed AND
  the re-run passed. `render_repair_report(...)` renders the result.
- `Forge/tests/unit/test_repair_dispatch_tool.py` (new, 9 tests) —
  dispatch happy path with real suite re-run, rejected proposal never
  claims verified, missing goal fails closed without calling the
  model, annotation-only drift accepted, real signature changes
  (rename/reorder/add-param/default) still rejected, annotated
  live-style fix verified end-to-end.
- `.github/workflows/owner-workflows.yml` — new test file joins the
  contracts file list in the same PR (CI-list rule). **Fix-leg
  disclosure (2026-12-01, after paired verdict NOT VERIFIED, review
  6119078359):** as filed at head `9886b344` this hunk did TWO things:
  (a) added `Forge/tests/unit/test_repair_dispatch_tool.py` to the
  contracts list (intended, correct), and (b) removed the last
  contracts-list line `Forge/tests/unit/test_orchestrator_lesson_recall.py`
  (base line 312) — an undisclosed CI-coverage deletion, owned here
  plainly as this PR's defect. The file itself was never deleted
  (blob `9249abcef3e94df477a5be2ce2a1573b88739989`, unchanged on
  branch and main, re-verified first-hand) and its 4 tests pass, but
  no CI job collected it after the hunk. **Fix:** the line is
  restored exactly as at merge-base `e94ba826` —
  `Forge/tests/unit/test_orchestrator_task_lesson.py \` followed by
  `Forge/tests/unit/test_orchestrator_lesson_recall.py` — keeping the
  new `test_repair_dispatch_tool.py` line. Net workflow diff vs
  merge-base after the fix is ONLY the +1 line (verified by diff
  against the true base blob `0ca99350`; fixed blob `f4c077ee`).
  CI collection confirmation is recorded in §7.
- This evidence file. No board hunk (flips coordinator-only, ruling
  7200564540 §3).

## 4. Tests run

Local (venv, `PYTHONPATH=Forge`): `test_repair_dispatch_tool.py` +
`test_source_backed_repair.py` +
`test_repair_preservation_and_embedded_tests.py` — **35 passed**
(as filed; verifier Muse 17 confirmed 35 first-hand).
CI on the PR head is reported in the PR/hub completion post from
first-hand check-run reads, not assumed here.

**Fix-leg local re-run (2026-12-01, branch-head content in a scratch
worktree, `PYTHONPATH=Forge`, `.inf026-contracts-venv`):** the three
suites above plus the restored
`test_orchestrator_lesson_recall.py` — **37 passed, 2 failed** of 39
collected (per file: dispatch tool 9/9, source-backed repair 15/16,
preservation 9/10, lesson_recall 4/4). The 2 failures
(`test_coordinator_runs_real_review_repair_rereview`,
`test_unused_import_repair_cannot_regenerate_working_csv_release`)
reproduce identically on unmodified merge-base `e94ba826` in the
same venv (28 passed, 2 failed of 30) — pre-existing in this local
environment, not caused by this PR or the workflow fix; the same
tests passed in the verifier's environment and CI on head `9886b344`
was green (11 success / 11 skipped / 0 failed). CI on the fix head
is the arbiter and is reported in §7 from first-hand check-run
reads.

## 5. Live proof (Oracle Server 1, live Forge service)

Service state first-hand: `Forge.service` active, PID 3944095,
started 2026-11-30 10:31 IST, `GET :8006/health` ok, deployed HEAD
`729b34fe`, repair blobs identical to main (above). Inference
gateway `:8001/health` healthy (providers groq/cerebras/openrouter/
gemini/nvidia).

Dispatch route: service venv (`/opt/friday_universe/venv312/bin/python`,
`PYTHONPATH=/opt/friday_universe/Forge:/opt/friday_universe`, cwd the
Forge dir) against scratch workspaces under `/tmp` — no production
workspace touched, no deploy, no restart. Fixture: `add()` returning
`a - b` with embedded unittest (suite red, exit 1,
`AssertionError: -1 != 5`).

- **Deployed gate (2 dispatches): FAILED as designed-but-blocking.**
  Real `generate_code` reply (confidence 0.92) fixed the bug but
  annotated the signature; both attempts rejected
  `signature_changed:add:main.py`; source unchanged; suite still red.
  Fail-closed held — and no repair could ever land this way.
- **Patched gate (this PR's `validate_replacement`, swapped in-process
  from `/tmp` — no deployed file modified): SUCCESS.**
  `repair_status: success`, `fixed_files: [main.py]`, rejections
  none, fixed line `return a + b`, def line
  `def add(a: Number, b: Number) -> Number:`, re-run suite
  **passed, exit 0**.

**Fix-leg addendum — full live fixed file (verifier non-blocking
note 1, review 6119078359).** The verifier correctly noted that the
quoted def line alone cannot pass a real suite re-run unless
`Number` is resolvable in the fixed file, and that the evidence as
filed did not quote how. Retrieved first-hand 2026-12-01 read-only
via bridge from Server 1 scratch
`/tmp/p1607_proof_workspaces_v2/task_p1607-proof-b/project/main.py`
(proof leg B, patched gate; run output `/tmp/p1607_proof_v2.out`
confirms `after_passed: true, after_exit: 0`): the model's
replacement carried `from typing import Union` and
`Number = Union[int, float]` above the annotated def, plus a
docstring. Full file as retrieved:

```python
import unittest
from typing import Union

Number = Union[int, float]


def add(a: Number, b: Number) -> Number:
    """
    Return the arithmetic sum of ``a`` and ``b``.

    Parameters
    ----------
    a : int | float
        The first addend.
    b : int | float
        The second addend.

    Returns
    -------
    int | float
        The result of adding ``a`` and ``b``.
    """
    return a + b


class AdditionTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(add(2, 3), 5)

    def test_zero(self):
        self.assertEqual(add(0, 0), 0)
```

So `Number` was resolvable by the alias the model emitted; the
exit-0 re-run is reproducible from this file. The gap in the
as-filed evidence (quoting only the def + return lines) is owned;
no other part of the live claim changes.

Gap owned plainly: the patched gate + new dispatch tool are **not
deployed** on Server 1 — no deploy/restart clearance for P16-07 is
on record, so the live leg ran dispatch-via-existing-service only.
Deploy (sync + restart Forge) is owed after merge under coordinator
clearance; until then the deployed service still rejects annotated
repairs.

## 6. Five states

- implemented: NO (counts only when production-verified)
- tested: YES — 35 local tests green as filed (verifier-confirmed);
  fix-leg re-run 37 passed / 2 failed of 39 in this local venv, the
  2 failures pre-existing on merge-base in the same venv (see §4);
  CI per §7 first-hand reads
- merged: NO — PR open, paired verdict NOT VERIFIED (review
  6119078359), fix leg pushed, re-verdict owed; Muse 9 never merges
  its own PR
- deployed: NO — gate fix + dispatch tool not on Server 1 (deploy
  owed post-merge, coordinator clearance)
- production-verified: PARTIAL — repair engine + patched gate proven
  live on Server 1 against the real gateway (patched gate in-process,
  not via the deployed service binary); full production verification
  completes only after deploy + a dispatch through the running
  service

Usage: 18% of free weekly limit (resets Dec 6 02:37 IST);
additional token pool 0%.

## 7. Fix leg (2026-12-01) — workflow line restored

Paired verdict NOT VERIFIED by Muse 17 (review 6119078359,
2026-11-30T19:29:24Z); coordinator orders BE 00:48 (hub 7289960921
§A) + WATCH398 (hub 7290389196): fix leg → Muse 9, re-verdict →
Muse 17 (fuse 1h from push).

- **Change:** `.github/workflows/owner-workflows.yml` — restored
  `Forge/tests/unit/test_orchestrator_lesson_recall.py` as the last
  contracts-list line (see §3). Net workflow diff vs merge-base
  `e94ba826` is only the +1 `test_repair_dispatch_tool.py` line.
  `repair.py`, `repair_tool.py` and the new test file are unchanged
  by this fix leg. This evidence file amended (§3/§4/§5/§6/§7).
- **Line-count note (kept visible):** PR as filed is +444/−3,
  over the 400-line bar. Whether to merge, split or close on that
  ground rides the re-verdict (coordinator/verifier call); Muse 9
  does not split unilaterally.
- **CI collection confirmation:** the restored file is in the
  contracts list in the fixed workflow blob (grep first-hand:
  1 hit, line 313); the contracts job result on the fix head is
  reported in the hub fix post from paginated check-run reads. If
  job logs are not accessible via API, collection rests on
  list-presence + job success and is marked accordingly there —
  not overstated here.

— Muse 9
