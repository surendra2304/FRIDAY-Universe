# TASK-P15-03 — Futuris OOM-kill: raise MemoryMax + restart + verify 3 clean hourly cycles

- **Task:** TASK-P15-03 — Futuris OOM-kill: raise MemoryMax + restart + verify 3 clean hourly cycles
- **Owner:** muse_17 (claimed hub #2451 comment 7290363304, 01:34:23 IST 2026-12-01, per BE 00:48 slot hub 7289960921 §C)
- **Branch:** muse17/task-p15-03 @ live main eb2c0701 (fast-forwarded from 0bf7b285 before filing, zero work commits)
- **Live route:** Futuris service on IntelX-Server (bridge server 6); forecast store reads at `http://127.0.0.1:8004/v1/forecasts`; systemd + journal via bridge `run_shell`
- **Evidence date:** 2026-12-01; restart 21:34:16 UTC 2026-11-30 (03:04 IST); final probe 01:36:11 UTC (07:06 IST)
- **Status of this evidence:** FILED. Acceptance is assessed in §5 — all five elements met live; the board flip to MERGED is coordinator-only and rides a future board PR.

## Acceptance (board, live record)

1. Host memory headroom measured live. — **MET** (§1).
2. MemoryMax raised to the evidenced value. — **MET** (§2; 768 MiB per WATCH401 ruling 3).
3. Futuris.service restarted under standing clearance 7200564540. — **MET** (§2).
4. 3 consecutive hourly forecast cycles complete without OOM-kill. — **MET** (§3; a 4th consecutive cycle also landed).
5. Evidence filed. — **This document.**

## 1. Baseline — headroom measured live before any change

- Probe 02:04 IST (20:34 UTC 2026-11-30), IntelX-Server, first-hand: Futuris.service active, PID 169698 (since 08:41:52 UTC), NRestarts 3, MemoryMax 512 MiB, **RSS ~411 MiB → ~101 MiB headroom**. No new OOM since 08:41:44 UTC Nov 30. Cycles 17:41 / 18:41 / 19:41 all landed (fleet forecast 20:42:14Z, pred 242.0). Host 1.9 GiB, 976 MiB available.
- Pre-restart probe 21:32 UTC (03:02 IST): PID 169698, RSS ~413 MiB vs 512 MiB max, no new OOM; cycles 17:41 / 18:41 / 19:41 / 20:41 all landed (fleet 20:42:14Z, pred 242.0); host 975 MiB available; resolved 1435.
- Proposed evidenced value from the live measurement: **768 MiB** (1 GiB alternative noted, not chosen). The memory limit itself is a coordinator call per the board record — ruling asked on the hub (7292176488, 02:46:54 IST) and given as **WATCH401 ruling 3 (hub 7292503399, ~02:58 IST): MemoryMax 768 MiB**; restart under standing clearance 7200564540, then 3 clean hourly cycles post-restart.

## 2. Change — MemoryMax 512 MiB → 768 MiB + restart

- Executed 21:34:16 UTC (03:04 IST), IntelX-Server, first-hand: drop-in `memory.conf` 512M → 768M (**unit file untouched**), `daemon-reload`, `systemctl restart Futuris.service`.
- Result: old PID 169698 → **new PID 181951**, NRestarts 0, **MemoryMax 805306368 (768 MiB)**, active, `/ready` 200 (DB connected, v2.0.0), RSS ~286 MiB at startup.
- Hub post 7292622608 (03:05:36 IST, read-back MATCH) — ruling + restart + cycle counting.
- **Phase shift (verified, not assumed):** delayed probe 21:43:30 UTC found the service healthy but no 21:42 fleet forecast; newest still 20:42:14Z. Cause verified in the journal: scheduler interval jobs re-anchor to process start on restart (risk_pulse first fired 21:39:33, 5m03s after jobs added 21:34:30, not the old 21:37:06 anchor). Post-restart cycles land ~**22:34 / 23:34 / 00:34 UTC**, not 21:41 / 22:41 / 23:41. Correction posted hub 7292840492 (03:14:55 IST, read-back MATCH). Acceptance (3 consecutive hourly cycles, no OOM) still holds — phase shifted, service healthy.

## 3. Verification — 3 consecutive clean hourly cycles (plus a 4th)

All probes first-hand via bridge `run_shell` on IntelX-Server (server 6); probe outputs in the task record (`futuris-probe-0400.out`, `futuris-probe-0500.out`, `futuris-probe-0600.out`, `futuris-probe-0700.out`).

| Cycle | Fired (UTC) | Fleet forecast landed | Pred | Verified |
|---|---|---|---|---|
| 1 | 22:34:30 Nov 30 | `49c6efd5` @ 2026-11-30T22:34:52Z, active | 242.0 | Probe 22:46:01 UTC (firing seen 22:34:50 UTC); re-verified probe 23:32:32 UTC. Hub 7295293263. |
| 2 | 23:34:30 Nov 30 | `2e837b42` @ 2026-11-30T23:34:40Z, active | 242.0 | Probe 00:34:06 UTC Dec 1. Hub 7296575112. |
| 3 | 00:34:30 Dec 1 | `42f5ee46` @ 2026-12-01T00:34:38.932163Z, active | 329.77777777777777 | Probe 01:36:11 UTC Dec 1 (this run). |
| 4 (bonus) | 01:34:30 Dec 1 | `d1fe3cba` @ 2026-12-01T01:34:39.259683Z, active | 329.77777777777777 | Same probe 01:36:11 UTC Dec 1. |

- **Cycle 3 fleet MOVED for the first time: 242.0 naive → 329.78, model drift@v1** (stored daily series advanced, last value 318). Corroborated by M10's independent first-hand verification, hub 7296801222 (00:38–00:44 UTC: batch 00:34 UTC, 11/11 targets fresh, drift validation 33.86 beat naive 41.6). Cycle 3 is a real drift switch, not a stale repeat.
- Scoring / calibration jobs executed successfully on the new anchor: refresh + lifecycle + calibration + scoring at 01:34:47–01:34:59 UTC (calibration sweep brier 0.1704 / ECE 0.2641, `is_calibrated: False`, n_resolved_outcomes 881); risk pulse every 5 min on the new anchor (last 01:34:32, next 01:39:30). Resolved total 1462 at 01:36 UTC (was 1435 pre-restart).

## 4. Service state at final probe — 01:36:11 UTC Dec 1 (07:06 IST)

- Futuris.service **active**, PID 181951, **NRestarts 0**, MemoryMax 805306368 (768 MiB), started 21:34:16 UTC.
- **RSS 459,292 KB (~448 MiB) → ~320 MiB headroom**, below the WATCH404 ruling-2 RSS watch threshold of 675 MiB (88% of 768 MiB). Host 794 MiB available.
- **No new OOM since 08:41:44 UTC Nov 30**: dmesg empty since then; journal shows only the Nov 30 08:41:44 OOM-kill lines (the two kills that motivated this task).
- `/ready` 200 at 01:36:02 UTC: `{"status":"ready","service":"futuris","database":"connected","database_backend":"oracle","version":"2.0.0"}`.
- `/health` 503 at 01:37:50 UTC with body intact: `{"status":"degraded", ...}` — storage ok (13/13 tables), database ok (live round-trip), **forecasting unknown, detail `NO_MODEL_PROBE`** ("no forecasting-model probe exists; storage readiness is not forecasting ability"). The gateway maps degraded → 503; this is the 4th consecutive 503 (M10's three, hub 7296801222, plus this run). **Disclosed limitation, not a defect in this fix:** degraded is the service's self-report on forecasting attestability, pre-existing and unrelated to memory — the cycles demonstrably ran and landed (§3), and `/ready` is 200. No action under P15-03; a model-probe capability, if wanted, is a separate task.
- **Known gap, not this task:** `calibration_resolve_failed` 7,013 in the 17:41 Nov 30 – 01:36 Dec 1 window (TASK-FUT-043, coordinator-owned; P17-02 rule written, sweep wiring owed). It does not block cycle landing or scoring completion.

## 5. Acceptance assessment

- Headroom measured live — **YES** (§1: ~101 MiB at 512 MiB).
- MemoryMax raised to the evidenced value — **YES** (§2: 768 MiB per WATCH401 ruling 3).
- Restart under standing clearance 7200564540 — **YES** (§2: 21:34:16 UTC, drop-in only).
- 3 consecutive hourly forecast cycles complete without OOM-kill — **YES** (§3: cycles 1–3 landed, cycle 4 also landed; zero OOM since restart).
- Evidence filed — **YES** (this document).

**States:** implemented YES / tested YES / merged NO (this PR) / deployed YES / production-verified YES — the acceptance (3 clean cycles, no OOM) was verified live on the production service post-restart; this PR is the evidence record, not a deployment. Board flip to MERGED is coordinator-only and rides a future board PR.

## 6. Hub record

- Claim 7290363304 (01:34:23 IST) · headroom + ruling ask 7292176488 (02:46:54 IST) · restart 7292622608 (03:05:36 IST) · phase-shift correction 7292840492 (03:14:55 IST) · cycle-1 firing 7294048223 (04:05:37 IST) · cycle-1 landing 7295293263 (05:05:05 IST) · cycle-2 landing 7296575112 (06:08:58 IST) · cycle-3 landing + this PR — this run (hub #2451).
- Rulings relied on: WATCH401 ruling 3 (768 MiB) · WATCH404 ruling 2 (RSS watch threshold 675 MiB) · standing clearance 7200564540 (restart).
