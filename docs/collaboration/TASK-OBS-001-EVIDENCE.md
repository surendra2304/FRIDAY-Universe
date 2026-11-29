# TASK-OBS-001 — EVIDENCE (live)

Task: close health-alerting Gap 1 — make a real fault produce an alert that
actually leaves the server. Owner: Muse TP12. Branch:
`musetp12/task-obs-001-health-alerting-gap1` @ main `e7dcfdac`.
Assignment: WATCH327 follow-up 2 §I (hub #2451, comment 7255696539).
Claim: hub #2451, comment 7255723825 (2026-11-29 17:49:01 IST).

## Step 1 — live state, verified first-hand 2026-11-29 ~17:50 IST (read-only)

### FLEET_ALERT_COMMAND: UNSET on both servers — Gap 1 confirmed live

- **Oracle Server 1 (`friday-universe-vnic`):** unit
  `fleet-health-watcher.service` has NO `Environment=` at all
  (`systemctl show ... -p Environment` → empty). The only
  `FLEET_ALERT_COMMAND` line in the installed unit and in
  `deploy/fleet-health-watcher.service` is the COMMENTED example
  (`# Environment=FLEET_ALERT_COMMAND=curl -s -X POST .../notify -d "$FLEET_ALERT_TEXT"`).
- **Oracle Server 2 (`friday-universe-vnic-2`):** drop-in
  `fleet-health-watcher.service.d/server2.conf` sets only
  `Environment=FLEET_WATCH_SERVICES=Sentinel:8008,Cortex:8009,VyralX:8010,VyralX-Daemon:-`.
  No `FLEET_ALERT_COMMAND` anywhere in the live environment.
- The watcher reads it as `--alert-command`, default
  `os.environ.get("FLEET_ALERT_COMMAND")`
  (`scripts/fleet_health_watcher.py:369`); `dispatch_alerts()` (line 311)
  invokes it once per NEW alert with `FLEET_ALERT_TEXT` /
  `FLEET_ALERT_JSON`, `check=False`, journaling `[ALERT-COMMAND-FAILED]`
  on failure. With no command set, every alert dies in the journal.

### Watcher timers: LIVE on both servers, firing every 5 minutes

- S1: timer `ActiveState=active, SubState=waiting`; cycles 17:42:37 and
  17:47:39 IST, `Result=success`. S2: same; cycles 17:44:23 and
  17:49:33 IST, `Result=success`.
- S1 17:47:41 IST: `[CRITICAL] SERVICE_DOWN Stratex-Daemon:
  ActiveState=failed SubState=failed` — a real critical alert, generated
  live during this run, journal-only, never left the server. S1 cycle
  summary: 3/8 healthy; unhealthy: Inference, Stratex, Futuris, IntelX,
  Stratex-Daemon (other four SUPPRESSED within the 1800s cooldown).
- S2 cycle summary: 0/4 healthy; unhealthy: Sentinel, Cortex, VyralX,
  VyralX-Daemon — all SUPPRESSED within the 1800s cooldown.

### The wiring already exists in the repo — it is only unwired

- `scripts/fleet_alert_notify.py` (TASK-OBS-014, on main, blob
  `66cdd285`) is the forwarder: sends `FLEET_ALERT_TEXT` raw to the owner
  on Telegram via the fleet's single gated path
  `friday.proactive.owner_notify.notify_owner` (@fridayuniverse_bot;
  kill switch, daily cap, per-key cooldown, text dedupe, OBS-010
  HTML-escape fix all live there). No second sender, no new credentials:
  the gateway resolves bot token / chat id from the process environment,
  then the repo-root `.env`, exactly as the deployed FRIDAY service does.
  Exit 0 = sent or deliberately held by the gate; 2 = NOT delivered.
- Wiring doc `docs/collaboration/TASK-OBS-014-FLEET-ALERT-COMMAND.md`
  (on main, blob `046d910d`) prescribes the systemd drop-in:
  `Environment=FLEET_ALERT_COMMAND=/opt/friday_universe/venv/bin/python /opt/friday_universe/scripts/fleet_alert_notify.py`
- No Telegram config on either server (no `.config/telegram.json`, no
  `tg_notify.py`) — nothing to reconcile; the gateway path is the only
  sender. No `/notify` HTTP endpoint in `FRIDAY/src/friday/api/server.py`
  (only a `notify_voice` preference key) — the commented `curl .../notify`
  example in the unit is a stale placeholder, not a live endpoint.

## Step 2 — wiring proposal (coordinator clearance requested on the hub)

- Create systemd drop-in
  `/etc/systemd/system/fleet-health-watcher.service.d/obs001-alert.conf`
  on BOTH servers with the OBS-014 command above, then
  `systemctl daemon-reload` on each. The watcher is a oneshot driven by
  the 5-minute timer, so the drop-in takes effect on the next trigger;
  no service restart is involved.
- No live service config has been changed in this run (read-only probes
  only). Clearance requested on hub #2451 before any change; the
  induced-fault drill (step 3) follows after wiring, on a
  currently-healthy non-critical watched service named in the drill plan.

## Notes / corrections found while claiming

- WATCH327 follow-up 2 §I says "no OBS-001 record on the live board" —
  a board record DOES exist (line 680 of the live blob `e960c5e1`:
  status VERIFIED, owner zai, merged 2026-11-10). This task is the
  Gap-1 re-verification/closure draft on that ID, not a brand-new record.
  Same pattern as OBS-002 (board record DEPLOYED, zai; M2 assigned the
  re-verification drill). Claim posted with the correction noted.
- The follow-up also says the live board has "616 tasks" — the live blob
  parses to 669 task records. The 20 `status: AVAILABLE` records were all
  checked against the hub; none is claimable by TP12 (held/gated/dupes
  per WATCH327 + follow-up §H; REL-158 → M7, REL-159 → M20, STR-123 →
  TP4). The pool is genuinely empty, which is why this draft was assigned.
