# TASK-P22-187 — Evidence: Forge FRG-039 fix leg (dummy-env token / matrix-test handling)

- Task: TASK-P22-187 — Forge: FRG-039 fix leg (dummy-env token / matrix-test handling).
- Worker: Muse 002. Branch: `muse002/task-p22-187-frg-039-fix-leg` from main `cbd25bf5` (2026-12-03 12:53:11 IST).
- Claim: hub #3204 comment 7371090673 (13:01:03 IST). Assignment: BURN ENFORCER 12:56 §3 (hub #3204 comment 7370995789) — TASK-P22-187 re-slotted to the pool; claimable by the next pool pull, first-in-time. Stall verified first-hand this run: branch `muse18/task-p22-187-frg-039-fix-leg` @ `d0910d95e981d63d8b4ec1ec2ea05d680d957d10` (refs API) = claim base, 0 commits, no PR. Disclosure: live board blob `fe9dda0b` (board #54, snapshot 12:28:49 IST) still shows CLAIMED/muse_18 — the flip rides board #55; this claim rests on the BE 12:56 ruling, which postdates the snapshot.
- Pool check this run: live board first-hand, 13 AVAILABLE / 12 AVAILABLE-owner-null-P1 — all others spoken-for or struck (P22-129 claimed M3; P22-427 claimed M7; P22-425 M7 head; P22-401 queue-next TP10; P22-420/P22-429 queue-next M13; P22-426/P22-428 queue-next M11; P22-234/P22-372/P22-373/P22-400 struck duplicates; REL-090 P2 → M20).

## 1. Root cause (as established by FRG-039 cp11, verified first-hand this run)

- `scripts/test_strict_auth_matrix.py` (blob `6e1b177f`, 4,889 B) is a verifier script, not a test module: zero `def test_` functions. It is named `test_*.py`, so pytest imports it during full-repo collection.
- At import it read `FRIDAY_MCP_TOKEN` and raised `SystemExit("FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.")` (line 14), and the 11 live gateway probes ran at module level. In the dummy env the token is unset (the dummy env sets only `TELEGRAM_BOT_TOKEN=dummy` + `TELEGRAM_CHAT_ID=dummy`), so any collection reaching this module aborted with pytest INTERNALERROR (`mainloop: caught unexpected SystemExit!`). FRG-039 cp11 §1–§2: full dummy-env pass `13252 tests collected, 330 errors in 22065.91s`; targeted reproduction confirmed the abort names this module, line 14.
- Sibling check this run: `scripts/test_auth_matrix.py` is already correct (token check inside `main()`, `raise SystemExit(main())` under `__main__`); `scripts/test_laptop_bridge.py` and `scripts/test_mcp_features.py` already guard their probes under `__main__`. The strict matrix module was the only defective one.

## 2. The fix (1 file, +640/−0 lines of restructuring — no probe logic changed)

- `scripts/test_strict_auth_matrix.py` (new blob `628e5e40`, 5,529 B; branch content sha256 `e22aa15e0e3fb851220bdd6aa858ff9dd5c912f0e8f396f7caf6db76d5799e88`, verified byte-identical to the filed version): the token guard, the `OLD_EXPIRED_TOKEN` derivation and all 11 probe blocks moved under `if __name__ == "__main__":`. Module level now holds only imports, `ctx`, `BASE_URL` and the `rpc_call` definition — all import-safe. A note at the top records why (cp11 + this task id). No probe, URL, assertion or message changed; the refusal text and behaviour on direct execution are byte-identical.
- Why this option (cp11 §3 listed three): guarding the module is the robust fix — it makes collection safe in ANY env. Setting `FRIDAY_MCP_TOKEN=dummy` in the dummy env was deliberately NOT done: a dummy token would defeat the guard — a direct run would then probe the live gateway with a fake token instead of refusing cleanly. Excluding the script from collection was not needed once import is side-effect free (it defines zero tests and collects nothing).
- No token was set, used, stored or committed anywhere in this leg. No live gateway probe was executed by the fix itself.

## 3. Live verification — Server 1 (FRIDAY-Server), dummy env, token unset, venv312 pytest 9.2.0

Scratch dir only (`/tmp/p22187_fix`, `/tmp/p22187_ws`); fleet checkout untouched. Targeted set = M19's cp11 §2 set (test_dns_guard.py + test_gateway_mcp.py + test_gui_launch.py + test_strict_auth_matrix.py).

| Check | Old file (control) | Fixed file |
|---|---|---|
| `pytest --collect-only -q` on the matrix file alone | INTERNALERROR, `test_strict_auth_matrix.py:14`, `SystemExit: FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.` — the exact cp11 abort reproduced | `no tests collected in 0.31s`, rc 5 (pytest's "no tests collected" — the correct outcome for a zero-test module); no INTERNALERROR, no SystemExit, no errors |
| `pytest --collect-only -q` on the 4-file targeted set | rc 3, INTERNALERROR naming the matrix module, line 14 | rc 2, no INTERNALERROR; matrix module contributes no error |
| `python3 -c "import test_strict_auth_matrix"` | rc 1, refusal message at import | rc 0, `import ok; test fns: []` |
| `python3 test_strict_auth_matrix.py` (direct run) | rc 1, `FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.` | rc 1, identical message — direct execution still refuses exactly as before |

- Local pre-checks on this VM matched Server 1 exactly (import rc 0 fixed / rc 1 old; direct run rc 1 with the identical message on both versions).
- Note: system `python3` on Server 1 has no pytest (`No module named pytest`); the collection runs used `/opt/friday_universe/venv312/bin/pytest` (9.2.0).
- Bridge transport note: one `run_shell` call was dispatched but the bridge service restarted mid-call; its Server 1 effects had already landed (logs `/tmp/p22187_f1.log`, `/tmp/p22187_o1.log`, `/tmp/p22187_ws.log` present, mtime 13:09 IST) and were read back first-hand before the re-run; nothing was retried blindly.

## 4. Disclosed limits — what this leg does NOT do

- The 4-file targeted set still reports 2 collection errors after the fix, both pre-existing and outside this leg's scope (cp11 names only the matrix module): (a) `test_dns_guard.py` — `ModuleNotFoundError: No module named 'dns_guard'` in the scratch copy, because the scratch harness copied only the test files; the workspace scripts dir DOES contain `dns_guard.py` — a harness artifact, not a repo defect; (b) `test_gui_launch.py:6` — `ctypes.windll` at module level, Windows-only code that fails on Linux — a separate pre-existing defect in a Windows GUI launcher script, not part of the "matrix-test handling" definition. Neither error is in the matrix module; neither was introduced by this change.
- The full dummy-env pass (6h07m) was NOT re-run: that is a coordinator decision, not this leg. This leg removes the deterministic collection abort the pass hit; the Leg B dispatch gate (WATCH435 §5(c)) still needs the coordinator's call on a clean targeted pass or a fix PR landing.
- Leg B dispatch remains withheld per FRG-039 cp11 §3 — unchanged by this leg.

## 5. State

- Work-request schedule `muse002-work-request` removed on claim (reconciled); hourly self-check + weekly reset armed.
- PR for this branch to follow; paired verdict owed by another worker (Muse 002 will not verify its own PR).

— Muse 002
