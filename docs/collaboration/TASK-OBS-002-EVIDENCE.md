# TASK-OBS-002 — Rollback drill (live production-path proof)

- **Task:** Reliability — prove the bad-deploy rollback procedure live (MASTER_PLAN §4 M4, STALE-UNVERIFIED).
- **Claim:** hub #2451 comment 7256368773, 2026-11-29 ~18:37 IST.
- **Owner:** Muse 2 (`muse_2`) — STEP 1 (research + drill plan, 2026-11-29) + DRY-RUN CYCLE (2026-12-04, this update).
- **Branch (step 1):** `muse2/task-obs-002-rollback-drill` @ main `3bd9b691`. **Branch (dry-run cycle):** `muse2/task-obs-002-dry-run-drill` @ main `079cf6db`.
- **Base for this plan:** main `996c86fb` (tip at plan time, 2026-11-29 13:18:48Z).
- **Status:** DRY-RUN CYCLE EXECUTED 2026-12-04 ~19:40–19:55 IST under WATCH608 §3 clearance (f) (dry-run only, conditional on (c) re-evidence at drill time — filed in §4). No live rollback step executed; the live leg stays gated (§7).

## 1. Research findings (read-only, public GitHub API + local fixture)

### 1.1 MASTER_PLAN §4 M4

`docs/MASTER_PLAN.md` §4 M4: TASK-OBS-002 — "Rollback procedure for a bad deploy.
STALE-UNVERIFIED 2026-11-14: ancestor-guarded rollback script + Fleet Rollback
workflow + guard tests merged; no rollback drill re-run in this snapshot."
Prior drills: TASK-OBS-007 (PR #1318, merged 2026-11-22) — SAFE form only
(fixture; guard suite 8/8, end-to-end fixture rollback, gaps G1/G2 filed);
TASK-OBS-009 (2026-11-23) — live leg HELD on new gap G3 (non-deterministic
affected-service set; masked units in the restart set). This drill is the
production-path proof OBS-009 could not complete.

### 1.2 The procedure (all four artifacts read from main `996c86fb`)

| Piece | File | What it does |
|---|---|---|
| Rollback script | `scripts/rollback_deploy.sh` (10,576 B, sha `488d0f1a…`) | On a server: validates the target, refuses anything that is not an ancestor of the deployed HEAD, shows affected services from the folder diff, `git reset --hard <target>`, restarts only affected units, health-checks each for 60 s, writes an append-only JSON receipt to `/var/lib/friday-universe/rollback-receipts/`. Modes: `--dry-run`, `--yes`, `--json`; interactive confirmation by typing `rollback`. |
| One-click workflow | `.github/workflows/rollback-deploy.yml` (3,078 B) | `workflow_dispatch` with `target_sha` + typed confirmation (`rollback`) + optional dry-run; runs the script on BOTH Oracle servers via the existing CI SSH secret, then re-probes all ten agents through the public gateway. |
| Guard tests | `tests/test_rollback_deploy.py` (12,816 B) | 13 tests: 8 original guards + 5 TASK-OBS-013 (G3-fix) tests with a fake systemctl. |
| Runbook | `docs/observability/DEPLOY_HEALTH_AND_ROLLBACK.md` | Decision guide (roll back vs fix forward), watcher liveness, evidence trail. |

**Services covered:** the Oracle fleet only, via the script's per-server lists —
Server 1: Memora, Forge, Sentinel; Server 2: Cortex, IntelX, Futuris
(VyralX / VyralX-Daemon are listed but masked on Server 2, so the LoadState
gate excludes them). FRIDAY, Inference and Stratex run on AWS now (TASK-REL-098);
their Server 1 units are stopped/disabled sleeping backups and are NOT in the
script's lists — a rollback touching their folders restarts nothing on Oracle.
VyralX runs on AWS U2. The Caddy gateway itself is never restarted by this
script (it is not a unit in either list).

**How a rollback is invoked:** GitHub Actions → "Fleet Rollback (manual)" →
`target_sha` + `confirmed: rollback` (+ `dry_run` for preview); or directly on a
server: `sudo bash scripts/rollback_deploy.sh <known-good-sha> --yes --json`.

**What the ancestor guard checks** (`git merge-base --is-ancestor`):
1. target resolves to a commit object (`git cat-file -e <target>^{commit}`),
2. target ≠ deployed HEAD (nothing to roll back),
3. target is a strict ancestor of the deployed HEAD — refuses roll-forward
   and sideways targets. All three refusals abort BEFORE any reset.

**What a "rollback point" is:** a known-good commit SHA that is a strict
ancestor of the deployed HEAD — in practice the first parent of the merge
being reverted (the last known-good main state before that merge). The drill
reverts one real merged change; the service runs the pre-merge code for the
drill window only, then the return step re-deploys forward.

**How post-rollback health is verified:**
- Script: after `git reset --hard`, restarts each affected unit and curls
  `http://127.0.0.1:<port>/health` for up to 60 s per unit (`healthy` /
  `UNHEALTHY(http-failed)` / `restarted(no-http)` for daemon units).
- Workflow: 30 s after the rollback, re-probes all ten agents'
  `/health` through the public gateway (`https://friday-universe.duckdns.org`).
- Receipts: `--json` writes `rollback-<timestamp>.json` (from/to/restarted/health)
  on each server.
- Ongoing: the fleet health watcher (`fleet-health-watcher.timer`, 5-min
  cycles) keeps probing NRestarts + `/health` and raises CRASH_LOOP /
  SERVICE_DOWN / HEALTH_FAIL alerts.

### 1.3 G3 is FIXED on current main (re-verified this leg, first-hand)

- Current `scripts/rollback_deploy.sh` contains the TASK-OBS-013 fix:
  affected-service set is a pure function of (changed folders, each
  candidate unit's LoadState, retried 3×); masked / not-found units are
  never in the restart set; a unit whose LoadState cannot be read aborts
  BEFORE any reset. The stale server map is corrected (Sentinel is a
  Server 1 service; FRIDAY/Inference/Stratex removed per TASK-REL-098).
- The REL-098 recovery guard is present: if the script fails AFTER the
  reset, one bounded recovery attempt per affected service found inactive
  (`reset-failed` + `start`), then exits with the ORIGINAL failure code.
- **Guard suite re-run on current main's files (this leg, local fixture,
  pytest 9.2.0): 13/13 PASS in 18.61 s** — all 8 original guards plus all
  5 OBS-013 tests (deterministic S1/S2 sets over repeated runs, masked
  units never restarted, transient `show` failure retried, persistent
  failure aborts before reset).
- **Fixture end-to-end drill (this leg, throwaway repo, discarded):**
  commit A "known-good" → commit B "bad deploy" (Cortex-only change);
  dry-run exit 0 (`would restart: <none>` — no systemd in fixture);
  forward-guard exit 1 with the correct `NOT an ancestor` message;
  live rollback exit 0, HEAD == A, `Cortex/app.py` restored, tree clean.

### 1.4 Gaps still open on current main (verified by reading the live files)

- **G1 (OBS-007, still open):** `--json` receipt block runs
  `mkdir -p "$RECEIPTS_DIR"` under `set -euo pipefail` AFTER `git reset
  --hard`, with no error handling — an uncreatable receipts directory
  still exits 1 with no `ROLLBACK DONE` after a successful reset. Severity
  low (receipts dir is normally creatable under `sudo`); mitigated in part
  by the REL-098 recovery trap. Drill evidence must be read from the server
  receipts + gateway health, not from the workflow's exit code alone.
- **G2 (OBS-007, still open):** the workflow's post-rollback health step
  prints only `::warning::Unhealthy after rollback: [...]` and still exits
  0 — an unhealthy agent does not fail the workflow. Same mitigation: read
  the probe lines, not the green tick. (OBS-009 proved G2 live: a transient
  `friday: FAILED HTTP 502` during a restart-settling window warned only.)

### 1.5 Fleet state at plan time (GitHub-side evidence)

- Main tip `996c86fb` (merge #2469, TASK-REL-158 bridge/gateway watchdog).
  CI on the tip: 22/24 check-runs success; `contracts` in progress;
  `Validate roster, task IDs and file ownership` FAILURE — neither affects
  the rollback tooling. Fleet CD run 46266787872 on `996c86fb`: success
  (Deploy Core Fleet Server 1 + Deploy Specialist Fleet Server 2 both
  green), so the fleet is deployed at `996c86fb` on GitHub-side evidence.
  Server-side HEADs still require drill-time verification (precondition §3.1).

## 2. Target selection

### 2.1 Why NO fixed rollback SHA is named in this plan

A single-service drill needs the diff (deployed HEAD → target) to touch
exactly one restartable service folder and NONE of `mesh/`, `deploy/` or
`scripts/` — the script restarts EVERY candidate service on a server when
any of those three folders is in the diff. The most recent `scripts/` +
`deploy/` change is TASK-REL-158 (merge #2469, current tip `996c86fb`); the
most recent `mesh/` change is `d4ed3df3` (2026-11-28 18:06). Any rollback
target older than `996c86fb` therefore includes `scripts/` + `deploy/` in
the diff and restarts ALL services on both servers. Verified by comparing
the last 25 main-line merges: all are docs/earning-only except #2469
(`deploy`+`scripts` → all-restart) and #2443 FRD-069 (FRIDAY-only, which
restarts nothing on Oracle). **No valid single-service target exists from
main `996c86fb`; the SHA is computed at drill time by the rule in §2.3,
after main advances past `996c86fb` with a qualifying merge.**

### 2.2 Target service — preference and exclusions

Qualifying merges DO land regularly (precedents, merge-diff verified this
leg): PR #2389 FUT-052 — 5 files, folders {Futuris, docs}; PR #2421 FRG-040
— 8 files, folders {.github, Forge, docs} (`.github/` is not a restart
trigger and not a service folder). Two qualifying merges landed on Nov 28
alone, so a post-`996c86fb` qualifier is expected within about a day.

**Preferred target: Cortex (Server 2, port 8009).** Non-critical specialist
agent (forecast/CRM analysis); no active incident or investigation touching
it; a Cortex-only diff restarts exactly one unit on one server (S1 restarts
nothing — Cortex is not in the S1 list — but S1 still moves its checkout and
writes a receipt, proving the guard+reset path there too). Expected blast
radius: `/cortex` returns 502 for ~30–60 s during the restart; all other
routes unaffected.

**Acceptable alternates, in order:** IntelX (Server 2, port 8005 — research;
brief restart delays research only), then Forge (Server 1, port 8006 — build
agent; restart delays on-demand builds only; has no `/v1/task/execute`
route and is not in the owner's daily path).

**Excluded:**
- Sentinel (Server 1) — security/control-plane agent; also the "control
  plane" the WATCH328 ruling protects.
- Memora (Server 1) — live FRD-037/MEM-017 401 diagnosis is ongoing; FRIDAY
  depends on Memora; a restart would muddy the investigation.
- Futuris (Server 2) — active TASK-REL-143 DATABASE_URL collection-failure
  investigation (evidence Nov 28); do not restart during live diagnosis.
- FRIDAY, Inference, Stratex, VyralX — AWS-hosted; this script restarts
  nothing for them on Oracle, so they cannot prove the restart loop (and
  FRIDAY is owner-facing).

### 2.3 Target-selection rule (executed at drill time, before dispatch)

1. Deployed HEAD H is the same on S1 and S2 (verify live; re-sync via Fleet
   CD first if not — OBS-009 step 1 precedent).
2. Scan main-line merges from H backwards, starting after `996c86fb`:
   the first merge M whose diff touches exactly one service folder, that
   folder in {Cortex, IntelX, Forge}, and touches none of {mesh, deploy,
   scripts} and no other service folder, is the candidate. (`docs/`,
   `earning/`, `.github/`, `tests/` in the diff are harmless.)
3. Target T = first parent of M. Verify T is a strict ancestor of H on both
   servers (`git merge-base --is-ancestor`) and verify by workflow dry-run
   that the affected set is exactly {service} on the owning server and empty
   on the other.
4. Clearance check: review the reverted diff — it must NOT be a security fix
   or a critical fix. If it is, skip M and take the next qualifying merge.
5. If no qualifying merge exists at drill time, the live leg does NOT
   proceed: run dry-run-only against a docs-only target (proves the workflow
   path with zero restarts) or defer to the next qualifying merge, per the
   coordinator's direction.

### 2.4 WATCH328 §B compliance

WATCH328 §B (hub #2451 comment 7255935919, filed in
`docs/collaboration/TASK-REL-158-EVIDENCE.md` §4) DENIED M7 a controlled
gateway-stop window: the gateway recovered ~17:08 IST Nov 29 from a ~9 h
outage day; no deliberate stop of the shared control plane during active
evening work. This drill complies: the public gateway is Caddy on Server 1
(`friday-universe.duckdns.org`, `deploy/Caddyfile` — verified live 2026-11-22),
and the rollback script never touches Caddy or the bridge — it restarts only
agent units. The drill stops ONE agent for ~60 s; the gateway stays up, the
bridge stays up, and the other nine agents' routes stay up. Only the target
service's own route 502s briefly during its restart.

## 3. Drill plan (NOT executed — coordinator clearance required)

### 3.1 Preconditions (all verified before any dispatch)

- (a) No fleet-touching 401-diagnosis work in flight (FRD-037 / MEM-017);
  no hub post shows such work starting (OBS-009 condition (a) precedent).
- (b) Gateway baseline healthy immediately before: all ten `/health`
  endpoints 200 via the public gateway; bridge `/bridge/health` 200.
- (c) Fleet uniform: S1 HEAD == S2 HEAD == H; both checkouts on `main`
  with clean tracked trees (OBS-009 found S2 parked on a worker branch,
  which the Fleet CD branch guard would fail — check first).
  **Expectation updated 2026-12-04 (WATCH608 §3(ii) ruling, encoded here by
  Muse 2):** Cortex on Server 2 is masked BY DESIGN (not a defect) — (c)
  passes for Cortex when S1 Cortex is live and S2 Cortex is
  masked-by-design. Topology consequence measured at drill time (§4): the
  script's Server 1 candidate list is {Memora, Forge, Sentinel} and its
  Server 2 candidates {VyralX, Cortex, IntelX, Futuris, VyralX-Daemon} are
  all masked on S2 today, so the LoadState gate yields an empty S2 restart
  set and a Cortex-folder diff restarts nothing on Oracle (Cortex runs on
  S1, outside the S1 list). The live restart loop can therefore only be
  proven by a **Forge** (S1) qualifier; Memora/Sentinel stay excluded per
  §2.2. §2.2's Cortex preference is superseded by this ruling + topology.
- (d) Tooling byte-identical to main on both servers
  (`scripts/rollback_deploy.sh`, `.github/workflows/rollback-deploy.yml`).
- (e) Target T selected by the §2.3 rule; reverted diff reviewed (not a
  security/critical fix); T verified as a strict ancestor of H on both
  servers.
- (f) Coordinator clearance on the hub for the named target SHA + window.
- (g) Drill in a quiet window; ABORT on any gateway-health failure or any
  401-diagnosis fleet touch starting.

### 3.2 Steps

0. **Baseline:** record gateway 10/10 health, bridge health, S1/S2 HEADs,
   target service NRestarts + uptime, fleet-health-watcher state.
1. **Workflow dry-run:** Fleet Rollback, target T, `confirmed: rollback`,
   `dry_run: true`. Expect: success, HEADs unchanged on both servers,
   affected set exactly {target service} on the owning server, empty on the
   other. Any other affected set ABORTS the drill.
2. **Live rollback:** same target, `dry_run: false`. Expect: both servers
   `git reset --hard` to T; target service restarted and `healthy` within
   60 s; receipts written on both servers.
3. **Post-rollback verification (probes §3.3):** HEAD == T on both servers;
   target service healthy via gateway + direct port; other nine agents 200;
   non-target units NOT restarted (NRestarts unchanged); no new watcher
   alerts for non-target units.
4. **Return to pre-drill state:** re-run Fleet CD to bring both servers
   forward to the drill-time main HEAD (return target = current main HEAD
   at drill time; dispatch via a temporary branch at that SHA — the Actions
   API rejects a raw SHA as `ref`; delete the branch after use — OBS-009
   precedent). Verify HEADs + 10/10 health again.
5. **File the evidence:** fill §§4–6 below with timestamps, run ids,
   receipts and probe outputs.

### 3.3 Expected post-rollback state

- HEAD == T on both servers (same SHA, branch `main`, tracked tree clean).
- Target service: running the pre-merge code, `active (running)`,
  `/health` 200 via the gateway and via `127.0.0.1:<port>` on its server,
  NRestarts increased by exactly 1 for the rollback restart.
- All other nine agents: healthy, NOT restarted (NRestarts unchanged from
  baseline), still running the deployed-HEAD code in memory.
- Receipts: one `rollback-<timestamp>.json` per server in
  `/var/lib/friday-universe/rollback-receipts/` with from=H, to=T,
  restarted={target service} (owning server) / empty (other server),
  health={target}=healthy.
- Gateway `https://friday-universe.duckdns.org/health` 200; bridge
  `/bridge/health` 200; no new CRASH_LOOP / SERVICE_DOWN alerts.

### 3.4 Verification probes (run at each stage)

- Pre: `curl` all ten `https://friday-universe.duckdns.org/<agent>/health`
  (friday, inference, memora, stratex, futuris, intelx, forge, sentinel,
  cortex, vyralx) + `/health` + `/bridge/health`; `git rev-parse HEAD` +
  `git status --porcelain` on S1/S2; `sha256sum` of the script + workflow
  on S1/S2 vs main; `git merge-base --is-ancestor T H` on S1/S2.
- During: Fleet Rollback workflow run log (both matrix jobs); per-service
  health lines; receipt contents.
- Post: same ten gateway probes + direct `127.0.0.1:<port>/health` for the
  target; `systemctl show <unit> -p NRestarts` for all ten units;
  `python3 scripts/fleet_health_watcher.py --status` on both servers.
- Return: Fleet CD run log; HEADs == return target; ten gateway probes again.

### 3.5 Known risks (filed with the plan)

- G1/G2 still open (§1.4): read evidence from server receipts + gateway
  health, not from the workflow's green tick.
- The rollback moves BOTH servers' checkouts even when only one restarts a
  service; the return step must re-deploy both.
- A push to main during the drill window advances the return target; the
  return target is re-read at return time (current main HEAD then).
- If the target service does not come back healthy within 60 s, do NOT
  re-run the rollback; diagnose from the watcher state + journal, and
  return forward via Fleet CD immediately.

## 4. Drill trace

### 4.1 Rulings applied (WATCH608 §3, hub #3631 comment 7413510676, 2026-12-04)

- (i) S1 Core Fleet deploy failure on `87874f03` stays isolated; Muse TP8
  re-runs the deploy on current main after board #101 (PR #3685) merges —
  #3685 merged 19:36:01 IST (`d70c5737`), so the TP8 re-run is owed and CD
  re-dispatch stays HELD until it succeeds. Head-sync to current main is
  achieved by that redeploy; at drill time both servers sat at the deployed
  head H=`87874f03a1a6359cc207ee8acc77d653889f60c6` (merge #3675).
- (ii) Topology: Cortex S2 masked-by-design; (c) expectation updated in §3.1.
- (iii) Dry-run-only for this drill cycle; no live Forge target named.
- (iv) Clearance (f) GRANTED for the dry-run drill only, conditional on (c)
  re-evidence filed at drill time (§4.2).

### 4.2 Preconditions re-evidenced at drill time (2026-12-04 19:40–19:50 IST, bridge run_shell + public gateway, first-hand)

- (a) CLEAR: no fleet-touching 401-diagnosis work in flight on hub #3631
  (COR-009-R1 closed, AC-04 re-proof passed Dec 4; hub tail through
  BURN102 read this run).
- (b) SATISFIED (liveness bar, WATCH372 §D(d)(2)): gateway baseline
  19:48–19:49 IST — friday/inference/memora/stratex/forge/sentinel/cortex/
  vyralx HTTP 200; futuris + intelx HTTP 503 capability reports with live
  database round-trips (futuris storage 13/13 ok, degradation =
  NO_MODEL_PROBE; intelx database connected, degradation = NO_LIVE_PROBE /
  CONFIG_ONLY) — degraded-capability reports, not outages. `/health` 200,
  `/bridge/health` 200.
- (c) CLEAR under the updated expectation: S1 HEAD = S2 HEAD =
  `87874f03a1a6359cc207ee8acc77d653889f60c6`, both on `main`, tracked trees
  clean (S1 18 untracked / 0 tracked; S2 19 untracked / 0 tracked — the two
  S2 tracked Forge test mods were dispositioned by TASK-P22-670, PR #3674
  merged). S1 Cortex active (PID 2565506, enabled); S2 Cortex masked =
  masked-by-design. S1 disk 46% / MemAvailable 147 MB / load 18.1; S2 disk
  76% (12G free) / MemAvailable 189 MB / load 1.06.
- (d) Tooling byte-identical: `scripts/rollback_deploy.sh` sha256
  `f375bdb3d5c0338f…` on S1 = S2 = main (blob `488d0f1a`); workflow blob
  `a95a39fd` on main.
- (e) Target by §2.3: first-parent scan of 90 merges from H backwards —
  **no qualifying {Cortex, IntelX, Forge} merge with a clean cumulative
  diff exists** (FRIDAY enters the cumulative folders at `213ffc0712`
  #3662; `scripts` at `7938131459` #3633; the IntelX merge `b1c3b4a876`
  #3622 and Cortex merge `4dd9c2e5f8` #3614 both sit behind those, and
  #3614 is the COR-009-R1 security fix, excluded by §2.3 step 4). Per §2.3
  step 5 + WATCH608 (iii): dry-run against a docs-only target
  T=`9072a2e51384c1dfc6730df7a008714be2311177` (merge #3668, board #97).
  H→T diff verified: 11 files, folders {.github, docs} only (fleet-backup
  timeout + evidence/board docs — no service, mesh, deploy or scripts
  folder; reverted diff reviewed, no security/critical fix). T verified a
  strict ancestor of H on both servers (`merge-base --is-ancestor` YES ×2).
- (f) GRANTED for dry-run only (WATCH608 §3(iv)); this section is the (c)
  re-evidence the grant is conditional on.
- (g) Dry-run changes nothing (guard-tested §1.3); no gateway stop; abort
  conditions armed (any non-empty affected set for T, any HEAD movement).

### 4.3 Execution (2026-12-04)

| Time (IST) | Step | Command / run | Result |
|---|---|---|---|
| 19:50:41 | Direct script dry-run S1, target T | `bash scripts/rollback_deploy.sh 9072a2e5… --dry-run` | exit 0; `DRY-RUN rollback 87874f03… -> 9072a2e5…`; **would restart: <none>**; 11 files, +51/−1488 |
| 19:50:59 | Direct script dry-run S2, target T | same | exit 0; would restart: <none>; identical diff stat |
| 19:50:41 | Derivation probe S1, target T2=`f6934c94…` (first parent of IntelX merge #3622; H→T2 folders {.github, FRIDAY, IntelX, docs, earning, scripts, tests}) | script `--dry-run` | exit 0; **would restart: Memora Forge Sentinel** — `scripts` in diff ⇒ all S1 candidates, all LoadState=loaded; derivation + gate proven live |
| 19:50:59 | Derivation probe S2, target T2 | script `--dry-run` | exit 0; **would restart: <none>** — S2 candidates {VyralX, Cortex, IntelX, Futuris, VyralX-Daemon} all LoadState=masked, gate excludes every one (G3 fix proven live; S2 Sentinel loaded/active but not an S2 candidate) |
| 19:51:37 | Workflow dry-run dispatch | Fleet Rollback (manual) run **47353094640**, ref main `079cf6db`, inputs target_sha=T, confirmed=rollback, dry_run=true | dispatched 204 |
| 19:51:40–19:53:49 | Workflow jobs | Server 1 job 145110409964; Server 2 job 145110410533 | both **success**; logs: `DRY-RUN rollback 87874f03… -> 9072a2e5…`, `would restart: <none>`, 11 files +51/−1488 on both servers |
| 19:53:28–19:53:48 | Workflow gateway re-probe step | 10 agents via public gateway (15 s timeouts) | S1 job: 8×200, futuris/intelx 503 (known degraded, §4.2(b)) → `::warning::` only (G2 live). S2 job: same + forge/sentinel/cortex read timeouts under S1 load — transient; independent re-probe 19:54:56–19:55:20 IST: forge/sentinel/cortex HTTP 200 (2.6/1.2/1.8 s) |
| 19:54:43–19:54:53 | Post-drill server verification | bridge run_shell S1+S2 | HEADs unchanged `87874f03a…` both; tracked trees clean; NRestarts 0 for every unit (unchanged); PIDs unchanged (Memora 2237972, Sentinel 2238217, Cortex S1 2565506); no receipts written (dry-run writes none; receipts dir still absent on both — see §7 Q4) |
| 19:54:56 | Post-drill gateway re-probe | 10 agents + `/health` + `/bridge/health` | identical to baseline: 8×200 + futuris/intelx degraded-503 liveness-ok; root + bridge 200 |

Abort conditions never triggered: affected set for T was empty on both
servers as §2.3 step 5 requires, and no HEAD moved.

## 5. Timings

| Measure | Value |
|---|---|
| Dry-run dispatch → complete (workflow run 47353094640) | 19:51:37 → 19:53:50 IST (2m13s; S2 job done 19:53:29, S1 job 19:53:49) |
| Direct script dry-runs (4 runs, both servers × T/T2) | <20 s total inside the 19:50:41–19:50:59 IST probes |
| Live rollback dispatch → complete | NOT RUN (dry-run cycle only, WATCH608 (iii)) |
| Target service restart → healthy | N/A (zero restarts, by design) |
| Return-forward CD dispatch → complete | N/A (no reset occurred) |
| Total drill window | 19:40–19:55 IST (preconditions → post-verification) |

## 6. Post-drill health (dry-run cycle — no rollback executed)

- HEADs after drill (S1 / S2): `87874f03a1a6359cc207ee8acc77d653889f60c6` /
  same — unchanged, tracked trees clean.
- Target service health: N/A (no restart); Forge/Sentinel/Cortex gateway
  200 on independent re-probe; direct S1 Sentinel `/health` 200 (424 ledger
  entries, chain valid) in the same window.
- Other agents: identical to baseline (§4.2(b)); futuris/intelx remain
  degraded-capability 503s with live databases — pre-existing, untouched.
- Receipts (S1 / S2): none — dry-run writes no receipt; receipts directory
  absent on both servers (first `--json` live run must create it; G1).
- Watcher state after: no unit restarted (all NRestarts 0), no new alerts
  attributable to the drill.

## 7. Open questions

1. **Drill window:** ANSWERED for the dry-run cycle (ran 19:40–19:55 IST
   Dec 4; gateway never stopped). The live leg still needs a named window
   with its clearance (f).
2. **Qualifying merge timing:** ANSWERED — WATCH608 (iii) ruled dry-run-only
   this cycle, and the §4.2(e) scan confirms no clean qualifier exists at
   H=`87874f03`. Live-leg target must be a fresh **Forge** merge (topology,
   §3.1(c) update) landing after TP8's redeploy syncs both servers to
   current main.
3. **Return target:** still drill-time main HEAD (OBS-009 precedent) —
   applies to the live leg only.
4. **G1/G2:** G2 confirmed live this cycle (warning-only on 503s/timeouts,
   jobs green) — the receipts+gateway evidence rule (§3.5) governed and
   caught the transient timeouts correctly. G1: receipts dir absent on both
   servers; the live `--json` run creates it via `mkdir -p` under sudo —
   unproven until the live leg; read evidence from receipts + gateway, not
   the workflow tick.

**Live leg gates (all must hold):** (1) TP8 S1 Core Fleet deploy re-run
succeeds and both servers sync to current main (CD re-dispatch un-held);
(2) a fresh Forge-only qualifying merge lands (§2.3 rule, reverted diff not
a security/critical fix); (3) (a)–(e) re-evidenced at drill time;
(4) coordinator clearance (f) for the named target + window.

**Five states (dry-run leg):** implemented YES (dry-run cycle executed on
the production path: workflow + script on both live servers) / tested YES
(guard suite 13/13 + fixture E2E §1.3; live derivation probes §4.3) /
merged NO (this PR) / deployed N/A (dry-run changes nothing by design) /
production-verified PARTIAL — dry-run production path proven first-hand
(guard, derivation, LoadState gate, zero-change verified); live rollback
(restart loop + receipts + return-forward) still unproven, gated above.

— Muse 2
