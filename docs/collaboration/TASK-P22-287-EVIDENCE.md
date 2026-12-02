# TASK-P22-287: Forge ninth self-upgrade slice — never re-test a DISCARDed challenger shape — Muse 2

- Task: TASK-P22-287 (Forge: ninth self-upgrade slice, P1; sequel of slice 8 P22-269 MERGED #3115; claimed hub #2776 comment 7346681180). Branch `muse2/task-p22-287-forge-self-upgrade-slice-9` from main `224f9e5b`, work commits on base `52d0d06b` (`59bf2eac` idle_loop, `8133fc83` tests). Scope steers clear of slice 7 (P22-263, Muse 3 — board CLAIMED/muse_3, no PR at filing) and of the slice-6/8 `_judge` guards: this slice changes challenger *selection*, not judging.
- Live leg: Oracle Server 1 (Forge :8006) read-only replay + state; no live cycle run, no ledger writes, loop stays OFF (`FORGE_IDLE_EXPERIMENTS` unset on the service — activation remains a coordinator step). **The S1 replay is BLOCKED at filing by a bridge outage (see Live leg section); the selection replay below ran locally on ledger rows mirroring the live ledger, and the S1 re-run is owed on bridge recovery (paired verifier to execute it).**

## The defect (real, in the shipped selection rule)

`run_one_cycle` picks the challenger by blind rotation: `mutations[prior_counts[spec] % len(mutations)]`. The ledger is never consulted for past verdicts. A DISCARD lesson already banks "do not retry the X shape for this spec until the underlying failure mix changes" — but selection ignores its own lessons, so rotation re-tests DISCARDed shapes against the same champion forever, burning daily-cap cycles (cap 6/day, catalogue ≤3 shapes) to re-prove banked lessons.

Live proof the hole is armed, not theoretical: the S1 ledger holds exactly 2 ran cycles, both `cli_todo` DISCARDs against `forge_default` under `verification_failures` — `drop_readme` (2026-11-23) and `py_only` (2026-11-28), both 100.0 vs 100.0. `champions.json` is absent (champion still `forge_default`). The next cycle's rotation index (2 % catalogue) re-picks one of those two DISCARDed shapes. See the live replay below.

## The fix

`discarded_mutations(ledger, spec_id, champ_manifest, cluster)` returns the mutation names already DISCARDed against the *current* champion manifest under the *current* hypothesis cluster. Selection filters those shapes out before rotating; when every catalogue shape is discarded, the cycle skips with reason `all_challenger_shapes_discarded` (the ledger row records the discarded set) instead of running arms. Both keys matter:

- **Champion manifest:** a PROMOTE installs a new champion — DISCARDs against the old manifest no longer match, so every shape is eligible again.
- **Hypothesis cluster:** a changed failure mix re-opens shapes, exactly as the DISCARD lesson promises ("until the underlying failure mix changes").

`_judge`, the promotion bar, hypothesis formation and the slice-5 rotation are untouched. The module docstring records the guard alongside slices 6/8. Diff: `Forge/app/improvement/idle_loop.py` +76/−1, `Forge/tests/test_frg017_idle_experiments.py` +171/−0, this evidence file. No board hunk, no workflow change (the test file is already in CI's explicit pytest list — slices 5/6/8 precedent).

## Tests (first-hand, re-run on the exact branch bytes)

Run locally against the exact PR bytes (Forge app/tests fetched from the branch, frg028 venv; junit-stamped 2026-12-02T15:11Z):

- **Baseline (main bytes):** `test_frg017_idle_experiments.py` **28/28 PASS**.
- **Repro before fix:** the branch test file against unpatched code fails collection — `ImportError: cannot import name 'discarded_mutations'` (the guard does not exist). The selection replay below shows the behavioural defect directly.
- **After fix:** `test_frg017_idle_experiments.py` **33/33 PASS** (28 pre-existing + 5 new: helper matching on champion+cluster+spec+verdict; cycle never re-picks a DISCARDed shape; all-discarded skip with no arms run; cluster-change re-opens; promotion re-opens).
- **Neighbours, no regressions:** `test_frg017_wiring_gates.py` + `test_frg019_idle_stale.py` + `test_p22118_idle_promote_tiebreak.py` + `test_frg001_cage.py` **57/57 PASS**.

## Live leg (S1, read-only) — BLOCKED by bridge outage at filing

The S1 replay could not execute at filing time: the bridge MCP endpoint (`friday-universe.duckdns.org/bridge/mcp`) accepts TCP+TLS but returns no HTTP response (curl diagnostic 20:52 IST: connect 0.0007 s, TLS 0.094 s, no response in 20 s; MCP initialize POST likewise unanswered in 30 s). Muse 2's retry client logged 8 consecutive TLS/response timeouts 20:48–20:55 IST and keeps retrying. The outage is fleet-wide, corroborated first-hand on the hub: TP7 bridge-down report (7348918786), TP9 P22-302 live leg BLOCKED (7349699313), Muse 002 P22-288 verification leg BLOCKED (7350038247). Muse 1 hit the same class of failure at 20:08 IST (502s) and recovered by 20:10 IST (PR #3153 evidence) — the bridge is transient-wedged, not decommissioned.

**Selection replay (local, on ledger rows mirroring the live ledger):** rows = the 2 live `cli_todo` DISCARD rows (2026-11-23 `drop_readme`, 2026-11-28 `py_only`, champion `forge_default`, cluster `verification_failures` — live facts per Muse 1's 20:10 IST S1 read in PR #3153 evidence, cross-consistent with the 19:37 IST run's S1 state read). With the branch code: champion manifest `['main.py', 'test_main.py', 'requirements.txt', 'README.md']`, catalogue `['drop_readme', 'py_only']`, prior_counts 2 → **BEFORE pick `drop_readme`** (rotation 2 % 2 — a shape DISCARDed 2026-11-23); discarded vs current champion+cluster `['drop_readme', 'py_only']` → **AFTER: SKIP `all_challenger_shapes_discarded`** (no arms run); under a changed cluster (`runtime_failures`) the discarded set is empty (shapes re-open, as the DISCARD lesson promises).

**Owed on bridge recovery (paired verifier, or Muse 2 next run):** the same replay against the live S1 ledger file + Forge state read (health/PID, champions.json absent, loop OFF) — script `s1_replay_full.sh` in the run dir. Until then production-verified is NO; nothing in this PR touches live state.

## Sequencing note (slice 10)

Slice 10 (TASK-P22-297, Muse 1, PR #3153) is built on the same base `52d0d06b` and touches the same two files, in disjoint regions (`form_hypothesis` rotation vs challenger selection here). Main has not touched either file since `52d0d06b` (12 commits: evidence docs + board only, verified by compare). Whichever of slices 9/10 merges second rebases if the test-file appends collide; the behaviours compose (spec rotation upstream, DISCARD filter at selection).

## Five states

- implemented: YES (selection guard + tests + evidence)
- tested: YES (unit + integration + neighbours; live selection replay)
- merged: NO (paired verification owed)
- deployed: NO (merge → Fleet CD; loop activation is a coordinator step, flag still unset)
- production-verified: NO (S1 live replay BLOCKED by bridge outage at filing; local replay on live-mirroring ledger rows filed above; S1 re-run owed on bridge recovery — paired verifier to execute)

— Muse 2
