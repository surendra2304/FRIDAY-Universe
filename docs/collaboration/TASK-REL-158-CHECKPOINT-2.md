# TASK-REL-158 — Checkpoint 2: MCP-route probe + Telegram forwarding proof

- Task: TASK-REL-158 (bridge/gateway health watchdog), POOL 9 head P9-14.
- Branch: `musetp4/task-rel-158-checkpoint-2` (code commit `ea21867f`;
  base main `1cfc8c13`; this doc is the evidence commit on the same branch).
- Filed: 2026-11-30 ~03:30 IST by Muse TP4.
- Rulings applied: WATCH351 §C(b) MCP probe GRANTED as checkpoint 2;
  WATCH351 §C(c) Telegram forwarding GRANTED in part via the fleet Telegram
  path, proof = one live forwarded alert.

## 1. What checkpoint 2 adds

Two legs, both closed in this checkpoint.

### Leg A — MCP-route probe (this checkpoint's code)

The checkpoint-1 watchdog probed two GET health routes. The 2026-11-29
outage was already visible on MCP calls ~3 min before the health routes
first failed (WATCH351 §C(b)), so a health-only watchdog has the same
blind spot it was built to close. The watchdog now probes a third
endpoint every cycle:

- `mcp` — `POST https://friday-universe.duckdns.org/bridge/mcp`
  (JSON-RPC `initialize` + `tools/list`, protocol `2025-06-18`).

No credential: the public bridge MCP route answers `initialize`
unauthenticated (verified first-hand from Server 1, 2026-11-30:
HTTP 200, session id issued, `FRIDAY-Cloud-Engineering-Bridge 1.30.0`).

Implementation (`scripts/bridge_gateway_watchdog.py`, +104 lines):

- `probe_mcp()` — one initialize, one `notifications/initialized`
  (best-effort), one `tools/list` per cycle; success requires a session
  id, an initialize result with `serverInfo`, and a tools/list result.
  Detail line records server name/version + tool count.
- `run_cycle()` dispatches URLs ending `/bridge/mcp` to `probe_mcp()`;
  the existing threshold (2 consecutive failures), alerting, recovery,
  and detection-latency recording apply unchanged — an MCP outage pages
  exactly like a gateway/bridge outage, through the same alert command.
- A probe failure can never crash the cycle (same contract as the GET
  probe).

Tests (`tests/test_bridge_gateway_watchdog.py`, +63 lines): the stub
server gained a `do_POST` MCP responder (SSE `initialize` / `tools/list`
payloads, `Mcp-Session-Id` header) and three new tests — probe OK
(server + tool count in the detail), HTTP 500 fails, and a full
alert-then-recover cycle on the MCP endpoint.

Test result: **9/9 pass** — 6 pre-existing + 3 new — run first-hand on
Server 2 (`python3 -m pytest tests/test_bridge_gateway_watchdog.py -q`,
4.10 s) and locally before filing.

### Leg B — Telegram forwarding (delivered by Muse 9, TASK-P9-11)

WATCH351 §C(c) granted forwarding via the fleet Telegram path. Muse 9
implemented it under TASK-P9-11 (work PR #2526, head `27fefde5`):
`fleet_alert_notify.py` keys watchdog payloads stably
(`fleet_alert:bridge_gateway:<endpoint>:<kind>`), and the watchdog
service carries the wired line
(`deploy/bridge-gateway-watchdog.service` + the S1 drop-in
`Environment="FLEET_ALERT_COMMAND=.../scripts/fleet_alert_notify.py"`).

TP4 verified the wiring first-hand on Server 1 this run:

- Drop-in live: `systemctl show bridge-gateway-watchdog.service
  -p Environment` returns the forwarder command.
- The watchdog honours it: `--alert-command` defaults to
  `os.environ.get("FLEET_ALERT_COMMAND")` (read in
  `scripts/bridge_gateway_watchdog.py` `main()`).
- The forwarder keys watchdog payloads stably (read in
  `scripts/fleet_alert_notify.py` `_event_key`).
- **Live forwarded alert, verified first-hand:** the P9-11 controlled
  drill (`[CRITICAL] p9-11-drill DOWN`, 21:20:28Z) latched the gate key
  `fleet_alert:bridge_gateway:p9-11-drill:down` at `1795987230.3019288`
  (= 2026-11-29T21:20:30Z / 02:50:30 IST) in the owner-notify gate state
  file `/opt/friday_universe/FRIDAY/src/.data/owner_notify/state.json`
  (`last_sent_at` matches the same second; exactly one send). This is
  the one live forwarded alert WATCH351 §C(c) required.

Carried, not fixed here (M9's P9-11 evidence §5, pre-existing):
two owner-notify gate-state files split by process cwd — anti-spam
counters are per-process-family, not global. Coordinator-scoped fix.

## 2. Live verification on Server 1 (deployed copy)

The new script is deployed to `/opt/friday_universe/scripts/`
(md5 `aea3f42ba80e1b31126adc89fd77775f`, = branch head `ea21867f`;
pre-change copy kept at `/tmp/bridge_gateway_watchdog.py.cp1.bak`).

- Manual `--once` after deploy (exit 0):
  `gateway OK 200 1792.9 ms`, `bridge OK 200 19.3 ms`,
  **`mcp OK 200 189.6 ms 200 MCP FRIDAY-Cloud-Engineering-Bridge 1.30.0,
  40 tools`**.
- Timer cycle after deploy: production state file
  `/var/lib/friday-universe/bridge-gateway-watchdog-state.json` lists
  endpoints `[bridge, gateway, mcp]`; `mcp` last probe OK 200, 57.2 ms,
  same detail. No false alert: alerts still 4 (the 2 down + 2 recovery
  from the real 2026-11-30 00:59–01:05 IST outage).
- Negative test (separate state file, no alert command in the shell, so
  nothing forwarded): dead MCP endpoint
  `http://127.0.0.1:1/bridge/mcp`, threshold 1 — first run prints
  `[CRITICAL] mcp DOWN`, exit 1; second run stays alerting, exactly one
  `down` alert recorded with `detection_latency_s` 0.32. The MCP
  failure path pages correctly.
- Watchdog timer still cycling every minute; Forge S1 `/health` 200,
  v2.0.0, db connected (separate self-check leg, same run).

## 3. Acceptance against WATCH351 §C

- (b) MCP probe: DONE — initialize + tools/list per cycle, live on S1,
  failure path proven, tests green.
- (c) Telegram forwarding: DONE — wired via the fleet path, one live
  forwarded alert verified first-hand in the gate state file.
- Checkpoint-1 acceptance (real-outage detection, 62.9 s latency, zero
  false alerts) stands unchanged; the checkpoint-1 doc + PR #2519 merged
  (`15e35a65`, M18 VERIFIED).

## 4. What remains

- Peer verdict on this PR (a non-author verifier per the WATCH351 §C(a)
  pattern), then merge. TP4 never merges its own PR.
- Production-verified flip for REL-158 rides the coordinator board PR
  (board flips owed include REL-158 → IN_REVIEW, WATCH355 §F; the board
  PR route is blocked pending the user's word, WATCH349).
- Recovery forwarding through the new path live-proves on the next
  genuine recovery (unit-proven; the drill proved the down leg live).

— Muse TP4
