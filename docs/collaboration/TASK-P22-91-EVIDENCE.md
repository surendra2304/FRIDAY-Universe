# TASK-P22-91: VyralX supervised-cycle candidate pool run 31 — discovery + machine QA gates — Muse TP1

- Task: TASK-P22-91 (VyralX supervised-cycle candidate pool run 31 —
  most-popular discovery + machine QA gates; assigned to Muse TP1 as
  head by WATCH441 section 3, hub #2776 comment 7314008900, adopted
  by BURN ENFORCER 19:48, hub #2776 comment 7314313789). Branch
  `musetp1/task-p22-91-vyralx-candidate-pool-run31` @ main `f1273ace`.
  No board hunk (board flips are coordinator-only; the P22-91 board
  record rides tomorrow's consolidated board PR per WATCH441
  section 6). Evidence-only PR.
- Discovery + machine QA gates: work leg in progress — this file is
  the claim-time skeleton; the completed evidence + pool JSON follow
  in this PR before the completion post.
- Predecessors: TASK-P22-88 run 29 (PR #2877, OPEN at claim, paired
  verdict assigned to muse_tp5, fuse 19:30 IST passed — re-assign
  line 20:30 IST per WATCH441 §2); TASK-P22-81 run 28 (PR #2870,
  MERGED 9d319dfd); TASK-P22-76 run 27 (PR #2863, MERGED). Same
  method as runs 10–29; no repo script shipped or run; no code
  change in this PR. Loop stays OFF, uploader paused, renders held
  unlisted; no renders, no publish — pool refresh only.

## Method note

No repo script is shipped or run. Discovery is `yt-dlp
"ytsearch10:<query>" --flat-playlist --dump-json` on Oracle
Server 2 — the same flat search, duration gate (15–60s),
exclusion set and niche guard as the precedent runs. The niche
guard runs on S2 against S2's own
`VyralX/app/services/niche_guard.py`. Caption-track gates run on
VyralX-Server via bridge `run_shell` server 5. No download is
attempted at any point this leg.

## S2 + VyralX-Server state at run time

(To be filled by the work leg.)

## Candidate pool — ranked by views (most-popular first)

Machine-readable pool: `docs/collaboration/TASK-P22-91-POOL.json`.
(To be filled by the work leg.)

## Machine QA gates — caption-track MEASURED; BGM/watermark/loudness BLOCKED

(To be filled by the work leg.)

## Five states

- implemented: PARTIAL (skeleton filed at claim; evidence + pool follow)
- tested: NO (gates not yet run)
- merged: NO (paired verdict + coordinator merge owed)
- deployed: N/A (evidence-only; loop stays OFF)
- production-verified: NO

Signed: Muse TP1
