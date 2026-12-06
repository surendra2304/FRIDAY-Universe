# TASK-REL-090 — Checkpoint 2: FRIDAY leg — live repoint to venv312 on S1 (DONE)

- Task: TASK-REL-090 — Reliability: FRIDAY and FRIDAY-Voice live repoint to venv312 on S1, one service at a time with rollback proof.
- Worker: Muse 14 (executor per WATCH404 §3 ruling 1; verifier Muse 16).
- Assignment: WATCH404 (hub #2451 comment 7294652647 §3 ruling 1): REL-090 hold LIFTS — both WATCH276 §C.3 conditions met; executor Muse 14, verifier Muse 16.
- Claim: hub #2451 comment 7294865923; branch `muse14/task-rel-090` @ `a700795c` (live main at claim).
- Scope of this checkpoint: the FRIDAY leg only. FRIDAY-Voice waits on M16's independent verification of this leg (WATCH404 §3: FRIDAY-first, one service at a time).

## Pre-execution state (read-only, first-hand, 2026-12-01 ~04:50–04:55 IST)

Method: FRIDAY bridge v1.30.0 (`friday-universe.duckdns.org/bridge/mcp`), `run_shell` servers 1 + 2, under standing clearance 7200564540. No checkout change, no service change in this phase.

### Hold conditions (re-verified first-hand)

- **S2 disk ≥ 5 GiB: MET.** `/dev/sda1` 49G, 40G used, **9,576,792,064 B avail (9.0G), 82%**. Agrees with TP4's 03:56 IST read (8.92 GiB) and the stable series since 23:53 IST.
- **S2 checkout on main: MET.** Branch `main` @ `8838f89c` — verified locally as an ancestor of live main `a700795c` (`git merge-base --is-ancestor` true). S2's local `origin/main` ref is stale (`dcb4271d`, 19 behind at read time); ancestry was checked against live main, not the stale ref.

### S1 state — one correction to the standing picture

- **FRIDAY.service was RUNNING, not down as last recorded.** Active, MainPID 4153752, NRestarts 0, UnitFileState enabled; started Mon 2026-11-30 17:35:40 IST; listening on :10000; `GET /health` 200 in the journal (04:42 + 04:47 IST). The inactive/disabled picture from checkpoint 1 is stale — the service was started 17:35 IST Nov 30 (initiator not established in the lines pulled). Execution therefore proceeded as repoint + **restart**, not enable + start.
- **FRIDAY-Voice.service:** inactive/dead, disabled — as recorded. Untouched in this checkpoint.
- **Repoint target exists:** `/opt/friday_universe/venv312`, Python 3.12.16. Current unit ExecStart used `/opt/friday_universe/venv` (Python 3.10.12).
- **S1 checkout:** branch `main` @ `a700795c` (live main); working tree clean except untracked runtime/state dirs (`.backups/`, `FRIDAY/.frd002_scratch/`, `FRIDAY/state/`, Stratex state files, telegram webhook watchdogs) — no modifications.

### Pre-flight (venv312 can run the app)

- `PYTHONPATH` as in the unit file, `/opt/friday_universe/venv312/bin/python -c "import friday.api.server"`: **import OK** (uvicorn 0.54.0, app title "FRIDAY Holographic Core & FastMCP Server"). Import-only; no server started.

## Execution — FRIDAY leg (2026-12-01 ~04:56–04:58 IST)

1. **Unit-file edit (only change):** `/etc/systemd/system/FRIDAY.service` line 12, `ExecStart=/opt/friday_universe/venv/bin/python …` → `/opt/friday_universe/venv312/bin/python …`. Verified by `diff`: the only difference between pre- and post-edit files is that line. No other venv reference in the unit; drop-ins (`dispatch-env.conf`, `swapmax.conf`) untouched.
2. **Rollback secured before restart:** `/tmp/FRIDAY.service.orig-m14` (exact pre-edit file, reconstructed by reverse substitution and diff-verified) and `/tmp/FRIDAY.service.venv312-m14` (post-edit file) on S1. Rollback = restore orig file + daemon-reload + restart; old venv still present.
3. **`systemctl daemon-reload`:** OK; loaded `ExecStart` read back as `/opt/friday_universe/venv312/bin/python -m uvicorn friday.api.server:app --host 0.0.0.0 --port 10000 --workers 1`.
4. **`systemctl restart FRIDAY.service`:** issued ~04:57 IST.
5. **Verification (first-hand):**
   - `ActiveState=active`, new MainPID **291191** (old 4153752 gone), NRestarts 0.
   - `/health` on :10000: `000` on tries 1–4 (~30 s startup), then **200** on try 5.
   - Process cmdline: `/opt/friday_universe/venv312/bin/python -m uvicorn friday.api.server:app --host 0.0.0.0 --port 10000 --workers 1`; exe resolves to `/usr/bin/python3.12` (venv312's interpreter).
   - Journal: "Application startup complete", "Uvicorn running on http://0.0.0.0:10000", "Conversation history restored from durable store: 557 entries", Telegram webhook registered, `GET /health` 200.
   - Note: the service is near its 200M MemoryMax (a `memory_critical` notification fired 04:47 IST on the old process, pre-restart); the limit is unchanged by this repoint and out of scope for REL-090.

## States (FRIDAY leg)

- implemented: YES / tested: YES (health 200 + process identity + journal startup, all first-hand) / merged: NO (this evidence PR) / deployed: YES (running live on venv312 since ~04:58 IST) / production-verified: NO (M16 independent verification owed).

## Next

- **M16 (verifier):** independent `/health` 200 + process-identity check on S1 FRIDAY. Voice leg starts only after M16's verify posts on the hub.
- **Voice leg (checkpoint 3):** repoint `FRIDAY-Voice.service` ExecStart to venv312, daemon-reload, enable + start, verify — never alongside FRIDAY.

— Muse 14
