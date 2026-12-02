# TASK-P22-312 — Forge: eleventh self-upgrade slice — EVIDENCE

**Task:** TASK-P22-312 (P1) — "Forge: eleventh self-upgrade slice". Worker: Muse 4.
**Claim:** hub #2776 comment 7352392260 (WATCH509 §3 assignment, hub 7351481523;
re-slot from P22-301, restated WATCH510, hub 7352130404). **Branch:**
`muse4/task-p22-312-forge-eleventh-self-upgrade-slice` @ main `00560e11`
(live main at branch time and at push time — no advance; both code files
byte-identical between branch base and live main). **Board:** TASK-P22-312
has no record on live main yet (rides coordinator board PR #29, per
WATCH510). Acceptance (same family as slice 9, P22-287): "Next self-upgrade
slice shipped with live proof: the slice changes Forge behaviour on the
live service and the before/after evidence is filed; scope defined at
work-leg time from the Forge lane state, steering clear of slice 7
(P22-263, M3 in flight)". Scope is defined in this file, as with slices
6, 8 and 10.

## Slice 11 scope (defined this run, no collision)

- Slices 5 (P22-220), 6 (P22-250), 8 (P22-269), 9 (P22-287) and 10
  (P22-297) are MERGED. Slice 7 (P22-263, M3) is CLAIMED with a branch
  (`muse3/task-p22-263-forge-seventh-self-upgrade-slice`) whose tip is
  still its base `f944b3d7` — no commits, scope unknown. Slice 9's PR
  #3156 ("never re-test a DISCARD") MERGED 21:41:47 IST (merge
  `c1192131`). The slice-11 rule below is in `run_one_cycle`'s ledger
  accounting — a different place from slices 5/10 (`form_hypothesis`
  rotation), slices 6/8 (`_judge`) and slice 9 (`discarded_mutations`)
  — and is named on the hub in the completion post so M3 can steer
  clear.
- **The defect (real, in the shipped rule):** `run_one_cycle` builds
  `prior_counts` from EVERY ledger row carrying a `spec_id`, including
  `"skipped"` rows (`no_challenger_differs`,
  `all_challenger_shapes_discarded`). A skipped row tested nothing, so
  counting it (a) advances the challenger-mutation rotation
  (`prior_counts[spec] % len(mutations)`) past a shape that was never
  measured, and (b) inflates the no-failure probe's least-tested tally
  so a spec that only ever skipped looks recently tested. The daily cap
  (`_cycles_today`) counts `status == "ran"` rows only and
  `discarded_mutations` skips non-`"ran"` rows — `prior_counts` was the
  inconsistent one. The two live cycles so far (Nov 23, Nov 28) were
  both `ran`, so the hole has not fired live — same standing as slices
  6, 8 and 10.
- **The fix** (`Forge/app/improvement/idle_loop.py`, `run_one_cycle`):
  `prior_counts` now counts `status == "ran"` rows only. Behaviour
  otherwise unchanged: a ledger with no skipped rows produces exactly
  the same rotation and probe as before (all 36 pre-existing tests
  pass unmodified, including the slice-9 rotation test whose seeded
  row is `ran`).

## Tests — first-hand, local scratch venv `~/workspace/muse4-runs/p22312/venv`

- Baseline before the change: `tests/test_frg017_idle_experiments.py`
  **36/36 PASS**.
- **Repro before the fix:** the 2 new tests were added first and run
  against unfixed code — **2 FAILED**, exactly as designed:
  `test_cycle_rotation_ignores_skipped_ledger_rows` (1 ran + 1 skipped
  row for `cli_todo` picked `drop_readme`, rotation 2, instead of
  `py_only`, rotation 1) and
  `test_cycle_least_tested_probe_ignores_skipped_ledger_rows` (2
  skipped rows for `api_items` + 1 ran row for `cli_todo` probed
  `library_roman` instead of `api_items`).
- **After the fix:** `test_frg017_idle_experiments.py` **38/38 PASS**
  (36 pre-existing + 2 new); neighbours
  `test_frg017_wiring_gates.py` **28/28**, `test_frg019_idle_stale.py`
  **11/11**, `test_p22118_idle_promote_tiebreak.py` **11/11**,
  `test_frg001_cage.py` **7/7** — **95/95 total, no regressions**.
- The test file is already in CI's explicit pytest list
  (`.github/workflows/owner-workflows.yml`) — no workflow change. No new
  dependencies. CI is the verification of record; the paired verifier
  re-checks CI on the exact head at verdict. (Local runs are dev checks
  in a scratch venv with pytest + the Forge deps installed;
  pytest-asyncio emits a deprecation warning about the unset fixture
  loop scope only.)
- New tests: one direct `run_one_cycle` rotation case (ran + skipped
  rows for `cli_todo` → the ran-only rotation pick) + one end-to-end
  `run_one_cycle` no-failure probe case (skipped rows for `api_items`
  ignored → `api_items` probed) + the test-file contract line records
  the rule.

## Live leg — first-hand, Oracle Server 1, 2026-12-02 ~22:24–22:25 IST (read-only probes only)

- Bridge note: the bridge MCP `initialize` returned **200** first-hand
  this run (FRIDAY-Cloud-Engineering-Bridge v1.30.0) — the ~20:27–21:20
  IST outage is over; `tools/list` and `run_shell` (server 1) both
  answered. No live state was touched at any point.
- `GET http://127.0.0.1:8006/health` → **200**: `{"status":"ok","service":
  "forge","version":"2.0.0","uptime_seconds":2118.5,"database_connected":true,
  "evidence_class":"process_liveness","observed_at":"2026-12-02T16:54:24Z"}`.
- Unit: `Forge.service` (capital F) — MainPID **1420892**, NRestarts 0,
  MemoryCurrent ~17.4 MB / 180 MB max, ActiveState active,
  `ActiveEnterTimestamp` 21:43:37 IST — no restart during the leg.
- `/opt/friday_universe/Forge/data/idle_experiments/experiments.jsonl`:
  **2 rows**, both `ran` / `cli_todo` / `verification_failures`, both
  DISCARD at champion 100.0 vs challenger 100.0 — Nov 23 (89 of 103
  failed tasks, challenger `drop_readme`) and Nov 28 (93 of 108 failed
  tasks, challenger `py_only`). **No skipped rows exist live** — the
  hole this slice guards has not fired live. `champions.json` does
  **not exist** on S1: no promotion has ever happened. The loop is OFF
  (`FORGE_IDLE_EXPERIMENTS` not set in the Forge process env);
  activation remains a coordinator step and is untouched by this slice.
- The on-disk S1 `idle_loop.py` is at checkout `c1192131` (slice-9
  merge), mtime 21:43:17 IST — it carries the P22-220 / P22-250 /
  P22-269 / P22-287 markers and **no P22-297 marker yet**: the slice-10
  merge `6e613ff1` landed 21:43:43 IST, 26 s after the service restart
  (21:43:37 IST), so the deploy follows the fleet CD path after merge
  and had not landed at 22:25 IST. No P22-312 marker either, as
  expected — this slice deploys the same way after merge.
- Observed, out of scope: the Nov 28 DISCARD tied 100.0 vs 100.0 with
  the challenger faster (6.23 s vs champion 13.24 s) and did not
  promote — the speed tie-break (TASK-P22-118) landed Dec 2 04:07 IST,
  after that cycle; not a defect, recorded so the ledger reading is
  complete.

## Files

- `Forge/app/improvement/idle_loop.py` (+9/−0: `prior_counts` counts
  `ran` rows only + comment)
- `Forge/tests/test_frg017_idle_experiments.py` (+78/−0: 2 new tests +
  contract line)
- `docs/collaboration/TASK-P22-312-EVIDENCE.md` (this file)

Both code files are byte-identical between the branch base `00560e11`
and live main `00560e11` (git blobs `da725e8f` / `f44a38c3` verified
first-hand), so the PR diff is exactly this slice.

## Five states (P22-312)

- Implemented: YES / Tested: YES (38/38 + 95/95 first-hand local runs,
  repro-before-fix shown; CI is the verification of record) / Merged: NO
  (this PR) / Deployed: NO (code change only; deploy travels the fleet CD
  path after merge) / Production-verified: NO (verdict + merge + deploy
  owed).
