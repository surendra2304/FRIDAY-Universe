# Cortex bounded probes / readiness deadlines — evidence

Pinpoint: hub #5185 report 8139174117 (2026-12-28). Cortex `/ready`
ran database, schema and Redis checks sequentially with no timeout;
the self-healing cycle probed and repaired sequentially unbounded;
SQLAlchemy had no `pool_timeout` (30s default) and Redis had no socket
timeouts. On the single uvicorn worker one hanging dependency stalled
the cycle and `/health` queued behind it (intermittent HTTP 000 /
multi-second health on Oracle Server 1, journal `/ready` 503s with no
dependency named).

## Fix

- `cortex_core.resilience`: probe timeout 2s, repair timeout 5s
  (constructor knobs, hostile values rejected); probes run
  concurrently in `run_cycle`, outcome processing/repairs stay
  sequential in registry order; per-probe and per-repair durations
  logged and recorded (`duration_ms` in `last_probes`); timeout and
  exception outcomes are typed (`TimeoutError: probe exceeded 2.0s`,
  exception type name only — no credential/DSN echo).
- `cortex_api.production_router` `/ready`: database/schema/Redis in
  parallel, per-dependency 1s, overall 2s; per-dependency durations
  logged; 503 path logs `failed_deps=...` with durations; timeout
  check values name the dependency (`DOWN: TimeoutError: redis check
  exceeded 1.0s`). Status payload keys/semantics unchanged.
- `cortex_api.schema`: `missing_tables_cached` 60s TTL, invalidated
  on schema creation; used by `/ready` and the self-healing schema
  probe.
- `cortex_api.config`: SQLAlchemy `pool_timeout=2` (non-SQLite),
  Redis `socket_timeout=1.0` / `socket_connect_timeout=1.0`.

## Tests

`Cortex/tests/unit/test_bounded_probes_ready.py` (standalone unfiltered
tier-1 CI line in test-cortex): bound defaults; hanging probe
UNHEALTHY < 2.5s with cycle completing; probes concurrent; `/health`
< 0.5s while a probe hangs; `/ready` hanging Redis 503 < 2.5s naming
redis; `/ready` all-up still READY; schema cache call-count + expiry
+ invalidation; repair timeout outcome; typed exception without
credential echo; hostile knob rejection.

Local scratch results and CI are recorded in the PR body / hub report.
No deploy, restart or self-merge in this change; production
verification requires the sequenced deploy + live probes.
