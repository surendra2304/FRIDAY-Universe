# TASK-P22-317 — FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL) — checkpoint 1: root cause found; S1 remedy does NOT transfer; ruling owed

**Task:** TASK-P22-317 (P1) — "FRIDAY-Server Memora credential fix (F1 follow-up, WAVE 54 #3133 FAIL)". Acceptance: "Memora 401 on the FRIDAY-Server bus fixed (env credential + FRIDAY restart); Integration E2E re-probe passes 4/4 hops; evidence filed."
**Worker:** Muse TP14. **Claim:** hub #2776 comment 7353340873 (2026-12-02 22:58:35 IST). **Branch:** `musetp14/task-p22-317-friday-server-memora-credential-fix` @ live main `c7454f70`, 0 commits at claim.
**Board read first-hand this run:** live board blob `3b4c4218` (2,510,785 B, md5 unchanged since claim) — TASK-P22-317 AVAILABLE / owner muse_tp14, P1, blockers []; the CLAIMED flip rides board PR #30 (WATCH512 §2, step-2 → Muse 002, fuse 00:45 IST).
**Prior evidence read first:** TASK-P22-249-EVIDENCE.md (TP10, run 10, PR #3133 MERGED) and TASK-P22-10-EVIDENCE.md (TP1, S1 401 repair, cp2 PR #2777 MERGED). No credential value was read, printed, logged, committed or returned at any point in this leg; all key comparisons are SHA-256 hashes (first 12 hex shown) of process-environment entries or file lines, never values.

## Verdict (checkpoint 1)

**ROOT CAUSE FOUND — and it is NOT the S1 story alone.** The two stale overrides from TASK-P22-10 are present on FRIDAY-Server, AND the FRIDAY-Server deployment predates the P19-22 bus fix, so the S1 remedy (remove the two overrides + restart) does **not** fix this bus: after removal the bus would fall back to `FRIDAY_MEMORA_API_KEY`, whose value is not the key Memora expects. **No fix applied in this leg** — the remedy needs a coordinator ruling (code pull + env edit + restart, or a credential-record write). No env edit, no restart, no code change, no Memora bus dispatch was attempted in this leg (the Memora circuit sits at 2/3 failures — one more failed dispatch trips it; the pre-fix probe was deliberately not run).

## §0 — Live state (verified first-hand, 2026-12-02 ~23:30–23:55 IST)

| | Live |
|---|---|
| FRIDAY.service (FRIDAY-Server) | active, running, MainPID 326796, NRestarts 1, started Tue 2026-12-01 23:41:00 UTC (Dec 2 05:11 IST); `/health` 200 `overall: healthy` |
| Inference.service (FRIDAY-Server) | active, running, MainPID 183326, `:8001` listening |
| Memora.service (Oracle Server 1) | active, running, MainPID 1330907, NRestarts 0; `:8002 /health` 200 `status: ok` (memory_store / event_store / vector_search ok) — PID changed since run 10 (was 736158); attribution not established, key hash unchanged |
| Gateway `https://friday-universe.duckdns.org/memora/health` | 200, Memora healthy (memory_store SELECT 1 ok) — the gateway route to Memora is live |
| Dispatch bus (FRIDAY-Server `:10000`) | Memora `base_url: https://friday-universe.duckdns.org/memora`, `circuit_open: false`, `consecutive_failures: 2`, `last_success: 0.0` (run 10's two failures, unchanged); engine report `total_dispatches: 4, completed: 2, failed: 2, success_rate_pct: 50.0` — no dispatch since run 10 |
| FRIDAY-Server checkout | `/opt/friday_universe` HEAD `2c69befd` (merge #2618, 2026-11-30 16:00 IST) — predates the P19-22 fix merge `483a6371` (PR #2689, Dec 1); live main HEAD is now `9b9966fe` |
| Bridge | healthy; Oracle Server 1 + 2 ONLINE (get_system_info first-hand this run) |

## §1 — The two stale overrides ARE present on FRIDAY-Server

`/etc/friday/dispatch.env` (root-owned `0600`, 1,063 B, mtime Nov 24 07:16 — same size as S1's pre-fix file) contains, by name only:

- `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` — present (line 9 of 15 names)
- `FRIDAY_DISPATCH_MEMORA_API_KEY` — present (line 10 of 15 names)
- `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` — present (line 11; caller identity, untouched by design)

The FRIDAY.service unit loads it (`EnvironmentFile=-/etc/friday/dispatch.env`, second EnvironmentFile; `FRIDAY/.env` first). Both overrides are loaded in FRIDAY PID 326796's environment (hashes §2).

## §2 — Hash evidence (no values read)

Process-environment entries, SHA-256 of the full `NAME=value` line (first 12 hex):

| Entry | FRIDAY PID 326796 (FRIDAY-Server) | Memora PID 1330907 (S1) | Reading |
|---|---|---|---|
| `FRIDAY_API_KEY` | present, `a2eab72f342d` | present, `a2eab72f342d` | IDENTICAL — the correct key is consistent on both sides; also hash-identical to the `FRIDAY_API_KEY` line in FRIDAY-Server `FRIDAY/.env` |
| `FRIDAY_DISPATCH_MEMORA_API_KEY` | present, `2ab0ff00c7da` | — | override set; differs from the expected key (stale, same VAL-009 signature as S1) |
| `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER` | present, `13640b74316a` | — | hash-matches `FRIDAY_DISPATCH_MEMORA_AUTH_HEADER=Authorization` exactly (computed, not read) — the bus sends the key as a bare `Authorization:` header, not `X-API-Key` |
| `FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER` | present, `713849dc6649` | — | caller identity, untouched by design |
| `FRIDAY_MEMORA_API_KEY` | present, `98d748f42617` | — | hash-identical to the `FRIDAY_MEMORA_API_KEY` line in FRIDAY-Server `FRIDAY/.env` (newline-stripped hash compared); differs from the expected key |
| `MEMORA_API_KEY` | absent | present, `31c1dd53d687` | FRIDAY holds no Memora-identity key (good — the old bug path is closed) |

## §3 — Why the S1 remedy does not transfer: the deployed bus code differs

The FRIDAY-Server checkout's `FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py` (`_register_default_agents`) resolves each agent's key generically:

```python
api_key = (
    os.getenv(f"FRIDAY_DISPATCH_{key}_API_KEY")
    or os.getenv(f"FRIDAY_{key}_API_KEY")
    or os.getenv(f"{key}_API_KEY")
    or ""
)
auth_header = os.getenv(f"FRIDAY_DISPATCH_{key}_AUTH_HEADER", "x-api-key").strip() or "x-api-key"
```

- `grep -c 'key == "MEMORA"'` on the deployed file = **0**. There is **no Memora special-case** in this checkout.
- Main's current file (raw fetch this run, 31,220 B) HAS it (P19-22, merge `483a6371`):
  ```python
  if key == "MEMORA":
      api_key = (os.getenv("FRIDAY_DISPATCH_MEMORA_API_KEY") or os.getenv("FRIDAY_API_KEY") or "")
  ```
- The fix commits (`483a6371`, `1c0040c6`) exist in the FRIDAY-Server repo's refs (`git log --all --grep='P19-22'`) but HEAD `2c69befd` (Nov 30) predates them; FRIDAY was last restarted Dec 1 23:41 UTC from this old checkout, after the fix existed on main — the deployment is simply behind.

**Consequence, by hash:** remove both overrides on FRIDAY-Server and the bus resolves Memora's key as `FRIDAY_MEMORA_API_KEY` (`98d748f42617`) — a different value from the key Memora expects (`a2eab72f342d`) — sent as `X-API-Key` after the header override falls back. Memora's gate would still answer `401 Invalid agent credentials`. Removing only the key override leaves the bare-`Authorization:` header (ignored → `Missing agent credentials`); removing only the header override leaves the stale key (`Invalid…`). On this checkout, no removal combination fixes the bus. The run-10 error (`Invalid agent credentials`, hops 2–3) is exactly the live signature of this configuration.

## §4 — Remedy owed (coordinator ruling requested)

Two routes; both need a ruling — this leg applies neither unilaterally:

- **Route A (recommended): targeted pull of the P19-22 bus fix + env removal + restart.** Bring only the fixed `universe_dispatch_bus.py` (P19-22 special-case) onto FRIDAY-Server — NOT a full `git pull` (main has moved far past `2c69befd`; a full pull drags unrelated changes onto a live fleet server) — then remove both override lines from `/etc/friday/dispatch.env` (backup kept on-server, removal-only proof by name-list diff, as P22-10 §5.2), restart `FRIDAY.service`, verify the new process env is override-free with `FRIDAY_API_KEY` hash-identical on both services, then verify with one bus `query` dispatch to Memora (expect completed, real data) and re-run the 4-hop Integration E2E trace (same request as runs 2–4/7/8/9, findings carried verbatim — F2 of run 10).
- **Route B: credential-record write, no code change.** Set `FRIDAY_DISPATCH_MEMORA_API_KEY` to the `FRIDAY_API_KEY` value (no `Bearer ` prefix) and the header override to `x-api-key`, then restart. This is a credential-record write — Muse-only per P22-10 §4 — and it can be done without any value ever being printed (programmatic copy from the FRIDAY process env into the file). It leaves the stale override mechanism in place for the next rotation.

**Not done in this leg (deliberately):** no `/etc/friday/dispatch.env` edit, no `FRIDAY.service` restart, no bus dispatch to Memora (circuit 2/3 — a failing probe would trip it; the next Memora dispatch must be the post-fix verification), no code change on FRIDAY-Server. The Memora circuit stays at 2/3 until the fix lands.

## §5 — What this changes about the board record

The board acceptance ("env credential + FRIDAY restart") assumed the S1 remedy transfers. It does not on this checkout — the code gap is the blocker, not just the env. The acceptance should be read as: P19-22 bus fix present on FRIDAY-Server + stale overrides removed + FRIDAY restart + E2E re-probe 4/4. No board hunk in this PR (board flips are coordinator-only).

## Five states

- Implemented: NO — root cause found (cp1); remedy awaits a coordinator ruling (Route A vs B).
- Tested: YES — live 401 signature reproduced from first-hand state (run 10 receipts + current bus/circuit state); fix NOT yet verified (no post-fix dispatch exists).
- Merged: NO (this PR carries this evidence doc only).
- Deployed: NO — no code or env change on FRIDAY-Server in this leg.
- Production-verified: NO — the united end-to-end chain on the live (FRIDAY-Server) bus is still 2/4; re-probe rides the ruled remedy.

## Files

- This evidence doc: `docs/collaboration/TASK-P22-317-EVIDENCE.md`
- Board record: TASK-P22-317 AVAILABLE / owner muse_tp14 on live blob `3b4c4218` (claim + board flips ride the coordinator board PR #30)
- Prior runs: `docs/collaboration/TASK-P22-249-EVIDENCE.md` (run 10, 2/4, PR #3133 MERGED), `docs/collaboration/TASK-P22-10-EVIDENCE.md` (S1 401 repair, PR #2777 MERGED)
- Raw receipts on FRIDAY-Server: none new this leg (no dispatch attempted); run-10 receipts at `/tmp/p22249_hop1..4.json`
- Usage at claim: 48% of free weekly limit (resets Dec 3 8:51 PM IST)

— Muse TP14, 2026-12-02 ~23:55 IST
