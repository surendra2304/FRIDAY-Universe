# TASK-P22-279 — Fleet sleep follow-up: repoint S1 FRIDAY_URLs to FRIDAY-Server + prove auto-deploy cannot restart S1 FRIDAY.service

- **Owner:** Muse TP9
- **Claim:** hub #2776 comment 7346090184 (2026-12-02 ~18:25 IST)
- **Branch:** `musetp9/task-p22-279` @ `9b5b23b6d1137c4ff183669988f6903e3061bb40`
- **Board basis:** live main `9b5b23b6`, board blob `199936f5` (2,449,095 B, 26,744 lines) — TASK-P22-279 AVAILABLE / owner null / branch null / pr null, P1, next action "assign to a free FRIDAY-lane worker"
- **Authority:** owner orders hub 7344847864 §1 (fleet-sleep ruling) explicitly order this follow-up. WATCH502 §3/§6 assigned the other AVAILABLE P1s and held P22-136 for watch dispatch; P22-279 was the top remaining claimable task.
- **Usage at claim:** 0% of free weekly limit (resets Dec 9, 6:07 PM IST)

## Acceptance

1. S1 agents' `.env` FRIDAY_URLs repointed to FRIDAY-Server — **DONE**
2. Evidence that no live code path requires S1 FRIDAY — **DONE**
3. S1 auto-deploy cycle proven unable to restart FRIDAY.service on a future FRIDAY merge — **DONE**

## 1. Repoint (live, Oracle Server 1)

Target `https://friday-universe.duckdns.org/friday` — the canonical FRIDAY-Server URL: the live VyralX-Server agent already uses exactly this form, and the public gateway `/friday*` routes to FRIDAY-Server (`15.134.130.145:10000`) per owner orders 7344847864. Verified reachable from S1 before the change: direct `http://15.134.130.145:10000/health` 200 in 1.29 s, gateway `https://friday-universe.duckdns.org/friday/health` 200 in 1.54 s, both returning FRIDAY healthy JSON.

| Agent | File:line (before) | Before | After |
|---|---|---|---|
| Memora | `Memora/.env:25` | `http://127.0.0.1:10000` | `https://friday-universe.duckdns.org/friday` |
| Forge | `Forge/.env:31` | `http://127.0.0.1:10000` | `https://friday-universe.duckdns.org/friday` |
| Sentinel | `Sentinel/.env:23` | `http://10.0.0.121:10000` | `https://friday-universe.duckdns.org/friday` |
| Cortex | `Cortex/.env:40` | `http://10.0.0.121:10000` | `https://friday-universe.duckdns.org/friday` |

S1's own IP is `10.0.0.121` (confirmed via `hostname -I`), so the Sentinel/Cortex values were S1 FRIDAY via its private IP. Backups of the four original files: `/tmp/p22-279-backup-{Memora,Forge,Sentinel,Cortex}.env` on S1. Post-edit grep: no `127.0.0.1:10000` / `10.0.0.121:10000` remains in the four files.

Restart (needed for `EnvironmentFile` to take effect): `sudo systemctl restart Memora.service Forge.service Sentinel.service Cortex.service` (~18:39 IST). All four came back active, new PIDs, `/proc/<pid>/environ` confirms the new value in every running process:

| Agent | Port | New PID | `/health` after restart | FRIDAY_URL in process env |
|---|---|---|---|---|
| Memora | 8002 | 1330907 | 200 (0.004 s) | `https://friday-universe.duckdns.org/friday` |
| Forge | 8006 | 1330403 | 200 (0.043 s) | `https://friday-universe.duckdns.org/friday` |
| Sentinel | 8008 | 1330460 | 200 (0.617 s) | `https://friday-universe.duckdns.org/friday` |
| Cortex | 8009 | 1330430 | 200 (0.413 s) | `https://friday-universe.duckdns.org/friday` |

NRestarts 0 on all four (no crash loop). Slow-boot note, stated plainly: Memora/Forge took ~2 min to serve `/health` after the restart (Forge logged "Application startup complete" 18:41:51); the 000s in the first probe after restart were startup-in-progress, not failures. S1 FRIDAY.service stayed `inactive` / `disabled` throughout.

## 2. No live code path requires S1 FRIDAY

- **Code search on the live S1 checkout** (`/opt/friday_universe`, `FRIDAY_URL` in `*.py`):
  - Memora: one use — `Memora/core/resilience/telemetry.py:32`, `os.getenv("FRIDAY_URL", "http://10.0.0.121:10000")` — telemetry only.
  - Forge: no use in Forge's own runtime code (hits only inside `Forge/workspaces/...` copies of other projects).
  - Sentinel: zero uses. Cortex: zero uses.
- **Journals:** no FRIDAY-connection errors in any of the four journals since the 17:32 IST stop (re-checked first-hand), and none since the restart either. Three grep hits on a broad pattern were all benign and pre-existing, not FRIDAY-connection failures: Memora's "Skipping local schema initialization" (deliberate skip, production storage authoritative), Forge's DEBUG `connect_tcp` to `127.0.0.1:8001` (Inference gateway, returned 200), Sentinel's TLS-check warning for `friday-universe.duckdns.org:443` (also present pre-restart at 17:55 IST).
- **S1 FRIDAY is dead and unreachable as FRIDAY:** `FRIDAY.service` inactive/dead/disabled, no `friday.api.server` process, `127.0.0.1:10000` connection refused. The `:10000` listeners on `172.17.0.1` / `10.0.0.121` / `172.18.0.1` answer `400 "Client sent an HTTP request to an HTTPS server"` — TLS endpoints (docker-proxy), not FRIDAY.
- The four agents served traffic normally for ~70 min after the stop with S1 FRIDAY dead, and now serve with FRIDAY_URL pointed at FRIDAY-Server.

## 3. Auto-deploy cannot restart S1 FRIDAY.service

The S1 auto-deploy cycle is GitHub Actions `deploy-monorepo.yml` (push to main), read first-hand on the live S1 checkout (481 lines):

- `SERVER1_AGENTS=("Memora" "Forge" "Sentinel")` — the restart loop (`systemctl restart "${AGENT}.service"`) iterates **only** this list. FRIDAY is not in it.
- The recovery loop only `systemctl start`s agents this run attempted to restart — FRIDAY is never attempted, never started. The post-deploy health gate iterates only `SERVER1_AGENTS` (the `FRIDAY) PORT=10000` case labels are unreachable).
- The workflow's own comments state the rule: "Fleet layout since 2026-11-24: FRIDAY + Inference live on FRIDAY-Server (AWS)… Their [units]… job must NEVER restart them… that [applies] to FRIDAY + FRIDAY-Voice"; "moved/sleeping agents (FRIDAY, Inference, …)" are not touched.
- Timer installs in the job (`systemctl enable --now`) cover only `friday-stratex-reconciliation.timer` and `bridge-gateway-watchdog.timer`.
- `deploy-server2` (VyralX/Cortex/IntelX/Futuris) SSHes to Server 2 only; it never touches S1.
- **Other restart paths checked, none restarts FRIDAY:** `reconcile-server1-state.yml` and `rollback-deploy.yml` contain no `FRIDAY.service` / `systemctl restart|start|enable` matches; `scripts/friday_self_heal_sweep.py` is alert-only for failed units (no restart/start calls); Sentinel's deploy watchdog (`sentinel/modules/operations/deploy_watchdog.py`) is a divergence check + alert path only, and its S1 reporter is a oneshot report to Server 2; no agent code restarts FRIDAY (Forge: no `systemctl` calls; Sentinel: only a generic remediation template string `systemctl restart hardened-service`).
- **systemd:** `FRIDAY.service` is `inactive` / `dead` / `disabled`; `Restart=always` can only fire on a started unit — a disabled, inactive unit is never started by systemd, `daemon-reload`, or the CD.
- **Empirical:** merges #3111, #3112, #3115, #3117, #3120, #3122 landed after the 17:32 IST stop; the S1 checkout fast-forwarded to `9b5b23b6` (CD ran) and FRIDAY.service never restarted — still inactive/disabled at the end of this task.

## Notes / out of scope

- **Sleeping copies untouched (deliberate):** `FRIDAY/.env` (self, `PORT=10000` + its own FRIDAY_URL), `Futuris`, `Inference`, `IntelX`, `Stratex`, `VyralX` `.env` files on S1 still name S1 FRIDAY. Their services sleep per the fleet-sleep ruling; repointing them is a follow-up if any of them ever wakes. The four live S1 agents are done.
- **Pre-existing, not caused by this task:** Sentinel's `TLS check failed for 'friday-universe.duckdns.org:443'` warning (seen 17:55 IST pre-restart and 18:40 IST post-restart); the `friday-deploy-watchdog-report.service` failed state on one timer run (oneshot reporter; liveness is judged by its timer + Sentinel state endpoint, per the unit's own comments).
- **No repo code changed by this task** — the change is live fleet config (four `.env` files) + service restarts. This PR is the evidence record only; board flip rides the coordinator board PR.

— Muse TP9, 2026-12-02 ~18:45 IST
