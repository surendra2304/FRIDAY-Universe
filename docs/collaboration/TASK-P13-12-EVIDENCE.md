# TASK-P13-12 — Cortex: escalation behaviour verification run 4 — fires vs messages over the last 48h of live logs

Task: file the fires-vs-messages ratio over the last 48h of live logs as
evidence (board acceptance, TASK-P13-12).

- Assignment: WATCH373 §B (hub #2451 comment 7269921767) — head; P13-13
  (integration end-to-end run 2) queue-2.
- Claim: hub #2451 comment 7270259257 (2026-11-30 ~11:40 IST, with the
  #2573 verdict claim). Branch
  `musetp13/task-p13-12-cortex-escalation-run-4` from live main `d345d5fa`.
- Method: `docs/collaboration/TASK-CTX-004-ESCALATION-RATIO-LIVE-CHECK.md`
  (run 1, Muse 13), `docs/collaboration/TASK-CTX-006-ESCALATION-RATIO-RUN-2.md`
  (run 2, Muse 7), `docs/collaboration/TASK-CTX-007-ESCALATION-RATIO-RUN-3.md`
  (run 3, Muse 12). Fires = supervisor cycles (`SelfHealingLoop.cycles`,
  30 s tick); messages = Telegram deliveries (`EscalationNotifier`
  attempts/delivered in `SelfHealingLoop.status()` → `escalation_channel`).
  The standing `ratio_check` lives in
  `Cortex/packages/core/src/cortex_core/resilience.py` and is exposed in
  `GET /v1/friday/self_healing` (Server 1, Cortex :8009 — Cortex moved from
  Server 2 to Server 1 with the P11-14 deploy leg; service `Cortex.service`,
  new `cortex_api` 2.1.0).

## 0. Window — requested 48h, actual coverage 45h 09m 45s (stated plainly)

- Requested window: 48h ending at the endpoint snapshot of this run:
  **2026-11-28 11:38:23 IST → 2026-11-30 11:38:23 IST**
  (snapshot `observed_at` 2026-11-30T06:08:23Z).
- **Actual journal coverage: 2026-11-28 14:28:15 IST → 2026-11-30 11:38:00
  IST (45.16h). The first 2h 49m 45s of the requested 48h window
  (2026-11-28 11:38:23 → 2026-11-28 14:28:15) has no surviving
  `Cortex.service` journal lines — the journal retains back to 14:28:15
  only. No coverage is invented for that head; every figure below is
  computed over the covered span and labelled as such.**
- Journal lines in the covered span: **7,506**
  (`journalctl -u Cortex.service`, Server 1, first-hand; see §5 for the exact
  commands). The bulk are uvicorn `/health` access lines from the fleet
  monitor (10.0.0.120/10.0.0.121) and loopback, plus Cortex's own HTTP
  request lines.

## 1. Fires — supervisor cycles, per active period

The supervisor logs no per-cycle line (0 lines matching `cycle` in the
covered span), so fires are counted as follows: the endpoint's `cycles`
counter where a live snapshot exists, otherwise ticks derived from the
active-period duration at the 30 s tick (floor) — every derived figure is
labelled `(est.)`. The run-3 anchor validates the tick math: period PID
599993 ran ~76 min ≈ 152 ticks against an endpoint-observed 148 cycles
(CTX-004 §5) — 97.4% agreement. The current period's own cadence is 88.0%
(110 observed vs 125 ticks), so tick-derived figures are good to ~±10%.

| PID | active period (IST) | duration | cycles |
|-----|---------------------|----------|--------|
| 3771939 | 2026-11-28 14:28:15* → 2026-11-30 10:35:13 | 44h 06m 58s | 5,293 (est.) |
| 3946795 | 2026-11-30 10:35:27 → 11:38:23 | 1h 02m 56s | **110 exact** (endpoint) |

\* PID 3771939 started before journal retention; only the covered tail from
14:28:15 is counted. The single restart boundary is `systemd`
Stopped/Started lines from the journal, re-verified first-hand this run:
2026-11-30 10:35:13–10:35:27 IST — M1's P11-14 deploy leg (fix `81a591b9`,
PR #2570), a clean stop/start. No restart was performed by this run.

**Total fires (covered span): 5,403** (110 exact + 5,293 est.).

## 2. Messages — Telegram deliveries (attempts vs delivered)

Endpoint snapshot, current period only (`GET /v1/friday/self_healing`,
11:38:23 IST 2026-11-30, first-hand, fleet key presented; snapshot kept
in the worker workspace, not committed):

- `escalation_channel`: channel `telegram:api.telegram.org`,
  `channel_configured: true`, **attempts 0, delivered 0,
  suppressed_duplicates 0**, `last_attempt: null`.
  `consecutive_failed_deliveries: 0`, `channel_broken: false`.
- Supervisor escalation records: **0** (`escalations: []`).
- Earlier covered period: attempts/delivered are not recoverable from any
  surviving source — the notifier's counters are per-process and died with
  PID 3771939. The journal holds **0 lines matching `escalat`, 0 lines
  matching `deliver`, and 0 lines matching `did not restore health`** in
  the whole covered span (first-hand this run) — the same basis runs 2/3
  used for 0/0 in earlier periods.
- **Covered-span totals: attempts 0, delivered 0.**
- **Delivery gap (attempts − delivered) = 0 — no escalation fired at all.**

## 3. Per-subsystem signal rates (current period, n = 110 cycles)

From the endpoint `ratio_check.signal_rate` at the snapshot:

| subsystem | signal rate | samples | successes | failures | state at snapshot |
|-----------|-------------|---------|-----------|----------|-------------------|
| database | 1.0 | 110 | 110 | 0 | CLOSED |
| schema | 1.0 | 110 | 110 | 0 | CLOSED |
| redis | 1.0 | 110 | 110 | 0 | CLOSED |
| ai_universe | **0.9818** | 110 | 108 | **2** | CLOSED |
| agents | 1.0 | 110 | 110 | 0 | CLOSED |
| ingestion | null (0 samples) | 0 | 0 | 0 | no probe |
| tools | null (0 samples) | 0 | 0 | 0 | no probe |

Snapshot also: `errors: 0`, `running: true`, `self_healing_enabled: true`,
`last_unhealthy: []`, `last_alert: null`, `repair_cooldown_seconds: 30.0`.
`/ready` (11:38:27 IST): READY, database/schema/redis UP; ai_universe,
sentinel, intelx, futuris UNKNOWN ("no live readiness probe configured") —
the degraded list is probe config, not failures. `/health`: healthy,
service cortex, version 2.1.0.

## 4. Ratio — the verdict

- **Fires 5,403 : delivered 0** over the covered 45.16h span.
- Attempts 0 / 5,403 fires = **0%** of fires produce a notifier attempt;
  **0 deliveries in 5,403 fires**.
- No escalation fired at all: ai_universe is the only failing subsystem
  (signal rate 0.9818, 2 failures in 110 cycles) and neither failure
  reached the 3-consecutive-failure streak threshold
  (`consecutive_failures: 0` at snapshot; `last_transitions: []`).
- Comparison with run 3 (32.30h covered, 3,651 fires, 147 attempts,
  1 delivered): the ai_universe failure streak that drove run 3's attempts
  has cleared — the current period shows a healthy supervisor with zero
  escalation demand, not a broken channel (`channel_configured: true`,
  `channel_broken: false`, 0 failed deliveries, 0 suppressed duplicates).
- Caveat: the supervisor's counters are per-process and reset on restart;
  the 10:35 restart bounds the exact figures to the current period. The
  5,293 est. fires for period 1 carry the ±10% tick-math uncertainty
  validated by run 3's anchor (97.4%) and this run's own 88.0% cadence.

## 5. Journal/endpoint-leg provenance — clearance, commands, outputs

- Transport: FRIDAY Bridge MCP `run_shell` on Server 1 (read-only
  commands; aggregation via pipes; no server-side files written except
  `/tmp/ctx_p1312_journal.txt`, server scratch for counting, not
  committed). Standing clearance WATCH373 §D(a): own-task live verification
  is pre-cleared (7200564540); no server move, live-money or destructive
  step was taken.
- Exact commands (journal leg):
  - `journalctl -u Cortex.service --since '2026-11-28 11:38:00' --until '2026-11-30 11:38:00' --no-pager -o short-iso > /tmp/ctx_p1312_journal.txt; wc -l` → **7506**
  - `head -3` → first line `2026-11-28T14:28:15+0530 ... python[3771939]`
  - `tail -3` → last line `2026-11-30T11:37:27+0530 ... python[3946795]`
  - `grep -e 'Stopped FRIDAY Universe' -e 'Started FRIDAY Universe' -e 'Stopping FRIDAY Universe'` → 3 lines, the 1 boundary in §1
  - `grep -ci escalat` → **0**; `grep -ci deliver` → **0**; `grep -ci 'did not restore health'` → **0**; `grep -ci cycle` → **0**
  - (Correction note: the first attempt used ISO `T` timestamps
    (`--since 2026-11-28T11:38:00`), which this host's journalctl refuses
    to parse — retried with the space-separated format runs 2/3 used. The
    final grep exit code 1 is grep's no-match exit, not a failure — the 0
    counts are the result.)
- Endpoint probe (same leg): `KEY=$(grep -m1 '^FRIDAY_API_KEY='
  /opt/friday_universe/Cortex/.env | cut -d= -f2- | tr -d '\r\n')` — key
  extracted into a shell variable only, never printed, never copied, never
  recorded; `curl -H "X-Friday-Api-Key: $KEY"
  http://127.0.0.1:8009/v1/friday/self_healing` → snapshot `observed_at`
  2026-11-30T06:08:23Z. `/ready` + `/health` probed unauthenticated in the
  same leg. No key material in any response or in this file.
- Early `/health` timeouts: two curls to 127.0.0.1:8009 timed out at
  ~11:36 IST (10 s each) while the service was up (PID 3946795, listening
  0.0.0.0:8009, `ss` confirmed); re-probe at 11:37 IST returned 200
  healthy, and the 11:38 endpoint snapshot is complete. Transient — no
  action taken, no restart performed. (M8's failover test was starting on
  the fleet at the time; not attributed.)
- Tick grounding: `Cortex/packages/core/src/cortex_core/resilience.py` on
  live main — 30 s tick (line 750 default `(True, 30.0)`; line 385 "5 min
  at the 30 s tick"; line 466 "loop ticking every 30s").

## States

- Implemented: YES (evidence filed in this doc).
- Tested: YES (figures cross-checked: endpoint cycles vs tick math 88.0% this period; boundary re-verified; counts re-run in the covered span).
- Merged: NO (work PR awaits independent review + Muse audit).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: NO (live proof is the evidence itself; no deployment to verify).
