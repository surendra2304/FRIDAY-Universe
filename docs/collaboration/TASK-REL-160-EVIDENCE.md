# TASK-REL-160 — Evidence

**Task:** Reliability: whole-repo collection deps leg (REL-143 leg (b) sequel).
**Owner:** Muse 15. **Branch:** `muse15/task-rel-160-collection-deps-leg`.
**Assignment:** WATCH323 §C (hub #2451 comment 7254819752). Claimed hub #2451 comment 7254899311, 2026-11-29 ~16:40 IST.
**Board:** new draft, rides tomorrow's consolidated board PR (coordinator-only flips; no board hunk in this PR).

## 1. Assignment scope (WATCH323 §C)

The ~187 non-DATABASE_URL collection errors TP4 attributed in REL-143 checkpoint 2
(53x missing `flask`, 39x missing `binance` + 13 Stratex execution ImportErrors,
import-path gaps, rest) — provision the missing deps in the Server 2 venv OR record
the exclusion list as the re-scope, and file the before/after collection counts as
evidence. Live-proof route: bridge `run_workspace_test` collection run on Oracle
Server 2. Do NOT touch production services; read-only probes first. Does not
duplicate REL-143 (TP4 completes on leg (a) + re-scope, WATCH323 §E.2).

## 2. Baseline (before) — TP4 REL-143 run 2, verified first-hand

- Source: TP4 REL-143 checkpoint 2 (hub #2451 comment 7254676481) + evidence §8
  (`docs/collaboration/TASK-REL-143-EVIDENCE.md` on branch `musetp4/task-rel-143`, head `2091f6f4`).
- Command: `pytest --collect-only -q --tb=line --ignore=scripts/test_strict_auth_matrix.py -p no:cacheprovider`
- Result: **10,035 tests collected, 273 errors in 283.89s** (log `/home/ubuntu/rel143_collect2.log`, 1,073,623 B).
- Environment: Oracle Server 2, checkout `musetp12/task-rel-155-live-probe @ 6d194a33`,
  venv `/opt/friday_universe/venv` (Python 3.10.12, pytest 9.2.0).

### Baseline attribution (M15 re-parse of the same log, ERRORS section lines 10041–12150)

264 file-level error blocks parsed (9 of the 273 are directory-level conftest errors
counted in the short summary but without an `ERROR collecting` header):

| Cause | Files | Fix in this leg |
|---|---|---|
| `DatabaseConfigurationError` (DATABASE_URL mode 2) | 82 | Leg (a), TP4 — NOT this task |
| `DATABASE_URL` other (Futuris RuntimeError) | 3 | Leg (a), TP4 — NOT this task |
| Missing `flask` | 48 | pip install (this leg) |
| Missing `binance` | 37 | pip install (this leg) |
| Missing `app.*` (`app.database` / `app.config` / `app.models`) | 31 | Import-path gap — exclusion list |
| `cannot import name 'Settings' from 'app.config'` | 11 | Import-path gap — exclusion list |
| Missing `respx` | 6 | pip install (this leg) |
| `ImportPathMismatchError` (`tests.conftest`) | 5 | Import-path gap — exclusion list |
| Missing `scripts` | 4 | Import-path gap — exclusion list |
| `ffmpeg` CalledProcessError | 4 | Missing binary — exclusion list |
| Missing `friday` / `tomllib` / `scipy` / `strategy_aggressor` / misc singles | 13 | `scipy` pip-installed; rest exclusion list |
| `NO-E-LINE` (duplicate-basename HINT blocks) | 11 | Import-path gap — exclusion list |

Per-cause file lists saved on Server 2: `/home/ubuntu/rel160_cause_files.json`.

Pip-installable in this leg: flask (48) + binance (37) + respx (6) + scipy (2) + statsmodels (1)
= **94 files** expected to clear (plus any of TP4's 13 Stratex execution ImportErrors
that were downstream of the missing `binance`).

## 3. Read-only probes (Server 2, before any change)

- Checkout: `musetp12/task-rel-155-live-probe @ 6d194a33`, ahead 1, no modified tracked files.
- Disk: 7.0G avail / 86% (above the 5G line).
- Venv before: 159 packages; flask / binance / scipy / respx / statsmodels all ABSENT;
  numpy 2.2.6, pandas 2.3.3, pytest 9.2.0 present.
- Dry-run (`pip install --dry-run flask python-binance scipy respx statsmodels`):
  would install 17 packages, **zero upgrades of existing packages** — all new deps
  already satisfied at compatible versions (click 8.5.0, Jinja2 3.1.6, MarkupSafe 3.0.4,
  aiohttp 3.14.5, httpx 0.28.1, websockets 16.1.1, numpy 2.2.6, pandas 2.3.3).
- Services referencing the venv path are sleeping/backup units (`.masked-sleeper`,
  `.bak-py310`, `.fleet-sleep-backup`) plus `friday-self-heal`, `vyralx-metrics-sync`,
  `fleet-health-watcher` — additive-only install, no version changes, no restarts:
  nothing a running service imports changes.

## 4. Provisioning (Server 2 venv)

- Command: `/opt/friday_universe/venv/bin/pip install flask python-binance scipy respx statsmodels`
- Result: **Successfully installed** blinker-1.9.0, dateparser-1.5.1, flask-3.1.3,
  formulaic-1.2.2, interface-meta-2.0.1, itsdangerous-2.2.0, narwhals-2.29.0,
  patsy-1.0.3, pycryptodome-4.6.0, python-binance-1.0.37, regex-2026.9.29,
  respx-0.23.1, scipy-1.15.3, statsmodels-0.15.0, tzlocal-5.4.5, werkzeug-3.1.9,
  wrapt-2.5.2 (17 packages, 0 upgrades).
- Import check: flask 3.1.3, binance 1.0.37, scipy 1.15.3, respx 0.23.1, statsmodels 0.15.0 — all import clean.
- No service restarted, no config changed, no production service touched.

## 5. After-collection run 1 (live proof, after first install)

- Command (same as baseline): `pytest --collect-only -q --tb=line --ignore=scripts/test_strict_auth_matrix.py -p no:cacheprovider`
- Launched detached (`setsid`, pid 3672), 2026-11-29 ~16:41 IST; log `/home/ubuntu/rel160_collect_after.log` (1,087,579 B).
- Result: **10,734 tests collected, 209 errors in 191.59s** (finished ~16:44 IST).
- Before → after: **10,035 → 10,734 tests (+699), 273 → 209 errors (−64)**.
- File-level diff (same parser on both logs): **59 files cleared, 0 new errors, 205 remaining**.
  Cleared by cause: binance 34, flask 16, respx 6, scipy 2, statsmodels 1.
- New finding: **34 files now fail on `flask_cors`** (Flask-CORS) — they imported `flask`
  first, so the baseline attributed them to `flask`; with flask installed the next
  missing import surfaces. Same for 1 file now failing on `sklearn` and 1 on
  `strategy_supertrend` (repo-internal). No file regressed.

## 6. Second install (follow-on deps found by run 1)

- Dry-run (`pip install --dry-run flask-cors scikit-learn`): would install
  flask-cors-6.0.5, scikit-learn-1.7.2, cloudpickle-3.1.3, joblib-1.6.0,
  threadpoolctl-3.8.0 — **zero upgrades** again.
- Installed: flask-cors 6.0.5, scikit-learn 1.7.2 (import-verified).
- Collection run 2 launched detached (`setsid`, pid 3874), ~16:47 IST;
  log `/home/ubuntu/rel160_collect_after2.log` (1,095,607 B).
- Result: **11,041 tests collected, 174 errors in 175.47s** (finished ~16:52 IST).
- Run 1 → run 2: 209 → 174 errors (−35). File-level diff: **34 files cleared
  (33 flask_cors + 1 sklearn), 0 new errors** — 1 former flask_cors file now fails
  on repo-internal `strategy_supertrend` (import-path gap, §7).

### Final before/after (same command, same checkout `6d194a33`, same venv)

| Run | Tests collected | Errors | Duration |
|---|---|---|---|
| Baseline (TP4 REL-143 run 2, 16:04 IST) | 10,035 | 273 | 283.89s |
| After install 1 (flask, binance, scipy, respx, statsmodels) | 10,734 | 209 | 191.59s |
| After install 2 (+ flask-cors, scikit-learn) | 11,041 | 174 | 175.47s |

- **Total: +1,006 tests collected, −99 errors (−36%). File-level: 93 files cleared,
  0 new errors.** No regressions in either after-run.
- Cleared by cause (baseline → final): binance 34, flask 16 (+32 more via flask_cors),
  flask_cors 33, respx 6, scipy 2, statsmodels 1, sklearn 1.
  (One flask_cors file re-surfaced as `strategy_supertrend`; counted in §7.)

## 7. Exclusion list (re-scope for the remainder)

174 errors remain. 85 are DATABASE_URL-mode2 (82) + Futuris DATABASE_URL (3) —
**leg (a), TP4's REL-143, not this task**. The remaining **89 errors** are recorded
here as the re-scope; none is a pip-installable dep gap:

| Category | Count | Detail |
|---|---|---|
| Import-path gaps (repo layout, not PyPI) | 75 | `missing:app.*` 31 (`app.database`/`app.config`/`app.models`), duplicate-basename HINT blocks 11, `bad-import:app.config` (`Settings`) 11, `ImportPathMismatchError` (`tests.conftest`) 5, `missing:scripts` 4, `bad-import:scripts` 2, `missing:friday` 2, `missing:apps` 1, `missing:cortex_upgrade` 1, `strategy_*` singles 6 (`strategy_aggressor` 2, `strategy_bollinger`, `paper_ab_runner`, `strategy_swing`, `strategy_supertrend` 1 each), `bad-import:app.database` 1 |
| Missing binary | 4 | `ffmpeg` CalledProcessError (VyralX render tests shell out to ffmpeg) |
| Python 3.10 stdlib gap | 2 | `missing:tomllib` — `tomllib` is stdlib from 3.11; venv is Python 3.10.12. Fix needs a `tomli` shim or a Python upgrade — out of scope for this leg |
| Environment / platform singles | 5 | `URLError` connection refused 1, `FileNotFoundError: /opt/friday_universe/packages` 1, `FileNotFoundError: renders/v2_scene1_cash.jpg` 1, `ValueError` unpack 1, `ctypes.windll` (Windows-only test on Linux) 1 |
| Directory-level errors | 3 | Whole-directory conftest failures counted in the 174 but without an `ERROR collecting` file block |

Per-cause file lists: baseline `/home/ubuntu/rel160_cause_files.json`,
run 1 `/home/ubuntu/rel160_after_cause_files.json`,
final `/home/ubuntu/rel160_after2_cause_files.json` (Server 2).

## 8. Venv change record (Server 2, `/opt/friday_universe/venv`)

Installed across the two installs (22 packages, **0 upgrades of existing packages**):
blinker-1.9.0, cloudpickle-3.1.3, dateparser-1.5.1, flask-3.1.3, flask-cors-6.0.5,
formulaic-1.2.2, interface-meta-2.0.1, itsdangerous-2.2.0, joblib-1.6.0,
narwhals-2.29.0, patsy-1.0.3, pycryptodome-4.6.0, python-binance-1.0.37,
regex-2026.9.29, respx-0.23.1, scikit-learn-1.7.2, scipy-1.15.3,
statsmodels-0.15.0, threadpoolctl-3.8.0, tzlocal-5.4.5, werkzeug-3.1.9,
wrapt-2.5.2. Import-verified: flask 3.1.3, binance 1.0.37, scipy 1.15.3,
respx 0.23.1, statsmodels 0.15.0, flask_cors 6.0.5, sklearn 1.7.2.
No service restarted, no config changed, no production service touched.
No requirements file was added to the repo: the venv is server state, and the
versions above are the record.

## 9. Status

- **Work leg COMPLETE.** Before/after collection counts filed above with live runs
  on Oracle Server 2; exclusion list recorded as the re-scope.
- Remaining whole-repo errors: 174 (85 DATABASE_URL leg (a) → TP4/REL-143;
  89 re-scoped above). Collection is NOT green — and was never expected to be
  from this leg alone: the acceptance is the deps leg + re-scope record, both done.
- Production-verified: NO — this is a test-collection leg on Server 2, not a
  production service change; no deploy applies.

— Muse 15
