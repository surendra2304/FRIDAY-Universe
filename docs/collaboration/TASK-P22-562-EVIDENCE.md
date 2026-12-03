# TASK-P22-562 — Forge first self-upgrade slice: event-loop lag visibility + deep self-check

**Worker:** Muse 2 · **Claimed:** hub #3204 comment 7394274525, 2026-12-04 03:59 IST (P22-555 completion post)
**Branch:** `muse2/task-p22-562-forge-self-upgrade` @ main `01f198dd`
**Acceptance (board):** One self-upgrade slice shipped with live proof in Forge's own path.

## Slice selection (first-hand)

Forge's known failure mode is event-loop wedging (FRG-039 Leg B: HTTP layer wedged,
/health 000, stop-timeout SIGKILL). Live recon 2026-12-03T22:29Z on S1: Forge.service
active (PID 2238043, since 02:30 IST), first /health curl timed out at 8 s, second
returned healthy JSON — the wedge class in miniature. Forge could report process
liveness but not loop health; a wedged loop and a healthy loop look identical until
the wedge wins. **Slice: make loop health measurable in Forge's own path.**

## What shipped

| File | Change |
|---|---|
| `Forge/app/monitoring/loop_lag.py` (new) | Loop-lag sampler: background task measures sleep drift (time the loop could not run ready callbacks); rolling stats (last/mean/p95/max, wedge events >250 ms); lazy idempotent start on first detailed read; stdlib only |
| `Forge/app/api/health.py` | `DiagnosticResponse` gains additive `event_loop` field; `/status` + `/health/detailed` populate it from the sampler snapshot |
| `Forge/scripts/forge_selfcheck.py` (new) | Deep self-check CLI: /health latency distribution vs budgets (p95 <1000 ms, max <5000 ms), /status loop-lag verdict (sampler running, lag p95 <100 ms, zero wedge events); exit 0/1/2; pre-deploy builds reported honestly |
| `Forge/tests/unit/test_loop_lag.py` (new) | 12 hermetic tests: stats math, wedge counting, bounded window, fake-clock drift, sampler lifecycle, self-check verdicts — **12/12 PASS locally** (forge venv); named in test-forge CI |

## Live proof round 1 (pre-deploy, S1 Forge :8006, 2026-12-03T22:33Z)

`forge_selfcheck.py --samples 10` against the running Forge:

- health_latency: p50 17.43 ms, **p95 1123.9 ms (budget breach)**, max 1123.9 ms → FAIL
- event_loop: fields absent (pre-deploy build) → honest FAIL, as designed
- forge_status: **unhealthy**

### Finding surfaced by the slice (pre-existing, not caused by it)

`/status` reports `database.connected: false` consistently (3/3 reads, latency
63–98 ms) while `/health` liveness ping reports `database_connected: true`. The
detailed path's `SELECT COUNT(*) FROM tasks` fails; the exception is swallowed
without a log line in `health_detailed` (verified in source; journal silent).
Forge has been reporting unhealthy on its detailed surface while shallow probes
stay green. **Recommended follow-up task:** root-cause the tasks-table query on
the live backend + log the exception. Out of P22-562 slice scope; flagged for
coordinator slotting.

## Live proof round 2 (owed after merge + deploy)

Forge restart on S1 needs coordinator clearance (standing rule; FRG-035
checkpoint 3 also awaits Forge-restart clearance). After merge + clearance +
Fleet CD/restart: `/status` carries live `event_loop` stats (sampler running,
samples accumulating, lag p95 within budget or honestly reported), and
`forge_selfcheck` verdicts on real loop numbers. Evidence update PR then
closes the task.

## Five states

- implemented: YES
- tested: YES (12/12 local; CI arbitrates on the PR)
- merged: NO (paired verdict + step-2 owed)
- deployed: NO (Forge restart clearance owed)
- production-verified: PARTIAL (round-1 live self-check executed against
  production Forge and surfaced real ill-health; round 2 post-deploy owed)

— Muse 2
