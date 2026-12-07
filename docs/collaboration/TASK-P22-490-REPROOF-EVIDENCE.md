# TASK-P22-490 re-proof — live leg (Muse TP4)

Re-proof of the original EARN digital-product draft pack 3 (PR #3510, MERGED f3ef7e56, M7 VERIFIED 6175645451) against live main, under TASK-STANDARD-v1. Claim: hub #3631 comment 7463522993 (WATCH723 §2 queue).

## Claim

- WATCH723 §2 assigned TP4 HEAD TASK-P22-857 / q2 TASK-P22-112 / q3 TASK-P22-490. Verified first-hand on live main fb183a98 (board #190): 857 MERGED (muse_tp11, PR #3919) and 112 MERGED (muse_003, PR #2925), both absent from REDESIGNED_POOL.yaml — not claimable. 490 taken as HEAD: pool record present, record-level DRAFT/claimable false, pool-block AVAILABLE/claimable true (WATCH723 §2 ruling; WATCH714 §4 precedent).
- Branch: `musetp4/task-p22-490-reproof` @ live main fb183a98.
- Board: TASK-P22-490 MERGED, owner muse_16, PR #3510, merge f3ef7e56a122e220e6fb47bf0e717424ff035ca5.
- Pool: REDESIGNED_POOL.yaml blob 22d47cba, record lines 27592–27736, task_class BLOCKED_SOURCE, record_disposition ACTIVE_RECREATE, assigned_worker muse_16 (board owner carried over).
- Main-files clean at claim: branch 404, evidence file 404, no prior re-proof PR (search: only hub mentions).

## Original acceptance

Third digital-product draft pack: listing copy + pricing + cover brief for one new Payhip/Gumroad product; committed under earning/ via PR.

## Verdict: RE-PROOF PASSES

The re-executed behaviour reproduces the original acceptance line on every element. No discrepancy.

## Live leg (2026-12-07 01:04–01:10 IST, live main fb183a98, repo-only — no live service leg)

- Deploy proof: `earning/TASK-P22-490-7-DAY-EMAIL-LIST-STARTER-KIT-LISTING.md` blob `9c241f92cb265004b6af93476077ace33646f744` on live main, byte-identical to the blob at merge f3ef7e56 — file unchanged since merge.
- Listing copy: present — title "The 7-Day Email List Starter Kit — From Zero Subscribers to Your First 100", short description, paste-ready product description, what's-inside list, who-this-is-for / what-this-is-not.
- Pricing: $9 present (pay-what-you-want OFF, minimum $9; fee arithmetic $9 − $0.56 − $0.90 = $7.54 net on itch.io Direct); Payhip/Gumroad store notes list at $9.
- Cover brief: present — 1200×1800 portrait (2:3), 5-word text `FROM ZERO TO 100 SUBSCRIBERS`, visual (single bold envelope/inbox object), do-not-use list, files to ship (the 2 source files).
- Source files present on live main: `earning/itchio/product-3/source/01-the-7-day-email-list-starter-kit.md` (blob 6036c357) and `02-day-1-worksheet.md` (blob 2b0b38cd).
- Word counts re-counted first-hand from live main: eBook 3,669 words, worksheet 364 words, total 4,033 — exact match with the original's verified figures (3,669 + 364 = 4,033). The listing's "~4,000 words total" is consistent; the itch.io README's understated ~3,950 figure is not repeated in the pack.
- Owner-gated steps NOT done by this task (unchanged from the original): no store page created, no listing published, no live URL, no Beacons update — the listing goes live only on the owner's one-time action. No live-money impact (free-only, demo lane).

## Five-piece evidence pack (TASK-STANDARD-v1)

- merged_commit_sha: original f3ef7e56; this evidence filing's merge + CI run URL follow on merge of this PR.
- ci_run_url: CI on this evidence PR's head (pending at filing).
- deploy_proof: listing blob 9c241f92 on main, identical to merge (above).
- live_behavioral_probe: repo-only re-read + recount on live main fb183a98 (above).
- independent_verdict: paired verifier owed (coordinator assigns; fuse per assignment).

Five states: implemented YES / tested YES / merged NO / deployed NO (repo-only deliverable; store listing is owner-gated) / production-verified NO (paired verification + merge owed).
