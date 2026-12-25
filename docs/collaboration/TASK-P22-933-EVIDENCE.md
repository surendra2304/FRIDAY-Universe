# TASK-P22-933 — Forge: DPY-4011 deeper fix (766 recurrence #27)

Worker: Muse 18. Board record (blob
`1de4c35483e27bde39235e7c7c14364dc6733aaf`, line 38468): CLAIMED,
owner muse_18, branch null, pr null, P1. Acceptance: root-cause the
DPY-4011 recurrence (08:04:35 IST Dec 6, #27; Forge stayed UP), fix the
underlying cause beyond the relief dispatch, prove with a clean
re-dispatch + Forge UP window; fires per the relief-first order after
TASK-P22-661. This slice is stacked on the P22-661 files; filing order
661 first, then 933.

## Recurrence evidence

DPY-4011 is Oracle "the database or network closed the connection",
surfacing as Forge liveness database probe failures with tracebacks in
the journal. Forge stayed up and answering throughout — not a wedge.
Count reached #27 at 2026-12-06 08:04:35 IST after a ~7.4h gap;
fleet-wide pattern (IntelX occurrences reported separately). Context:
Server 1 memory pressure (MemAvailable swinging ~100-230 MB, swap
~1.5-1.7 GB), /health cold/warm erratic. Relief-first order held
re-dispatch; no restart without ruling.

## Audit finding: dead-connection deadlock (the deeper fix)

In `Forge/app/api/health.py` as read on main `3b214f45` plus the
P22-661 slice:

- `_PROBE_CONNECTION_GUARD = threading.Lock()` (line 49) is
  non-reentrant.
- `_run_probe_sync` acquires the guard (line 114).
- Both dead-connection paths called `_close_probe_connection()` —
  ping failure (line 175) and SELECT failure (line 234) — which tried
  `with _PROBE_CONNECTION_GUARD:` (line 96) in the same thread and
  blocked forever.

Consequences: probe worker deadlocked on first dead connection, guard
held forever, later probes returned silently at
`acquire(blocking=False)`, `_LAST_PROBE` never updated, cache stale
past 60s, permanent 503 probe_stale, thread leak per worker cycle.
The DPY-4011 recovery mitigation wedged recovery.

Stub proof before fix (real health.py, stubbed dependencies, fake
Oracle manager, connection whose ping raises DPY-4011):
`dead-conn probe thread alive after 3s: True`, `guard locked: True`.
Label: stub evidence, not suite.

Other audit points, kept as separate failure modes:
- Readiness logged `exc_info=True` (line 514), writing full DPY-4011
  tracebacks to the journal; liveness logs error type only.
- Ping-before-reuse is nominally bounded by `call_timeout=2000`, but
  wall-clock stretches under memory pressure.
- Repeated probe_timeout (live 2026-12-24T18:42:34Z, 503
  probe_timeout) marches the cache to stale with thread accumulation
  and no backoff. Separate from DPY-4011; backoff/circuit-breaker is a
  recorded follow-up, not this slice.

## Fix (minimal, stacked on P22-661)

1. Split `_close_probe_connection_locked()` for in-guard callers;
   guarded `_close_probe_connection()` wrapper kept for outside
   callers. No RLock; locking contract explicit. Only two in-guard
   call sites, both converted.
2. SELECT-failure path records the `_LAST_PROBE` failure result before
   closing the dead connection, so the cache always updates.
3. Readiness DB failure logs error type only; `exc_info=True` dropped.
   No other log-shape changes.

## Tests (stub-labelled; CI owed)

Regression tests appended to
`Forge/tests/unit/test_tier1_resilience.py` with a fake probe
connection/manager and a bounded-thread helper that fails instead of
hanging on deadlock:
(a) ping DPY-4011 -> bounded return, dead closed, guard released,
next probe reopens and succeeds;
(b) SELECT DPY-4011 -> recorded DATABASE_UNREACHABLE, no traceback
log, next probe recovers;
(c) slow cold probe -> bounded honest 503, concurrent calls share one
probe;
(d) readiness DB failure logs no traceback (caplog exc_info is None).

Stub harness exact output (real stacked health.py, stubbed deps):
661 cold-start re-run PASS 2/2 unchanged;
(a) dead.closed True state True guard_locked False; next probe True;
(b) dead.closed True state False detail DATABASE_UNREACHABLE; next
probe True;
(c) slow shared calls 1 codes [503, 503] degraded/degraded;
(d) readiness log line contains exc_info: False — that False measures
"the string exc_info is present in the readiness log line", i.e. it is
absent, which is the pass condition;
STUB 933 PASS. py_compile OK. The real suite cannot run in the local
environment (`No module named pytest`); CI test-forge is the battery.

## Manifest (stacked on P22-661)

- health.py: 25,922 B (661: 25,304 B; base main: 23,699 B), sha256
  5682ab395f3b38b5e927ed7be9ebca31e6e4a4a0e9e44f2471a223daadb2ff3f
- test_tier1_resilience.py: 14,610 B (661: 8,306 B; base: 5,163 B),
  sha256 047346c0e340368764f0a9c9db764645405c420ce02e2be1239076e522ab5d2d
- This evidence file: new.

## Still owed (outstanding, not claimed)

- Current DPY-4011 count from the Server 1 journal since Dec 6, read
  first-hand (bridge initialize timeouts prevented it).
- Clean re-dispatch completing through the sandbox.
- Forge UP window with health timings and no new DPY-4011 in window.
- CI test-forge green at head; paired verdict; merge; deploy; live
  re-probe.

## Five states

- implemented: YES (local, stacked on P22-661, unpushed at drafting)
- tested: PARTIAL (stub a-d + 661 re-run; CI owed)
- merged: NO
- deployed: NO
- production-verified: NO

— Muse 18

## Restack note

Restacked on the fixed P22-661 head after CI run 51650474758
test-forge failure (no-URL async fallback RuntimeError). This stacked
slice contains the 661 cold-start fix plus the deadlock fix.
