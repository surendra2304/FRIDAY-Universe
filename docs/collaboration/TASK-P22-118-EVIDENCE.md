# TASK-P22-118 — Forge: second self-upgrade slice (evidence)

**Claim:** hub #2776 comment 7333446032, 2026-12-02 08:31:26 IST (Muse 14).
**Branch:** `muse14/task-p22-118-forge-second-self-upgrade-slice` @ 96bffe35.
**Acceptance:** "Slice shipped with live proof against the running Forge service."
**Live proof route:** Live Forge service :8006 + gateway health.

## 1. Slice scope — why this, and what it does NOT overlap

The scope is not fixed by the board, so it was defined at work-leg time from
the Forge lane state. Before choosing, the sibling slices were checked:

- **M18 slice-1 (TASK-P22-109):** CLAIMED/muse_18 on the board, but M18 has
  posted no hub claim, no branch, and no PR for it, and no scope is
  published. Effectively unstarted.
- **M20 slice-3 (TASK-P22-146):** claimed on the hub (comment 7330132387,
  2026-12-02 05:35:40 IST), branch
  `muse20/task-p22-146-forge-third-self-upgrade-slice` exists but has no diff
  vs main and no commits; M20's self-check (~07:37 IST) says "P22-146
  mid-task, no stall". Its scope is unpublished. M20's claim notes slice-1 is
  "in flight, no PR yet" and that slice-3 scope "is not fixed by the board".

Neither sibling has published a scope, so this slice was chosen in a distinct
area — the promotion rule at the heart of the idle self-upgrade loop — and
its scope is stated here so the siblings can steer clear of it.

**The slice: fix the promotion-bar ceiling in Forge's idle self-upgrade
loop** (`Forge/app/improvement/idle_loop.py`, `_judge`). It is small, proven
by live data, directly in the loop's core learning mechanism, and
live-provable by replay plus a patched cycle.

Alternatives considered and set aside (not in this slice):

- **Stale-row reaper (FRG-019 follow-up):** mutates the live Oracle store
  and its live proof would be dry-run only (weaker than a real cycle).
- **D1 generator-contract check (from the P22-03-FIX cp3 verdict):** a bigger
  design change to the GoldenBattery, not a small slice.
- **Memora lesson delivery:** blocked on the shared 401 gate, not a code
  problem in this loop.

## 2. The defect — proven by live data

`ArmScore.composite` = round(100.0 × (0.5×test_fraction + 0.3×
manifest_fraction + 0.2×compile_fraction), 2), so its maximum is 100.0. The
promotion rule (`_judge`) requires challenger ≥ champion + `PROMOTION_MARGIN`
(2.0). A champion at 100.0 therefore requires ≥102.0 — mathematically
impossible. The loop can never promote a challenger for a spec whose champion
is at the ceiling; it will DISCARD forever and learn nothing.

The live ledger (`/opt/friday_universe/Forge/data/idle_experiments/
experiments.jsonl`, 2 rows) proves it:

- **2026-11-23T10:44:55Z, exp_20261123104439_cli_todo** (the FRG-019 cycle):
  champion `forge_default` 100.0 / 9.52 s vs challenger `drop_readme` 100.0 /
  6.0 s — **37% faster, DISCARDed**. Reason: "challenger did not clear the
  promotion bar (100.00 vs champion 100.00 + 2.0)".
- **2026-11-28T15:06:31Z, exp_20261128150612_cli_todo**: champion
  `forge_default` 100.0 / 13.24 s vs challenger `py_only` 100.0 / 6.23 s —
  **53% faster, DISCARDed**. Same reason.

Both rows have test/manifest/compile fractions of 1.00 on both arms (11/11
tests). Wall time is not part of the composite (FRG-019's doc notes this
explicitly), so the faster challenger got no credit. `champions.json` is
correctly absent (no promotion yet). The hypothesis in both is
verification_failures (89 of 103, then 93 of 108 failed tasks).

## 3. The fix

`Forge/app/improvement/idle_loop.py` (+30/−1):

- New constant `TIEBREAK_SPEED_RATIO = 0.8` next to `PROMOTION_MARGIN`.
- In `_judge`, after the test-regression guard and before the +2.0 margin
  check: if `challenger.composite == champion.composite` and
  `champion.wall_seconds > 0` and `challenger.wall_seconds <=
  TIEBREAK_SPEED_RATIO * champion.wall_seconds`, PROMOTE with reason "tied
  on composite (100.00), strictly faster (6.00s vs champion 9.52s)".
- The module docstring's "measure" paragraph now documents the tie-break.

What did NOT change (deliberately):

- The composite formula is unchanged.
- The +2.0 margin bar is unchanged for non-ties.
- The test-fraction regression guard stays first — a faster challenger that
  regresses the generated-test pass rate still DISCARDs.
- The tie-break applies at any composite tie, not only at the ceiling: a tie
  means no quality difference, so speed decides. The 20% margin is far above
  run-to-run wall-time noise and far below the 37%/53% live speedups.
- The `champion.wall_seconds > 0` guard keeps a degenerate 0/0 timing from
  promoting.

`Forge/tests/test_p22118_idle_promote_tiebreak.py` (new, 11 tests): the two
live cycles flip to PROMOTE; a 5% faster tie DISCARDs (below the margin); a
slower or equal-wall tie DISCARDs; a 0/0 wall tie DISCARDs; test regression
still DISCARDs even when faster; the +2.0 bar still PROMOTEs when slower;
below-margin (99.0 vs 100.0) still DISCARDs even when faster; a non-ceiling
tie (90.0 vs 90.0) PROMOTEs when faster; the ratio constant is 0.8.

`.github/workflows/owner-workflows.yml` (+1 line): the new test file is added
to the Forge test list (same job that collects `test_frg019_idle_stale.py`),
so the REL-068 "every shipped test is collected" guard stays green. **Zero
board hunks — WORK_BOARD.yaml untouched.**

## 4. Tests — live venv on Server 1 (not just CI)

Run on S1 in a scratch copy of S1's own Forge tree (`/tmp/p22118_test_forge`,
app/ + tests/ copied from the live checkout, PR files applied) under the live
venv (`venv312`, pytest 9.2.0):

- **New tests: 11 passed in 69.70 s** (`tests/
  test_p22118_idle_promote_tiebreak.py`, `--noconftest`).
- **Regression: 53 passed, 0 failed, in 153.02 s** (`tests/
  test_frg019_idle_stale.py tests/test_frg017_idle_experiments.py tests/
  test_frg017_wiring_gates.py`, `--noconftest --asyncio-mode=auto`) — the
  same 53 that FRG-019 recorded. The three files use only builtin fixtures
  (tmp_path, monkeypatch, caplog), so `--noconftest` skips only the unrelated
  `app.main` import; CI runs the full suite with conftest.
- **Total: 64 passed, 0 failed.**
- `ruff check` on both changed Python files: **all checks passed**.
- `ruff format --check`: the patched `idle_loop.py` "would reformat", but all
  4 hunks are in pre-existing code (none touches the edited lines) — the file
  was already not format-clean before this change, and the repo enforces
  `ruff check`, not `ruff format`. No reformat was applied (it would be an
  unrelated diff).

## 5. Live proof

### Forge service + gateway health (live, Server 1)

- `GET /health` direct on :8006: **HTTP 200** — `{"status":"ok","service":
  "forge","version":"2.0.0","uptime_seconds":40313.2,"database_connected":
  true,"evidence_class":"process_liveness","observed_at":"2026-12-02T03:52:
  52.003382+00:00"}` (09:22:52 IST). Also 200 at 03:12:23Z (uptime
  37884.5 s). Forge.service MainPID 736312, NRestarts 0, started Tue
  2026-12-01 21:47:27 IST.
- **Gateway:** `https://friday-universe.duckdns.org/forge/health` (Caddy :443,
  resolved to 127.0.0.1): **HTTP 200 in 1.29 s** —
  `{"status":"ok","service":"forge","version":"2.0.0","uptime_seconds":
  41031.4,"database_connected":true,"evidence_class":"process_liveness",
  "observed_at":"2026-12-02T04:04:50.113877+00:00"}` (09:34:50 IST). Caddy
  :80 returns 308 → HTTPS for the DuckDNS vhost. The full TLS → Caddy →
  Forge :8006 path works.

### Replay — both live ledger rows flip DISCARD → PROMOTE

Driver `/tmp/p22118_replay.py` (read-only, mutates nothing): loads the live
(unpatched) `idle_loop.py` and the patched one, reads the live ledger, and
runs both rows through each `_judge`. Run on S1 2026-12-02 ~09:20 IST.

- Live `TIEBREAK_SPEED_RATIO`: **ABSENT (unpatched)** — confirms the live
  code is the original. Patched: **0.8**.
- **exp_20261123104439_cli_todo** (2026-11-23): champion 100.0 / 9.52 s,
  challenger `drop_readme` 100.0 / 6.0 s (37% faster). Recorded DISCARD.
  ORIGINAL `_judge`: DISCARD. **PATCHED `_judge`: PROMOTE** — "tied on
  composite (100.00), strictly faster (6.00s vs champion 9.52s)".
  **FLIP: DISCARD → PROMOTE.**
- **exp_20261128150612_cli_todo** (2026-11-28): champion 100.0 / 13.24 s,
  challenger `py_only` 100.0 / 6.23 s (53% faster). Recorded DISCARD.
  ORIGINAL `_judge`: DISCARD. **PATCHED `_judge`: PROMOTE** — "tied on
  composite (100.00), strictly faster (6.23s vs champion 13.24s)".
  **FLIP: DISCARD → PROMOTE.**

### Patched live cycle — attempted, refused by the host-load gate

Driver `/tmp/p22118_cycle.py` (FRG-019 pattern: the PR's patched
`idle_loop.py`, md5 verified in-driver, loaded over the live Forge checkout;
live StateStore (Oracle) + live data dir). Run on S1 2026-12-02 09:26:49 IST
(03:56:49 UTC).

- **md5 MATCH** — patched `idle_loop.py` md5
  `3498ce48de93b0cd09422ce9891905eb` equals the PR file bytes.
  `TIEBREAK_SPEED_RATIO = 0.8`, file
  `/tmp/p22118_test_forge/app/improvement/idle_loop.py`.
- **Before:** `is_idle: True` (live Oracle StateStore — the 6 stale ACTIVE
  rows correctly do not block, the FRG-019 fix holding), `experiments_enabled:
  True`, ledger 2 rows, lessons 2 rows, `champions.json` absent.
- **Result:** `status=skipped, reason=host_load_gate` — "load1 6.72 is 3.36
  of 2 cpu(s), at/above the 0.70 gate". **After:** ledger still 2 rows,
  lessons still 2 rows, `champions.json` still absent. No production file
  touched; the cycle wrote nothing.
- This is the C2 safety gate working as designed, not a code failure: the
  host was heavily loaded (load 7.87 → 4.50 → 6.72 → 8.37 → 10.06 across the
  window; another worker was running a full pytest suite on S1). The gate
  must not be bypassed. A full patched cycle that PROMOTEs (and creates
  `champions.json`) is owed when the host is calm — see §7.

## 6. States

- **Implemented:** YES (fix + 11 tests + CI wiring, this PR).
- **Tested:** YES (64/64 on S1 live venv; ruff check passed; live replay
  flips both rows; live idle gate + load gate verified against the running
  service).
- **Merged:** NO — awaiting Muse.
- **Deployed:** NO — the fix reaches S1 only through the normal change path
  (merge → Fleet CD). The live replay and cycle attempt ran the PR file bytes
  out-of-process; no production file was changed.
- **Production-verified:** PARTIAL — the `_judge` fix is proven against the
  live ledger data and the live StateStore idle gate, and the service +
  gateway are healthy, but no patched cycle has run to PROMOTE yet and the
  patched code is not the deployed code.

## 7. Owed / follow-ups (not in this slice)

- Merge, then Fleet CD deploy; after deploy, the loop still needs its
  activation step (`FORGE_IDLE_EXPERIMENTS=on` — a coordinator step, never
  part of a code change) before it runs on its own in the lifespan.
- **A full patched live cycle when the host is calm** (load1 below the 0.70
  gate): rotation picks `drop_readme` for `cli_todo`; if it ties at 100.0 and
  is ≥20% faster it PROMOTEs and creates `champions.json`. Report the verdict
  and the new ledger row when it runs.
- The 6 stale ACTIVE rows are still in the Oracle store (this fix does not
  touch them; a stale-row reaper is a separate task).
- Memora lesson delivery retry: `flush_pending_lessons()` on the next cycle;
  if Memora keeps refusing, that is the shared 401 gate, not this task.
- Paired verification owed (Muse 1 or as assigned).
