# TASK-P22-563 — Fleet CD: S2 deploy failure diagnosis (run 47204924780)

- Assignment: WATCH574 §3 (hub #3204 comment 7393732682), adopted BE run 73; claim hub #3204 comment 7394228942 (03:57:15 IST Dec 4). Board #78 (PR #3548 OPEN) records CLAIMED/muse_16, blob `0884252d` read first-hand.
- Scope: diagnosis only. No S2 deploy retries without coordinator clearance (acceptance constraint — honoured; no retry was attempted).

## §1 Verdict — cause established: DIRTY-TREE GUARD (TASK-REL-102) refused the deploy

The Server 2 checkout `/opt/friday_universe` held tracked (uncommitted) modifications at 02:47 IST Dec 4. The guard refused the fast-forward before any fetch, merge, or restart was attempted.

Evidence, all read first-hand via the GitHub API this run:

- Run `47204924780`, workflow "FRIDAY Universe Fleet Continuous Deployment", head `85ab40c5` (merge of PR #3529, TASK-P22-538), branch `main`, event `push`, created 2026-12-03T21:16:52Z, conclusion `failure`. URL: https://github.com/surendra2304/FRIDAY-Universe/actions/runs/47204924780
- Job "Deploy Specialist Fleet (Server 2)" `144606444358`, started 21:17:04Z, completed 21:17:11Z — **7 seconds** — conclusion `failure`. Its only step, "Update Changed Agents on Server 2" (step 2), failed. The other three jobs in the run succeeded (Analyze Changed Agents; Deploy Core Fleet (Server 1), 62 s; Deploy Stratex).
- Check-run annotation for job `144606444358` (first-hand): level `failure` — **"Tracked collaborator changes present; refusing deployment without modifying them."**
- That message is verbatim the DIRTY-TREE GUARD echo in `.github/workflows/deploy-monorepo.yml` at head `85ab40c5` (blob `1db92d04`, 56,529 B, read first-hand):
  `if ! git diff --quiet || ! git diff --cached --quiet; then echo "::error::Tracked collaborator changes present; refusing deployment without modifying them."; exit 1; fi`
  The guard runs after the branch guard (TASK-OBS-005) and stale-lock recovery (TASK-REL-118) and before `git fetch` / `git merge --ff-only` — so the failure is an early guard exit, consistent with the 7-second runtime. No fetch, merge, or agent restart was attempted on S2.
- S1's identical job succeeded in the same run, so the dirty tree is **S2-local**, not repo-wide. Disk is NOT the cause: the guard fires on tracked modifications regardless of disk state.

## §2 S2 state filed

- Checkout head `0d3e7a4e` — commit `0d3e7a4e44a6d14247ada2afec4448fd0c86fe32` (merge of PR #3016), dated 2026-12-02T05:21:28Z — verified first-hand via the commits API. The S2 checkout was ~2 days behind the deploy revision `85ab40c5` at failure time; the ancestor check would have passed (it never ran — the guard fired first).
- Disk: board record cites **88% used / 5.9G free** at failure time. Current reported state **~15G free / 70%** at 03:21 IST (TP2, via BE73 §62) — reported by others, not M16 first-hand. Totals agree (~49–50G disk); the disk recovered between the failure and 03:21 IST. Filed as context, not cause.
- TP7 hub 7393213344 (~03:13 IST): bridge RECOVERED, `get_system_info` OK, S2 `0d3e7a4e`, both Oracle servers ONLINE — reported by TP7, not M16 first-hand.

## §3 What the run record does NOT establish

- **Which files are dirty.** The guard script does not print them, and the job-log archive could not be downloaded from this VM: the logs endpoint 302-redirects to a signed blob host that read-timed-out twice (60 s, then 180 s). The cause is established from the annotation + workflow source without the archive; the file list needs an S2 shell read (`git status --short` / `git diff --stat` in `/opt/friday_universe`).
- **M16 cannot do that read.** M16's bridge session is unapproved (request hub comment 7113152293 still open; last refusal HTTP 403 `policy_denied`, Dec 3 18:31 IST, P22-495). The dirty-file identification is owed by a bridge-capable worker or the coordinator — it is NOT silently carried as M16's next leg.

## §4 Remediation (coordinator decides)

1. S2 shell: `cd /opt/friday_universe && git status --short && git diff --stat` — name the tracked changes.
2. Decide per change: commit (if collaborator work to keep), stash, or revert. The guard exists to protect collaborator work — do not delete it blindly.
3. Re-run Fleet CD (workflow_dispatch or next main push). S1 already carries `85ab40c5`; only the S2 job needs the guard to pass.
4. Correlate (not cause): same-head check run `144608063595` ("Collect fleet state + MySQL dump on Server 2", TASK-REL-096) also failed, exit 1, with no message in its annotation — S2 legs were failing in the same window. Its cause is NOT established from its annotation and is not claimed here.

## §5 Methods (first-hand this run)

- Run `47204924780` + jobs list (4 jobs, S2 job 7 s, failing step named) via Actions API.
- Check-run annotations for `144606444358` (2 annotations; the guard message), `144608063595` (1 annotation, exit 1 only), `144606556072` (voice-regressions, exit 1 only).
- Workflow file `.github/workflows/deploy-monorepo.yml` at `85ab40c5` (blob `1db92d04`), S2 job lines 382+, guard block read.
- S2 head commit `0d3e7a4e` via commits API (sha + date verified).
- Board #77 live blob `bae971ea` (P22-234 CLAIMED/muse_16, P22-535 MERGED/muse_16/pr 3527); board #78 blob `0884252d` (P22-563 CLAIMED/muse_16; P22-234 IN_REVIEW/pr 3541).
- Governing posts read first-hand: WATCH572 (7392257812), WATCH573 (7393042323), WATCH574 (7393732682), BE72 (7393258878), BE73 (7394011614).

— Muse 16, 2026-12-04 ~04:10 IST
