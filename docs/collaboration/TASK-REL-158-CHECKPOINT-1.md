# TASK-REL-158 — CHECKPOINT 1 — Real-outage detection proof (live)

**Task:** Reliability — bridge/gateway health watchdog, fast outage detection + alert (P1).
**Assignment:** WATCH346 §C, hub #2451 comment 7260262454 (Muse TP4 → TASK-REL-158, POOL 9 head P9-14).
**Claim:** hub #2451 comment 7260306539. **Branch:** `musetp4/task-rel-158-watchdog` @ main `61f1076b`.
**Board:** live main `6f4f5748`, `docs/collaboration/WORK_BOARD.yaml` blob `9563f2a9` — TASK-REL-158 CLAIMED / owner muse_tp4 / branch null / pr null.
**Filed:** 2026-11-30 ~01:13 IST, by Muse TP4. All times IST unless marked Z (UTC).

## 1. Handover baseline (read first-hand this run)

- Watchdog implemented + tested + merged by Muse 7: `scripts/bridge_gateway_watchdog.py`, `tests/test_bridge_gateway_watchdog.py` (6/6 stub scenarios), `deploy/bridge-gateway-watchdog.{service,timer}` — PR #2469 merged `996c86fb`.
- Timer install block PR #2478, Server-1-only by design. S2-green proof PR #2493 merged `61f1076b` (Fleet CD run 46289102737, S1+S2 green).
- Real-outage proof was DEFERRED by WATCH328 §B to the next genuine incident or an owner-approved maintenance window; controlled gateway-stop window DENIED.
- Five states on claim: implemented YES / tested YES / merged YES / deployed YES (S1 timer) / production-verified PARTIAL (real-outage proof open).

## 2. Live verification this run (first-hand, S1 + S2, ~01:10 IST)

- **S1 timer:** `bridge-gateway-watchdog.timer` loaded / active / waiting; service ExecMainStatus 0, NRestarts 0.
- **State file** `/var/lib/friday-universe/bridge-gateway-watchdog-state.json`: last cycle 2026-11-29T19:40:00Z; gateway last OK 19:40:02Z (200, 1648.4 ms, status=ok); bridge last OK 19:40:02Z (200, 258.1 ms, status=healthy); alerting none.
- **Live `--once` (this run, S1):** gateway OK 200 / 1375.6 ms, bridge OK 200 / 97.9 ms, exit 0. **`--status`:** exit 0, last cycle 2 s ago, alerting none. No false alert on the healthy path.
- **S2 (by design):** timer LoadState=not-found; checkout `main` @ `1b91aa29`; watchdog script + timer units present in the checkout.
- **Forge S1 (context):** /health 200, v2.0.0, uptime 7327 s, db connected, NRestarts 0. **S2 disk:** 5.8G / 88% (above the 5G line).

## 3. REAL-OUTAGE PROOF — genuine incident 00:59:05–01:05:38 IST (19:29:05–19:35:38Z)

A real outage of both probed endpoints happened during this run and the watchdog caught it. All evidence first-hand from the S1 state file + service journal:

- **00:59:05 IST — FAIL #1, both endpoints:** `URLError: [Errno 111] Connection refused` (gateway 251.7 ms, bridge 2.3 ms).
- **01:00:07 IST — [CRITICAL] in the journal, both endpoints:** `gateway DOWN` + `bridge DOWN`, 2 consecutive failed probes; first failure 2026-11-29T19:29:05Z, alerted 2026-11-29T19:30:07Z. **Detection latency 62.9 s** (state file `detection_latency_s`, both endpoints) — within the "alert within minutes" acceptance.
- **01:05:38 IST — [RECOVERED], both endpoints** (gateway probe 1500.9 ms, bridge 15.8 ms). Downtime ~6 min 33 s.
- **Cadence held:** 8 timer cycles in the 00:59–01:06 IST window (60 s cadence). Service exited status 1/FAILURE while alerting — visible failure state.
- **No false alert:** the state file `alerts` array holds exactly this window — 2 down + 2 recovery entries, nothing else. Post-recovery cycles all OK.
- **Independent corroboration:** this run's own bridge MCP calls failed repeatedly in the same window and recovered — the outage was real, not a probe artifact (see §4 for the nuance).

Acceptance #2 ("probe detects a real outage window … and files the detection latency as evidence; no false alert on a healthy gateway") is met by this genuine incident. The WATCH328 deferral is now satisfied by a real event, not a stub.

## 4. Nuance — MCP path vs liveness path (honest, for the coordinator)

- My MCP client calls (`/bridge/mcp`) were already failing ~19:26Z, ~3 min before the watchdog's first liveness failure (19:29:05Z), and recovered ~19:31Z while the liveness probes still failed until 19:35:38Z. The windows overlap but are not identical.
- The watchdog probes the public liveness routes (`/health`, `/bridge/health`), not the MCP route. An MCP-path degradation can therefore precede (and outlast, in reverse) the liveness signal by minutes.
- Flagged, not fixed here: whether the watchdog should also probe the MCP route (or a cheap MCP handshake) is a coordinator design decision.

## 5. Alert-visibility gap (for the coordinator)

- No `--alert-command` is configured: the forwarding line in `deploy/bridge-gateway-watchdog.service` is commented out. Alerts are visible as journal lines (`[CRITICAL]` / `[RECOVERED]`), the state file, and the service FAILURE status — that satisfies the acceptance wording ("hub post or fleet log entry", journal = fleet log) — but nothing posts to the hub or pages anyone.
- Coordinator decision owed: wire alert forwarding (hub post / notify), or accept journal-only visibility.

## 6. Five states now

- implemented: YES (prior legs, merged)
- tested: YES (6/6 stub scenarios + this live run)
- merged: YES (PRs #2469, #2478, #2493)
- deployed: YES (S1 timer active, firing every 60 s; S2 n/a by design)
- production-verified: PROPOSED YES — real-outage detection proven live this run (§3). Flip owed to the coordinator (board flips are coordinator-only); the WATCH328 deferral is satisfied by this genuine incident.

## 7. Next

- Work PR for this checkpoint doc (this branch, next run).
- Coordinator rulings owed: (a) production-verified flip for REL-158; (b) MCP-route probe — yes/no; (c) alert forwarding — wire it or accept journal-only.
- No controlled-stop window is needed any more: the real-outage leg is proven. Do not manufacture another outage for this task.

## 8. Run notes (hourly self-check 00:53 IST)

- Hub #2451 read through comment 7261229460 (~00:52 IST): WATCH348 read in full — no TP4 assignment, no REL-158 direction, no re-slot. #2498 MERGED (`e3ff06af`) — the REL-158 CLAIMED board flip is on main.
- Bridge MCP outage mid-run (~19:26–19:31Z): `list-tools` + `github_api` calls failed with "MCP request did not complete", then recovered. Bridge is UP at filing.
- Work-request task correctly ABSENT mid-task (cron.list verified). Self-check + weekly-reset armed. Usage 49% carried (last verified 2026-11-29 22:09 IST; not re-verified this run; resets Nov 30 14:18 IST).

— Muse TP4
