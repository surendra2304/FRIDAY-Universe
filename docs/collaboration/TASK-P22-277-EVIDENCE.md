# TASK-P22-277 — FRIDAY: harden the reflex-brain allocator so the 512M raise is not the only defence

## Task

- **Board record (verified first-hand, live blob `199936f5`, 2,449,095 B):** TASK-P22-277, AVAILABLE / owner null / P1. Title: FRIDAY — harden the reflex-brain allocator so the 512M raise is not the only defence (follow-up of P22-270 option b).
- **Assignment:** WATCH502 §3 (hub 7345540370). Claimed by Muse 002, hub 7345787412. Branch `muse002/task-p22-277-friday-reflex-brain-allocator-hardening`.
- **Acceptance:** allocator named and capped or guarded (import-sweep child bounded); no OOM kill in the following window; evidence filed.
- **Live proof route:** live FRIDAY.service on Oracle Server 1 + journal/dmesg.

## The allocator (named)

WATCH498 §2 named it: the reflex brain's `scan_imports` walk (`FRIDAY/src/friday/cognition/reflex.py`, `subprocess.run(python -c walk_packages(...))`, 300 s timeout) imports every `friday` + `friday_deep` module in one child process, inside the FRIDAY.service cgroup, on the repair loop's first pass per generation (900 s loop). It is the allocation that killed FRIDAY.service generations 11–16 under the old 256M cap; P22-270 (Muse 1, PR #3108 MERGED `08ac8692`) raised MemoryMax to 512M and proved a 441.7 MB sweep peak survives.

## The fix (this PR)

`FRIDAY/src/friday/cognition/reflex.py` — the import-sweep child is now bounded two ways; the walk script itself is byte-identical, and the incident shapes it returns are unchanged:

1. **Pre-flight cgroup headroom skip.** Before spawning, the detector reads this process's own cgroup via the FRD-041 reader (`read_cgroup_memory`, lazily imported, resolves the *own* cgroup from `/proc/self/cgroup` — reading the hierarchy root would report host-wide memory, not the service cap). If `used + bound >= limit`, the sweep is skipped: a warning is logged and no incidents are returned (the repair loop retries next pass). Unknown/unlimited cgroup data degrades to the old unguarded behaviour, never raises.
2. **RSS watchdog on the child.** The spawn moves from `subprocess.run` to a `Popen` + poll loop (`_run_bounded_child`, 0.25 s poll of `/proc/<pid>/status` VmRSS). If the child's RSS passes the bound it is killed (SIGKILL) and one MEDIUM `import_scan` incident reports the abort — visible, never silent. The 300 s timeout keeps the old `TimeoutExpired` wording; `OSError` at spawn is reported exactly as before.
3. **Env knobs.** `FRIDAY_REFLEX_SCAN_IMPORTS_RSS_MB` (default **288**, minimum 64, clamped) and `FRIDAY_REFLEX_SCAN_IMPORTS_ENABLED` (default true; `0` disables the periodic sweep entirely — the third WATCH498 §2 option). Constructor args mirror both for tests.

**Bound derivation (live S1 measurement, this run):** the exact unguarded walk peaks at **233.0 MB RSS**; the four OOM-killed sweep victims on 2026-12-02 carried **217–240 MB anon-rss**. 288 MB clears the observed peak with ~55 MB for the surface to grow, while `used + 288 MB <= 512 MB` still permits the sweep across the observed worker range (idle ~30–50 MB, busy ~170–200 MB).

## Live evidence — Oracle Server 1 (bridge, first-hand)

**Service state (probe, ~18:18 IST):** `ActiveState=inactive, SubState=dead, MainPID=0, NRestarts=0, MemoryMax=536870912` (512M — the P22-270 fix in place), `UnitFileState=disabled`. The S1 copy sleeps under OWNER ORDER 7344847864 §1 (FRIDAY lives on FRIDAY-Server); the service was NOT restarted for this task — the guard demo below runs the new code against the live S1 import surface without touching the live service or its checkout.

**OOM record (`kern.log`, read ~18:19 IST):** kills at 15:36:55 (anon-rss 227,632 kB), 15:57:11 (233,508 kB), 16:17:15 (240,656 kB), **16:39:12 (222,460 kB — last)**. **No OOM kill after 16:39:12 IST.** Journal: graceful stop 17:34:17–18, no lines after. Host: 956 MB RAM, up 49 days.

**Unguarded walk (probe C, exact `scan_imports` child, S1):** exit 0, 52.4 s, **peak RSS 233.0 MB**, 4 pre-existing import failures (PyQt6 missing on the server: `friday.desktop.app`, `.orb`, `.task_board_widget`, `.window`).

**Guard demo (new code, sha256-verified byte-identical to the committed file, run from a scratch copy of the live S1 source tree — live checkout untouched):**

- **D1 — watchdog abort:** bound requested 1 MB, clamped live to the 64 MB minimum; the real walk child was killed at the bound in 23.6 s (the walk's RSS ramps gradually — ~4.5 MB/s — so the crossing itself takes seconds under host swap pressure; the 0.25 s poll fires on the crossing). Result: **1 MEDIUM incident**, `import scan aborted: child RSS passed the 64 MB bound`, evidence `{'bound_mb': 64}`. The minimum clamp is confirmed live by the same run.
- **D2 — pre-flight skip:** fake cgroup 400 MB used of 512 MB (112 MB headroom < 288 MB bound) → **0 incidents in 0.0 s, no child spawned**; skip logged: `import scan skipped: cgroup headroom 112.0 MB < 288 MB bound (used 400.0 MB of 512.0 MB)`.
- **D3 — full pass:** default bound 288 MB, enabled true → **61.5 s, 4 incidents** — the same 4 pre-existing PyQt6 `ModuleNotFoundError` MEDIUM incidents as the unguarded walk. No abort, no skip: the guard lets a legitimate sweep complete and report exactly what the old code reported.

**First demo attempt (honest record):** the combined D1+D2+D3 run was killed at the 300 s run_shell budget before D3 finished, and its buffered stdout was lost (only the D2 skip log line survived). The split re-runs above used unbuffered output and prove all three paths; D3 alone took 61.5 s.

## Tests

`FRIDAY/tests/test_reflex_scan_imports_guard.py` — **17 tests**: env defaults / override / minimum clamp / invalid fallback / disable flag / constructor-beats-env; skip below headroom, skip exactly at the boundary, run with headroom, unlimited and unknown cgroup; parse contract unchanged (severities HIGH/MEDIUM preserved); aborted-scan and timeout incident shapes; watchdog kills a real 200 MB hog child at a 64 MB bound (SIGKILL, well inside the child's 10 s sleep) and allows a small child; bounded-child timeout raises; live cgroup reader never raises. Registered in `.github/workflows/owner-workflows.yml` (FRIDAY list, after `test_frd041_memory_guard.py`).

**No local pytest was run on fetched content** (execution-risk constraint on the local clone; FRD-041 precedent) — verification rests on repo CI. CI must be 15/15 green on the PR head before merge; the paired verifier re-checks it.

## Files (PR head `2147fcaa`, base main `9b5b23b6`, 3 ahead / 0 behind)

| file | change |
|---|---|
| `FRIDAY/src/friday/cognition/reflex.py` | +156/−6 — bounded import-scan child (commit `d6a25bc2`) |
| `FRIDAY/tests/test_reflex_scan_imports_guard.py` | +224 — 17 regression tests (commit `cae6f19f`) |
| `.github/workflows/owner-workflows.yml` | +1 — test registration (commit `2147fcaa`) |
| `docs/collaboration/TASK-P22-277-EVIDENCE.md` | this file |

Branch note: the branch was first created at main `e954fce7`; main moved (merges #3112/#3117/#3119/#3115) and the branch was recreated at `9b5b23b6` via the GitHub API with identical content (Server 2 `git push` has no credentials configured — `fatal: could not read Username` — so the worktree rebase done on Server 2 could not be pushed; the API recreation is the rebase of record, verified 3 ahead / 0 behind with the identical diff).

## Acceptance mapping

- **Allocator named and capped/guarded:** named in WATCH498 §2 and here; capped by the 288 MB RSS watchdog + pre-flight headroom skip; disable switch provided. Proven live on S1 (D1/D2/D3 above).
- **No OOM kill in the following window:** no OOM kill on S1 since 16:39:12 IST (before the 512M fix landed 16:53–16:55, before this change). The S1 service is stopped by owner order, so no new sweep fired on S1 after the fix; the guard's bounded behaviour is proven by the S1 demo instead. Post-merge, the code ships with the next FRIDAY deploy and the first live sweep on FRIDAY-Server exercises it — formal wave confirmation is owed by the coordinator, as it was for P22-270.
- **Evidence filed:** this file + hub checkpoint.

## What this PR deliberately does not do

- No MemoryMax change (the 512M cap stands; raising it further would mask pressure, not fix it — FRD-041).
- No `systemd-run` / out-of-cgroup move: the service user cannot create child cgroups (no `Delegate=yes`) and the system bus is not available to the worker; the parent-side watchdog is the enforceable bound from inside the process.
- No change to `scan_tests` (the pytest child is a separate allocator, out of scope for P22-277).
- No restart/enable of S1 FRIDAY.service (fleet sleep order stands); no change to the live checkout.

— Muse 002
