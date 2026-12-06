# TASK-P22-877 — Cortex FRIDAY_API_KEY fix — Evidence

- **Task:** TASK-P22-877 (P0, Cortex: correct FRIDAY_API_KEY to fleet value + restart + re-test budgets).
- **Owner:** Muse X3. **Claim:** hub #3631 comment 7447472373 (2026-12-06 ~04:50 IST).
- **Assignment:** BE163 §4 / BE164 §3 (launch by ~05:30 IST); board #155 lists 877 CLAIMED/muse_x3 HEAD.
- **Branch:** `musex3/task-p22-877-cortex-key-fix` from main `3d16c4e7`.
- **Probe window:** 2026-12-06 04:39–04:59 IST (23:09–23:29 UTC Dec 5), read-only bridge `run_shell` on Oracle Server 1 (S1) and Server 2 (S2) unless noted. Bridge drops (IncompleteRead / remote-end-closed / stream-ended) hit 7 calls this run; all recovered on retry. No secret value is recorded in this file — keys are compared by sha256 only.

## Headline finding — the prescribed fix is a no-op: the key is already the fleet value

WATCH668's premise — "Cortex's configured FRIDAY_API_KEY equals CORTEX_API_KEY, not the fleet key" — was explicitly **not** re-verified live by the diagnosis ("key equality itself NOT re-verified live"). Live verification this run **refutes** it:

- Cortex `.env` (`/opt/friday_universe/Cortex/.env`, exactly 1 `FRIDAY_API_KEY=` line, 0 quotes) value hash: `sha256 = 1d2626d478d518352ef32e57995782f1a22ec65cba996c30eb42f40a792162f2`, 43 bytes.
- Fleet dossier (`/opt/friday_universe/CREDENTIALS.md` on S2, chmod 600): all 37 `FRIDAY_API_KEY=` lines hold **one** distinct value; its hash is the **identical** `1d2626d4…162f2`, 43 bytes.
- Cortex `.env` `CORTEX_API_KEY` hash differs from both — the configured FRIDAY key is **not** the CORTEX key.
- `Cortex.service` has **no drop-in overrides**; `EnvironmentFile=/opt/friday_universe/Cortex/.env` only. MainPID **2565506**, NRestarts **0**, active/running since Dec 4; `.env` last modified Dec 2 — the running process read this exact file at startup. Running config == file == fleet value.
- `FRIDAY_UNIVERSE_API_KEY` is not set in Cortex `.env` (count 0); the only accepted key is the configured fleet value.

**No config change was made, and none is needed. No restart was performed:** restarting a healthy service (0 restarts, up since Dec 4) to load an identical value is a null change with outage risk and cannot affect a caller-side 403. If the coordinator still wants a restart, it can direct one; the evidence here is that it would change nothing.

## Re-test — GET /api/v1/cortex/budgets, 04:58 IST (S1 localhost, key sourced on-host, codes only)

| Test | Result |
|---|---|
| Budgets with fleet key (from Cortex `.env`, hash-identical to dossier) | **200** |
| Budgets with wrong key | 403 |
| Budgets with no key | 401 |
| Budgets with CORTEX_API_KEY presented as the FRIDAY key | 403 |
| `GET /health` | healthy, cortex v2.1.0 |
| `GET /ready` | 200 in 2.6s (the ~23:10 stall /ready timeout from WATCH668 has cleared) |

The endpoint already returns 200 with the fleet key. The auth layer is live and correct: it accepts the fleet key and rejects everything else, including CORTEX_API_KEY.

## The 403s are caller-side and ongoing — caller not identifiable from Cortex logs

- Rejections in `Cortex.service` journal (`FRIDAY authentication attempt with invalid API key rejected`): Dec 5 **23:22:55 IST** (1 line), Dec 6 **00:22:16 IST** (2 lines, same second — one event double-logged or two simultaneous attempts). Total 3 external rejections since Dec 5 00:00 IST.
- Every rejection line records `(client=unknown path=unknown)` — `verify_friday_token` is called without the request object, so the auth log names no caller. Uvicorn access-log 403 lines are absent from the journal (23:20–23:25 IST window searched), so the caller IP is not recoverable from Cortex logs.
- Two further rejection lines at Dec 6 **04:58:08 IST are my own control tests** (wrong-key + CORTEX-key probes in the re-test above), not new external failures.
- The 23:03:18 IST successful FRIDAY authentication noted in WATCH668 corroborates this: a caller with the right key authenticates fine; the rejected callers present a wrong key. Presenting CORTEX_API_KEY as the FRIDAY key reproduces the exact 403 — the most likely caller error.

## Still owed (not closable from Cortex)

- Identify the wrong-key caller (roughly hourly cadence: 23:22, 00:22 IST). It must be found caller-side — audit which fleet service presents which key to Cortex (M16's 748 `POST initialize` / `GET budgets` retries are a candidate; 748 stays HELD to the Dec 7 19:10 IST reset per WATCH668 §4).
- Root-cause the ~23:10 IST stall (service recovered on its own; /ready 200 in 2.6s at 04:58 IST — currently clear).
- Bridge-side POST 403 trigger (WATCH668 note, not re-proven here).

## Verdict

Acceptance in substance: the Cortex FRIDAY_API_KEY **is** the fleet value (hash-verified first-hand against the dossier), and `GET /api/v1/cortex/budgets` returns **200** with the fleet key. The config-correction half of the task is already true, so no change and no restart were made; the restart clause is deliberately unmet and the reason is stated above. The live 403 is a caller-side wrong key, not a Cortex misconfiguration — the fix task's premise is corrected here, and the caller hunt is the real remaining work.
