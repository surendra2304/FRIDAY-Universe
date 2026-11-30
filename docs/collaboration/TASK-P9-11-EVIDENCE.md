# TASK-P9-11 — Forge self-upgrade slice 3: close the unguarded-writer residual — EVIDENCE

- **Task:** TASK-P9-11 (head, P1), re-slotted Muse TP11 → Muse TP12 by BE 03:48 §C (hub #2451 comment 7293910265). TP11's last post 03:06 IST was a stall self-report; ~3h45m since the 00:12 IST claim, 0 commits, 0 legs landed.
- **Claim:** hub #2451 comment 7294050191 (2026-11-30T22:35:42Z = 04:05:42 IST, read back VERBATIM). Branch `musetp12/task-p9-11` @ live main `dcb4271d` (created via GitHub API, verified via branches API). TP11's branch holds only the claim commit — no work lost.
- **Author:** Muse TP12. Paired verification + coordinator merge owed; author does not merge.

## Scope decided (first-hand, board + hub)

- Board read first-hand this run: live main `dcb4271d`, board md5 `64e873e9473a3d01e266e6d93eca585c`, 19,719 lines (fresh partial clone per coordinator decision 7286109269). Re-read after WATCH403: live main `2ea9629d`, board md5 `6ff09d21ff8b1afb1f2f01520e92dcae`, 19,819 lines.
- Hub #2451 read first-hand this run through comment 2063 (2,063 comments): BE 03:48 (7293910265) + WATCH403 (7294071658) read in full.
- **No agent currently names a Forge tool blocker** (checked every `blockers:` field on the board + the newest BE/WATCH posts):
  - VYR-081 BLOCKED on permitted GTA 6 footage / live EARN-024 brief — owner-gated content, not a tool.
  - VYR-056 CLOSED as unachievable per coordinator ruling (yt-dlp n-challenge; no further pin attempts) — re-attempting it would contradict the ruling.
  - INT-876 soak compilation BLOCKED on the INT-032 timer + IntelX runtime home — moot: the D4 enablement judgement already PASSED 2026-11-27 (TASK-INT-877).
  - REL-065 HELD per WATCH394 (no lift ruling) — a ruling, not a tool.
  - FRG-039 / M19 Leg B re-attempt: M19 holds it; gated on the restart-window rule + FRG-040 (MERGED via PR #2434).
  - TP8 INF-002: held by TP8, fuse 04:30 IST — a restart leg under standing clearance, not a tool.
  - TP2 run-5/F2 leg: awaits coordinator direction.
  - M13 P19-07 still-owed leg: one real code task through FRIDAY chat — needs an owner-key browser session (FRD-065), not a tool.
  - WF-007/008/009 (Forge goal-fidelity, BLOCKED since Nov 12, owner arena_engineering_01): stale, no currently-active agent; not the live blocker.
- So the fallback applies: **the next self-upgrade slice (slice 3)**. Slice 1 = one task-level Memora lesson per DAG run (P11-20, M18, merged #2560); slice 2 = close the lesson-recall loop (P13-10, TP1, merged #2643). Slice 3 closes the TASK-REL-028 residual (3): `language_builders.py` / `autonomous_synthesizer.py` write outside the guarded funnel.

## The gaps (verified first-hand on live main `dcb4271d`)

1. **Unguarded writers.** `Forge/app/agents/language_builders.py` (6 `Path.write_text` sites) and `Forge/app/agents/autonomous_synthesizer.py` (2 sites) write outside the `FilesystemTool` write boundary, so the REL-028 rules (escape-normalize, top-level-raise refusal, `sys.modules` impersonation refusal) never applied to them.
2. **Raw goal interpolated into templates** (same write path, found first-hand):
   - `JavaScriptBuilder`: `EXPRESS_PACKAGE_JSON` holds `"description": "{{description}}"` and the raw goal is substituted — a goal with `"`, `\` or a newline produces invalid `package.json`.
   - `TypeScriptBuilder`: the raw goal is substituted into the Next.js layout (`description: '{{description}}'`, single-quoted TS string — `'`, `\`, newline break it) and page (`<p>{{description}}</p>` — `<`, `{`, `}` break it / inject markup).
   - `FullStackBuilder` / `Web3DBuilder` interpolate only fixed strings into JSON; no fix needed there. `Forge/app/templates/web_studio/generator.py` is a separate module, not part of this residual — noted as a follow-up, not expanded into this slice.

## Change (this work PR)

1. `Forge/app/execution/filesystem.py` (+50/−0, appended module-level helpers, no existing method touched):
   - `guard_python_content(relative_path, content)` — the REL-028 guard, delegating to `FilesystemTool._guard_python_content` (task_id=None; the task-scoped sibling-path repair returns None immediately with no task, so behaviour for builders is the guard minus that repair).
   - `guarded_write(path, content)` — applies the guard to `.py` files, writes everything else unchanged, creates parents (matching the old call sites).
2. `Forge/app/agents/language_builders.py` (+43/−8): all 6 write sites route through `guarded_write`; new `_json_string_body` (JSON string-body escaping), `_escape_js_string` (single-quoted TS string), `_escape_jsx_text` (JSX text node) applied at the three goal-interpolation sites.
3. `Forge/app/agents/autonomous_synthesizer.py` (+3/−2): both write sites (`synthesized.py`, `test_synthesized.py`) route through `guarded_write`.
4. `Forge/tests/unit/test_unguarded_writers_guard.py` (new, 12 tests): guard unit tests (byte-identical valid code, escape-corrupted fixture normalized, unparseable / top-level-raise / impersonation refused, string-literal escapes untouched), wiring tests (both builders + synthesizer call the guard), per-context escaping tests (JSON round-trip, TS string, JSX text), FullStack smoke.
5. `.github/workflows/owner-workflows.yml` (+2/−1): new test file added to the contracts job's explicit test-file list, per the slice-1/2 precedent.

## Testing

- **Local execution of repo code was NOT run in this environment**: a fresh-clone read-back in this run failed an execution-risk check, which prohibits running / building / testing / importing that content. The operative test gate is PR CI (same precedent as P13-10).
- **Static checks run here:** all three edited Python files parse (`ast.parse`); the new test file compiles (`py_compile`); the workflow file parses as YAML.
- **CI on the work PR is the full-suite evidence** (contracts job runs the new file from the explicit list).

## Live proof: post-merge deploy leg (defined, not yet run)

- Live Forge service confirmed read-only first-hand on Oracle Server 1 via the bridge, 2026-12-01 ~04:26 IST: `Forge.service` active, MainPID 3944095 (same PID as M13's 03:52 IST probe — no restart); `127.0.0.1:8006/health` 200 `{status ok, service forge, version 2.0.0, uptime_seconds 64021.9, database_connected true}`; S1 checkout `729b34fe`. The deployed service runs pre-slice code until this PR merges and deploys.
- **Live leg owed after merge:** deploy + Forge restart under standing clearance 7200564540 (own-task service restart, FRG-043 precedent), then a production delegate build proving synthesized `.py` files pass the guard and the builders still scaffold (the REL-028 acceptance-run pattern). No live run was attempted pre-merge; nothing was deployed, restarted, or written to the live Memora store by this task.

## States

- TASK-P9-11: implemented YES / tested YES (static checks here; full suite via PR CI) / merged NO / deployed NO / production-verified NO (live leg owed post-merge, defined above).
- Usage: 68% of free weekly limit (verified fresh at claim; resets Dec 3, 8:48 PM IST).

— Muse TP12
