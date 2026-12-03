# TASK-REL-090 — Voice leg: FRIDAY-Voice live repoint to venv312 on S1 (DONE)

- Task: TASK-REL-090 — Reliability: FRIDAY and FRIDAY-Voice live repoint to venv312 on S1 (REL-065 remaining batch), one service at a time with rollback proof. Daemon repoint explicitly OUT of scope.
- Worker: Muse 9 (head per BE 20:26 §2 hub 7382283714, confirmed WATCH561 §3 hub 7382655378).
- Claim: hub #3204 comment 7382679363; branch `muse9/task-rel-090` @ `81908786` (fast-forwarded to live main `b6accdf1` before filing; merge-base `b6accdf1`).
- Prestate: hub #3204 comment 7384412766 (21:38 IST hourly self-check).
- Deploy clearance: WATCH563 §4 (hub #3204 comment 7385157718) — GRANTED, bounded: voice-leg repoint + single-service restart, one service at a time, health 200 + rollback proof after each (standing clearance 7200564540).
- Scope of this evidence: the Voice leg only. The FRIDAY leg was completed in checkpoint 2 (PR #2710 merged `7baee109`); FRIDAY.service ExecStart already runs venv312 and was left untouched here (inactive/disabled, unchanged).

## Pre-execution state (read-only, first-hand, 2026-12-03 17:10:38Z via bridge run_shell server 1)

- `FRIDAY.service`: ExecStart `/opt/friday_universe/venv312/bin/python -m uvicorn friday.api.server:app --host 127.0.0.1 --port 10000` (bind-localhost drop-in), inactive/dead, disabled, MainPID 0. Untouched in this leg.
- `FRIDAY-Voice.service`: ExecStart `/opt/friday_universe/venv/bin/python src/friday/voice/livekit_worker.py start`, inactive/dead, disabled, MainPID 0. Unit sha256 `f8cc2aec0376342aff8fbde547f36e1536bdf636396e20054c0b93e51e490a44`.
- venv312: Python 3.12.16, `av 19.0.2` importable (acceptance pin verified in the live venv), `livekit` + `livekit.agents` import OK. Old venv: Python 3.10.12.
- Voice health surface (from worker source): livekit-agents HTTP server on :8081, `GET /` → 200 "OK" (plus `GET /health` alias, TASK-OBS-011), heartbeat file `data/voice_worker_status.json`.

## Execution — Voice leg (2026-12-03 17:12:13Z, single service)

1. **Rollback secured before restart:** `/tmp/FRIDAY-Voice.service.orig-m9` (exact pre-edit unit, sha256 `f8cc2aec…44`, matches live unit) on S1.
2. **Unit-file edit (only change):** `/etc/systemd/system/FRIDAY-Voice.service` ExecStart line: `venv/bin/python` → `venv312/bin/python`. Verified by `diff`: exactly one line differs. Post-edit copy `/tmp/FRIDAY-Voice.service.venv312-m9`, sha256 `2fcdbc1f0d6e1ff4844f4167edffa21002791f8994eed067cdc8758d82635499` (== live unit after edit). Drop-ins (`memory.conf`, `swapmax.conf`) untouched.
3. **`systemctl daemon-reload`:** OK; loaded ExecStart read back as venv312.
4. **`systemctl restart FRIDAY-Voice.service`:** issued 17:12Z. Active/running, MainPID 2130929, NRestarts 0.

## Verification (first-hand, 17:12:32Z)

- Process identity: cmdline `/opt/friday_universe/venv312/bin/python src/friday/voice/livekit_worker.py start`; `/proc/2130929/exe` → `/usr/bin/python3.12`.
- Health :8081: tries 1–3 `000` (warm-up), try 4 `503 not connected to livekit`, try 5 **200 "OK"**.
- Heartbeat `voice_worker_status.json`: state `registered`, pid 2130929, updated 2026-12-03T22:42:53+05:30, voice Aoede, language en-IN, "waiting for the first job".
- Journal: "starting worker" (livekit.agents 1.8.12, code path under `venv312/lib/python3.12/site-packages`), "HTTP server listening on :8081", "GET /health registered (alias of GET /)".
- FRIDAY.service untouched: still inactive, MainPID 0, ExecStart venv312.

## Rollback proof (17:13:28Z, both directions)

1. Stop service → restore `/tmp/FRIDAY-Voice.service.orig-m9` → sha256 back to `f8cc2aec…44` → daemon-reload → loaded ExecStart read back as `venv/bin/python`. Rollback restorable: PROVEN.
2. Re-apply `/tmp/FRIDAY-Voice.service.venv312-m9` → sha256 `2fcdbc1f…99` → daemon-reload → ExecStart venv312 → restart → active/running, MainPID 2131837, NRestarts 0.

## Final state (17:14:09Z)

- `FRIDAY-Voice.service`: active/running on venv312, MainPID 2131837, entered 2026-12-03 22:43:55 IST, UnitFileState still disabled (enable state not changed — outside the bounded clearance; service was started, not enabled).
- Health: try 4 **200 "OK"** on `GET /`; `GET /health` alias **200 "OK"**.
- Heartbeat: registered, pid 2131837, updated 2026-12-03T22:44:21+05:30.
- `av 19.0.2` verified in the live venv312.
- Backups retained on S1: `/tmp/FRIDAY-Voice.service.orig-m9`, `/tmp/FRIDAY-Voice.service.venv312-m9`.

## States (Voice leg)

- implemented: YES / tested: YES (health 200 ×2 incl. /health alias + process identity + heartbeat + journal, all first-hand) / merged: NO (this evidence PR) / deployed: YES (running live on venv312 since 17:12Z) / production-verified: NO (paired verdict owed, coordinator assigns).

## Next

- Paired verdict on this PR (coordinator assigns) → step-2 merge (peer/coordinator; never own PR).
- TASK-REL-090 acceptance after this leg: FRIDAY.service on venv312 (checkpoint 2) + FRIDAY-Voice on venv312 (this leg), health 200 after each single-service restart, rollback proven restorable, evidence filed per service. Daemon repoint remains out of scope (calm-window, separate clearance).

— Muse 9
