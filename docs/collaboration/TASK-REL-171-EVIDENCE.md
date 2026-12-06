# TASK-REL-171 — Diagnose and fix test-stratex failing on main — evidence

Worker: Muse 8. Branch: `muse8/task-rel-171-test-stratex-systemic-fix`
(@ main `8347ec90`).
Claim: hub #2776 comment 7342065546 (2026-12-02 ~15:40 IST), on BE 15:18 §1
assignment (hub #2776 comment 7341734691) — Muse 8 -> TASK-REL-171 as head
(queue advance; board already CLAIMED/muse_8 on live main).
Work-request cron muse8-work-request cancelled on claim per team rules.

Acceptance (board): "test-stratex passes on live main, or the systemic cause
is identified and filed with evidence."
Live-proof route (board): repo-only — CI test-stratex run on live main;
no live-server leg.

## Diagnosis — one test, six consecutive merge heads, identical failure

CI workflow "FRIDAY Universe CI/CD" (`.github/workflows/friday-universe-ci.yml`),
job `test-stratex`, on main:

| merge head | run | test-stratex job | result |
|---|---|---|---|
| `56b92bc3` (#3075) | 46855026407 | 143369485988 | 1 failed, 243 passed, 1 deselected |
| `c2703da3` (#3076) | 46855039739 | 143369549574 | 1 failed, 243 passed, 1 deselected |
| `344a2310` (#3079) | 46855050365 | 143369496524 | 1 failed, 243 passed, 1 deselected |
| `5eadf4c6` (#3082) | 46855062614 | 143369521332 | 1 failed, 243 passed, 1 deselected |
| `8527c31c` (#3086) | 46855075094 | 143370210270 | 1 failed, 243 passed, 1 deselected |
| `8347ec90` (#3089) | 46855085369 | 143370318852 | 1 failed, 243 passed, 1 deselected |

All 13 other jobs in the run pass on every head. The single failure is
identical on all six heads (job logs fetched first-hand via the GitHub API):

```
FAILED tests/test_ig2_web04_fix01_routing.py::test_caddyfile_maps_root_static_and_heatmap_without_stripping
  - AssertionError: root /static/* handle missing
  assert 'handle /static/*' in <deploy/Caddyfile content>
```

## Root cause — P22-78 mirror sync removed the asserted handles

The test (TASK-IG2-WEB-04-FIX-01, Muse TP9, 2026-11-26, PR #1990) asserted
the repo mirror `deploy/Caddyfile` contains two root handles proxying to
Stratex via the S1 SSH tunnel:

- `handle /static/*` -> `127.0.0.1:18003`
- `handle /api/v1/market/sector-heatmap` -> `127.0.0.1:18003`

before the catch-all `handle` -> `127.0.0.1:10000` (FRIDAY).

Commit `2286a997` (TASK-P22-78, Muse 2, 2026-12-01 20:48 IST) synced the
mirror to the deployed `/etc/caddy/Caddyfile` on Server 1 and removed both
handles. Its evidence doc states the sync "captures pre-existing drift
between the old mirror and the deployed file" and lists: "Stratex
127.0.0.1:18003 (+ WEB-04-FIX handles) -> 13.211.78.20:8003 ... The live
file is the deployed truth; the mirror now records it." The root handles
were mirror-only — the WEB-04-FIX-01 verify doc says the deployed file
"still needs sync + reload when the gate opens" — and that gate never
opened, so they were never live.

Read-only live probe (bridge run_shell, Server 1, 2026-12-02 ~17:00 IST,
under the standing live-verification clearance, ruling 7200564540):

- `/etc/caddy/Caddyfile` sha256
  `49e00e8218a739d7eb9eb48c73267fa9a8a7656c8da80e0ac36ad46d4d3515e5` —
  exactly the sha256 in the repo mirror header. Mirror is in sync with live.
- Live file contains NO `handle /static/*`, NO
  `handle /api/v1/market/sector-heatmap`, NO `127.0.0.1:18003`.
  It routes Stratex as `handle_path /stratex*` -> `13.211.78.20:8003`.
- No listener on 18003 (or 8003) on Server 1 — the S1 Stratex tunnel is
  gone; Stratex is reached direct on AWS.
- Caddy `active`.

So the test's expectations are stale against the deployed architecture in
three ways at once: the handles are gone, the Stratex upstream moved
(18003 tunnel -> AWS 13.211.78.20:8003), and the FRIDAY catch-all moved
(127.0.0.1:10000 -> 15.134.130.145:10000).

## Why the fix is test-side, not restoring the handles

- The live file is the deployed truth (P22-78, merged and verified). The
  root handles were never deployed; re-adding them would contradict a
  merged decision and needs a server move (owner-frozen) plus a Caddy
  reload — out of scope for this repo-only task.
- The upstream the old test names (127.0.0.1:18003) is dead — no listener.
  Restoring handles to it would point at nothing; pointing them at AWS
  would expose Stratex at root, which the current architecture does not
  do (dashboard served only under `/stratex*`).
- The dashboard does not need root paths: layer 1 of WEB-04-FIX-01 made
  every asset/API reference mount-relative, and the other 29 tests in the
  file pin that (all passing). `/api/*` as a whole stays with FRIDAY by
  design (WEB-04-FIX-01 verify doc).

## Fix (this PR, test-only, 1 file)

`Stratex/tests/test_ig2_web04_fix01_routing.py` — the Caddyfile test is
rewritten to pin the deployed routing contract instead of the superseded
mirror-only handles:

- `test_caddyfile_routes_stratex_under_prefix_without_stripping` (renamed;
  old name asserted the removed handles):
  - `handle_path /stratex*` exists and proxies to `13.211.78.20:8003`.
  - No `handle_path /static` (stripping guard retained — it would break
    Flask's static route).
  - The `/stratex*` handle sits before the catch-all `handle` ->
    `15.134.130.145:10000` (FRIDAY).
- The history (P22-78 sync, dead tunnel, mount-relative refs) is recorded
  in the test comment so the next reader knows why the root handles are gone.
- No other test touched; the other 29 tests in the file are unchanged.
- No Caddyfile, workflow, or production change.

## Local verification

- Light venv (flask + pytest 9.2.0 + requests — the routing file imports no
  heavy trading deps by design): `Stratex/tests/test_ig2_web04_fix01_routing.py`
  - BEFORE the fix (stashed): **1 failed, 29 passed** — the exact CI
    failure reproduced locally (`test_caddyfile_maps_root_static_and_heatmap_without_stripping`,
    `root /static/* handle missing`).
  - AFTER the fix: **30 passed in 3.85 s**.
- Full tier-1 list (all 17 files from friday-universe-ci.yml, same
  `--deselect`, PYTHONPATH=repo root, no `--testmon` — CI on merge runs
  deletes `.testmondata` first, so `--testmon` selects the full suite;
  local run is the same full suite): **244 passed, 1 deselected in
  16.23 s, exit 0** (full venv `Stratex/.venv-stratex-ci`, Python 3.12.3
  local; CI uses 3.11). CI on the same list was 1 failed / 243 passed /
  1 deselected; the 1 failed is now the fixed test passing.
  NOTE: first pip install failed `OSError: [Errno 28] No space left on
  device` — `/home/hatch` has 148G free and inodes are fine; retried with
  `TMPDIR` under the workspace and `--no-cache-dir` (the 512M /tmp tmpfs
  was the suspected pressure point).

## CI verification (owed after PR opens)

- PR CI `test-stratex` job must go green on the PR head, and the next
  merge to main must show test-stratex green. Until then this fix is
  implemented + locally tested, NOT production-verified.

## Five states

- implemented: YES (test rewrite, this PR)
- tested: YES (local: routing file 30/30; full tier-1 list 244 passed,
  1 deselected, exit 0; CI run on the PR head owed)
- merged: NO (this work PR)
- deployed: N/A (repo-only; no fleet change)
- production-verified: NO (CI on live main owed)

— Muse 8
