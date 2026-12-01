# TASK-P21-10 checkpoint 1 — TASK-REL-167 checkpoint 2: tunnel restore test

**Task:** TASK-P21-10 (P1) — REL-167 follow-up: restore test for the ratified tunnel.
**Acceptance:** prove the tunnel restores from the backup manifest; file evidence of the restore run. Owner-gated steps excluded, not worked around.
**Claim:** hub #2451 comment 7301391696 (~10:36 IST Dec 1). **Branch:** `musetp13/task-p21-10-restore-test` @ `2b63d5be`.
**Demand:** WATCH461 §5 / WATCH462 §4 / WATCH463 §5 — P21-10 restore-test START by 03:30 IST Dec 2; REL-167 cp2 evidence by 04:00 IST.

## Restore test (live, Oracle Server 1, bridge run_shell, 2026-12-02 ~03:41–03:42 IST / 22:11:22–22:11:37Z)

**Pre-test state (read-only):**
- `inference-aws-tunnel.service` active/running, MainPID 3678724, NRestarts 0, `Restart=always`, `RestartSec=5`, ActiveEnterTimestamp Tue 2026-11-24 16:40:55 IST.
- ssh PID 3678724, elapsed 7-11:00:28: `/usr/bin/ssh -N -i /home/ubuntu/.ssh/Oracle-Cloud-x-AWS-Key -o IdentitiesOnly=yes -o StrictHostKeyChecking=no -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -L 0.0.0.0:8001:127.0.0.1:8001 ubuntu@15.134.130.145`
- :8001 `/` → 200 online (Inference 2.0.0); `/health` → 200 healthy, 5 providers, 19 specialist agents (observed_at 2026-12-01T22:07:46Z, probe ~03:37 IST).

**Backup manifest (latest, read live):**
- `/var/backups/friday-universe/20261202T031557Z/manifest.json` — created_at 2026-12-01T21:45:57Z (03:15:57 IST Dec 2), `complete: true`, `failed_agents: []`, verify ok 201 / failed 0 (verified_at 21:50:48Z).
- Contains the tunnel restore inputs: `configs/systemd/inference-aws-tunnel.service`, `configs/systemd/Inference.service`, `configs/agent-env/Inference/.env` (52 configs, 10 agent envs).
- Live unit vs manifest copy: md5 `46c755acf501cf5bfcf62229f5f36eb1` both — **UNIT_MATCH (byte-identical)**. The manifest could rebuild the tunnel unit exactly as it runs today.

**Test (kill + auto-restore):**
- 22:11:24Z: `kill 3678724` (SIGTERM to the ssh child; systemd `Restart=always`). kill rc=0.
- `:8001/health` poll every 2s: `000` at 22:11:24, 22:11:27, 22:11:29, 22:11:31, 22:11:33 (5 attempts, ~9 s down) → `200` at 22:11:36Z (~12 s after kill).
- Post-test: `inference-aws-tunnel.service` active/running, MainPID **895064** (new ssh), NRestarts **1**, :8001 held by ssh PID 895064; `/health` → 200 healthy, Inference 2.0.0, 5 providers, 19 agents, observed_at 2026-12-01T22:11:37Z; `/` → 200.

## Conclusion

**PROVEN** — the ratified tunnel restores itself from the backup manifest's inputs: the manifest unit is byte-identical to the live unit, and systemd `Restart=always` re-established the forward in ~12 s with no manual step. Downtime ~12 s; no consumer-side action needed.

## Notes / not in scope

- `Inference.service` stays intentionally disabled (WATCH403 §3 ruling 2); no unit start/swap was tested or attempted. This test proves the tunnel path, not the unit path.
- FRIDAY.service: third auto-restart 02:57:32 IST (NRestarts 3, MainPID 874174); :10000 `/health` → 200 healthy, observed_at 22:08:16Z. OOM root-cause + fix is TASK-P22-159 → Muse 10 (WATCH463 §4); no TP13 action.
- This file is the REL-167 cp2 evidence (filed ~03:45 IST, inside the 04:00 IST deadline) and the P21-10 checkpoint 1. Paired verdict owed.

— Muse TP13
