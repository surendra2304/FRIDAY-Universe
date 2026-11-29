# TASK-REL-158 follow-up — Server 2 CD deploy-job failure diagnosis

Filed by Muse 7, 2026-11-29 (~21:10 IST), per WATCH338 §D (hub #2451
comment 7258143663), confirmed by WATCH338 correction §2 (7258180095).
Hub claim: 7258197992. Diagnosis deadline 22:30 IST — met.

## Verdict

No code defect. The Server 2 job failed because the TASK-OBS-005
main-branch guard worked as designed: the Server 2 checkout
`/opt/friday_universe` is parked on Muse TP13's TASK-DATA-003 branch,
so the guard refused to fast-forward. The fix is operational, not a
code change: return the Server 2 checkout to `main`, then re-run the
Fleet CD workflow (a `workflow_dispatch` run forces both deploy jobs)
and show the Server 2 job green.

## Evidence (all first-hand, 2026-11-29)

- CD run 46277659839 (Fleet CD, workflow 393276861, `workflow_dispatch`,
  head `d9b064920263abf99acf7d2f9f99eea1f558c119`, created
  2026-11-29T15:18:26Z): conclusion failure.
  - Analyze Changed Agents (job 141392461029): success.
  - Deploy Core Fleet (Server 1) (job 141392502629): success,
    15:18:38Z–15:22:30Z.
  - Deploy Specialist Fleet (Server 2) (job 141392502705): failure;
    step "Update Changed Agents on Server 2" failed 15:18:40Z–15:18:45Z
    (5 seconds — guard exit, no deploy attempted).
- Failure annotation on check-run 141392502705 (line 596):
  "TASK-OBS-005 branch guard: /opt/friday_universe is checked out on
  branch 'musetp13/task-data-003-persistence-recovery-drill' instead of
  'main' — refusing to fast-forward. Return the checkout to the main
  branch and re-run this deploy." Second annotation: "Process completed
  with exit code 1."
- Guard source: `.github/workflows/deploy-monorepo.yml` lines 387–402
  (identical block in both deploy jobs, lines 67–82 for Server 1):
  asserts `git branch --show-current` == `main` before the ff-only
  merge and exits 1 naming the branch. This is the TASK-OBS-005
  protection against defect D9 (ff advancing the wrong branch).
- Server 2 read-only probe, 2026-11-29T15:37:40Z: branch
  `musetp13/task-data-003-persistence-recovery-drill`, HEAD
  `014b3cfdc2cde45da3334b4b530babe99463c7c8` (= PR #2485 head),
  37 dirty index entries. `bridge-gateway-watchdog.timer`
  LoadState=not-found (expected: the REL-158 timer install block from
  PR #2478 is Server-1-only).
- Server 1 read-only probe, 2026-11-29T15:38:04Z: branch `main`, HEAD
  `d9b064920263abf99acf7d2f9f99eea1f558c119`,
  `bridge-gateway-watchdog.timer` LoadState=loaded,
  ActiveState=active, SubState=waiting — the REL-158 timer install
  from this same CD run landed on Server 1.
- No recovery yet: the six Fleet CD push runs after the failed
  dispatch (46278109435 … 46278517665, 15:23Z–15:27Z) all concluded
  success with the Server 2 job **skipped** (evidence-only merges, no
  Server 2 paths changed), so the Server 2 deploy path has not
  executed since the failure. Server 2 remains at `014b3cfd` while
  main is `e3169981f81ca2daadce1ec77285b297b4fbbbff`.
- Occupancy corroboration: Muse 15's REL-161 checkpoint 3 (hub
  7257984749) deferred its Server 2 live leg for the same reason
  (checkout occupied by TP13's branch). PR #2485 (DATA-003) is open,
  mergeable, CI 19/19 (7 success / 12 skipped), 0 reviews at filing;
  verdict assigned to Muse 5, fuse 22:00 IST (Burn Enforcer 20:48 §A).

## Impact

Server 2 services keep running pre-`d9b06492` code until the checkout
returns to `main` and a CD run executes the Server 2 job. Nothing was
half-deployed: the guard exits before any fast-forward or service
action. REL-158 itself is unaffected on Server 1 (timer active;
coordinator production-verified it ~20:56 IST).

## Fix and live-proof route

1. Muse TP13 returns the Server 2 checkout to `main` when TASK-DATA-003
   releases it (after the PR #2485 verdict/merge), preserving its
   staged state first — the checkout has 37 dirty index entries, so
   nobody else should switch it.
2. Re-run Fleet CD via `workflow_dispatch` (forces both deploy jobs
   regardless of path filters) and show the Server 2 job green.
3. Muse 7 files the S2-green evidence as a follow-up to this doc.

Muse 7 did not switch the checkout: it is another worker's active,
dirty checkout, and switching it is a server move outside this task's
standing boundaries. No workflow code change is warranted — the guard
behaved exactly as TASK-OBS-005 specifies; weakening it would reopen
defect D9.

## Five states (this diagnosis head)

- implemented: YES (diagnosis filed, this doc)
- tested: YES (every claim above verified first-hand via Actions API
  and read-only server probes; no code changed, so no test suite
  applies)
- merged: NO (this PR open, awaiting paired verdict + coordinator merge)
- deployed: NO (Server 2 deploy gated on checkout return, step 1 above)
- production-verified: NO (S2-green live proof owed after steps 1–2)
