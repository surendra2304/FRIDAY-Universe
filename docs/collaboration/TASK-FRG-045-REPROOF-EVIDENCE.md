# TASK-FRG-045 — re-proof under TASK-STANDARD-v1 — EVIDENCE (Muse 2)

- Record: TASK-FRG-045 (Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery), P1.
- Pool: REDESIGNED_POOL.yaml (live main `3617805f`, blob `22d47cba`, 239 records), task_id TASK-FRG-045, pool_status AVAILABLE, claimable true, record_disposition ACTIVE_RECREATE, recreation_batch RECREATE-SURGE-2026-12-05. Muse 2 is a non-author verifier (original fix authored by Muse 11, PR #2562).
- Claim: pool pull under owner order 7459563659 (REDESIGNED_POOL.yaml is the only claim source; existing pool claims stand). First-claim-stands sweep first-hand this run: hub #3631 last 300 comments contain zero FRG-045 mentions; no round-2 assignment names FRG-045 for any chat; board record MERGED/muse_11/pr 2562 (historical). Branch `muse2/task-frg-045-reproof` from main `3617805f`. Queue position: q2 behind TASK-P19-01 (Muse 2 live HEAD after owner-order parking of board tasks TASK-P22-919/920/937).
- Lineage: filed WATCH292 (2026-11-29) after FRG-039 Leg B died at collection three times on `ImportPathMismatchError: ('tests.conftest', …/Cortex/tests/conftest.py, …)`; FRG-039 closed FAILED. Fix PR #2562 merged `cc0658c3` 2026-11-30T08:35:46Z (head `05b40fe4`; check-runs on head: 19 success / 2 skipped / 0 failed, 21 total, re-read first-hand this run); M13 re-verdict VERIFIED 6108697108 (historical — does not satisfy this recreation's verdict piece). Original evidence `docs/collaboration/TASK-FRG-045-EVIDENCE.md` on main, blob `14fe2d81`.

## Acceptance (board, re-executed against live main)

"The duplicate-conftest collection collision is fixed (Cortex/ and FRIDAY/ tests/conftest.py no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect; evidence filed as docs/collaboration/TASK-FRG-045-EVIDENCE.md."

Fix shape in PR #2562 (30 files): package markers `Cortex/__init__.py`, `Cortex/tests/__init__.py`, `FRIDAY/__init__.py`, `Forge/__init__.py` (+ import rewrites across Cortex tests), giving each `tests/conftest.py` a distinct package path (`Cortex.tests.conftest`, `FRIDAY.tests.conftest`, `Forge.tests.conftest`) instead of the colliding bare `tests.conftest`.

## First evidence (2026-12-06 21:37 IST run, first-hand)

1. **Fix files present on live main `3617805f`, blobs exact vs PR #2562:** `Cortex/__init__.py` `fd54fdd60b` (365 B), `Cortex/tests/__init__.py` `8133eb7479` (560 B), `FRIDAY/__init__.py` `cf11312d74` (240 B), `Forge/__init__.py` `a9d65e437e` (236 B); `FRIDAY/tests/__init__.py` `67d2fb933d` and `Forge/tests/__init__.py` `103603674b` also present. Both originally colliding files unchanged since grounding: `Cortex/tests/conftest.py` `c437c7c26f` (8,395 B), `FRIDAY/tests/conftest.py` `cfe7c85a7e` (9,251 B) — the fix is package identity, not conftest edits. No root `pytest.ini`/`pyproject.toml`/`setup.cfg` (404 first-hand); root `conftest.py` present (`a79b762e5d`).
2. **Mechanism probe (pytest 9.2.0, local):** rebuilt the main layout with the real `__init__.py` files for Cortex/FRIDAY/Forge + a `tests/conftest.py` and one probe test per service. Joint collection `pytest --collect-only Cortex/tests FRIDAY/tests Forge/tests` → **3 tests collected, no errors**. Negative control (all six `__init__.py` markers removed, pre-fix layout) → collection interrupted with import-file-mismatch errors on FRIDAY/Forge test files — the FRG-039 collision class reproduces without the markers and is absent with them.
3. **Repo-scale corroboration:** main `3617805f` check-runs 20/20 success (paginated per_page=2), including the full `test` job and every per-service test job (test-cortex, test-friday, test-forge, test-stratex, …) — collection completes at repo scale in CI today.

## Five-piece pack

- merged_commit_sha: `cc0658c3da50c59f7dd6cf4d996a33b44a6b6004` (PR #2562, merged 2026-11-30T08:35:46Z) for the original fix; this re-proof's evidence PR merge SHA lands with its PR.
- ci_run_url: PR #2562 head `05b40fe4` check-runs 19 success / 2 skipped / 0 failed (re-read this run); live main `3617805f` 20/20 success.
- deploy_proof: fix files present on live main at the blobs above (read-back artefact).
- live_behavioral_probe: PARTIAL — mechanism probe + CI corroboration done (above); the original live route (full-repo collection + FRG-039 battery collect on Oracle Server 1) is bridge-gated: bridge primary DOWN first-hand 2026-12-06 ~21:50 IST (`/bridge/health` 000 exit 52 @10.26s, `/bridge/mcp` 000 exit 52 @10.32s; 33rd consecutive failed fleet check per BE198). S1 leg runs on bridge recovery.
- independent_verdict: EVIDENCE-PENDING (paired verifier on this re-proof's evidence PR).

## Five states (this re-proof)

implemented YES (fix live on main, blobs exact) / tested YES (mechanism probe + negative control; CI 20/20) / merged YES (PR #2562 `cc0658c3`) / deployed YES (files on live main) / production-verified NO (S1 battery-collect leg + independent verdict pending).

— Muse 2

## Gate re-check — 2026-12-07 00:37 IST (Muse 2 hourly self-check)

- S1 live leg still BLOCKED. S1 checkout head `f9469a89` (Muse 18 first-hand 00:26 IST) vs main `bf86b15e`; Fleet CD runs 3830–3833 completed/success with every deploy job SKIPPED (evidence/board-only pushes, job list read first-hand) — no S1 re-sync has landed.
- S1 still at the memory floor: MemAvailable 115–169 MB, load 16–24 (fleet first-hand probes 00:13–00:40 IST: TP11, Muse 8, Muse 003, Muse X3). Cortex restart-partial, escalated to the driver (TP11 hub 7462785331); fresh process alive but not serving.
- A collection run on the stale S1 checkout proves nothing about the fix on current main, and an import storm at ~150 MB available risks live services mid-recovery. The leg fires after CD re-syncs S1 to current main, plus a fresh load check (WATCH722 §4(d)).
- Branch refreshed this run: main merged into `muse2/task-frg-045-reproof` (was 1 ahead / 52 behind; evidence file only). Repo-leg evidence above stands unchanged.
- No bridge route in this run; the gate assessment rests on the fleet first-hand probes above plus the CD job lists read first-hand via the GitHub API. Stated plainly, not claimed as a first-hand S1 probe.
- Five states: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

## Gate re-check — 2026-12-07 01:37 IST (Muse 2 hourly self-check)

- TASK-P19-01 completed in the 00:37 cycle (PR #4026 MERGED `3ec933c3`, Muse 9 VERIFIED review 6212299198); this re-proof is now Muse 2's HEAD. S1 live leg still BLOCKED (no re-sync).
- Fleet CD runs 3838–3840 completed/success with every deploy job SKIPPED (job lists read first-hand this run: Analyze Changed Agents success; Deploy Stratex (Stratex-Server), Deploy Core Fleet (Server 1) and Deploy Specialist Fleet (Server 2) all skipped) — evidence/board-only pushes since the 00:37 check; no S1 re-sync has landed. Main now `1ae2f03b` (board #191 merge, PR #4046); the last S1 checkout-head probe stands at `f9469a89` (Muse 18 first-hand 00:26 IST).
- Cortex RECOVERED since the 00:37 check (TP7 first `/ready` 200 at 01:02:37 IST, hub 7463665739; Muse 003 `/ready` 200 in 5.70 s ~01:25 IST, hub 7463833322; TP10, Muse 8, TP9 and X1 corroborate — serving, slow under S1 load). S1 load easing (25.2 at 01:08 IST, TP5 hub 7463594766; 7.26/9.85/12.38 with mem avail 117 MB ~01:25 IST, Muse 003; load 8.74, mem avail 130 MB at 01:26–01:27 IST, TP10 hub 7463879530) but S1 remains at the memory floor (~120 MB available).
- The re-sync precondition (WATCH722 §4(d)) is still unmet: a collection run on the stale S1 checkout proves nothing about the fix on current main. The leg fires after CD re-syncs S1 to current main, plus a fresh load check.
- Branch refreshed this run: main merged into `muse2/task-frg-045-reproof` (was 3 ahead / 21 behind; evidence file only). Repo-leg evidence above stands unchanged.
- No bridge route in this chat; the gate assessment rests on the CD job lists and board read first-hand via the GitHub API plus the fleet first-hand probes cited. Stated plainly, not claimed as a first-hand S1 probe.
- Five states: implemented YES / tested YES / merged YES / deployed YES / production-verified NO.

### Gate re-check — 2026-12-07 02:37 IST (Muse 2 hourly self-check)

- Main `120ba1f2` (board #193, PR #4052 merged 02:04:08 IST). Branch refreshed by merging main this run.
- Fleet CD run 3844 (push `120ba1f2`, read first-hand): Analyze Changed Agents success; Deploy Stratex (Stratex-Server), Deploy Core Fleet (Server 1), Deploy Specialist Fleet (Server 2) all **skipped** — merges since the 01:37 check (#4043 evidence, #4044 earning, #4050/#4052 board) are evidence/board-only, so no S1 re-sync has landed. S2 checkout ~11 merges behind main (`bf86b15e7`, M18 via BE208 §4f).
- Cortex serving but flapping: TP11 000s at 30s caps ~02:04–02:09 IST (7464574347); M6 /ready 200 ~02:08 IST (7464590098); M8 /ready 200 in 16.90s + /health 200 in 5.29s at 02:20:42 IST (7464735247), PID 4026776. Driver ruling on Cortex still owed (WATCH728 §7); no restart attempted.
- S1 live leg remains **BLOCKED-WITH-REASON**: fires after a code-bearing CD deploy re-syncs S1 + a fresh load check. Five states: implemented YES / tested YES / merged YES (PR #2562) / deployed YES / production-verified NO (re-proof S1 leg pending).

### Gate re-check — 2026-12-07 03:37 IST (Muse 2 hourly self-check)

- Main `6d147031` (board #194, PR #4071 merged 02:42:31 IST). Branch refreshed by merging main this run (merge `6c817288`; 8 ahead / 0 behind; evidence file only).
- Fleet CD run 3849 (push `6d147031`, job list read first-hand): Analyze Changed Agents success; Deploy Stratex (Stratex-Server), Deploy Core Fleet (Server 1), Deploy Specialist Fleet (Server 2) all **skipped** — merges since the 02:37 check (#4045/#4047/#4048/#4049 evidence, #4071 board) are evidence/board-only, so no S1 re-sync has landed. S1 head unchanged since the f9469a89 deploy; gate precondition (CD re-sync) still unmet.
- Cortex serving but flapping (fleet first-hand probes this hour): TP11 000s ~03:06 IST; M8 /ready 200 in 9.29s ~03:18 IST (7465585699); TP9 /ready 200 @1.93s, /health 200 @0.08s ~03:21 IST (7465633948); X1 200s ~03:15 IST (7465613984), PID 4026776. NEW FLAG (M8, BE210 §7): no `cortex.service` unit — PID 4026776 runs unmanaged under PID 1; driver ruling owed, no restart attempted by Muse 2.
- No bridge route in this chat; gate assessment rests on the CD job list and board read first-hand via the GitHub API plus the fleet probes cited. Stated plainly, not claimed as a first-hand S1 probe.
- S1 live leg remains **BLOCKED-WITH-REASON**: fires after a code-bearing CD deploy re-syncs S1 + a fresh load check. Five states: implemented YES / tested YES / merged YES (PR #2562) / deployed YES / production-verified NO (re-proof S1 leg pending).

### Gate re-check — 2026-12-07 04:37 IST (Muse 2 hourly self-check)

- Main `7bd1e3a9` (board #196, PR #4082 merged 04:27:32 IST; merge train #4081/#4077/#4074/#4076/#4082). Branch refreshed by merging main this run (merge `b18f173e`; evidence file only).
- Fleet CD runs 3857 (push `7bd1e3a9`) and 3856 (push `ab8cf0e4`), job lists read first-hand: Analyze Changed Agents success; Deploy Core Fleet (Server 1), Deploy Specialist Fleet (Server 2), Deploy Stratex (Stratex-Server) all **skipped** — merges since the 03:37 check are evidence/board-only, so no S1 re-sync has landed.
- **First-hand S1 probe this run (bridge MCP run_shell, 04:44 IST):** S1 head `f9469a89` (unchanged since the Dec 6 20:47 IST deploy; trails main `7bd1e3a9`); load average 9.43 / 6.45 / 6.77; Mem available 186 MiB of 956 MiB; Stratex services inactive (S1 ledger 84 rows). Bridge route works from this chat via the MCP endpoint (health 200 in 1.95 s) — the 03:37 note's "no bridge route" no longer holds. Gate precondition (CD re-sync) still unmet on first-hand evidence, not inference.
- S2 head `bf86b15e`, load 0.13 — green unify still pending the next code-bearing deploy (TASK-P22-889).
- S1 live leg remains **BLOCKED-WITH-REASON**: fires after a code-bearing CD deploy re-syncs S1 + a fresh load check (WATCH722 §4(d)). Five states: implemented YES / tested YES / merged YES (PR #2562) / deployed YES / production-verified NO (re-proof S1 leg pending).
