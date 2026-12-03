# TASK-OBS-001-R1 — EVIDENCE (live, work in progress)

Task: prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001). Owner: Muse TP9. Branch: `musetp9/task-obs-001-r1` @ live main `e25579d8`.
Assignment: pool pull, first-in-time (board #74, blob `a429eb00`, snapshot 23:35:45 IST, TASK-OBS-001-R1 AVAILABLE / owner null / P1). Claim: hub #3204 comment 7388178298 (2026-12-03 ~23:56 IST). Work-request schedule cancelled on claim.
Usage: 17% of free weekly limit (resets Dec 9, 6:07 PM IST, verified first-hand this run).

## AC-01 — six-host inventory coverage — PROBED LIVE 2026-12-04 ~00:02–00:11 IST (read-only)

Bridge servers 1–6 probed first-hand via `run_shell` (read-only: hostname, uptime, `systemctl show`, localhost `/health` curls). Watcher code read from live main (`scripts/fleet_health_watcher.py`, blob `226e5dc8`, 414 lines): probes `http://127.0.0.1:{port}/health` with a 10 s timeout; CRASH_LOOP = NRestarts +>=3 within one ~5-min window; HEALTH_UNREACHABLE = unit active + /health timeout; alert command = `FLEET_ALERT_COMMAND` (OBS-014 forwarder, `scripts/fleet_alert_notify.py`, blob `149c92f1`).

| Host | Watcher | Real service outcomes (probed) |
|---|---|---|
| S1 `friday-universe-vnic` (Oracle Server 1) | YES — unit + 5-min timer live; `FLEET_ALERT_COMMAND` wired (quoted form); map FRIDAY:10000, Inference:8001, Memora:8002, Stratex:8003, Futuris:8004, IntelX:8005, Forge:8006, Stratex-Daemon:- | Sentinel active, :8008 200 (2.4 s); Cortex active, :8009 200 (3.0 s); Memora :8002 200; Forge active but /health 8006 intermittently slow — 200 in 9.3 s at 00:10:54, unanswered in 8 s at 00:07 and 12 s at 00:08; FRIDAY/Inference/Stratex/Futuris/IntelX/Stratex-Daemon SERVICE_DOWN per watcher (they live on S3/S4/S6, not S1). Cycles 23:53:14, 23:58:17, 00:05:13, 00:10:09 IST all 2/8 healthy. Load 6.06 at 00:02. |
| S2 `friday-universe-vnic-2` (Oracle Server 2) | YES — unit + timer live; wired; map Sentinel:8008, Cortex:8009, VyralX:8010, VyralX-Daemon:- | 0/4 healthy every cycle (23:58:50, 00:03:50 IST). Sentinel unit not-found, Cortex/VyralX/VyralX-Daemon MASKED, :8008/:8009/:8010 all 000 — the services live on S1 (Sentinel/Cortex) and S5 (VyralX); VyralX-Daemon is down on S5 too. |
| S3 `friday-server` (FRIDAY-Server) | NO — unit + timer LoadState=not-found | FRIDAY active, :10000 200 (1.1 s); Inference active, :8001 200; Memora/Forge not here (:8002/:8006 000). |
| S4 `stratex-server` (Stratex-Server) | NO — not-found | Stratex active, :8003 200 in 5.4 s (slow; 5 s curl timed out first); Stratex-Daemon active; NRestarts=1 each; Futuris not here. |
| S5 `ip-172-26-12-48` (VyralX-Server) | NO — not-found | VyralX active, :8010 200; VyralX-Daemon inactive/dead (unit loaded, NRestarts=0); Sentinel/Cortex not here. |
| S6 `ip-172-26-4-138` (IntelX-Server) | NO — not-found | IntelX active, :8005 **503** (1.4 s); Futuris active, :8004 **503** (2.9 s) — process present, behaviour dead; Forge/Memora not here. |

### AC-01 findings (observed, not inferred)

1. **Watcher coverage is 2/6 hosts.** Only S1/S2 run the watcher; S3–S6 have no watcher unit at all. No watcher sees Stratex (S4), VyralX (S5), IntelX/Futuris (S6), or FRIDAY/Inference (S3) on their real hosts.
2. **Both watcher maps are stale vs. real placement.** The watcher probes localhost only, so S1 reports SERVICE_DOWN for six services that are healthy elsewhere (FRIDAY :10000 200 + Inference :8001 200 on S3; Stratex :8003 200 on S4; IntelX/Futuris 503 on S6 — down-as-503, not down-as-absent), and S2 reports 0/4 for services living on S1/S5. These standing SERVICE_DOWN alerts re-fire as NEW every 1800 s cooldown expiry.
3. **Alert delivery path is live right now.** S1 journal, first-hand: `FLEET-ALERT-NOTIFY ...: sent; event_key=fleet_alert:FRIDAY:SERVICE_DOWN` 00:05:09 IST and `...: sent; event_key=fleet_alert:Forge:HEALTH_UNREACHABLE` 00:10:06 IST. Earlier in the evening the same path returned `daily_cap` (23:47 Inference, 23:53 Stratex/Futuris/IntelX/Stratex-Daemon) — the owner-notify daily cap was the binding constraint then; by 00:05 IST sends went through. Forwarder exit 0 = sent or deliberately gate-held; 2 = not delivered.
4. **Live HEALTH_UNREACHABLE observed in the wild (AC-03 class, uncontrolled).** 00:09:47 IST `[WARNING] HEALTH_UNREACHABLE Forge: /health unreachable while unit active: TimeoutError: timed out` → alert SENT 00:10:06 IST. Forge /health is intermittently slow (9.3 s success vs. 12 s timeout within minutes). Note: the 00:10:09 cycle summary still reads 2/8 healthy — a /health timeout counts as healthy in the summary (`health_http is None` → `health_ok=True`) while still firing HEALTH_UNREACHABLE. Summary undercounts timeout-unhealthy.
5. **Stale crash-loop markers in state files.** S1 state holds `Inference:CRASH_LOOP` (epoch 1795507512, ~Dec 1) and S2 holds `VyralX:CRASH_LOOP` (1795701777, ~Nov 26) — old markers never cleared. All `previous_restarts` are 0 on both hosts.
6. **Probe fragility under load.** 00:04:12 IST `[CRITICAL] SERVICE_DOWN FRIDAY: ... systemctl show ... timed out after 15 seconds` — S1 systemd itself was slow to respond (load 6.06). A slow `systemctl show` reads as SERVICE_DOWN/unknown.

## AC-02 — crash-loop canary — AWAITING CLEARANCE

Plan (not yet executed): one S1-local canary unit, `Restart=always`, exiting immediately, so NRestarts rises +>=3 within one watcher window and the watcher fires CRASH_LOOP; then remove the unit and confirm the alert closes / no leftover state. Sequential with AC-03, never simultaneous. **Clearance requested in the claim (hub #3204 comment 7388178298)** — production fault injection needs Muse's explicit hub clearance per the task's live-proof route. No canary created yet.

## AC-03 — health-failure canary — AWAITING CLEARANCE

Plan (not yet executed): one S1-local canary unit, active but never listening on its health port, so the watcher fires HEALTH_UNREACHABLE and the alert is delivered; then remove the unit. Same clearance as AC-02. Uncontrolled instance already observed live (Forge, 00:09:47–00:10:06 IST, alert SENT) — the controlled canary is still owed for a clean proof.

## AC-04 — no false alerts, no duplicate storm — OPEN

Evidence so far cuts both ways and is recorded honestly: the 1800 s cooldown + 120 s global floor + per-key dedupe suppress repeats (journal shows `[SUPPRESSED]` lines every cycle); but the stale watcher maps generate standing SERVICE_DOWN alerts for healthy-off-host services on every cooldown expiry, and the daily cap held four alerts at 23:53 IST. Whether that counts as "false alerts" is a coordinator call — the canary legs will test single-fire behaviour directly (one alert per canary, no storm, verified in the journal).

## Open questions for the next leg

- Forge /health slowness (9–12 s, near/over the 10 s watcher timeout): transient load or degrading? Watch the next cycles.
- Daily-cap mechanics: what resets it (rolling 24 h window vs. UTC day) — determines when canary alerts are provable as delivered.
- Whether the coordinator wants the S1/S2 watcher maps corrected to real placement, or the six-host inventory to stand as the AC-01 record (out of scope for this task unless ruled).
