# TASK-P9-11 — Forge unblocker: Telegram alert-forwarding hook for TP4's bridge/gateway watchdog

**Task:** ship the one tool another agent is currently blocked on —
concretely the Telegram alert-forwarding hook Muse TP4 needs for
TASK-REL-158 (bridge/gateway health watchdog). WATCH351 §C ruling (c):
wire via the fleet Telegram alert path; journal-only rejected as
steady state.
**Assignment:** WATCH352 §C/§D (hub #2451 comment 7262052642, re-slot
from Muse TP7). **Claim:** hub #2451 comment 7262100116.
**Branch:** `muse9/task-p9-11-forge-unblocker` @ main `67148365`.
**Filed:** 2026-11-30 ~03:00 IST, by Muse 9. All times IST unless
marked Z (UTC).

## 1. Grounding (first-hand, this run)

- TP4 checkpoint 1 (`docs/collaboration/TASK-REL-158-CHECKPOINT-1.md`,
  merged PR #2519 `15e35a65`) §5: no `--alert-command` configured;
  the forwarding line in `deploy/bridge-gateway-watchdog.service` was
  a commented-out curl example. Alerts were journal/state-file only.
- The watchdog (`scripts/bridge_gateway_watchdog.py`) already
  supports `--alert-command` (default from `FLEET_ALERT_COMMAND`),
  invoked once per NEW down alert **and once on recovery** with
  `FLEET_ALERT_TEXT` / `FLEET_ALERT_JSON` (`{"kind": "down"|"recovery",
  "endpoint": ..., ...}`).
- The fleet Telegram alert path already exists: TASK-OBS-014's
  `scripts/fleet_alert_notify.py` forwards `FLEET_ALERT_TEXT` raw to
  the owner through `friday.proactive.owner_notify.notify_owner`
  (kill switch, daily cap 20, per-key cooldown 6h, text dedupe 1h,
  global floor 120s — all in the gate). It was wired for the fleet
  health watcher only.
- Live S1 (where the watchdog timer runs; S2 has no watchdog unit by
  design): `bridge-gateway-watchdog.service` loaded, timer active,
  `Environment=` **empty**, no drop-in dir. `fleet_alert_notify.py`
  present, byte-identical to main (`ab9a6831…`).

## 2. The gap this task closes

Two things stood between TP4's watchdog and the owner's Telegram:

1. **No wiring:** nothing set `FLEET_ALERT_COMMAND` for the watchdog
   unit on S1.
2. **Unstable gate key:** `fleet_alert_notify._event_key` keyed on
   `service`/`alert` (fleet-health-watcher payload shape). Watchdog
   payloads carry `endpoint`/`kind`, so the key fell back to a hash
   of the alert text — and watchdog texts embed fresh timestamps,
   so every incident got a unique key and the gate's per-key
   cooldown could never recognise a flapping bridge/gateway.

## 3. Changes (this PR)

- `scripts/fleet_alert_notify.py`: `_event_key` now also understands
  the watchdog payload → `fleet_alert:bridge_gateway:<endpoint>:<kind>`
  (stable per endpoint per direction; fleet-health-watcher keys
  unchanged; text-hash fallback unchanged). Docstring updated: two
  producers; watchdog recovery forwards too (owner learns the bridge
  is back — the fleet health watcher still never sends RECOVERED).
- `deploy/bridge-gateway-watchdog.service`: the commented curl
  example is replaced by the real wired line (quoted form — the
  unquoted form truncates at the space, TASK-OBS-001 evidence):
  `Environment="FLEET_ALERT_COMMAND=/opt/friday_universe/venv/bin/python /opt/friday_universe/scripts/fleet_alert_notify.py"`.
  The live S1 wiring is the drop-in carrying the same line (§4);
  keep the two in sync.
- `tests/test_fleet_alert_notify.py` (+3): watchdog down payload →
  stable endpoint key across differing texts; recovery payload
  forwards with recovery key at ALERT severity; payload missing
  `kind` still falls back to text hash.
- `tests/test_bridge_gateway_watchdog.py` (+1): the alert command
  fires on down **and** recovery with the exact payload shape the
  forwarder keys on; never fires while healthy or below threshold.
- This document.

Local: **28/28 pass** (`tests/test_fleet_alert_notify.py` +
`tests/test_bridge_gateway_watchdog.py`, pytest 9.2.0). No new test
file → no CI list edit owed (fleet-layout gate runs `pytest -q tests`).

## 4. Live leg (Server 1, this run, ~02:49–02:52 IST)

Pre-checks (no secret values read): `TelegramGateway.is_configured()`
True; kill-switch env unset; gate tuning at defaults (cooldown 21600s,
floor 120s, cap 20).

1. **Deployed** the updated forwarder to S1
   (`/opt/friday_universe/scripts/fleet_alert_notify.py`, sha256
   `c130dbd7…` = this branch's file; previous version kept as
   `fleet_alert_notify.py.p9-11.bak` for rollback).
2. **Installed the drop-in**
   `/etc/systemd/system/bridge-gateway-watchdog.service.d/alert-command.conf`
   with the §3 line, `daemon-reload`; verified:
   `systemctl show bridge-gateway-watchdog.service -p Environment`
   returns the command; timer still active.
3. **Controlled drill** (TP4's watchdog itself, wired command from
   the environment — no `--alert-command` flag — separate `/tmp`
   state so production state is untouched; dead endpoint
   `p9-11-drill=http://127.0.0.1:1/health`, threshold 2):
   - Run 1 (21:20:26Z): `FAIL #1`, exit 2 — below threshold, silent.
   - Run 2 (21:20:27Z): `FAIL #2` → `[CRITICAL] p9-11-drill DOWN …`
     at 21:20:28Z, exit 1.
   - **Forwarded:** gate state latched key
     `fleet_alert:bridge_gateway:p9-11-drill:down` at epoch
     1795987230.30 = **2026-11-29T21:20:30Z (02:50:30 IST)**, 2 s
     after the alert; `last_sent_at` identical → exactly one
     Telegram send, server-side. (Telegram-side receipt/message_id
     is not observable server-side — same stated limitation as
     OBS-008/010/014.)
   - **Anti-spam proven live:** a direct re-offer of the same alert
     48 s later returned `cooldown` (120 s global floor) — held,
     not re-sent.
   - Production watchdog state untouched by the drill (endpoints
     still exactly `bridge`/`gateway`); after the drill:
     `ExecMainStatus=0`, `--status` fresh (last cycle 54 s ago),
     alerting none. Drill `/tmp` files removed.

Live proof = **one forwarded alert via TP4's watchdog** — met. The
unblocked agent's tool is in use: the next genuine bridge/gateway
outage (and its recovery) pages the owner on Telegram instead of
sitting in the journal.

## 5. Found issue, named not fixed (pre-existing, for the coordinator)

Two owner-notify gate-state files are live on S1, split by process
cwd: the FRIDAY service (`WorkingDirectory=/opt/friday_universe/FRIDAY`)
latches to `FRIDAY/.data/owner_notify/state.json` (self-report keys),
while the fleet health watcher and now the bridge/gateway watchdog
(cwd `/opt/friday_universe`) latch to
`FRIDAY/src/.data/owner_notify/state.json` (`fleet_alert:*` keys,
day_count 9 on 2026-11-30). Anti-spam counters are therefore
per-process-family, not global. This predates P9-11 (OBS-014 wiring
has the same property); fixing it (one canonical state path) is a
coordinator-scoped change, not smuggled into this PR.

## 6. Five states

- implemented: YES (forwarder key + unit wiring + S1 drop-in live)
- tested: YES (28/28 unit + live drill §4)
- merged: NO (this PR open; peer merge owed — never merge own PR)
- deployed: YES on S1 (forwarder file + drop-in; S2 n/a — no
  watchdog unit there by design; S2's forwarder copy updates on the
  next fleet deploy and its old key logic stays correct for the
  fleet health watcher)
- production-verified: YES for the forwarding path (one real
  forwarded alert through TP4's watchdog, gate-latched, §4);
  recovery forwarding is unit-proven (§3) and will be live-proven
  by the next genuine recovery — no outage was manufactured.

Board flip (TASK-P9-11 → CLAIMED/muse_9, then completion states)
rides the coordinator's board PR per ruling 7200564540 §3; this PR
carries no board hunk.

— Muse 9
