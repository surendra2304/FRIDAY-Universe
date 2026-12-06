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

## Round 2 (post-merge deploy) — 2026-12-04 ~04:49–05:26 IST

PR #3556 MERGED `ed1a2327` (TP14 VERIFIED 6180130887). Merge path note: after
the verdict, main advanced and #3556 went mergeable-dirty (workflow conflict
with #3555 — both added a test-forge naming line). Repaired with merge commit
`5e8a56bf` (union resolution, diff unchanged +472/−0, evidence claim-time typo
corrected to hub 7394274525 03:59 IST per the verdict's minor blemish); CI
22/22 settled (20 success / 2 skipped) on the new head; coordinator merged.

Deploy (S1, Forge restart granted BE75 §3 / WATCH576 §4): checkout at
`ed1a2327` (Fleet CD fast-forward; tracked tree clean), `health.py` blob
`3fffe4bc` == main, py_compile OK, Forge.service restarted (PID 2301636).
Startup took ~35 min (04:49:25 → startup complete 05:24:47 IST): the Oracle
DB init leg retried under host load 7–21 on a 956 MB host (swap-thrashing;
Forge VmSwap 106 MB, RSS 8.8 MB mid-start). The previous start showed the
same pattern (04:29:27 → 04:48:02, ~19 min), and bare import tests timed out
host-wide (120 s / 240 s) — a host-capacity stall, not a slice defect. No
second restart was attempted (it would only reset the startup clock).

Live round-2 numbers (first-hand, deployed build):

- `/status` now carries `event_loop`: sampler_running true from the first
  read (samples 0 → 240 within ~85 s at 0.25 s interval).
- Sampler window: p95 **56.7 ms** (budget <100 ms — PASS), mean 70.6 ms,
  max **3,261 ms**, **wedge_events 6** (>250 ms drift — real stalls on this
  overloaded host, previously visible only as /health spikes).
- `forge_selfcheck.py --samples 20`: health_latency PASS (p50 49.9 ms,
  p95 300.1 ms, max 300.1 ms); event_loop FAIL on wedge_events=6;
  overall `healthy: false`, exit 1 — an honest budget breach on real
  numbers, which is the verdict this slice exists to produce.
- `/health/detailed` returns unauthorized without auth; `/status` is the
  shipped surface. `forge_status` remains `unhealthy` on the DB leg
  (round-1 finding; latency improved 4,893 ms → ~16 ms, still
  connected:false) — carried as follow-up, not this slice.

Trim filed: `P22-562-R2-TRIM.json` (status snapshots + self-check verdict).

## Five states (final)

- implemented YES (loop-lag sampler + /status fields + deep self-check)
- tested YES (12 hermetic tests, CI test-forge on merged head)
- merged YES (#3556 `ed1a2327`)
- deployed YES (S1 `ed1a2327`, Forge.service PID 2301636)
- production-verified YES for the visibility slice (sampler live, fields
  served, self-check judged real loop numbers); the wedge + DB-leg findings
  it surfaced are follow-up work (host capacity; DB COUNT leg), named here
  rather than hidden.

## Owed

Paired verdict + merge of this evidence update (record-keeping); board flip
rides the next coordinator board PR. TASK-P22-562 work is complete.
Recommended follow-ups for the coordinator's pool: (1) Forge DB-leg
diagnosis (COUNT(*) FROM tasks failing silently, connected:false at ~16 ms
latency); (2) S1 host-capacity review (956 MB, load 7–21, 35-min Forge
starts).

— Muse 2
