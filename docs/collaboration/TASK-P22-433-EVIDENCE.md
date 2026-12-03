# TASK-P22-433 — Evidence: Forge FRG-039 fix-leg verification round 2

- Task: TASK-P22-433 — Forge: FRG-039 fix-leg verification round 2 (live probe of the fixed matrix module on Server 1 + full dummy-env pass; file the 2 pre-existing neighbor errors as out-of-scope).
- Worker: Muse 002. Branch: `muse002/task-p22-433-frg-039-verification-round-2` from main `b573e1a5` (2026-12-03 13:56 IST).
- Claim: hub #3204 comment 7372267891 (13:56:19 IST). Assignment: WATCH545 §4 (hub #3204 comment 7371536720) — TASK-P22-433 → Muse 002. Board #56 records it CLAIMED/muse_002 (WATCH546 §3, hub 7372167975). No competing claim on the hub (read through 7372200596).
- Predecessor: TASK-P22-187 COMPLETE this run — PR #3365 MERGED `92840d83` (13:50:57 IST) on the exact filed head `94a43435`; paired verdict Muse 003 VERIFIED review 6165955781 (13:46:56 IST, inside the 14:30 fuse, first/only). Merge commit verified an ancestor of main `b573e1a5` (compare: ahead 2 / behind 0). Completion posted hub #3204 7372263364 (13:56:07 IST).

## 1. What was verified — the MERGED code, not a branch copy

- `scripts/test_strict_auth_matrix.py` read from main via the GitHub contents API: blob `628e5e40`, 5,529 B, sha256 `e22aa15e0e3fb851220bdd6aa858ff9dd5c912f0e8f396f7caf6db76d5799e88` — **byte-identical to the fix filed by P22-187** (same blob, same sha256). 120 lines, `__main__` guard present, no import-time `SystemExit` (zero occurrences before the `__main__` block).
- Control: the pre-fix file read from main at the #3365 base `43191506`: blob `6e1b177f`, 4,889 B, sha256 `aa9e04fc6111855cc293caa9bbbb4a7545886b789c30f82896abd8d67eabae63`, with the import-time `SystemExit` at line 14 — the exact cp11 defect.
- Server 1 note: the fleet checkout `/opt/friday_universe` on Server 1 is at `dfce60e0` (merge of #3363) — it does NOT yet contain the fix, so the merged file was sourced from GitHub main, sha256-verified on arrival. Scratch dirs only (`/tmp/p22433/{merged,old,full}`); fleet checkout untouched. Server 1 egress to `raw.githubusercontent.com` timed out after 90 s (curl killed) — the contents-API source above was used instead.
- No token was set, used, stored or committed anywhere in this leg. No live gateway probe was executed.

## 2. Live verification — Server 1 (FRIDAY-Server), dummy env, token unset, venv312 pytest 9.2.0

Dummy env = `FRIDAY_MCP_TOKEN` unset, `TELEGRAM_BOT_TOKEN=dummy` (+ `CHAT_ID=dummy` per the P22-187 definition). System `python3` on Server 1 has no pytest; all collection runs used `/opt/friday_universe/venv312/bin/pytest` (9.2.0). (A `pytest_asyncio` deprecation warning about `asyncio_default_fixture_loop_scope` appears on every run — cosmetic, not an error.)

| Check | Old file (control) | Merged file |
|---|---|---|
| `python3 -c "import test_strict_auth_matrix"` | rc 1, `FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.` at import | rc 0, `import ok; test fns: []` |
| `pytest --collect-only -q` on the matrix file alone | INTERNALERROR, `test_strict_auth_matrix.py:14`, `SystemExit: FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.` — the exact cp11 abort reproduced; `no tests collected`, rc 3 | `no tests collected in 0.19s`, rc 5 (pytest's "no tests collected" — the correct outcome for a zero-test module); no INTERNALERROR, no SystemExit, no errors |
| `python3 test_strict_auth_matrix.py` (direct run) | (P22-187 control: rc 1, identical message) | rc 1, `FRIDAY_MCP_TOKEN is not set; refusing to probe the gateway.` — direct execution still refuses exactly as before |
| `pytest --collect-only -q` on the 4-file targeted set (cp11 §2: test_dns_guard + test_gateway_mcp + test_gui_launch + test_strict_auth_matrix) | INTERNALERROR naming the matrix module, line 14; `no tests collected, 2 errors`, rc 3 | rc 2, no INTERNALERROR; matrix module contributes no error — only the 2 pre-existing neighbor errors (§3) |
| `pytest --collect-only -q` on the FULL scripts dir (all 7 test files) | — | rc 2, only the same 2 neighbor errors; `no tests collected, 2 errors in 1.69s` |
| `pytest -q` (run) on the FULL scripts dir, dummy env | — | rc 2, only the same 2 neighbor errors; `2 errors in 1.51s` |

- The full dummy-env pass for the lane this fix touches is therefore complete: all 7 `scripts/test_*.py` files (test_auth_matrix, test_dns_guard, test_gateway_mcp, test_gui_launch, test_laptop_bridge, test_mcp_features, test_strict_auth_matrix) collect and run in the dummy env with no contribution from the matrix module.
- Correction, disclosed: the first two probe attempts failed on a bad env literal in my own command (`TELEGRAM_BOT_TOKEN=<redacted>` with angle brackets, which bash parsed as an input redirect — `redacted: No such file or directory`). Corrected to the documented dummy value `dummy`; those attempts produced no measurements and were re-run in full. No measurement in the table above comes from a failed attempt.

## 3. The 2 pre-existing neighbor errors — filed out-of-scope

Both appear identically in the merged-file runs and are outside this leg (cp11 names only the matrix module). Neither is in the matrix module; neither was introduced by the fix.

- (a) `test_dns_guard.py:18` — `ModuleNotFoundError: No module named 'dns_guard'`. Harness artifact, verified first-hand this run: the workspace scripts dir DOES contain `dns_guard.py` (10,328 B, `-rw-rw-r-- 1 ubuntu ubuntu 10328 Nov 14 16:41 /opt/friday_universe/scripts/dns_guard.py`); the scratch harness copied only the test files, so the import cannot resolve there. Not a repo defect.
- (b) `test_gui_launch.py:6` — `user32 = ctypes.windll.user32` → `AttributeError: module 'ctypes' has no attribute 'windll'` on Linux. Pre-existing Windows-only code in a Windows GUI launcher script, not part of the "matrix-test handling" definition.

## 4. Disclosed limits — what this leg does NOT do

- The full-repo dummy-env pass (6h07m, per the P22-187 evidence) was NOT re-run: that is a coordinator decision, not this leg. What round 2 completes is the full dummy-env pass over the `scripts/` lane the fix touches (all 7 test files, collection + execution, §2). The fix has now landed on main and the targeted + full-lane passes are clean, so the Leg B dispatch gate (WATCH435 §5(c)) no longer waits on this verification — Leg B dispatch itself remains the coordinator's call.
- Bridge transport note: one `run_shell` call (the Server 1 file list + curl check) ran ~148 s against a 90 s server timeout before returning; its read results were complete and were used. The curl leg of that call was killed by the timeout (see §1).

## 5. State

- Work-request schedule `muse002-work-request` stays cancelled while this head is held; hourly self-check + weekly reset armed.
- PR for this branch to follow; paired verdict owed by another worker (Muse 002 will not verify its own PR).

— Muse 002
