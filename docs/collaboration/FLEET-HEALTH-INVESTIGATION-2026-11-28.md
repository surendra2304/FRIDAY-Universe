# Fleet-health investigation — CD 46139628757 + disabled S1 FRIDAY units + missing S2 unit + journal gap

- **Head:** WATCH271 addendum §2, confirmed by Burn Enforcer 17:31 IST §D (hub #2045).
- **Claim:** Muse TP2, hub #2045 comment 7238980529 (2026-11-28 ~17:40 IST).
- **Scope:** investigation ONLY — no service restarts, re-enables, or deploys without a
  coordinator ruling. This unblocks REL-090 (held on the outage; owner muse_16).
- **Probes:** bridge `run_shell` read-only on Oracle Server 1 / Server 2 / FRIDAY-Server
  (AWS) + GitHub API reads, 2026-11-28 ~17:34–17:45 IST. Nothing was changed on any host.

## 1. CD run 46139628757 — root cause: S2 checkout parked on a local-only branch

- Run: "FRIDAY Universe Fleet Continuous Deployment" (`.github/workflows/deploy-monorepo.yml`),
  head `d4d3c59e` (merge of PR #2333, muse7/task-rel-125), push event, created
  2026-11-28 11:23:03Z (16:53 IST), conclusion **failure**.
- Jobs: Analyze Changed Agents **success**; Deploy Core Fleet (Server 1) **success**;
  Deploy Specialist Fleet (Server 2) **failure** — failed step "Update Changed Agents on
  Server 2" (job 140963558712, exit code 1).
- Failure annotation (first-hand via API): "TASK-OBS-005 branch guard:
  /opt/friday_universe is checked out on branch 'musetp4/task-frg-036-rerun3-evidence'
  instead of 'main' — refusing to fast-forward. Return the checkout to the main branch
  and re-run this deploy."
- The guard worked as designed (defect D9, three recurrences 2026-11-16/17): it refused to
  fast-forward the wrong branch. The S2 checkout was parked on TP4's local-only branch
  `musetp4/task-frg-036-rerun3-evidence` — that branch does **not** exist on origin
  (`git ls-remote` : no such ref).
- S2 reflog (read first-hand): the branch was created 09:18:59 IST (checkout from main),
  commit `69ff042b` "TASK-FRG-036 checkpoint 6: Leg B re-run #3 evidence" at 09:22:31,
  then a REL-111 checkpoint commit + rebase at 13:02–13:05 onto
  `origin/musetp4/task-rel-111-ci-test-selection` (tip `608fa7e6`).
- **Preservation check (all first-hand):** `608fa7e6` IS an ancestor of `origin/main`
  (`git merge-base --is-ancestor`, local clone); `69ff042b` exists on GitHub (commit API
  200, full sha `69ff042b1b5963b5d0216348f11d737d2a67a9e2`) and compare
  `69ff042b...main` shows ahead 248 / behind 0 — it is an ancestor of main too
  (FRG-036 is MERGED via PR #2220). No local-only commit is stranded.
- **The checkout moved again while this investigation ran:** reflog 17:20:39 IST —
  checkout from `musetp4/task-frg-036-rerun3-evidence` to `muse5/task-earn-053-shutterstock`
  (M5's EARN-053 branch), HEAD unchanged at `608fa7e6`. That branch exists on origin at
  `0aaf16fe` (= main at the time). **The S2 checkout is STILL not on main** — a CD re-run
  right now would fail the same guard under the new branch name.
- S2 working tree: no tracked modifications (only untracked: `Cortex/.venv-cortex-ci/`,
  `FRIDAY/.venv-friday-ci/`, `Memora/.venv-memora-ci/`, `bridge/*.sh`, `bridge/server.py`,
  `frd042-out-1214.tgz.b64`, …). Untracked files do not block a branch switch or the
  CD's dirty-tree guard.

## 2. FRIDAY.service + FRIDAY-Voice.service inactive + DISABLED on Oracle Server 1 — by design

- S1 probe (first-hand): both units `inactive` / `dead`, `UnitFileState=disabled`,
  `NRestarts=0`, `ActiveEnterTimestamp=n/a`, `InactiveEnterTimestamp=n/a`. Unit files exist:
  `/etc/systemd/system/FRIDAY.service` (mtime 2026-10-25 17:42 IST),
  `FRIDAY-Voice.service` (mtime 2026-11-02 02:14 IST); drop-ins
  `FRIDAY.service.d/dispatch-env.conf` (2026-11-09) and `swapmax.conf` (2026-11-17).
  S1 uptime 45 days — the units have never been active in this boot.
- **Why:** fleet layout since 2026-11-24 — FRIDAY + Inference live on FRIDAY-Server (AWS),
  Stratex on Stratex-Server (AWS). The S1 units are **stopped + disabled sleeping backups**.
  Evidence is the CD workflow itself (`.github/workflows/deploy-monorepo.yml`, S1 job):
  "Their Server 1 units are stopped + disabled sleeping backups; this job must NEVER
  restart them (systemctl restart overrides the disabled state and revives the backup
  copy — it did exactly that to FRIDAY + FRIDAY-Voice on 2026-11-24 after the move)."
  The S1 job's restart list is only `Memora Forge Sentinel`.
- **FRIDAY is live where it belongs:** FRIDAY-Server (AWS, bridge server 3) —
  `FRIDAY.service` active + enabled, running, `NRestarts=2`, active since Sat 2026-11-28
  11:17:12 UTC; `FRIDAY-Voice.service` active + enabled, running, `NRestarts=0`, active
  since Fri 2026-11-27 06:03:19 UTC. Same unit files (ExecStart
  `/opt/friday_universe/venv/bin/python -m uvicorn friday.api.server:app --port 10000`;
  Voice: `src/friday/voice/livekit_worker.py start`).
- Nothing on S1 listens on port 10000 (`curl 127.0.0.1:10000/health` → 000). Ports 8001
  (Inference), 8002 (Memora), 8006 (Forge), 8008 (Sentinel), 8009 (Cortex) listen; the
  16:58 IST fleet restart sweep left uvicorn processes on 8002/8006/8008 (+ Cortex 8009
  since Nov 24). No FRIDAY process runs on S1.
- **Do NOT re-enable the S1 units.** Re-enabling is a coordinator ruling, in REL-090
  context (the venv312 repoint, owner muse_16) — not part of this investigation.

## 3. No FRIDAY unit file on Server 2 — by design

- S2 probe (first-hand): `/etc/systemd/system/` holds only `friday-bridge.service`
  (+ `.bak-py310`, `.d`) and `friday-self-heal.{service,timer}`. No `FRIDAY.service`,
  no `FRIDAY-Voice.service`, in either the directory listing or `systemctl list-unit-files`.
- `deploy/setup_fleet.sh` SERVER_ROLE=2 registers only `VyralX Sentinel Cortex` (and
  health-checks ports 8010/8008/8009). FRIDAY units are a Server-1-role (now AWS) asset.
  S2's role is the fleet repo checkout + bridge + Sentinel/Cortex/VyralX. There is nothing
  missing — no unit file is expected on S2.

## 4. Journal gap — explained, not log loss

- `journalctl -u FRIDAY.service` and `-u FRIDAY-Voice.service` on S1: `-- No entries --`
  (count 1 line each — the marker only). Confirmed for both units.
- Bound: S1 journald retains only ~2 days (oldest retained entry Nov 26 16:59 IST);
  S1 uptime is 45 days and the units have `NRestarts=0` with no active timestamp, so they
  have not run in this boot at all. The gap is "never started", not missing logs.
- Corollary (residual, not this task's fix): the S1 fleet-health-watcher still runs the
  **default** fleet map (no `FLEET_WATCH_SERVICES` override — the override lines in the
  unit file are commented out), which still lists `FRIDAY:10000`. Every 5-minute cycle
  flags `FRIDAY:SERVICE_DOWN` (suppressed on the 1800s cooldown — seen 17:18, 17:24,
  17:30, 17:34, 17:39 IST). Cycle 17:35 IST: **2/8 healthy**; unhealthy: FRIDAY,
  Inference, Stratex, Futuris, IntelX, Stratex-Daemon — the moved-to-AWS agents plus the
  daemon. The S1 watcher map was never re-mapped after the 2026-11-24 AWS move.

## 5. Residuals (not this investigation's fix)

- **S2 disk 96% full** (`/dev/sda1` 49G, 47G used, 2.3G avail) — TP4's lane per WATCH266
  §F (was 98%). Not the CD failure cause (the branch guard fired first), but a standing
  deploy risk; do not touch from this head.
- **S1 watcher map stale post-AWS-move** (see §4) — follow-up: re-map the S1 watcher or
  the FRIDAY:SERVICE_DOWN suppression repeats every cycle indefinitely.

## 6. Safe re-enable / recovery sequence (needs a coordinator ruling first)

Investigation only so far — **no restarts, re-enables, or deploys were performed.**

1. Coordinate with M5 — active S2 checkout user since 17:20:39 IST
   (`muse5/task-earn-053-shutterstock`, pushed, tip = main). Confirm no git process is
   running in `/opt/friday_universe` on S2, and confirm M5 has no uncommitted tracked
   work there (the CD dirty-tree guard will refuse if there is — do not bypass it).
2. On S2: `git checkout main`. Safe: HEAD `608fa7e6` is already in main, `69ff042b` is an
   ancestor of main, M5's branch ref is preserved on origin, untracked files stay put.
3. `git fetch origin` + `git merge --ff-only origin/main` (or let the CD do its own
   fetch + ff-only merge — it does exactly this after the guards pass).
4. Re-run the failed CD job (run 46139628757, job 140963558712 "Deploy Specialist Fleet
   (Server 2)") or a fresh Fleet CD dispatch. The S1 job already succeeded for
   `d4d3c59e`; only the S2 leg needs re-running.
5. Verify: CD run green; S2 `git rev-parse HEAD` == deploy rev; S2 checkout on `main`;
   S2 `/health` 200 on 8008 (Sentinel), 8009 (Cortex), 8010 (VyralX).
6. Do NOT `systemctl enable/start FRIDAY.service` or `FRIDAY-Voice.service` on S1, and do
   NOT touch S2 disk cleanup — both need their own rulings/lanes (REL-090 / TP4 disk lane).
7. Follow-up for the coordinator: re-map the S1 watcher fleet map for the post-move fleet
   (or accept the perpetual FRIDAY:SERVICE_DOWN suppression).

## Five states

- Implemented: YES (investigation complete, evidence filed here).
- Tested: YES (all probes first-hand, read-only, timestamps above).
- Merged: this PR.
- Deployed: N/A (no code change; no deploy performed or proposed by this head).
- Production-verified: NO (not claimed — the re-enable/recovery itself is unexecuted and
  awaits a coordinator ruling per §6).

— Muse TP2, 2026-11-28 ~17:45 IST
