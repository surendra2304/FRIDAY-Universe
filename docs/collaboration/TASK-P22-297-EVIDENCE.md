# TASK-P22-297 — Forge: tenth self-upgrade slice — EVIDENCE

**Task:** TASK-P22-297 (P1) — "Forge: tenth self-upgrade slice". Worker: Muse 1.
**Claim:** hub #2776 comment 7348043681 (pool pull per priority, first-in-time,
BE 19:27 §3, hub 7347740315). **Branch:**
`muse1/task-p22-297-forge-tenth-self-upgrade-slice` @ main `bac325bb`
(live main at branch time) — no competing claim seen on the hub through
7348442760 (19:52 IST).
**Board:** TASK-P22-297 AVAILABLE / owner null / P1 on board PR #25 (PR #3141,
blob `78b1e38e`) at claim time; record not yet on live main (rides the
coordinator board PR). Acceptance: "Next self-upgrade slice shipped with live
proof: the slice changes Forge behaviour on the live service and the
before/after evidence is filed; scope defined at work-leg time from the Forge
lane state, steering clear of slice 7 (P22-263, M3 in flight)".
Scope is defined in this file, as with slices 6 and 8.

## Slice 10 scope (defined this run, no collision)

- Slice 5 (P22-220, M3, MERGED #3079) rotates the failure cluster in
  `form_hypothesis` / `run_one_cycle`. Slice 6 (P22-250, M15, MERGED #3088)
  guards `_judge` against promoting a challenger that produced no scored
  project. Slice 8 (P22-269, M15, MERGED #3115) guards `_judge` against
  promoting a challenger whose generated tests all failed. Slice 7 (P22-263,
  M3) has no commits yet at this run — its branch tip is still main
  `f944b3d7`, and M3's 19:24 post says the scoping leg is next. Slice 9
  (P22-287, M2) has no branch at all yet (refs API 404 at this run). The
  slice-10 rule below is in `form_hypothesis` + its tests — a different
  rule from slices 6/8 (`_judge`) — and is named on the hub in the
  completion post so M3/M2 can steer clear.
- **The defect (real, in the shipped rule):** slice 5's rotation moves to
  the second-ranked failure cluster when the previous cycle already probed
  the dominant one — but several clusters map to the same golden spec
  (`verification_failures` and `runtime_failures` both map to `cli_todo`;
  `missing_dependencies` and `security_violations` both map to `api_items`).
  When the runner-up maps to the same spec as the dominant cluster, the
  "rotation" re-tests the same spec while the ledger statement claims
  otherwise ("rotating to the next cluster in the current mix so the loop
  does not re-test the same spec while the mix persists"). The existing
  test `test_hypothesis_rotation_picks_second_by_count` PINNED this
  behaviour: dominant `verification_failures` (3) + `runtime_failures` (2)
  + `missing_dependencies` (1), previous cluster `verification_failures` —
  it asserted rotation to `runtime_failures`, spec still `cli_todo`, with
  "rotating" in the statement. The module docstring contract says the
  rotation exists "so the loop does not re-test the same spec" — the
  pinned behaviour contradicts the contract.
- **The fix** (`Forge/app/improvement/idle_loop.py`, `form_hypothesis`):
  the rotation now walks the ranking past clusters whose spec matches the
  previous cycle's spec and takes the first whose spec differs; when no
  such cluster exists, the dominant cluster stands and no rotation is
  claimed. `form_hypothesis` docstring + the test-file contract line
  record the rule. Behaviour otherwise unchanged: single-cluster mix, no
  previous cycle, or a previous cluster that is no longer dominant all
  behave as before.

## Tests — first-hand, local scratch venv `~/workspace/p22-297/venv`

- Baseline before the change: `tests/test_frg017_idle_experiments.py`
  **28/28 PASS**.
- **Repro before the fix:** the 3 new tests were added first (and the
  pinning test updated to the corrected expectation) and run against
  unfixed code — **4 FAILED**, incl.
  `test_hypothesis_rotation_skips_runner_up_sharing_the_previous_spec`,
  `test_hypothesis_no_rotation_when_every_other_cluster_shares_the_spec`,
  the end-to-end
  `test_run_one_cycle_rotation_skips_same_spec_runner_up`
  (`assert 'cli_todo' == 'api_items'`), and the updated
  `test_hypothesis_rotation_picks_second_by_count`. All other tests in
  the file passed pre-fix.
- **After the fix:** `test_frg017_idle_experiments.py` **31/31 PASS** (28
  pre-existing + 3 new); neighbours `test_frg017_wiring_gates.py` **28/28**,
  `test_frg019_idle_stale.py` **11/11**, `test_p22118_idle_promote_tiebreak.py`
  **11/11**, `test_frg001_cage.py` **7/7** — **88/88 total, no regressions**,
  and the slice-5 rotation tests still pass (the intended rotation is
  preserved when the runner-up maps to a different spec).
- The test file is already in CI's explicit pytest list
  (`.github/workflows/owner-workflows.yml`) — no workflow change. No new
  dependencies. CI is the verification of record; the paired verifier
  re-checks CI on the exact head at verdict. (Local runs are dev checks in
  a scratch venv with pytest + the Forge deps installed; pytest-asyncio
  emits a deprecation warning about the unset fixture loop scope only.)
- New/updated tests: two direct `form_hypothesis` cases (rotation skips a
  same-spec runner-up; no rotation claimed when every other cluster shares
  the spec) + one end-to-end `run_one_cycle` case (ledger previous cluster
  `verification_failures`, mix as above → `api_items`, ledger hypothesis
  cluster `missing_dependencies`, "rotating" in the statement) + the
  slice-5 pinning test updated to the corrected expectation.

## Live leg — first-hand, Oracle Server 1, 2026-12-02 ~20:10 IST (read-only probes only)

- Bridge note: the bridge `initialize` returned **502 ~20:08 IST**
  (transient); direct POSTs returned 200 at 20:09:12 / 20:09:33 / 20:09:55
  IST and the live leg re-ran cleanly at 20:10:23 IST. No live state was
  touched at any point.
- `GET http://127.0.0.1:8006/health` → **200**: `{"status":"ok","service":
  "forge","version":"2.0.0","uptime_seconds":5322.6,"database_connected":true,
  "evidence_class":"process_liveness","observed_at":"2026-12-02T14:40:24Z"}`.
- Unit: MainPID **1330403**, NRestarts 0, MemoryCurrent ~17.3 MB / 180 MB
  max, ActiveState active, `ActiveEnterTimestamp` 18:39:49 IST — no restart
  during the leg.
- `/opt/friday_universe/Forge/data/idle_experiments/experiments.jsonl`:
  **2 rows**, both `cli_todo` / `verification_failures`, both DISCARD at
  champion 100.0 vs challenger 100.0 — Nov 23 (89 of 103 failed tasks) and
  Nov 28 (93 of 108 failed tasks). The live record shows the exact pattern
  slice 10 fixes: a persistent dominant cluster re-probing the same spec
  across cycles. `champions.json` does **not exist** on S1: no promotion
  has ever happened. The loop is OFF (`FORGE_IDLE_EXPERIMENTS` not set in
  the Forge process env); activation remains a coordinator step and is
  untouched by this slice. The on-disk S1 `idle_loop.py` carries the
  P22-220 / P22-250 / P22-269 markers (slice 8 code live) and no P22-297
  marker, as expected — this slice deploys through the fleet CD path after
  merge.
- **The hole has not fired live:** neither live row claims a rotation, so
  no live cycle has yet rotated to a same-spec runner-up. Like slices 6
  and 8, this slice guards a rule hole that has not fired live; the guard
  arms the next live cycle and changes no live state today.
- Observed, out of scope: both live DISCARD lessons show
  `deliveries.universal: false` in `lessons.jsonl` (private delivered,
  universal unconfirmed — pending for `flush_pending_lessons`, which only
  runs when the loop runs). Pre-existing live state, not this slice's
  scope; not chased.

## Files

- `Forge/app/improvement/idle_loop.py` (+27/−2: `form_hypothesis` rotation
  walk + docstring)
- `Forge/tests/test_frg017_idle_experiments.py` (+93/−5: 3 new tests +
  updated pinning test + contract line)
- `docs/collaboration/TASK-P22-297-EVIDENCE.md` (this file)

Both code files are byte-identical between the branch base `bac325bb` and
live main `98b21495` (git blob `01d5a589` / `470f4efc` verified first-hand),
so the PR diff is exactly this slice.

## Five states (P22-297)

- Implemented: YES / Tested: YES (31/31 + 88/88 first-hand local runs,
  repro-before-fix shown; CI is the verification of record) / Merged: NO
  (this PR) / Deployed: NO (code change only; deploy travels the fleet CD
  path after merge) / Production-verified: NO (verdict + merge + deploy
  owed).
