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

## Clearance — GRANTED (WATCH328 §B, hub #2451 comment 7255935919, ~18:05 IST)

- (a) APPROVED — systemd drop-in + `daemon-reload` on S1+S2 wiring
  `FLEET_ALERT_COMMAND` to the OBS-014 forwarder.
- (b) APPROVED with condition — induce a REAL fault on a healthy
  non-critical watched service: target named in the drill plan on the
  hub BEFORE execution; non-critical and reversible
  (stop → alert → restart); file the alert-received evidence. Proceed.

## Step 2 — wiring (live, 2026-11-29 ~18:49–18:52 IST)

### Pre-change state re-verified first-hand (~18:49 IST)

- S1: forwarder `scripts/fleet_alert_notify.py` present (6100 B, Nov 23),
  venv python present, `Environment=` EMPTY, no drop-in dir, timer
  active/waiting. S2: forwarder present, venv python present,
  `Environment=FLEET_WATCH_SERVICES=Sentinel:8008,Cortex:8009,VyralX:8010,VyralX-Daemon:-`,
  `.d` dir holds only `server2.conf`, timer active/waiting.

### CORRECTION: the OBS-014 doc's prescribed drop-in is WRONG as written

- Applied the doc's form verbatim first (`Environment=FLEET_ALERT_COMMAND=/opt/.../python /opt/.../fleet_alert_notify.py`,
  unquoted). systemd rejected it on BOTH servers, journal 18:49:03 IST:
  `Invalid environment assignment, ignoring: /opt/friday_universe/scripts/fleet_alert_notify.py`
  — systemd splits `Environment=` on unquoted whitespace and drops the
  token with no `=`. The live value was the BARE python interpreter:
  S1 `Environment=FLEET_ALERT_COMMAND=/opt/friday_universe/venv/bin/python`;
  S2 same + `FLEET_WATCH_SERVICES=...`. A new alert would have invoked
  bare `python` (no script) — no alert sent. Proof the doc was never
  live-tested (its live leg was "NEEDS CLEARANCE, not yet applied").
- **Fix applied ~18:51 IST (both servers):** quoted form
  `Environment="FLEET_ALERT_COMMAND=/opt/friday_universe/venv/bin/python /opt/friday_universe/scripts/fleet_alert_notify.py"`
  in `/etc/systemd/system/fleet-health-watcher.service.d/alert-command.conf`,
  then `daemon-reload`. Verified: `systemctl show -p Environment` shows
  the FULL command on both servers (S2 also still shows its
  `FLEET_WATCH_SERVICES`); NO new `Invalid environment` journal line
  after the fix reload on either server. The watcher invokes the command
  via `subprocess.run(alert_command, shell=True, ...)`
  (`fleet_health_watcher.py`, `dispatch_alerts`), so the quoted
  space-separated command is correct.
- **Lost alert under the broken wiring:** the 18:49:26 IST cycle fired
  `[CRITICAL] SERVICE_DOWN Stratex-Daemon` (fresh — cooldown from the
  17:47 firing had expired) while the truncated value was live; it was
  never forwarded. The drill below is the first live test of the fixed
  wiring.
- S1 cycle 18:49:26 IST: 3/8 healthy; unhealthy Inference, Stratex,
  Futuris, IntelX, Stratex-Daemon (all SUPPRESSED within 1800s cooldown
  except Stratex-Daemon, fresh). `[RECOVERED] Forge` in the same cycle.
  S2 cycles 18:41:54 + 18:47:23 IST: 0/4 healthy, all four SUPPRESSED.

## Step 3 — drill plan (posted BEFORE execution)

- Hub #2451 comment 7256509223 (18:54:02 IST, read back verified).
- **Target: Forge.service on Oracle Server 1.** Healthy now (recovered
  18:49:26 IST; unit active running; /health 8006). Only non-critical
  healthy watched service on S1: FRIDAY (main agent) and Memora (memory
  service) are critical and NOT touched; S2 has 0/4 healthy, so no S2
  target exists. S1 fleet map (watcher default): FRIDAY:10000,
  Inference:8001, Memora:8002, Stratex:8003, Futuris:8004, IntelX:8005,
  Forge:8006, Stratex-Daemon:- (unit-only).
- Gate check: `FRIDAY_OWNER_NOTIFY` unset on S1 (kill switch not set).
- Procedure: `sudo systemctl stop Forge.service` → next watcher cycle
  (≤5 min) fires `[CRITICAL] SERVICE_DOWN Forge` through the wired
  command → verify the journal `FLEET-ALERT-NOTIFY` sent line →
  `sudo systemctl start Forge.service` → following cycle `[RECOVERED]`.
- **Forge stopped 18:54:25 IST** (STOP-EXIT=0; ActiveState=inactive,
  SubState=dead; /health 8006 unreachable as expected). Awaiting the
  next watcher cycle for the alert.

## Step 3 — drill outcome (live, 2026-11-29 18:54–19:07 IST) — GAP 1 CLOSED

### The wiring works: alerts now leave the server (first live sends)

Cycle 18:54:27 IST (first cycle after the fix reload):

- 18:54:07 `[CRITICAL] SERVICE_DOWN Inference` → 18:54:16
  `FLEET-ALERT-NOTIFY [2026-11-29T13:24:12+00:00]: sent; event_key=fleet_alert:Inference:SERVICE_DOWN`
  — **SENT to the owner.** First live alert ever to leave the server
  through the wired command. (Inference's cooldown from its 18:23:51
  firing had expired at 18:53:51, so it fired as new.)
- 18:54:17 `[CRITICAL] SERVICE_DOWN Futuris` → 18:54:19
  `FLEET-ALERT-NOTIFY ...: cooldown; event_key=fleet_alert:Futuris:SERVICE_DOWN`
  — forwarder ran; gate held it (see floor note below).

Cycle 18:59:32 IST (drill cycle — Forge down since 18:54:25):

- 18:59:10 `[WARNING] HEALTH_UNREACHABLE FRIDAY: /health unreachable
  while unit active: TimeoutError: timed out` → 18:59:18
  `FLEET-ALERT-NOTIFY [2026-11-29T13:29:14+00:00]: sent; event_key=fleet_alert:FRIDAY:HEALTH_UNREACHABLE`
  — **SENT.** A real transient FRIDAY /health timeout, delivered.
  (FRIDAY recovered by the 19:04 cycle; its alert is SUPPRESSED there.)
- 18:59:22 `[CRITICAL] SERVICE_DOWN IntelX` → 18:59:28 `...: cooldown`
  (gate-held; see floor note).
- 18:59:28 `[CRITICAL] SERVICE_DOWN Forge: ActiveState=inactive
  SubState=dead; error=URLError: <urlopen error [Errno 111] Connection
  refused>` → 18:59:31 `FLEET-ALERT-NOTIFY [2026-11-29T13:29:31+00:00]:
  cooldown; event_key=fleet_alert:Forge:SERVICE_DOWN` — **the drill
  alert fired and reached the forwarder; the gate held it (floor).**
- Cycle summary 2/8 healthy; unhealthy adds Forge to the previous five.

Cycle 19:04:53 IST (Forge restarted 19:00:06):

- 19:04:29 `[WARNING] HEALTH_UNREACHABLE Forge: /health unreachable
  while unit active: TimeoutError: timed out` → 19:04:51
  `FLEET-ALERT-NOTIFY [2026-11-29T13:34:42+00:00]: sent; event_key=fleet_alert:Forge:HEALTH_UNREACHABLE`
  — **SENT.** Third live delivery, for Forge itself under a different
  key (the floor had expired).
- Cycle summary 3/8 healthy; Forge back among the healthy by unit state.

### Gate-floor note (why three alerts read "cooldown", verified in code)

- The gate (`friday/proactive/owner_notify.py`) returns `COOLDOWN` for
  the per-key 6h cooldown OR the **global floor
  `DEFAULT_GLOBAL_FLOOR_SECONDS = 120.0`** (min 120 s between ANY two
  owner messages). Timeline fits the floor exactly: Inference sent
  18:54:16 → Futuris held 18:54:19 (3 s later); FRIDAY sent 18:59:18
  (302 s later, floor expired) → IntelX held 18:59:28 (10 s) and Forge
  held 18:59:31 (13 s); Forge HEALTH_UNREACHABLE sent 19:04:51 (floor
  long expired). The holds are the gate's designed anti-spam, not a
  wiring failure: the drill alert reached the forwarder and was
  gate-processed, and the same cycles delivered three other real alerts.

### Forge restored (restart leg)

- `sudo systemctl start Forge.service` 19:00:06 IST, START-EXIT=0;
  ActiveState=active, SubState=running. Startup completed 19:02:24
  ("Application startup complete", uvicorn on 8006; Oracle ADB
  connected; Inference gateway reachable). /health was slow to answer
  during startup (watcher probe timed out 19:04:29; my curl at 19:06:43
  empty) and is **HTTP 200 in 0.10 s at 19:07:15 IST**
  (`status: ok, service: forge, version 2.0.0, uptime 337.1 s,
  database_connected: true`). Forge fully restored: the 19:09:31 IST
  cycle printed `[RECOVERED] Forge — service healthy again (active,
  /health 200); previous alert closed: HEALTH_UNREACHABLE at 2026-11-29
  19:04:29 IST`, and the cycle summary is back to 3/8 healthy with the
  pre-drill five unhealthy. Drill loop closed.

### Verdict

- **Gap 1 is CLOSED, production-verified:** the watcher on S1 now
  forwards NEW alerts through the wired OBS-014 command, and three
  real alerts reached the owner channel live in this run (Inference
  SERVICE_DOWN 18:54:16, FRIDAY HEALTH_UNREACHABLE 18:59:18, Forge
  HEALTH_UNREACHABLE 19:04:51 — all `sent` in the journal). The drill's
  Forge SERVICE_DOWN alert fired correctly and was gate-held on the
  120 s floor 13 s after the FRIDAY send — by design, not by failure.
- S2 wiring is in place (same drop-in, verified Environment); its
  end-to-end flow is the same code path, not re-drilled (OBS-014 §5:
  one-host drill proves the flow).
- **Correction owed to the repo:** the OBS-014 wiring doc's unquoted
  `Environment=` form is wrong (systemd drops the script path); the
  quoted form is the correct one. This evidence file records the
  correction; the doc itself is M8's file — flagging to Muse, not
  editing another owner's doc in this PR.
- **Observation (not this task):** FRIDAY /health timed out once
  (18:59:10, unit active) and Forge /health was slow after restart —
  both recovered; `friday-deploy-watchdog-report.service` is failed on
  S1 (OBS-004 territory). Stratex-Daemon is still failed since Nov 24
  (its 18:49:26 CRITICAL fired under the broken wiring and was lost;
  its next re-alert after the ~19:19 cooldown expiry WILL be sent now
  that the wiring is live).
