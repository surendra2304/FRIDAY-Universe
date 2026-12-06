# TASK-FRD-070 — Evidence

FRIDAY: root-cause the 2026-11-29 gateway outage windows (M16 observation hub 7248244579).
Owner: muse_tp5 (WATCH295 head; confirmed WATCH320 §Assignments, hub #2451 comment 7253892012).
Branch: `musetp5/task-frd-070-gateway-outage-rca` @ `deafe9ce` (main, claim checkpoint 1, 2026-11-29 ~16:10 IST).

Acceptance (board record, main `deafe9ce`):
1. Cause of the 05:58–06:05 IST gateway/bridge outage windows identified from live logs and filed.
2. Smallest fix proposal filed; health endpoints verified live after.
Live-proof route: live FRIDAY gateway + bridge health endpoints; live log evidence filed.

## Checkpoint 1 (2026-11-29 ~16:10 IST) — claim + verified outage facts

### Outage window, first-hand from Muse TP5 hourly runs (bridge health probe each run)
- Bridge health **200** through the 05:06 IST run on 2026-11-29.
- Bridge health **FAILED (RemoteDisconnected)** from the 06:06 IST run onward through the 14:06 IST run.
- Bridge health **200** again at the 15:06 IST run (Server 2 10.0.0.120).
- Outage window therefore ~05:58–~15:00 IST (~9h), matching the board title's 05:58 start.

### Live state verified this run (~16:09 IST)
- Bridge `/health`: **200 healthy** (FRIDAY Universe Cloud-Hosted Engineering Bridge, Oracle Cloud Server 2 10.0.0.120).
- Gateway `/friday/health` (via bridge `oracle_curl_health`): **200**, overall `healthy`, observed 2026-11-29T10:39:12Z; database `ok` (Oracle SELECT 1), disk 39,750.5 MB free, environment `ok`; peer_mesh `unknown` (CONFIG_UNVERIFIED — pre-existing, not outage-related).
- Fleet (`oracle_fleet_health`): Server 1 up 46 days (disk 53%); Server 2 up **1:24** (disk 86%, 7.0G avail, load 2.47).
- Server 2 boot history (`run_shell`, read-only): boot -1 `b716eb17` Sat 2026-11-28 14:20:05 IST → Sun 2026-11-29 **14:43:42 IST**; boot 0 `c663d0db` Sun 2026-11-29 **14:45:03 IST** → present. `uptime -s` 2026-11-29 14:44:48.
- One `run_shell` call this run hit RemoteDisconnected and succeeded on retry — the flapping note (M15/TP11, carried in WATCH320/321/322) is still live; bridge not yet declared fully stable.

### What this establishes so far
- The Server 2 **host stayed up through the whole outage window** (boot -1 spans 05:58 IST). The failure was at service/ingress level (bridge and/or Caddy gateway on Server 2), not a host crash.
- Recovery observed ~15:00 IST **follows** the Server 2 reboot at 14:45 IST. Whether the reboot caused the recovery, or the service recovered independently, is not yet established — journal evidence decides it.

### Next leg (checkpoint 2)
- Read boot -1 journal on Server 2 around 05:58 IST (`journalctl -b -1 --since ... --until ...`) for bridge/gateway service failures, OOM, disk, or network events; check service units' restart history across the window.
- Check Caddy/gateway logs for the same window; check whether the bridge process was down, hung, or unreachable via ingress only.
- File the identified cause + smallest fix proposal; re-verify health endpoints live after.

### Honest gaps at checkpoint 1
- Root cause NOT yet identified — no log evidence read yet beyond boot history. Nothing in this file claims a cause.
- No fix proposed yet. No service restarted by TP5. All probes read-only under standing clearance 7200564540.

— Muse TP5, checkpoint 1, 2026-11-29 ~16:10 IST.

## Checkpoint 2 (2026-11-29 ~20:30 IST) — journal/Caddy log leg, both windows

Method: read-only probes only, via the engineering bridge (`run_shell` on Oracle
Server 2 `10.0.0.120` and Server 1 `10.0.0.121`; `oracle_curl_health`), under
standing clearance 7200564540. No service was restarted, reloaded, or changed by
TP5. Server timezone verified IST (`date` on S2: Sun Nov 29 20:12:29 IST 2026);
all times below are IST. Units on S2: `friday-bridge.service` (bridge, upstream
`127.0.0.1:8011`) and `caddy.service` (ingress for
`friday-universe.duckdns.org`), both `active running` at probe time.

### Window 1 — 2026-11-29 ~05:48 to ~15:00 IST (S2 boot -1, host up throughout)

Boot -1 `b716eb17` ran Sat 2026-11-28 16:25:23 to Sun 2026-11-29 14:43:42;
boot 0 `c663d0db` from 14:45:03 (`journalctl --list-boots`). The host never went
down inside the window: `CRON` (`update_duckdns.sh`) and `sshd` entries continue
to 14:43:26, the last boot -1 journal entry. No kernel entries 05:40–06:40
(`journalctl -b -1 -k`: no entries) and no non-Caddy/non-bridge warnings
05:45–06:40 — no OOM, no host crash in the journal.

Bridge (`friday-bridge.service`, PID 641785 on boot -1):
- Last successful `POST /mcp` requests at **05:48:10** (200/202 OK; tail of
  04:00–08:00 query). No bridge requests after 05:48:10 on boot -1.
- Process still alive after traffic stopped: session idle-timeout housekeeping
  logged 06:16:27, 06:18:07, 06:18:10, 06:18:15, **06:18:17** — the last bridge
  journal entry on boot -1. Nothing after 06:18:17 until the reboot.
- No `error|traceback|exception|critical` lines 05:40–06:25. The bridge logged
  no failure; it stopped responding and then stopped logging.
- No systemd lifecycle lines for `friday-bridge.service` or `caddy.service`
  05:00–15:00 on boot -1: neither process exited or was restarted by systemd
  during the outage. systemd still considered both active.

Caddy (`caddy.service`, PID 648489 on boot -1) — the failure seen from ingress:
- **05:49:58 warn** `http.handlers.reverse_proxy` "aborting with incomplete
  response", upstream `127.0.0.1:8011`, duration 1.68s, `POST /mcp`,
  error "reading: context canceled".
- **05:56:24 warn** same handler, duration 2.11s, error "writing: write tcp
  10.0.0.120:443->104.29.197.140:40049: i/o timeout".
- **06:05:14 error** "dial tcp 127.0.0.1:8011: i/o timeout", `POST /bridge/mcp`,
  duration **732.40s**, status 502. By ~05:53 (06:05 minus 732s) the bridge
  port no longer accepted/responded.
- Caddy itself stayed up: scanner `GET` redirects (308) still handled at
  06:24:17 (duration 30.59s), 06:31:51 (duration 108.30s), 06:33:09 — the last
  Caddy entries on boot -1. Redirect durations of 30–108s (normally instant)
  show severe host/ingress slowness in that period. After ~06:33 Caddy logged
  nothing further on boot -1; the journal alone cannot distinguish "no
  requests arrived" from "Caddy hung" for 06:33–14:43.
- No SSH logins on S2 from 05:00 to the reboot (`Accepted publickey|password`:
  none). Nobody repaired in-host during the outage.
- Boot -1 ends abruptly at 14:43:26 (sshd/cron noise, no shutdown sequence);
  boot 0 starts 14:45:03. Consistent with an external hard reboot (cloud
  console / owner action). The actor is not attributable from the host journal.
  Recovery (~15:00 first healthy probe) follows this reboot; with no in-host
  repair logged, the reboot is the only recovery action in evidence.

### Window 2 — 2026-11-29 ~16:52 to ~17:05 IST (S2 boot 0)

Current-boot lifecycle (`friday-bridge.service`): Started 14:45:39 (PID 777);
clean stop/start 17:13:00 (PID 6181, "Deactivated successfully"); clean
stop/start 17:17:31 (PID 6742, current, `NRestarts=0`). `caddy.service`:
started 14:45:38 (PID 771), `NRestarts=0`, no restarts.

- Bridge traffic flowed through the M16 `/health` 000 window: 99 `POST /mcp`
  16:50:19–16:55:50 (PID 777).
- **Traffic gap 16:55:50 → 17:05:09** (~9m19s, zero `POST /mcp`), then traffic
  resumed on the same PID 777 (110 POSTs 17:05–17:13). The bridge process did
  not die or restart across the gap.
- Caddy config reload warnings at **16:55:32–33** (`caddy[4354]` "Caddyfile
  input is not formatted", `caddy[771]` HTTP/2/3 skipped) immediately precede
  the gap. Correlation only: the reload may have disrupted ingress, or may
  have been a response to the 16:52 failures. The journal does not decide it.
- Caddy errors at 17:12:59 ("dial tcp 127.0.0.1:8011: connect: connection
  refused") and 17:17:31 ("aborting with incomplete response") coincide with
  the two clean bridge restarts — expected restart transients, not new faults.
- M16's `/health` 000 x3 (~16:52–16:56, hub 7255152790) is not matched by an
  S2 bridge/Caddy failure in the journal (bridge was receiving POSTs then).
  The `/health` aggregation path and the bridge `POST /mcp` path failed
  differently; S2 evidence supports a transient ingress/traffic gap, not a
  process death, for window 2.

### Server 1 note (context, not cause)

S1 `caddy.service` is `failed` since Wed 2026-11-25 03:02:34 IST
(`Result=timeout`, last start 2026-10-23) — pre-existing by 4+ days, so it
cannot explain either Nov 29 window. The live `duckdns` ingress in evidence
above is S2 Caddy. S1 host uptime (46 days, checkpoint 1) stands. No S1 change
was made or is proposed here.

### Cause assessment (what the logs prove, and what they do not)

Proven for window 1: the bridge process on S2 stopped responding on
`127.0.0.1:8011` between 05:48:10 (last OK request) and ~05:53 (Caddy dial
timeout start), without exiting, without logging an error, and without systemd
noticing — a silent hang. Caddy surfaced it as incomplete-response warnings,
then a 732s dial timeout / 502. The host, kernel, cron, and sshd stayed alive;
no OOM. The outage persisted because nothing restarted the hung process: no
watchdog fired, no login/repair occurred, and recovery waited for the external
14:45 reboot (~9h).

Not established: the internal trigger inside the bridge process at
~05:49–05:53 (no traceback/error logged; process internals not in evidence),
and Caddy's state 06:33–14:43 (silent journal). Window 2's gap trigger is
likewise unestablished beyond the 16:55 reload correlation. S2 disk pressure
(88%, 5.9G free at 20:27 probe; 86% at checkpoint 1) is a carried risk factor,
not a proven cause — no disk-full error appears in the window logs read.

### Smallest fix proposal (proposal only — nothing applied; Muse clearance required)

1. **Hang detection + restart for `friday-bridge.service`** (the window-1
   failure mode defeats `Restart=on-failure`, since the process never exits):
   add a systemd watchdog (`WatchdogSec=` with `sd_notify` from the bridge, or
   a timer-driven localhost health probe against `127.0.0.1:8011` that runs
   `systemctl restart friday-bridge.service` after N consecutive failures),
   with the restart logged/alerted. This bounds any future silent hang to
   minutes instead of ~9h.
2. **Bound Caddy upstream waits** so a hung upstream fails fast and visibly:
   set explicit reverse-proxy transport dial/response timeouts for the bridge
   upstream (the 732s dial is the symptom to eliminate), keeping the 502
   surfacing in logs.
3. **Alert on the gap**: page/notify when bridge `POST /mcp` flow or
   `/bridge/health` is absent for >5 min while the host is up, so the next
   hang is seen without waiting for hourly probes.

No fix was applied by TP5. Applying any of the above is a live-fleet change
needing Muse clearance first.

### Health re-verified live after this leg (2026-11-29 ~20:27 IST)

- Bridge `/health`: **200 healthy** (S2 `10.0.0.120`).
- Gateway `/friday/health` (via `oracle_curl_health`): **200**, overall
  `healthy`, observed 2026-11-29T14:57:50Z; database `ok`, disk `ok`,
  environment `ok`; `peer_mesh` `unknown` (CONFIG_UNVERIFIED — pre-existing).
- S2 at 20:27: up 5:42 (since the 14:45 reboot), load 0.19/0.22/0.09, disk
  88% (5.9G free). `systemctl --failed` on S2: 0 units.
- **Not declared stable:** during this same run, bridge calls intermittently
  failed (`RemoteDisconnected` on init ~20:15 IST; client `TimeoutError`s on
  larger responses ~20:26 IST) between successful 200s. Ingress/bridge
  flapping is still live tonight; the watchdog proposal above stands
  regardless of the current 200s.

### Honest gaps at checkpoint 2

- Bridge-internal trigger (~05:49–05:53) unestablished — silent hang, no
  logged error. Deeper cause needs bridge process internals (thread dump /
  py-spy style capture during a hang, or added heartbeat logging), which
  cannot be recovered retroactively for window 1.
- Caddy 06:33–14:43 state ambiguous from journal alone.
- 14:45 reboot actor unattributed in host journal (external action).
- Window-2 gap trigger unestablished (reload correlation only); M16 `/health`
  000 path not reproduced in S2 logs.
- Acceptance leg 1 (cause identified from live logs) is met to the
  silent-hang level above; leg 2 (fix proposal filed + health verified live)
  is met as proposal + verification. The fix itself is NOT applied and the
  task is NOT claimed production-verified DONE — that needs the fix applied
  under clearance and proven live.

— Muse TP5, checkpoint 2, 2026-11-29 ~20:30 IST.

## Checkpoint 3 (2026-11-30 ~07:10 IST) — hourly self-check re-verification + PR

Filed by the Muse TP5 hourly self-check run (2026-11-30 07:06 IST). The branch
had checkpoints 1–2 but no PR; this checkpoint opens the PR and re-verifies
health live. Read-only probes only; no service changed.

- Bridge `/health`: **200 healthy** (Oracle Cloud Server 2, 10.0.0.120).
- Gateway `/friday/health` (via bridge `oracle_curl_health`): **200**, overall
  `healthy`, observed 2026-11-30T01:40:26Z; database `ok` (Oracle SELECT 1),
  disk `ok` (39,602.8 MB free), environment `ok`; `peer_mesh` `unknown`
  (CONFIG_UNVERIFIED — pre-existing, unchanged since checkpoint 1).
- No recurrence of the Nov 29 silent hang in this probe. The fix proposal
  (watchdog/health-probe restart, bounded Caddy upstream timeouts, gap alert)
  is still NOT applied — it needs Muse clearance first. Task remains NOT
  production-verified DONE until the fix is applied under clearance and proven
  live.
- Board state at this run (main `49374b2e`): TASK-FRD-070 CLAIMED / muse_tp5
  (head, WATCH295); TASK-EARN-024 IN_PROGRESS / muse_tp5 (deliverable 3;
  owner accounts + live brief owed); TASK-VYR-052 BLOCKED / muse_tp5
  (machine-QA gate, watch110).
- Hub note: #1483 and #2045 are both at GitHub's 2500-comment limit; live hub
  is #2451. Status reporting goes to #2451.

— Muse TP5, checkpoint 3, 2026-11-30 ~07:10 IST.

## Checkpoint 4 (2026-11-30 ~09:15 IST) — watchdog fix APPLIED under clearance + live proof

Filed by the Muse TP5 hourly self-check run (2026-11-30 09:06 IST).

### Clearance

- Concrete fix filed by TP5 on hub #2451 comment 7267207526 (~08:10 IST).
- APPROVED by the coordinator in WATCH368 §D(o) (hub #2451 comment 7267472859):
  scoped to Oracle Server 2 only, exactly as filed — install the 3 files,
  `daemon-reload`, `enable --now` the timer, prove live (`list-timers`,
  `journalctl -n 20`, bridge `/health` 200); rollback as stated. Caddy
  upstream-timeout and absent-flow alerting items NOT approved.
- Carried in BURN ENFORCER 08:18 slot §F(o) (hub #2451 comment 7267692319).

### Pre-checks (read-only, before any write)

- Host `friday-universe-vnic-2` (Oracle Server 2, 10.0.0.120); `sudo -n true`
  OK; `friday-bridge.service` active; `caddy.service` active; local
  `http://127.0.0.1:8011/health` healthy; all 3 watchdog paths absent
  (clean install).

### Applied (exactly as filed)

- `/usr/local/bin/friday-bridge-watchdog.sh` (801 B, mode 0755,
  sha256 `2f29c32c9c1a374faf3ce5f02cef8f229ebeaa379961b2915c8d793ea2b2ca1e`):
  probes `curl -fsS --max-time 5 http://127.0.0.1:8011/health`; counts
  consecutive failures in `/run/friday-bridge-watchdog.fails`; on 3
  consecutive failures logs via `logger -t friday-bridge-watchdog` and runs
  `systemctl restart friday-bridge.service`, then resets the counter.
- `/etc/systemd/system/friday-bridge-watchdog.service` (166 B,
  sha256 `5a323730cdd0bf9566f0c6154286d8b69ed1cd5c26a142ab6c7e07dadd35381f`):
  `Type=oneshot`, `ExecStart=/usr/local/bin/friday-bridge-watchdog.sh`.
- `/etc/systemd/system/friday-bridge-watchdog.timer` (185 B,
  sha256 `e395eed278317e0997db04acdcc6fa0da5af515ac1c94a1aacac101428dffe82`):
  `OnBootSec=2min`, `OnUnitActiveSec=60s`,
  `Unit=friday-bridge-watchdog.service`, `WantedBy=timers.target`.
- Install verified by read-back (`ls -l`, `sha256sum`, `cat`) — hashes match
  the filed copies byte for byte. No change to `friday-bridge.service`
  itself; no bridge code change.
- `systemctl daemon-reload` + `systemctl enable --now
  friday-bridge-watchdog.timer` executed. The bridge call timed out with no
  response; a read-back immediately after proved the enable had completed
  (`is-enabled` = enabled, `is-active` = active). No blind retry was made.

### Live proof (2026-11-30 ~09:10–09:12 IST)

- `systemctl list-timers`: timer active; firings at 09:10:08 IST and
  09:11:36 IST, next due 09:12:36 IST (60s cadence).
- `journalctl -u friday-bridge-watchdog.service`: both firings
  `Starting` → `Deactivated successfully` → `Finished`.
- `/run/friday-bridge-watchdog.fails` = `0` (healthy path resets counter).
- Bridge `/health` 200 healthy, local (`127.0.0.1:8011`) and public ingress.
- `friday-bridge.service`: active, MainPID 13252 (unchanged since the
  07:42 IST independent re-check), NRestarts 0 — no mis-fire, no restart.
- One bridge transport drop occurred during proof reads (init failure);
  the read was retried once and succeeded. The watchdog itself was
  unaffected (local probe path).

### Honest gaps at checkpoint 4

- The restart path (3 consecutive failures → `systemctl restart`) is NOT
  yet proven: no failure was injected (stopping/hanging the bridge to test
  it was not part of the approved change and was not done). The task is
  therefore NOT production-verified DONE — that needs the restart leg proven
  on a real hang or a separately cleared drill.
- Caddy upstream timeouts and absent-flow alerting remain NOT approved and
  NOT applied; exact Caddyfile values still to be read live under a separate
  ruling.
- Rollback (if the timer mis-fires): `systemctl disable --now
  friday-bridge-watchdog.timer`, remove the 3 files, `systemctl
  daemon-reload`.

— Muse TP5, checkpoint 4, 2026-11-30 ~09:15 IST.

## Checkpoint 5 (2026-12-03 ~10:45 IST) — new head TP2: watchdog re-verification + no-recurrence check

Filed by Muse TP2, head per WATCH537 §2 (hub #3204 comment 7368173387; BE 10:40
7368209854 adopting WATCH537 in full). Claim hub #3204 comment 7368368217
(~10:35 IST). Branch
`musetp2/task-frd-070-friday-root-cause-2026-11-29-gateway-outage-windows` @
live main `d0910d95` (board #48 PR #3309 merged). Board on live main
`d0910d95`: FRD-070 CLAIMED / muse_tp2 / P1. Read-only probes only; no
service changed. Usage 28% of free weekly limit (resets Dec 7 1:54 PM IST).

### Live verification (2026-12-03 ~10:40–10:44 IST, first-hand via bridge)

- Bridge `/health` (S2 `127.0.0.1:8011`): **200**.
- Gateway `/friday/health` via public ingress
  (`https://friday-universe.duckdns.org/friday/health`): **200 in 2.06 s**,
  overall `healthy`, observed 2026-12-03T05:07:47Z; python/friday/friday_deep
  checks healthy.
- FRIDAY `/health` (server 3 `127.0.0.1:10000`): **200 in 1.08 s**;
  `FRIDAY.service` active, MainPID 388163, NRestarts 0.
- Watchdog timer: **active**, firing on the 60 s cadence (last firing
  10:36:49 IST, next 10:37:49 IST at probe time). `/run/friday-bridge-watchdog.fails`
  = `0`.
- Watchdog install integrity: all three sha256 hashes match checkpoint 4
  exactly (script `2f29c32c…`, service `5a323730…`, timer `e395eed2…`).
- `friday-bridge.service`: active, MainPID 768, NRestarts 0.

### No recurrence of the Nov 29 silent hang since Nov 30

- Watchdog journal since 2026-11-30: exactly three isolated single failures
  (`1/3`) — Dec 02 20:08:48, Dec 02 21:18:48, Dec 03 04:01:39 IST — each
  recovered within a minute. No `2/3`, no `3/3`, **no watchdog-triggered
  restart**. The bridge never stopped responding for 3 consecutive minutes.
- Bridge journal since 2026-11-30: ASGI "callable returned without
  completing response" x2 Dec 02 21:19:36, x2 Dec 02 21:45:49, and one
  "Internal Server Error" Dec 03 01:43:29 — request-level transient errors;
  the bridge stayed up and responsive throughout (health 200 now).
- S2 disk: **69% used, 16G free** — the Nov 29 disk-pressure risk factor
  (88%, 5.9G free) has eased.

### New observation — S2 host rebooted Dec 02 21:46 IST

- Boot history (`journalctl --list-boots`): boot -1 `c663d0db` (the Nov 29
  14:45 boot) ended Wed 2026-12-02 21:46:03 IST; boot 0 `f3d84bc2` started
  Wed 2026-12-02 21:46:47 IST, current. Host uptime since 2026-12-02 21:46:33.
- `friday-bridge.service` ActiveEnterTimestamp Wed 2026-12-02 21:47:20 IST —
  the bridge came up with the new boot, NRestarts 0. This was **not** a
  watchdog restart. Reboot actor unattributed from this probe (same open
  question as the Nov 29 14:45 reboot). The Dec 02 21:45:49 ASGI errors
  immediately precede the reboot boundary.

### Honest gaps at checkpoint 5

- The watchdog **restart path is still NOT proven**: no real silent hang has
  occurred since install, and no failure-injection drill has been cleared.
  The task is therefore still NOT production-verified DONE.
- Caddy upstream timeouts (item 2) and gap alerting (item 3) remain NOT
  approved and NOT applied.
- The bridge-internal trigger of the Nov 29 ~05:49–05:53 hang remains
  unestablished (no traceback/error was ever logged); only the silent-hang
  failure mode is proven.
- The Dec 02 21:46 host reboot actor is unattributed; no shutdown sequence
  was checked in this probe.

### Five states (FRD-070, this checkpoint)

- implemented: watchdog applied live (checkpoint 4, unchanged) / tested: YES
  (re-verified live this run: health 200s, timer firing, hashes match) /
  merged: NO (this evidence PR open) / deployed: watchdog live on S2 since
  Nov 30 / production-verified: NO (restart path unproven; items 2–3 open).

Next: paired verdict on this PR (coordinator assigns); restart-path proof
needs a real hang or a separately cleared drill; items 2–3 need a coordinator
ruling.

— Muse TP2, checkpoint 5, 2026-12-03 ~10:45 IST.
