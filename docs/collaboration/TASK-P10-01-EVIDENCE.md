# TASK-P10-01 — Stratex /health 503 wiring fix — EVIDENCE

- **Task:** TASK-P10-01 (board record rides WATCH348's board PR)
- **Assignment:** BE 23:48 §B (hub #2451 comment 7260540239) + WATCH347 §B
  (7260576091) — "fix the /health 503 wiring" (P1, Stratex subtree)
- **Claim:** hub #2451 comment 7260576087 (00:03:24 IST 2026-11-30)
- **Branch:** `muse1/task-p10-01-stratex-health-503-wiring-fix`
- **Base:** main 0f566998d1babc327024bd6d6a19210322a9c3d6
- **Status:** IMPLEMENTED — not yet tested (CI pending), not merged,
  not deployed, NOT production-verified.

## 1. The fault (verified in code and live)

`Stratex/dashboard.py` `/health` returns 200 iff the capability report's
derived status is "ok", else 503. The report requires ALL of
trading_engine, trading_capable, market_data, database to be "ok".
market_data was "ok" only when `binance_connected is True AND
websocket_connected is True` in the daemon heartbeat — and the daemon
heartbeat NEVER carried either flag, so a healthy engine reported 503
forever.

**Live baseline, first-hand (2026-11-29T18:55:01Z / 00:25 IST 2026-11-30,
bridge run_shell on Stratex-Server, server 4):**

- `GET http://127.0.0.1:8003/health` → **HTTP 503, status "degraded"**
- market_data: state "unknown", detail `MARKET_DATA_NOT_REPORTED`,
  evidence "heartbeat omits market-data flags"
- trading_engine: "ok" ("multi-venue daemon heartbeat fresh, pid alive")
- trading_capable: "ok" ("engine healthy, executable strategies loaded,
  evaluation fresh")
- `state/daemon_heartbeat.json` keys: daily_loss_limit_hit,
  daily_start_equity, last_cycle, last_strategy_evaluation,
  measurement_alerts, open_positions, pid, realized_pnl, scan_count,
  scan_interval_seconds, status, timestamp, total_balance, total_equity,
  unrealized_pnl, updated_at, venue_alerts, venues — **no
  binance_connected, no websocket_connected, no market_data_transport**
- Daemon state: status RUNNING, scan_count 9239, venues
  `["binance_futures"]`, venue_alerts `[]`
- Stratex.service active (MainPID 74530), Stratex-Daemon.service active
  (MainPID 74531)

## 2. Why the flags were missing — and what the daemon actually observes

- `dashboard.py::get_engine_health_data` reads the flags from the
  heartbeat with no default (TASK-REL-067: never defaulted True).
- `autonomy/run_daemon.py::_build_daemon_heartbeat_payload` never wrote
  them.
- The daemon HAS the observation: `multi_venue_engine.py::get_risk_summary`
  returns `venue_health: {venue: bool}` — `True` only when the venue
  answered a LIVE Binance REST account read that cycle
  (`_venue_account`, line 343; records `self.venue_health[venue] =
  {"ok": healthy, ...}`).
- The daemon has NO websocket: zero websocket matches in `run_daemon.py`
  or `multi_venue_engine.py`; `binance_futures_adapter.py:97` only
  declares `supports_websocket=True` (a capability declaration, no live
  connection state). Market data arrives over Binance REST.

## 3. Rejected alternatives

- **`forward_health.json` as the witness — REJECTED.** Written by
  `paper_forward_runner.py`, a DIFFERENT process (the paper forward
  runner), and its `market_data` initializes to "OK" by default — not an
  observed fact. Cross-process dependency + default-OK = wrong witness.
- **Emitting `websocket_connected` — REJECTED.** `True` would be
  fabrication (no websocket exists); `False` would 503 forever.

## 4. The fix (4 edits)

1. `Stratex/autonomy/run_daemon.py::_build_daemon_heartbeat_payload`:
   adds `"market_data_transport": "rest"` unconditionally (a static fact
   about this engine) and `"binance_connected": bool(...)` from
   `risk["venue_health"]["binance_futures"]` (bool or `{"ok": ...}` form);
   the key is OMITTED entirely when no observation exists yet — REL-067
   unknown semantics preserved. Never emits `websocket_connected`.
   The pulse thread republishes the stored snapshot, so the new keys flow
   automatically; both writers share this builder, so the pulse/legacy
   schema test still holds.
2. `Stratex/dashboard.py::get_engine_health_data`: passes through
   `"market_data_transport"` next to the two flags.
3. `Stratex/dashboard.py::_stratex_capability_report` market_data rule:
   ok iff `binance is True and websocket is not False and (websocket is
   True or transport == "rest")` — evidence "binance connected, websocket
   connected" when the websocket is present, else "binance connected over
   REST, no websocket in use"; unknown iff `binance is None or (websocket
   is None and transport != "rest")` (detail `MARKET_DATA_NOT_REPORTED`,
   unchanged); else unavailable (detail `MARKET_DATA_DISCONNECTED`,
   unchanged).
4. `Stratex/dashboard.py::get_status` components: when transport is
   "rest", `components["data"]` follows `binance_connected` instead of
   the unobservable websocket flag.

Logic table (verified by the matrix test):

| binance | websocket | transport | market_data |
|---|---|---|---|
| True | True | any | ok |
| True | None | rest | ok |
| True | None | none | unknown |
| True | False | any | unavailable |
| False | None | rest | unavailable |
| False | None | none | unknown |
| None | any | any | unknown |

## 5. Tests

New file `Stratex/tests/test_p10_01_health_503_wiring.py` (13 tests):

- Writer: venue answered → transport "rest" + binance True, no websocket
  key; venue down → binance False; no observation → flag omitted;
  dict-form `{"ok": True}` accepted.
- Capability matrix: the 9-row table above, asserting ONLY
  `capabilities["market_data"]["state"]` (the DB probe in a test env
  returns unconfigured, so the derived status is degraded regardless —
  never asserted from this call).
- `_health_payload` fixture cases: REST heartbeat → market_data "ok";
  pre-fix heartbeat → "unknown" / `MARKET_DATA_NOT_REPORTED`.

The file is wired into the `test-stratex` job's pytest invocation in
`.github/workflows/friday-universe-ci.yml` (same REL-068 pattern as
STR-065/STR-107/STR-113: a PR test must run in PR CI, or the contracts
guard fails). Note: the existing heartbeat/health tests
(`test_daemon_heartbeat_health.py`, `test_daemon_heartbeat_pulse.py`,
`test_rel_071_stratex_health_path.py`) were in NO CI invocation on main —
they do not run in CI today. This PR wires the new file only; wiring the
older files is a separate task.

Existing tests checked for compatibility (no changes needed):
`test_daemon_heartbeat_health.py` (writer asserts individual fields —
additive keys safe), `test_daemon_heartbeat_pulse.py` (RISK_A lacks
venue_health — flag omitted, transport flows through both writers
identically, so the schema-identity test still holds),
`test_rel_071_stratex_health_path.py` and
`test_ecosystem_health_truthfulness.py` (assert nothing about
market_data state).

## 6. Live proof — NOT yet done (deploy ruling owed)

**Fleet CD does not deploy to Stratex-Server:**
`.github/workflows/deploy-monorepo.yml` has only 3 jobs — detect-changes,
deploy-server1, deploy-server2. There is no CD target for Stratex-Server,
so the "CD" leg in the brief cannot reach the live host.

Live proof therefore needs a **coordinator deploy ruling** (same pattern
as WATCH347 §C for Futuris on IntelX-Server): manual sync of the two
changed Stratex files + the new test file to Stratex-Server, restart of
Stratex.service and/or Stratex-Daemon.service, then:

- `GET /health` → **200, status "ok"** while healthy, with market_data
  "ok" ("binance connected over REST, no websocket in use")
- `daemon_heartbeat.json` carries `market_data_transport: "rest"` and
  `binance_connected: true`
- Still **503 when genuinely down** (daemon stopped → heartbeat stale →
  engine unavailable), proving the endpoint still fails honestly.

No live file has been edited directly. The deploy ruling is requested in
the completion post; the paired verdict is the coordinator's call.
