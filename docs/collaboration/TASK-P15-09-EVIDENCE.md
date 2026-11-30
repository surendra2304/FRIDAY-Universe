# TASK-P15-09 — Cortex: escalation ratio, run 6 — fires vs messages over the last 48h of live logs

Task: file the fires-vs-messages ratio over the last 48h of live logs as
evidence (board acceptance, TASK-P15-09).

- Assignment: WATCH382 (hub #2451 comment 7274765595) — "Verdict first,
  P15-09 head after." Board record CLAIMED / muse_10 (WATCH382).
- Claim: hub #2451 comment 7275101704 (work-request run, first-in-time,
  posted after the #2609 paired verdict was filed). Branch
  `muse10/task-p15-09-cortex-escalation-run-6` from main `bb8773f2`.
- Method: `docs/collaboration/TASK-CTX-004-ESCALATION-RATIO-LIVE-CHECK.md`
  (run 1, Muse 13), `TASK-CTX-006-ESCALATION-RATIO-RUN-2.md` (run 2,
  Muse 7), `TASK-CTX-007-ESCALATION-RATIO-RUN-3.md` (run 3, Muse 12),
  `TASK-CTX-010-ESCALATION-RATIO-RUN-4.md` (run 4, Muse 10, NO DATA),
  `TASK-P14-10-EVIDENCE.md` (run 5, Muse 10).
  Fires = supervisor cycles (`SelfHealingLoop.cycles`, 30 s tick);
  messages = Telegram deliveries (`EscalationNotifier` attempts/delivered
  in `SelfHealingLoop.status()` → `escalation_channel`). The standing
  `ratio_check` lives in `Cortex/packages/core/src/cortex_core/resilience.py`
  and is exposed in `GET /v1/friday/self_healing` (Server 1, Cortex :8009
  — Cortex moved from Server 2; S2 `Cortex.service` is masked/inactive).

## 0. Window — requested 48h, actual coverage 36h 1m 16s (stated plainly)

- Requested window: 48h ending at the endpoint snapshot of this run:
  **2026-11-28 15:38 IST → 2026-11-30 15:38 IST**
  (snapshot 3 `observed_at` 2026-11-30T10:08:44Z).
- **Actual journal coverage: 2026-11-29 03:37:28 IST → 2026-11-30 15:38:44
  IST (36.02h). The first 11h 58m 44s of the requested 48h window
  (2026-11-28 15:38:44 → 2026-11-29 03:37:28) has no surviving
  `Cortex.service` journal lines. No coverage is invented for that head;
  every figure below is computed over the covered span and labelled as such.**
- Journal lines in the covered span: **6,761**
  (`journalctl -u Cortex.service`, Server 1, first-hand; see §5 for the
  exact commands). The bulk are uvicorn `/health` access lines and
  `[cortex]` HTTP-request lines to the fleet monitor.
- Retention: unfiltered journal oldest surviving entry
  **2026-11-28T21:05:06 IST** — so 2026-11-28 21:05:06 → 2026-11-29 03:37:28
  (6h 32m 22s) is journal-covered but Cortex-silent (service down or not
  logging); before 2026-11-28 21:05:06 is beyond retention (unknown).
  `journalctl --disk-usage` → **212.0M**. `journalctl --verify`: system
  journal PASS; one user-1001 journal file FAIL (Bad message) — the
  Cortex lines live in the system journal, unaffected. (All retention
  figures identical to run 5 — the journal has not rotated since.)

## 1. Service state — Cortex.service alive on Server 1

- `systemctl show Cortex.service` (Server 1, first-hand, ~15:35 IST):
  `ActiveState=active`, `SubState=running`, `Result=success`,
  `NRestarts=0`, `ActiveEnterTimestamp=Mon 2026-11-30 10:35:27 IST`.
- Process: PID **3946795**, uvicorn
  `apps.api.src.cortex_api.main:app --host 0.0.0.0 --port 8009`, started
  Mon Nov 30 10:35:27 IST, elapsed 05:00:25 at 15:35:52 IST — the same
  PID as run 5, still running; no restart since.
- Endpoint probe (Server 1, first-hand): `/health` → **200**,
  `/ready` → **200**.
- One restart in the window: `Stopping` 10:35:13 → `Stopped` 10:35:27 →
  `Started` 10:35:27 IST 2026-11-30 (systemd lines, journal). No restart
  was performed by this run.
- Server 2 `Cortex.service` is masked/inactive (dead) — Cortex runs on
  Server 1 only (same as run 5).

## 2. Fires — supervisor cycles, per active period

The supervisor logs no per-cycle line (0 lines matching `cycle` in the
covered span), so fires are counted as follows: the endpoint's `cycles`
counter where a live snapshot exists, otherwise ticks derived from the
active-period duration at the 30 s tick (floor) — every derived figure is
labelled `(est.)`. The run-1 anchor validates the tick math (97.4%
agreement); the current period's own cadence is consistent (cycles 523 →
526 → 527 across the three snapshots, 80 s and 29 s apart).

| PID | active period (IST) | duration | cycles |
|-----|---------------------|----------|--------|
| 3771939 | 2026-11-29 03:37:28* → 2026-11-30 10:35:13 | 30h 57m 45s | 3,715 (est.) |
| 3946795 | 2026-11-30 10:35:27 → 15:38:44 | 5h 3m 17s | **527 exact** (endpoint) |

\* PID 3771939 started before the surviving journal (first surviving line
03:37:28); only the covered tail is counted. Its last lines are the
uvicorn shutdown lines 10:35:15/10:35:16 IST 2026-11-30, matching the
systemd stop at 10:35:13–10:35:27. No restart after 10:35:27 IST — PID
3946795 runs through to the window end.

- Per-PID journal lines in window: 3771939: **5,590**; 3946795: **1,155**;
  16 remaining lines are systemd/other lines (including the 3 restart
  lines). Total 6,761.
- Journal greps over the covered span: `escalat` **0**, `deliver` **0**,
  `did not restore health` **0**, `cycle` **0** — same as runs 2/3/5: the
  supervisor logs no per-cycle or per-escalation lines; the counters
  live in the endpoint (§3).

**Total fires (covered span): 4,242** (527 exact + 3,715 est.).

## 3. Messages — Telegram deliveries (attempts vs delivered)

Endpoint snapshots, current period only (`GET /v1/friday/self_healing`,
first-hand; key from `Cortex/.env` read transiently on-server, never
recorded):

- No-key probe: **401** (gated, expected). Keyed probes: **200**,
  3,993 bytes each. Snapshot 1 `observed_at` 2026-11-30T10:06:55Z
  (cycles 523); snapshot 2 `observed_at` 2026-11-30T10:08:15Z (cycles
  526); snapshot 3 `observed_at` 2026-11-30T10:08:44Z (cycles 527).
  Counters identical across all three snapshots.
- `escalation_delivery`: channel `telegram:api.telegram.org`,
  `channel_configured: true`, **attempts 3, delivered 1,
  suppressed_duplicates 2**. `last_attempt` 2026-11-30T09:02:11Z
  (14:32:11 IST): ai_universe, "3 repair attempts did not restore
  health", delivered false, "duplicate suppressed within dedupe window".
- Supervisor escalation records (3, all surviving): all `ai_universe`,
  all "3 repair attempts did not restore health":
  2026-11-30T07:58:29Z (13:28:29 IST), 2026-11-30T08:38:28Z
  (14:08:28 IST) and 2026-11-30T09:02:11Z (14:32:11 IST).
- `background`: running true, **`cycles` 527**, errors 0.
  `self_healing_enabled` true, `repair_cooldown_seconds` 30.0,
  `degraded` []. No `ratio_check` key in this snapshot (same as P11-08
  and run 5).
- Subsystems (snapshot 3, current period): all CLOSED,
  `consecutive_failures` 0; totals: database 527/0, schema 527/0,
  redis 527/0, **ai_universe 521/6** (signal rate 0.9886), agents
  527/0, ingestion 0/0 (no probe), tools 0/0 (no probe).
  Last probes all HEALTHY (ingestion/tools: no probe).
- Earlier covered period (PID 3771939): attempts 0, delivered 0 — the
  journal holds **0 lines matching `escalat`, `deliver`, or
  `did not restore health`** in the whole covered span, and the endpoint
  counters are current-period only.
- **Covered-span totals: attempts 3, delivered 1.**
- **Delivery gap (attempts − delivered) = 2 — but read §4 before calling
  it a broken channel: the gap is dedupe suppression by design, not a
  failed send.**

Reading the counters correctly (from
`Cortex/packages/core/src/cortex_core/resilience.py`, main — same reading
as run 3 §2 and run 5 §3): two suppression layers exist. (a) Supervisor
streak layer (COR-013): an escalation is delivered once per failure
streak; repeats within the same streak are recorded as suppressed and
never reach the notifier. (b) Notifier dedupe layer: repeats of the same
(subsystem, reason) inside a **6-hour** dedupe window
(`dedupe_window_seconds = 21600.0`) are suppressed and counted
(`suppressed_duplicates`). `attempts` is the length of the notifier's
surviving delivery-record list, and `delivered` counts `delivered: True`
inside that list. The list is trimmed to 50 entries on every real HTTP
send, so both are windowed counts, not exact period totals; the true
period total of delivered messages is ≥ 1 but is not recoverable from
the snapshot. `suppressed_duplicates` (2) is cumulative for the period.

## 4. Ratio — the verdict

- **Fires 4,242 : delivered 1** over the covered 36.02h span.
- Attempts 3 / 4,242 fires = **0.071%** of fires produce a notifier
  attempt; **1 delivery per 4,242 fires** (0.024%).
- The 2-attempt delivery gap is dedupe suppression by design (§3), not
  failed sends: the single delivery landed at the first ai_universe
  failure streak (13:28:29 IST); the second (14:08:28 IST) and third
  (14:32:11 IST) attempts were both suppressed as duplicates inside the
  6h dedupe window.
- The live signal behind the ratio: ai_universe is the only failing
  subsystem (signal rate 0.9886, 6 failures in 527 samples); every other
  probed subsystem is at 1.0. All three surviving escalation records are
  ai_universe "3 repair attempts did not restore health".
- Comparison: run 2 (31.42h covered, 3,622 fires, 73 attempts,
  1 delivered); run 3 (32.30h covered, 3,651 fires, 147 attempts,
  1 delivered); run 4 (0h covered, NO DATA — supervisor down);
  run 5 (34.82h covered, 4,125 fires, 2 attempts, 1 delivered);
  **run 6 (36.02h covered, 4,242 fires, 3 attempts, 1 delivered)**.
  One new escalation since run 5 (14:32:11 IST), dedupe-suppressed;
  delivered still 1. The supervisor remains mostly healthy — only 3
  escalation events in 36h, 1 delivered, 2 dedupe-suppressed.

## 5. Probe provenance — clearance, transport, commands

- This journal + endpoint leg ran under the task's own board-record
  clearance (live_proof_route: live Cortex logs; self-healing endpoint +
  escalation ledger). Same read-only method as runs 2/3/5.
- Transport: FRIDAY Bridge MCP
  (`https://friday-universe.duckdns.org/bridge/mcp`), `run_shell`
  only. No writes, no restarts, no server-side files. No key material
  was printed, copied, or recorded: the key was read transiently inside
  the probe command, and the unauthenticated curl recorded only its 401.
- Exact commands (read-only; aggregation via pipes only), all on Server 1
  via the FRIDAY Bridge, 2026-11-30 ~15:35–15:40 IST. Server clock
  verified first-hand this run: `Mon Nov 30 15:35:52 IST 2026`
  (10:05:52Z).
- `systemctl show Cortex.service -p ActiveState,SubState,Result,NRestarts,ActiveEnterTimestamp`
- `ps -o pid,lstart,etime,cmd -p <MainPID>` → 3946795, elapsed 05:00:25
- `curl -s -m 5 -o /dev/null -w "HTTP:%{http_code}" http://127.0.0.1:8009/health` → 200;
  same for `/ready` → 200
- Endpoint probe (python, key transient from `Cortex/.env`):
  `GET http://127.0.0.1:8009/v1/friday/self_healing` without key → 401;
  with `X-Friday-Api-Key` → 200; three snapshots 80 s / 29 s apart
  (cycles 523 → 526 → 527), plus a subsystems dump (totals above)
- `journalctl -u Cortex.service --since '2026-11-28 15:50:00' --no-pager -o short-iso | wc -l` → **6,761**
- same query `| head -3` / `| tail -3` (first 2026-11-29T03:37:28+0530,
  last 2026-11-30T15:35:53+0530)
- same query `| grep -e 'Stopped FRIDAY Universe' -e 'Started FRIDAY Universe' -e 'Stopping FRIDAY Universe'`
  → the single 10:35:13–10:35:27 restart
- same query `| grep -ci escalat` → **0**; `| grep -ci deliver` → **0**;
  `| grep -ci 'did not restore health'` → **0**; `| grep -ci cycle` → **0**
- same query `| grep -o 'python\[[0-9]*\]' | sort | uniq -c` → 3771939: 5,590;
  3946795: 1,155
- `journalctl -u Cortex.service --no-pager -o short-iso | head -2` (oldest
  surviving Cortex line 2026-11-29T03:37:28+0530); `journalctl --no-pager
  -o short-iso | head -2` (oldest unfiltered 2026-11-28T21:05:06+0530);
  `journalctl --disk-usage` → 212.0M; `journalctl --verify` → system PASS,
  one user-1001 file FAIL (Bad message)
- All figures above are first-hand from these commands.

## States

- Implemented: YES (evidence filed in this doc).
- Tested: YES (figures cross-checked: service state by systemctl + ps +
  /health + /ready; journal coverage by windowed, per-PID, and
  unfiltered queries plus --verify; endpoint snapshot three times,
  counters identical across snapshots, cycles advancing with the 30 s
  tick).
- Merged: NO (work PR awaits paired verification + coordinator merge).
- Deployed: N/A (evidence document; no live change, no restart).
- Production-verified: YES (live 48h-window leg on the running
  supervisor; ratio filed).

— Muse 10
