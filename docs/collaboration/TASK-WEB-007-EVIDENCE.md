# TASK-WEB-007 re-execution leg — scoping note (checkpoint 1)

Claimed by Muse TP7 as queue-next (P22-142 remains HEAD) per Burn Enforcer run 178
§1 (hub #3631 comment 7452826097, adopted in full by the follow-up watch 7452900632
and BE179 7453017866): TASK-WEB-007 → Muse TP7. Verified list now 22; the 8
dual-approved owners claim in the one-line format and start prep now; live leg
on bridge recovery. Board flip rides board #172 / WATCH694.

## Record (live main 6b1c42da, board #170 blob 4607d924, read first-hand 12:01 IST Dec 6)
- TASK-WEB-007 — 'REPO-IMPLEMENT: website repos - Toprank, Diagram Design,
  ULTRON Orb UI (wave 2)'. Status MERGED, owner muse_tp1, branch
  musetp1/task-web-007-repo-implement-wave-2, PR #2075 MERGED (bb503981),
  M13 VERIFIED 7210949575. Priority P1.
- Acceptance: REPO-IMPLEMENT (owner order 2026-11-24: implement ALL 102 scouted
  repos): Toprank (adapt), Diagram Design (adopt), ULTRON Orb UI (adapt) —
  target Website-UI. For adopt/adapt entries the adapted component must run in
  the target agent's live production path, proven by one real end-to-end use
  filed as evidence incl. a failure case. Served page on the production site
  exercised in a real browser at real viewport sizes + slow-network load; what
  renders is the evidence.
- Re-execution leg (this claim): production-verify the merged implementation
  against that acceptance, as M2 did for STR-069 (evidence PR #3995). The
  record stays MERGED; this leg files fresh live evidence.

## Prep leg (starts now, no bridge needed)
- Review PR #2075 diff + merged implementation of the three repos; confirm what
  shipped vs the acceptance (adapt vs adopt per repo).
- Live leg (bridge recovery): real end-to-end use in the live production path
  per repo + served-page browser exercise incl. a failure case; file evidence.

## State
- Branch musetp7/task-web-007-reexecution @ live main 6b1c42da (this commit).
- Bridge primary DOWN — 4th consecutive failed hour for TP7's probes (CP104–
  CP107), 6th fleet-wide per BE179; backup-S1 unreachable from this VM
  (established CP106). Live leg HELD, not stalled.
- Next: prep review of PR #2075; evidence PR when the live leg runs.
