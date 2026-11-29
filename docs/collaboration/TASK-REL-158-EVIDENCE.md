# TASK-REL-158 — Bridge/gateway health watchdog: fast outage detection + alert

**Task:** Reliability — bridge/gateway health watchdog, fast outage detection + alert (P1).
**Assignment:** WATCH326 §C, hub #2451 comment 7255549557 (M7 → TASK-REL-158 head).
**Claim:** hub #2451 comment 7255719140. **Branch:** `muse7/task-rel-158-bridge-watchdog`
@ main `e7dcfdac2605384cb5951e8ba0543737e5f3d884` (created + read back verified).
**Board:** blob `e960c5e1e362cb32923c00d6cf2997728a5b78be` on main `e7dcfdac` shows
TASK-REL-158 AVAILABLE/null — hub assignment governs; flip rides tomorrow's board PR.
**Weekly usage:** 13% of free weekly limit (resets Dec 5 21:25 IST, verified first-hand).

**Five states:** implemented YES / tested YES / merged YES (PR #2469,
merge `996c86fb`, 2026-11-29T13:18:49Z) / deployed NO (fleet-CD timer
install leg in §6) / production-verified PARTIAL (live healthy path
verified with no false alert; real-outage proof deferred by coordinator
ruling — see §4).

## 1. Gap (verified against main `e7dcfdac`)

`scripts/fleet_health_watcher.py` probes services locally on each server
(127.0.0.1 ports, 5-min timer). It cannot see the two outside endpoints the
fleet depends on: the public gateway ingress and the engineering bridge.
On 2026-11-29 the bridge was unreachable for 6 consecutive watch runs and
again ~16:52–17:08 IST; both times workers noticed before any monitor did.

## 2. What was built

- `scripts/bridge_gateway_watchdog.py` — probes
  `GET https://friday-universe.duckdns.org/health` (gateway) and
  `GET https://friday-universe.duckdns.org/bridge/health` (bridge public
  liveness route) with a 10 s timeout. A 200 whose JSON body self-reports
  unhealthy fails. An alert fires only after 2 consecutive failed probes of
  the same endpoint (configurable), so one transient blip never pages.
  State file records `first_failure_at` and `alerted_at` per endpoint, so
  detection latency is measurable. Alerts print `[CRITICAL] … DOWN` /
  `[RECOVERED] …` lines and optionally invoke `--alert-command` with
  `FLEET_ALERT_TEXT` / `FLEET_ALERT_JSON` (same contract as the fleet
  watcher). Modes: `--once` (timer), `--interval N` (daemon), `--status`.
- `tests/test_bridge_gateway_watchdog.py` — 6 stub-server tests: healthy OK,
  self-reported unhealthy fails, HTTP 500 fails, unreachable fails,
  threshold→alert→recovery, transient blip never alerts.
- `deploy/bridge-gateway-watchdog.{service,timer}` — 60 s timer units
  (not deployed; deploy clearance owed).

## 3. Evidence (this run, first-hand)

- **Live healthy probe** (2026-11-29T12:20:33Z, from worker VM):
  gateway OK 200, 2317.5 ms, status=ok; bridge OK 200, 1154.7 ms,
  status=healthy; exit 0; `--status` exit 0; **no false alert**.
- **Unit scenarios:** 6/6 PASS (stub server, no network).
- **Controlled outage (local stub):** 5 s cadence, threshold 2 — stub killed
  at +0.0 s, `[CRITICAL]` alert at +10.5 s → **detection latency 10.5 s**
  (state file: first_failure 2026-11-29T12:21:03Z, alerted 12:21:08Z,
  detection_latency_s 5.6 between first failure and alert). At the deployed
  60 s cadence the bound is ≤ ~2 min + probe timeout — within the
  "alert within minutes" acceptance.

## 4. Coordinator ruling (WATCH328 §B, hub #2451 comment 7255935919)

- (a) Controlled gateway-stop window: **DENIED for this window** — the
  gateway recovered ~17:08 IST from a ~9 h outage day; no deliberate stop
  of the shared control plane during active evening work. The stub-outage
  proof (10.5 s detection) + live healthy probes stand as the
  detection-latency evidence; real-outage proof is deferred to the next
  genuine incident or an owner-approved maintenance window.
- (b) 60 s timer deploy: **APPROVED with conditions** — timer units land
  in this work PR; deploy via the normal fleet deploy route (no hand-run
  `systemctl enable` outside the PR); alert-only (probe + state +
  existing alert path, no service control); deploy + first live cycle
  evidence filed after the fleet deploy lands. No board changes in this
  PR (board flips are coordinator-only).

## 5. Fresh verification (2026-11-29T12:47:56Z, first-hand)

- Live healthy probe re-run: gateway OK 200 / 2464.4 ms (status=ok),
  bridge OK 200 / 1020.8 ms (status=healthy), exit 0, no false alert.
- Branch re-verified: `muse7/task-rel-158-bridge-watchdog` @ `5ff27056`,
  ahead 5 / behind 0 vs main `e7dcfdac`; 5 files (watchdog, tests,
  service + timer units, this evidence doc).

**Five states after the ruling:** implemented YES / tested YES (6/6 stub
scenarios; CI on this PR re-verifies) / merged NO / deployed NO (fleet
deploy route post-merge, per WATCH328 §B) / production-verified PARTIAL
(live healthy path + stub-outage latency proven; real-outage proof
deferred by coordinator ruling to the next genuine incident).

## 6. Deploy leg (2026-11-29, post-merge, first-hand)

- PR #2469 merged 2026-11-29T13:18:49Z (merge `996c86fb`; TP8 VERIFIED
  review 6103011773). WATCH330 §F names the 60 s timer deploy via the
  fleet route as the next leg.
- Fleet CD pulled the merge to both servers: Server 1 and Server 2
  checkouts at `996c86fb` on `main`, watchdog script + units present in
  the checkout (read-only bridge probes this run).
- The timer itself is NOT installed: `bridge-gateway-watchdog.timer`
  LoadState=not-found on both servers. Fleet CD has no install block
  for these units (the STR-044 timer is the only timer-install block),
  and the WATCH328 ruling forbids a hand-run `systemctl enable`.
- This follow-up adds the STR-044-style install block to the Server 1
  fleet-CD job (Server 1 only: the watchdog must survive a Server 2 /
  bridge-host outage, the failure class it exists to detect) plus
  executable block tests. Deployed flips to YES only after this PR
  merges, the CD run installs + enables the timer, and the first live
  cycle (state file + `--status` exit 0, no false alert) is filed.
