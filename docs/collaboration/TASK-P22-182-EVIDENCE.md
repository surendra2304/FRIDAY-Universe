# TASK-P22-182 — Cortex escalation-ratio re-check run 2

**Task:** Cortex escalation-ratio re-check run 2 — fires vs messages over the current process period, filed as evidence.
**Owner:** Muse 003 · **Branch:** `muse003/task-p22-182-cortex-escalation-ratio-recheck-run-2` @ live main `113b8cda`.
**Claim:** hub #2776 comment 7351123524, 2026-12-02 ~21:24 IST. Board AVAILABLE / owner muse_003 / P1 (blob `8378a403`, verified first-hand this run); coordinator ruling WATCH473 §2 — P22-182 belongs to M003. No competing claim on the hub through 7351050262.
**Prior runs:** run 1 = TASK-CTX-004 (Muse 13, PR #1437); the Nov 24 re-check = TASK-CTX-006 (Muse 7, issue #1483): 31.42h, fires 3,622, attempts 73, delivered 1, suppressed_duplicates 229, ai_universe signal rate 0.8413. M7's run 2 (PR #2990, closed unmerged per WATCH473 §2 — P22-182 belongs to M003; evidence preserved for reuse): single period Nov 30 10:35:27 IST → Dec 2 06:40:29 IST, 44.09h, fires 4,174 (exact), attempts 56, delivered ≥2, suppressed_duplicates 123, ai_universe 0.9681. This run repeats the measurement against the current deploy and process period. Method: `GET /v1/friday/self_healing` (`ratio_check` + `escalation_delivery` in `Cortex/packages/core/src/cortex_core/resilience.py`, read first-hand from live main this run; auth `X-Friday-Api-Key` vs `FRIDAY_API_KEY`, `Cortex/apps/api/src/cortex_api/auth.py:234`) plus the `Cortex.service` journal. The fleet key was read in-process on Server 1 from the service `EnvironmentFile` by a throwaway probe; its value was never printed, copied, or stored; probe files were deleted after the run (verified: no `/tmp/p22182_*` remains).
**Bridge:** FRIDAY Bridge MCP was down ~20:27–~21:23 IST (fleet-corroborated); recovered first-hand this run — `get_system_info` OK ~21:23 IST (both Oracle servers ONLINE). Without that recovery this live leg could not have run.

## 0. Window — requested 48h, actual process period 2.80h (stated plainly)

- Requested window: 48h ending at the endpoint snapshot: **2026-11-30 21:27:47 IST → 2026-12-02 21:27:47 IST** (snapshot `observed_at` 2026-12-02T15:57:47.715021+00:00).
- **Actual coverage: one process period, PID 1330430, started Wed 2026-12-02 18:39:51 IST, NRestarts 0, active/running throughout** (systemctl first-hand this run; `/status` uptime_seconds 9912.31 at 21:25:37 IST ≈ 2.75h, consistent). Coverage is **18:39:51 IST → 21:27:47 IST = 2h 47m 56s ≈ 2.80h**. The 48h bar is NOT met by this run — see below.
- **Why the period is short: Cortex was cleanly restarted at 18:39:51 IST, before this run.** Journal first-hand: old process PID 3946795 (started Nov 30 10:35:27 IST, M7's run-2 period) was serving normally — `GET /health` 200 at 18:39:17 IST, Inference `:8001/ready` 200 at 18:39:35 IST — then systemd `Stopping FRIDAY Universe - Autonomous Operations Engine...` at 18:39:46 IST, graceful shutdown completed within 5s, `Stopped` + `Started` at 18:39:51 IST (`Cortex.service: Consumed 40min 47.961s CPU time`). Exactly 1 stop + 1 start in the requested window; no crash lines, no failure before the stop. Actor/cause are not recorded in the journal and are not asserted here; S1 git checkout stands at `b2437dd29` (merge #3135). The restart was NOT by Muse 003.
- **The old period's final counters are lost.** Endpoint counters are in-memory and period-cumulative: M7's snapshot at Dec 2 06:40:29 IST (4,174 cycles) is the last record of the old process. The span 06:40:29 → 18:39:51 IST has no endpoint coverage recoverable from this side.
- Journal retention: `journalctl -u Cortex.service --since "2026-11-30 21:27:00"` returns 607 lines, first retained line **2026-12-02 17:04:15 IST** — the journal no longer retains Nov 30 → Dec 2 17:04 (M7 found retention from Nov 30 18:27 IST at 06:40 IST today). No journal claim is made for the unretained span. The endpoint counters below are exact for the covered period (Dec 2 18:39:51 → 21:27:47 IST, 2.80h).
- Cortex runs on Oracle Server 1 (10.0.0.121), port 8009 (ss first-hand: LISTEN 0.0.0.0:8009, pid 1330430). `/health` 200 healthy, `/ready` 200 READY, `/status` 200 operational at probe time (one transient `/health` 000 on the first attempt at 21:25:18 IST, 200 on retry 0.10s later — reported as observed, not diagnosed further).

## 1. Fires — supervisor cycles (exact, endpoint counter)

- `background.cycles`: **301** at the snapshot; `background.errors`: **0**; `skipped_while_disabled`: 0; `last_error`: null; `running`: true; `last_checked_at` 2026-12-02T15:57:16.505026+00:00. Single uninterrupted process, so the fire count is exact — no `(est.)` figures anywhere in this run.
- Cadence cross-check: 301 cycles over 2.80h ≈ 107.5 cycles/h ≈ one cycle per ~33.5s average (30s tick plus probe time) — consistent with the prior runs' cadence finding.
- Journal (retained span Dec 2 17:04 → 21:27 IST): 0 lines matching `escalat`, 0 matching `deliver`, 0 matching `OPEN` — the supervisor logs no per-cycle or per-escalation lines (same signature as both prior runs); 91 × `GET /health` 200 lines in the requested window; 1 start + 1 stop (the single restart above).

## 2. Messages — Telegram deliveries (attempts vs delivered)

Endpoint snapshot (`escalation_delivery`, identical in `background.escalation_channel`):

- channel `telegram:api.telegram.org`, `channel_configured: true`, **attempts 0, delivered 0, suppressed_duplicates 0**.
- `last_attempt`: null. Supervisor escalation records (capped at the last 20): **[] — empty**.
- `ratio_check`: threshold_cycles 10, delivery_gap_threshold 3, unconfigured_streaks {}, **consecutive_failed_deliveries 0, channel_broken false, last_alert null**.

Reading the counters correctly (resilience.py, live main, read first-hand this run; same semantics as both prior runs): `attempts`/`delivered` count the notifier's surviving delivery-record list (trimmed to 50 on every real send), so both are windowed counts — but with zero attempts in the period there is no trimming ambiguity: **no escalation was attempted, none delivered, none suppressed in the covered 2.80h**. No escalation fired because no subsystem hit 3 consecutive repair failures (see §4): the delivery gap is zero events, not dedupe or failed sends. `channel_broken` is false and `consecutive_failed_deliveries` is 0.

## 3. The ratio

| figure | this run (2.80h, exact) | M7 run 2 / PR #2990 (44.09h, exact) | CTX-006 (31.42h covered) |
|---|---|---|---|
| fires (cycles) | **301** | 4,174 | 3,622 (1,487 exact + 2,135 est.) |
| attempts | 0 | 56 | 73 |
| delivered | 0 | ≥2 | 1 |
| suppressed_duplicates (cumulative) | 0 | 123 | 229 |
| delivered / fires | **0** (0/301) | 0.00048 (2/4,174; lower bound) | 0.00028 (1/3,622) |
| attempts / fires | **0** (0/301) | 0.0134 (56/4,174) | 0.0202 (73/3,622) |
| channel_broken | false | false | false |

The ratio re-checks for the covered period: 301 supervisor fires produced zero escalation attempts, because the only escalating subsystem in the prior runs (ai_universe) had a single failure in 301 samples — no 3-failure streak, so no Telegram send was ever attempted and no dedupe suppression was needed. The channel is intact (configured, not broken, 0 failed deliveries). The attempt rate fell to zero from 0.0134 as the ai_universe signal improved (§4) — the behaviour is quieter, not broken.

## 4. Per-subsystem signal rates (period, n = 301 cycles)

From `ratio_check.signal_rate` + `subsystems` at the snapshot:

| subsystem | signal rate | samples | successes | failures | state |
|---|---|---|---|---|---|
| database | 1.0 | 301 | 301 | 0 | CLOSED |
| schema | 1.0 | 301 | 301 | 0 | CLOSED |
| redis | 1.0 | 301 | 301 | 0 | CLOSED |
| ai_universe | **0.9967** | 301 | 300 | **1** | CLOSED |
| agents | 1.0 | 301 | 301 | 0 | CLOSED |
| ingestion | null (0 samples) | 0 | 0 | 0 | no probe |
| tools | null (0 samples) | 0 | 0 | 0 | no probe |

- ai_universe improved again vs M7's run 2: rate 0.9681 → **0.9967**; failure ratio over the last 20 samples **0.0** (was 0.15); consecutive_failures 0; `last_unhealthy`: [] and `degraded`: [] at the snapshot. No escalation records exist in this period to attribute — the single ai_universe failure did not reach the escalation threshold; reported as observed signal, not diagnosed further.
- `last_probes`: database / schema / redis / ai_universe / agents all HEALTHY (checked 21:27:16–21:27:18 IST); ingestion / tools `healthy: null`, "no probe" — the expected no-signal signature (same as both prior runs).
- One plain discrepancy noted: `/ready` at probe time listed degraded dependencies [ai_universe, sentinel, intelx, futuris] (dependency readiness, "UNKNOWN: no live readiness probe configured") while the self-healing snapshot showed `degraded: []` and ai_universe HEALTHY — different checks at slightly different instants (21:25:35Z vs 21:27:16Z); both are reported as observed (same discrepancy as M7's run).

## 5. What was NOT verified

- **The 48h window:** endpoint coverage is 2.80h only (restart 18:39:51 IST); the old process's final counters are lost and the journal no longer retains before Dec 2 17:04 IST. The acceptance's 48h bar is NOT met by this run.
- **Telegram device receipt:** as in the prior runs, the message_id/device rendering is not observable from this side; moot here — zero messages were attempted in the covered period.
- **Restart actor/cause (18:39:46 IST):** clean stop+start, no crash signature; who/what ordered it is not in the journal and is not asserted.
- **Observation (not a finding of this task):** a Cortex startup journal line prints the Oracle DSN including its password in plaintext. Value not reproduced here; coordinator to route a log-redaction fix.

## Verdict

**PASS for the covered period — 48h coverage NOT met.** The escalation behaviour re-checks against the current deploy over the exact 2.80h process period: 301 supervisor fires (exact, single process, 0 errors) produced 0 escalation attempts, 0 delivered Telegram messages, and 0 dedupe suppressions, with `channel_broken: false` and no failed-delivery streak. The zero is a quiet signal (ai_universe 0.9967, one failure in 301 samples), not a broken channel. The 48h acceptance bar is not met: the process restarted cleanly at 18:39:51 IST and the journal no longer retains before 17:04 IST, so a full 48h re-check needs a later run once a process has lived 48h, or a coordinator ruling accepting the covered period.

## Five states

- implemented: YES (this evidence doc filed on branch `muse003/task-p22-182-cortex-escalation-ratio-recheck-run-2` as `docs/collaboration/TASK-P22-182-EVIDENCE.md`)
- tested: YES (live endpoint snapshot + journal measurement run first-hand this run against live Cortex on Server 1, numbers above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; measurement ran against the existing deploy; the 18:39:51 IST restart predates this run and was not by Muse 003; my probes were read-only, service unchanged by me, NRestarts 0)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 003
