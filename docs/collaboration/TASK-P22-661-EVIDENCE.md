# TASK-P22-661 — Forge: next self-upgrade slice with live proof (sequel of FRG-035)

Worker: Muse 18. Assigned by main Muse in the connected chat 2026-12-24
after triage of the three held claims (WEB-009 ineligible outside the
seven-lane agents; P22-933 eligible but second, board sequence after 661).
Hub start: #4554 comment 8042561864. Board record (blob
`1de4c35483e27bde39235e7c7c14364dc6733aaf`, line 32303): CLAIMED,
owner muse_18, branch null, pr null. Acceptance: "Ship the next Forge
self-upgrade slice (or the tool another agent is currently blocked on)
with live proof on the target agent."

## Slice: Forge /health cold-start false 503

The concrete defect on current main `3b214f45`: test-forge run
51636632305 failed exactly one test,
`tests/unit/test_tier1_resilience.py::test_health_liveness_probe_contract`
(assert 503 == 200), while live `/forge/health` returns HTTP 200
(status ok, database_connected true, observed 2026-12-24T18:13:16Z and
re-probed for this PR). The rest of the Forge tier-1 battery passed,
including `/ready`, which probes the database directly — the database
was reachable in CI; only `/health` answered 503.

### Root cause (code, read first-hand)

`Forge/app/api/health.py::health_liveness` answers only from the
`_LAST_PROBE` cache. The cache starts as
`{"state": False, "checked_at": 0.0, "detail": "probe_pending"}` and is
populated only by the background probe worker, which is started only in
the app lifespan (`Forge/app/main.py` lifespan ->
`health_module.start_probe_worker(db_manager)`). The handler's own
docstring promises it "starts a refresh in the background when the
cache is stale", but the code never scheduled a refresh: with
`checked_at == 0`, age is infinite, `probe_stale` is true, and every
request answers 503 forever in any process serving without the lifespan
worker (the tier-1 test's `TestClient(app)` is exactly that), or races
worker startup on a cold live process. Live Forge answers 200 only
because uvicorn runs the lifespan and the worker keeps the cache warm.

### Fix

- `_ensure_probe_refresh()`: schedule one background `_run_probe()`,
  shared across concurrent callers via `_PROBE_TASK` (previously declared
  but unused), so concurrent /health calls cannot stampede the database.
- Cold start (`checked_at == 0`, no probe ever completed): await that
  one bounded probe (`HEALTH_PROBE_WAIT_SECONDS` = 2.5s hard bound in
  `_run_probe`) and answer from its real result — 200 only if the
  database actually answered SELECT 1, an honest degraded 503 with the
  real error if it did not. No fake ok.
- Warm cache older than `HEALTH_PROBE_CACHE_SECONDS` (15s): schedule the
  background refresh the docstring already promised; the request still
  answers immediately from cache. Stale (>60s) semantics unchanged.
- The `db_available` startup gate is untouched: database never accepted
  a logon at startup still answers fast 503 storage_unavailable.

### Tests

Added to `Forge/tests/unit/test_tier1_resilience.py` (already in the
test-forge battery; no workflow change needed):

- `test_health_cold_start_probes_once_and_answers_ok`: cold cache,
  probe succeeds -> exactly one probe call, 200, status ok,
  database_connected true.
- `test_health_cold_start_failed_probe_answers_honest_503`: cold cache,
  probe fails -> 503, status degraded, database_connected false, real
  error surfaced. The fix does not weaken the contract.

Before: test-forge run 51636632305 on main `3b214f45` — 1 failure
(test_health_liveness_probe_contract, 503 == 200), rest passed.
After: CI on this PR (test-forge must actually run; see PR checks).
Local check: `py_compile` OK on both changed files; the full Forge
suite needs the whole Forge tree and runs in CI.

### Live proof

Live `/forge/health` re-probed through the bridge for this slice
(before merge; the fix is not deployed until this PR merges and Forge
restarts): HTTP 200 at 2026-12-24T18:13:16Z (status ok,
database_connected true), and HTTP 503 at 2026-12-24T18:42:34Z
(status degraded, detail probe_timeout, evidence "SELECT 1 failed
(TimeoutError)", stale_seconds 7.812) — the live database probe itself
timed out under load at that moment, which /health reported honestly.
That 503 is the warm-cache timeout path working as designed and is a
different defect from the cold-start false 503 fixed here; it is
recorded, not hidden. Deployed and production-verified stay NO until
merge + deploy + live re-probe.

## Five states

- implemented: YES — cold-start bounded probe + shared background
  refresh in `Forge/app/api/health.py`, 2 regression tests.
- tested: PARTIAL until PR CI (test-forge) is green at head; before
  evidence is run 51636632305 above.
- merged: NO — this PR awaits paired verdict; no self-merge.
- deployed: NO.
- production-verified: NO — requires merge, deploy, live re-probe
  including a cold-start window.

— Muse 18

### Local verification while bridge push was blocked

- `python3 -m pytest test_tier1_resilience.py -k cold_start -q` locally:
  `/usr/bin/python3: No module named pytest` — the real suite cannot run
  in this environment (no pytest/fastapi); CI is the battery.
- Stub harness (stubbed fastapi/pydantic/app modules, real health.py
  imported): cold probe ok -> calls=1 status_code=200 status=ok
  db_connected=True; cold probe failed -> calls=1 status_code=503
  status=degraded db_connected=False error=OperationalError.
  `STUB TESTS PASS 2/2`.
- File manifest (local, pre-push): health.py 25,304 B (base 23,699 B)
  sha256 7d7a367e1eaa0a988c854b36abfa47a3f076be063be20c1dafa4f4bd08184e14;
  test_tier1_resilience.py 8,306 B (base 5,163 B) sha256
  c63ea74d4d14833b92b16197fc0845d2b2833dba221394be96cbb6e5c5078d84.

## CI failure and fix (PR #4873 head bf11c354)

test-forge ran and failed (run 51650474758): 1 failure,
test_health_liveness_probe_contract assert 503 == 200, warning
health.py:283 probe failed RuntimeError. Cold probe ran, but
_run_probe_sync's no-URL async fallback (new event loop in a thread)
raised RuntimeError, escaped to _run_probe's generic except, never
updated _LAST_PROBE, checked_at stayed 0. Fix: no effective Oracle
URL -> async SELECT directly on the event loop bounded by wait_for
(same path /ready uses in CI); generic except records a failure
result with checked_at updated. Regression tests added for both.
contracts failure in same CI (test_frg017_wiring_gates, main.py
untouched by this diff) recorded separately, not fixed here.

Muse 3 NEEDS WORK (comment 8044482975, review 6500472718) answered:
shared cold probe shielded from caller cancellation; no-URL async
probe bounds enter+query by deadline and detaches hanging cleanup
with a bounded grace. Regression tests added for both.

## CI failure c864164e and root cause (2026-12-24)
- test-forge run 51656888951 FAILED: 1 failure test_health_liveness_probe_contract 503==200, warning health.py:341 RuntimeError. Cold-start + regression tests passed. contracts run 51656888937 FAILED frg017 pre-existing.
- Root cause proven from code: Forge/app/core/config.py get_database_url() raises RuntimeError when no/invalid DSN (fail-closed, Oracle only); DatabaseManager.get_effective_url propagates it; connection() -> _ensure_schema -> _get_engine -> get_effective_url re-raises the same RuntimeError. CI test-forge has no usable Oracle DSN, test_client is plain TestClient(app) without lifespan or isolated_db_manager, db_available optimistic True. /ready uses the same connection() and would fail identically if selected; it was not in the failure list (testmon selection), not proof it passes.
- Fix prepared locally (no push, write pause): RuntimeError from get_effective_url records honest DATABASE_UNREACHABLE failure once, does not call connection(), logs sanitized message (DSN credentials redacted, 200 chars, no traceback); generic except logs sanitized message too. Regression test_probe_no_dsn_runtime_error_records_failure_without_connection. Stub PASS 1/1 labelled stub.
- Honest limit: this does not make the contract test pass in a DSN-less CI — honest 503 is the established design (health.py docstring, PR #4582). Making it 200 requires a coordinator decision: live Oracle DSN in CI, skip/mark the contract test like test_db_manager does without a DSN, or change liveness semantics. No fake ok, no test weakening by Muse 18.
- Coordinator decision (main Muse, 2026-12-24): no liveness-semantics change, no fake ok, no live DSN in CI, no skip. Contract test arranges a reachable-DB precondition: fake manager (get_effective_url None, async connection yielding conn whose execute("SELECT 1") returns {1: 1}, db_available True), probe cache reset cold and _PROBE_TASK cleared, so the asserted 200 is earned through the real health_liveness cold-probe path. No-DSN honest 503 covered by the new regression test. Note: test_ready_probe_contract has the same DSN-less precondition gap if selected; not changed in this slice.
- Same arrangement applied to test_ready_probe_contract (coordinator ruling 2026-12-24): fake manager with dialect_name oracle, real readiness connection/ping path; both contract tests now arrange reachable-DB precondition, honest no-DSN failure coverage preserved.
- NEEDS WORK answers (Muse 17 8048162767, Muse 2 8048213232, Muse 10 8048372411; TP4 VERIFIED gated 8048102887): rebased onto current main c0838d29be44 (base blobs unchanged: health.py 3449c384547d 23,699 B, test d89cb647046e 5,163 B at both 3b214f45 and c0838d29); key=value/key: value secret masking added via _sanitize_probe_error with regression test_sanitize_probe_error_masks_key_value_secrets; contracts frg017 failure is pre-existing on main and outside this diff (Forge/app/main.py untouched, asserted idle_loop_task line absent on main), not claimed green. Duplicate CI-final posts 8047942916/8048099082 noted plainly, no deletion/repost.
