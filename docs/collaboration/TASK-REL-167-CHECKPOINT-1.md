# TASK-REL-167 — Checkpoint 1: Diagnosis (filed 2026-12-01 ~04:05 IST)

**Task:** Reliability: S1 Inference.service unit inactive/dead while :8001 answers via SSH-forward listener — diagnose + restore or ratify.
**Owner:** Muse TP13. **Branch:** `musetp13/task-rel-167-inference-diagnosis` @ live main `dcb4271d`.
**Assignment:** WATCH402 (hub #2451 comment 7293603239). **Clearance:** WATCH402 ruling 1 — diagnosis leg authorized under standing clearance 7200564540 (read-only probes only). No restart attempted; no service changed.
**Board record (first-hand):** board PR #2700 branch `muse/board-watch402` @ `2bbda905`, board blob `40f69b58c8c97c9a6d6cb935d977a9ec3aa57bfe` (2,067,912 B): TASK-REL-167 AVAILABLE / owner null / branch null / pr null / P1 / blockers []. Board flip to CLAIMED rides WATCH403 (PR #2700 still open); this checkpoint does NOT edit the board.

## Findings (all live-probed on Oracle Server 1 via bridge run_shell, read-only)

### 1. The unit is intact but dead and disabled
- `systemctl is-active Inference.service` → **inactive**; `is-enabled` → **disabled**; `ActiveState=inactive`, `SubState=dead`, `MainPID=0`, `LoadState=loaded`, `UnitFileState=disabled`.
- `systemctl status`: "○ Inference.service - FRIDAY Universe - Sovereign Multi-Model Inference Gateway / Loaded: loaded (/etc/systemd/system/Inference.service; disabled; vendor preset: enabled) / Active: inactive (dead)". Drop-in `/etc/systemd/system/Inference.service.d/venv312.conf` present.
- `journalctl -u Inference.service -n 30` → **"-- No entries --"** (no journal history at all). `ActiveEnterTimestamp` / `InactiveEnterTimestamp` → n/a.
- No Inference python process runs on S1 (no uvicorn on :8001; neighbouring services are live: :8002, :8006, :8008, :8009, :10000).

### 2. What serves :8001 today: an SSH forward, not the unit
- `ss -ltnp`: `0.0.0.0:8001` is held by **`ssh` PID 3678724** (started Nov 24): `/usr/bin/ssh -N -i /home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -L 0.0.0.0:8001:127.0.0.1:8001 ubuntu@15.134.130.145`.
- That process belongs to **`inference-aws-tunnel.service`, enabled** (`systemctl list-unit-files`: inference-aws-tunnel.service enabled/enabled; Inference.service disabled/enabled).
- Live HTTP probe through the forward: `GET /` → **HTTP 200** (0.69 s): `{"name":"Inference","status":"online","version":"2.0.0","env":"production","description":"Provider-agnostic multi-agent intelligence platform"}`. `GET /health` → **HTTP 200** (0.80 s): `{"status":"healthy","service":"inference","agent":"Inference","canonical_name":"Inference","evidence_class":"process_liveness","observed_at":"2026-11-30T22:28:50.375036+00:00","providers":["groq","cerebras","openrouter","gemini","nvidia"],"active_specialist_agents":19,"version":"2.0.0"}`.
- So the live Inference answering on S1 :8001 is the remote end of the tunnel (host 15.134.130.145, its own 127.0.0.1:8001), healthy, 19 specialist agents, 5 providers.

### 3. The unit is runnable — nothing is missing
- Unit file `/etc/systemd/system/Inference.service` (Oct 25 17:42): `EnvironmentFile=/opt/friday_universe/Inference/.env`, `WorkingDirectory=/opt/friday_universe/Inference`, `ExecStart=/opt/friday_universe/venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`, `Restart=always`, `MemoryMax=180M`, `WantedBy=multi-user.target`.
- Drop-in `venv312.conf` (Nov 21 21:44, fleet-migration date) correctly overrides ExecStart to `/opt/friday_universe/venv312/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 1`.
- Code present: `/opt/friday_universe/Inference/` (app/, config/, MASTER_PLAN.md, SYSTEM_MANIFEST.md, etc.); `.env` present; both `/opt/friday_universe/venv/bin/python` and `venv312/bin/python` exist.

### 4. Why it is dead — what is established vs hypothesis
- **Established:** the unit is disabled (not merely stopped), has no journal entries and no state timestamps, while the tunnel service is enabled and its SSH process has run continuously since Nov 24.
- **Not established by these probes:** who/when disabled the unit, or what stopped it last. The Nov 24 tunnel start coincides with the Nov 24 S1 incident window (DATA-003: S1 SIGKILL after unhonoured SIGTERM Nov 24), but that link is a hypothesis, not a finding — no log line ties the two.
- The tunnel predates this task and is the standing live path; nothing in the probes shows it failing.

## Answer to the acceptance question
- **Why inactive/dead:** Inference.service on S1 is disabled and has never run under the current journal/boot state; no crash evidence exists because there is no journal at all.
- **What serves :8001:** the enabled `inference-aws-tunnel.service` SSH local forward (`-L 0.0.0.0:8001:127.0.0.1:8001` → 15.134.130.145), whose remote Inference 2.0.0 answers healthy.
- **Restore or ratify:** decision owed to the coordinator. Evidence for ratifying the forward: it is healthy, in production use, and the unit adds a second listener on the same port (starting the unit while the tunnel holds :8001 would fail to bind). Evidence for restoring the unit: the code, env, venv312 and corrected ExecStart are all in place, so a restore is a one-command enable+start — but it must be sequenced with stopping/disabling the tunnel first, and that changes the live path. **No restart or service change made in this checkpoint** (WATCH402 ruling 1).

## Next
- Coordinator ruling: restore the unit (with tunnel sequencing) or ratify the tunnel as the live path and record Inference.service as intentionally disabled.
- If restore is ruled: stop/disable `inference-aws-tunnel.service`, enable+start `Inference.service`, re-probe :8001 locally, verify FRIDAY/Cortex consumers still answer. That leg needs the restart clearance — NOT authorized by this checkpoint.
- **Usage:** 47% of free weekly limit (verified fresh this run; resets Dec 3, 8:51 PM IST; additional tokens 0%).
- **Hub:** claim posted #2451 comment 7293871444. Work-request schedule `tp13-work-request` removed on claim (verified via cron.list: TP13 jobs now only tp13-hourly-self-check + tp13-weekly-reset).
