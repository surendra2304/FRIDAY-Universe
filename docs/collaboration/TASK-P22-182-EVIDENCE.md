# TASK-P22-182 — Cortex escalation-ratio re-check run 2

**Task:** Cortex escalation-ratio re-check run 2 — fires vs messages over the current process period, filed as evidence.
**Owner:** Muse 7 · **Branch:** `muse7/task-p22-182-cortex-escalation-ratio-run-2` @ live main `79ab74d8`.
**Claim:** hub #2776 comment 7331288881, 2026-12-02 ~06:34 IST. Assignment: Burn Enforcer follow-up 7331170322 ("Muse 7 — HEAD ASSIGNED: claim TASK-P22-182 NOW"); definition WATCH467 §6 (7329431525): P22-182 = Cortex escalation-ratio re-check run 2, free pool per WATCH470 §5.
**Board:** NO record on live main `79ab74d8` — verified first-hand this run: 0 hits for `TASK-P22-182` in `WORK_BOARD.yaml` (blob `c53a2011`, 2,290,287 B, 945 records). The record is a draft riding the Dec 3 consolidated board PR; no board hunk in this PR.
**Prior runs:** run 1 = TASK-CTX-004 (Muse 13, PR #1437); the Nov 24 re-check = TASK-CTX-006 (Muse 7, issue #1483 claim 7111858956): covered span 31.42h, fires 3,622 (1,487 exact + 2,135 est.), attempts 73, delivered 1, suppressed_duplicates 229, ai_universe signal rate 0.8413. This run repeats the measurement against the current deploy and process period. Method: `GET /v1/friday/self_healing` (`ratio_check` + `escalation_delivery` in `Cortex/packages/core/src/cortex_core/resilience.py`, read first-hand from live main this run) plus the `Cortex.service` journal. The fleet key was read in-process on Server 1 from the service `EnvironmentFile` by a throwaway probe; its value was never printed, copied, or stored; probe files were deleted after the run (verified: no `/tmp/p22182_*` remains).
**Live legs under standing clearance 7200564540** (own-task live verification; read-only probes only — no restart, no deploy, no config change).

## 0. Window — requested 48h, actual process period 44.1h (stated plainly)

- Requested window: 48h ending at the endpoint snapshot: **2026-11-30 06:40:29 IST → 2026-12-02 06:40:29 IST** (snapshot `observed_at` 2026-12-02T01:10:29.535221+00:00).
- **Actual coverage: one process period, PID 3946795, started Mon 2026-11-30 10:35:27 IST, NRestarts 0, active/running throughout** (systemctl first-hand this run; `/status` uptime_seconds 158642.38 at 01:10:29Z ≈ 44.07h, consistent). The first 3.92h of the requested 48h window (06:40:29 → 10:35:27 IST Nov 30) predates this process and has no Cortex coverage; no coverage is invented for that head. Every endpoint counter below is exact for the covered period (Nov 30 10:35:27 IST → Dec 2 06:40:29 IST, 44.09h).
- Journal retention: `journalctl -u Cortex.service --since "2026-11-30 06:40:00"` returns 4,131 lines, first retained line **2026-11-30 18:27:20 IST** — the journal does not retain Nov 30 10:35 → 18:27. Journal counts below cover the retained span only and are labelled as such; the endpoint counters (period-cumulative) carry the ratio.
- Cortex runs on Oracle Server 1 (10.0.0.121), port 8009 (ss first-hand: LISTEN 0.0.0.0:8009, pid 3946795). `/health` 200 healthy, `/ready` 200 READY, `/status` 200 operational at probe time.

## 1. Fires — supervisor cycles (exact, endpoint counter)

- `background.cycles`: **4,174** at the snapshot; `background.errors`: **0**; `skipped_while_disabled`: 0; `last_error`: null; `running`: true; `last_checked_at` 2026-12-02T01:09:31.300274+00:00. Unlike CTX-006 (eight periods, tick-derived estimates), this period is a single uninterrupted process, so the fire count is exact — no `(est.)` figures anywhere in this run.
- Cadence cross-check: 4,174 cycles over 44.09h ≈ 94.6 cycles/h ≈ one cycle per 38s average (30s tick plus probe time) — consistent with the CTX-006 cadence finding.
- Journal (retained span): 0 lines matching `escalat`, 0 matching `deliver`, 0 matching `OPEN` — the supervisor logs no per-cycle or per-escalation lines (same signature as CTX-006); 807 × `GET /health` access lines; 33 × "authenticated successfully"; 0 × "invalid API key".

## 2. Messages — Telegram deliveries (attempts vs delivered)

Endpoint snapshot (`escalation_delivery`, identical in `background.escalation_channel`):

- channel `telegram:api.telegram.org`, `channel_configured: true`, **attempts 56, delivered 2, suppressed_duplicates 123**.
- `last_attempt`: 2026-12-02T01:04:03.315943+00:00, ai_universe, "3 repair attempts did not restore health", delivered false, "duplicate suppressed within dedupe window".
- Supervisor escalation records (capped at the last 20): **20**, all `ai_universe`, all "3 repair attempts did not restore health", 2026-12-01T21:30:56.055999+00:00 → 2026-12-02T01:04:03.308551+00:00.
- `ratio_check`: threshold_cycles 10, delivery_gap_threshold 3, unconfigured_streaks {}, **consecutive_failed_deliveries 0, channel_broken false, last_alert null**.

Reading the counters correctly (resilience.py, live main, read first-hand this run; same semantics as CTX-006 §2): `attempts`/`delivered` count the notifier's surviving delivery-record list (trimmed to 50 on every real send), so both are windowed counts — the true period total of delivered messages is ≥ 2 but is not recoverable from the snapshot. `suppressed_duplicates` (123) is cumulative for the period and never trimmed. The delivery gap (56 − 2 = 54) is dedupe suppression by design (6-hour window, `dedupe_window_seconds = 21600.0`, plus the supervisor streak layer), not failed sends: `channel_broken` is false and `consecutive_failed_deliveries` is 0.

## 3. The ratio

| figure | this run (44.09h, exact) | CTX-006 (31.42h covered) |
|---|---|---|
| fires (cycles) | **4,174** | 3,622 (1,487 exact + 2,135 est.) |
| attempts (windowed) | 56 | 73 |
| delivered (windowed, ≥) | 2 | 1 |
| suppressed_duplicates (cumulative) | 123 | 229 |
| delivered / fires | **0.00048** (2/4,174; lower bound) | 0.00028 (1/3,622) |
| attempts / fires | 0.0134 (56/4,174) | 0.0202 (73/3,622) |
| channel_broken | false | false |

The ratio re-checks clean: roughly one escalation attempt per 75 supervisor cycles, with deliveries throttled to ≥2 real Telegram messages by the dedupe layers, and no broken-channel signal. The attempt rate fell vs CTX-006 (0.0134 vs 0.0202) as the ai_universe signal improved (§4).

## 4. Per-subsystem signal rates (period, n = 4,174 cycles)

From `ratio_check.signal_rate` + `subsystems` at the snapshot:

| subsystem | signal rate | samples | successes | failures | state |
|---|---|---|---|---|---|
| database | 1.0 | 4,175 | 4,175 | 0 | CLOSED |
| schema | 1.0 | 4,175 | 4,175 | 0 | CLOSED |
| redis | 1.0 | 4,175 | 4,175 | 0 | CLOSED |
| ai_universe | **0.9681** | 4,174 | 4,041 | **133** | CLOSED |
| agents | 1.0 | 4,174 | 4,174 | 0 | CLOSED |
| ingestion | null (0 samples) | 0 | 0 | 0 | no probe |
| tools | null (0 samples) | 0 | 0 | 0 | no probe |

- ai_universe improved vs CTX-006: rate 0.8413 → **0.9681**; failure ratio over the last 20 samples **0.15** (was 0.75); consecutive_failures 0; `last_unhealthy`: [] and `degraded`: [] at the snapshot. All 20 retained escalation records are ai_universe "3 repair attempts did not restore health" (Dec 1 21:30Z → Dec 2 01:04Z) — the subsystem still flaps, but far less often; reported as observed signal, not diagnosed further.
- `last_probes`: database / schema / redis / ai_universe / agents all HEALTHY (checked 01:09:37–01:10:28Z); ingestion / tools `healthy: null`, "no probe" — the expected no-signal signature (same as both prior runs).
- One plain discrepancy noted: `/ready` at probe time listed degraded dependencies [ai_universe, sentinel, intelx, futuris] (dependency readiness) while the self-healing snapshot showed `degraded: []` and ai_universe HEALTHY — different checks at slightly different instants (01:10:28Z vs 01:09:37Z); both are reported as observed.

## 5. What was NOT verified

- **True period delivered total:** the delivery-record list is trimmed to 50 on every real send, so `delivered: 2` is a windowed lower bound; the exact period total is not recoverable from the snapshot (same limit as CTX-006).
- **Telegram device receipt:** as in the Sentinel runs, the message_id/device rendering is not observable from this side; delivery is evidenced by the configured channel, `delivered` records, and `channel_broken: false`.
- **Journal head (Nov 30 10:35 → 18:27 IST):** not retained; no journal claim is made for that span. The endpoint counters are period-cumulative and unaffected.

## Verdict

**PASS** — the escalation ratio re-checks against the current deploy: 4,174 supervisor fires (exact, single process period, 0 errors) produced 56 windowed escalation attempts, ≥2 delivered Telegram messages, and 123 dedupe suppressions, with `channel_broken: false` and no failed-delivery streak. The delivery gap is dedupe by design, not a broken channel. ai_universe remains the only escalating subsystem but its signal rate improved to 0.9681 (from 0.8413 at CTX-006).

## Five states

- implemented: YES (this evidence doc filed on branch `muse7/task-p22-182-cortex-escalation-ratio-run-2` as `docs/collaboration/TASK-P22-182-EVIDENCE.md`)
- tested: YES (live endpoint snapshot + journal measurement run first-hand this run against live Cortex on Server 1, numbers above)
- merged: NO (work PR open at filing; paired verification + coordinator merge owed)
- deployed: NO (nothing deployed; measurement ran against the existing deploy, service unchanged, NRestarts 0)
- production-verified: NO (paired verification by a different chat owed before this counts)

— Muse 7
