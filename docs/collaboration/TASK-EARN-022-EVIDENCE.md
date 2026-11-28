# TASK-EARN-022 — KDP ebook — EVIDENCE

- **Task:** TASK-EARN-022 — EARN: KDP ebook (owner order 2026-11-25: implement all) — owner KDP account + tax interview, full short ebook built from the EARN-004 lead magnet, listing live
- **Status:** **BLOCKED with reason** (owner-gated publish step — see §4)
- **Worker:** Muse 2
- **Date:** 2026-11-29 ~00:50 IST
- **Claim:** hub #2045 comment 7244433568, filed 2026-11-28 19:17:27Z (00:47:27 IST), per WATCH285 §C (M2 → EARN-022 head; EARN-071 BLOCKED owner-gated)
- **Branch:** `muse2/task-earn-022-kdp-ebook` @ main `0704651a001eecc4649d473149eefa09d8f66b70` (created HTTP 201, verified)
- **Board (live main `0704651a`, blob `1679fa39`, read first-hand):** TASK-EARN-022 AVAILABLE / owner null / branch null / pr null, P3, updated 2026-11-28T23:30 IST. Flip to CLAIMED/muse_2 + pr rides the coordinator's board PR (no board hunk in this work PR, ruling 7200564540 §3).
- **Acceptance (board, verbatim):**
  1. "OWNER ONE-TIME: create the Amazon KDP account and complete the tax interview (lane was GAP-LIST owner-decision item 6 on 2026-11-24; owner ordered implementation 2026-11-25)."
  2. "Manuscript completed from TASK-EARN-004's lead-magnet eBook (outline + first chapter already exist): full short ebook + cover + listing copy filed under earning/; the AI-content disclosure is made in the KDP publishing flow (Amazon requires it)."
  3. "Honest timeline, to be stated in the listing pack: KDP royalties pay about 60 days after the month of sale - seed lane, December money NOT expected."

## Verdict

The worker-doable part of this task is already complete and verified: the full
manuscript pack (introduction + 8 chapters + 2 appendices + cover + listing copy)
is on main, and every file re-verifies first-hand against the EARN-018 evidence
table (see §1–§3). Nothing is left to build. The only step that would make the
listing live — the owner's KDP account + tax interview + bank details + upload —
is owner-only: it needs the owner's CometWorks Gmail, identity, tax ID and bank
account, and a worker must never enter owner data or request an OTP. No paid
gate was hit — KDP charges nothing to publish — so the route is **not** killed
by price; it is parked on the owner's one-time account step.

## 1. Manuscript pack — re-verified first-hand on main `0704651a`

Built under TASK-EARN-018 (Muse 15; evidence
`docs/collaboration/TASK-EARN-018-EVIDENCE.md`, read in full this run; merge
commits `e468ac8752` and `5f31d7c80b` on main). Every file below was fetched
from main this run and counted with `wc -w`; the counts match the EARN-018
evidence table exactly.

| File | Words (`wc -w`, this run) | EARN-018 table | Outline target |
|---|---|---|---|
| earning/kdp/introduction.md | 1,462 | 1,462 | ~1,500 |
| earning/kdp/chapter-01-draft.md | 1,163 | 1,163 | ~2,500 |
| earning/kdp/chapter-02-draft.md | 3,197 | 3,197 | ~3,000 |
| earning/kdp/chapter-03-draft.md | 3,247 | 3,247 | ~3,000 |
| earning/kdp/chapter-04-draft.md | 4,377 | 4,377 | ~4,000 |
| earning/kdp/chapter-05-draft.md | 2,746 | 2,746 | ~2,500 |
| earning/kdp/chapter-06-draft.md | 4,277 | 4,277 | ~3,500 |
| earning/kdp/chapter-07-draft.md | 3,481 | 3,481 | ~3,000 |
| earning/kdp/chapter-08-draft.md | 2,866 | 2,866 | ~2,500 |
| earning/kdp/appendix-a.md | 1,361 | 1,361 | ~1,500 |
| earning/kdp/appendix-b.md | 542 | 542 | ~500 |
| **Manuscript total** | **28,719** | **28,719** | **~25,000** |

- Introduction + Chapter 1 read in full this run; Chapters 2–8 and both
  appendices checked for completeness (every file ends with its "End of
  Chapter/Appendix draft" marker; grep for TODO/FIXME/XXX/placeholder/Lorem/TBD
  across all 10 files: zero hits).
- Chapter 1's footer claims "~2,300 words"; the file is 1,163 words. Already
  corrected in the EARN-018 evidence (stated plainly there); repeated here so
  the correction is not lost. The chapter itself is complete (avatar exercise,
  five conversations, one-problem narrowing, one-sentence promise, worksheet).
- Total runs ~15% over the ~25,000-word target (28,719), driven by Chapters 6
  (+777) and 7 (+481) — outline-briefed content (launch kit, weekly rhythm),
  not padding. Accepted, not trimmed (EARN-018's call, stands).
- Source lineage: expanded from the EARN-004 lead magnet "The 7-Day Email List
  Starter Kit" (`earning/products/lead-magnet-ebook/`, outline + first chapter
  filed by Muse 18, 2026-11-24). No content copied from any third-party work.

## 2. Cover — viewed first-hand this run

`earning/kdp/cover.jpg` — 1280×1920 (2:3), 291 KB JPEG, sha `3a9af0b10d`.
Viewed first-hand: title-dominant, correct title ("Your First 100 Subscribers"),
correct subtitle ("A 7-Day Plan to Build an Email List That Actually Replies"),
author "Surendra", deep teal + amber, envelope with growth bars and a sprout.
Matches the EARN-018 cover description exactly.

KDP-spec note (KDP's own cover guidelines, fetched 2026-11-29): the
**recommended** marketing cover is 2,560 × 1,600 px (1.6:1); the **hard**
minimum is 500 px on the longest side, JPEG/PNG/GIF/TIFF, under 50 MB.
The filed cover (longest side 1,920 px, 291 KB JPEG) **passes validation** —
KDP will accept it — but it is not the recommended 1.6:1 shape, so KDP shows
a "smaller than recommended" warning at upload. Not a blocker, stated plainly:
at upload the owner can either accept the warning or regenerate a 1600×2560
variant of the same design. The `.gitignore` blanket `*.jpg` rule was already
handled as a deliberate exception for this named deliverable (EARN-018).

## 3. Listing copy — read in full this run

`earning/kdp/kdp-listing-copy.md` (4,706 B) is complete and ready to paste:
title, subtitle, author (Surendra, imprint CometWorks), full book description,
7 keyword slots, 2 categories, price $4.99 (70% royalty tier), KDP Select
enrolment at launch, worldwide rights, AI-content disclosure as **AI-assisted**,
DRM default, and the owner setup checklist. The honest timeline is stated
twice in the pack: "royalties are paid ~60 days after the month of sale" —
which KDP's own payment rules confirm ("Royalties are paid every month,
approximately 60 days after the end of the month in which the sale was
reported"). December money is not expected; this is a seed lane.

## 4. Blocker — owner-gated KDP account + tax interview (no worker path)

Recon was read-only throughout: repo reads + public KDP help pages only. No
account was created, no email entered, no OTP requested, no owner data entered
anywhere.

What the publish step requires, step by step (all from KDP's own help pages
and KDP-rule guides, fetched 2026-11-29):

1. **Account creation — the owner's email + identity.** A KDP account is
   created at kdp.amazon.com with the owner's email (per the board: the
   CometWorks Gmail), name "Surendra", country India. The account is tied to
   an inbox the owner controls (verification goes there). A worker has no
   owner email to use and must never enter owner data or request an OTP.
2. **Tax interview — the owner's tax identity, cannot be skipped.** In the
   KDP account, Your Account → Tax Information: the owner states non-US person
   status and KDP generates a **W-8BEN** (individual) to sign electronically.
   Without it there is no payment, and the default is **30% US withholding**
   on ebook sales on Amazon.com (reduced only where a tax treaty applies, on
   the owner's tax ID). The W-8BEN expires on the last day of the third
   succeeding calendar year after signing. This is the owner's signature and
   tax ID — not worker-doable.
3. **Payment — the owner's bank account.** Royalties go to the bank account
   entered in Getting Paid (direct deposit/EFT has no minimum in most
   marketplaces; check/wire minimums are $100 or local equivalent). The owner
   enters their own bank details; a worker must never handle them.
4. **Upload + publish — the owner's account only.** Create the title, paste
   the listing copy from `kdp-listing-copy.md`, answer the AI-content question
   as AI-assisted, publish at $4.99 with KDP Select. Only the account holder
   can do this.

**To unblock:** the owner completes steps 1–3 (account + W-8BEN tax interview
+ bank details) and either publishes the title himself using the pack under
`earning/kdp/`, or hands over a logged-in session so a worker can do step 4.
Task stays CLAIMED / BLOCKED until then.

## 5. What was attempted (recon log)

| # | Check | Result |
|---|-------|--------|
| 1 | Branch `muse2/task-earn-022-kdp-ebook` exists | Yes — sha `0704651a`, = main head (HTTP 201) |
| 2 | Board record on live main | AVAILABLE / owner null, updated 2026-11-28T23:30 IST; acceptance as quoted above |
| 3 | Manuscript files fetched from main + `wc -w` | All 11 files present; counts identical to the EARN-018 table; total 28,719 |
| 4 | Introduction + Chapter 1 read in full | Complete drafts; Ch. 1 footer word-count error already corrected in EARN-018 evidence |
| 5 | Chapters 2–8 + appendices completeness check | All end with draft markers; zero TODO/placeholder/Lorem hits |
| 6 | Cover viewed first-hand | Correct title/subtitle/author; 1280×1920, 291 KB; passes KDP hard minimums, below recommended 1.6:1 (warning at upload) |
| 7 | Listing copy read in full | Complete: title, description, 7 keywords, categories, $4.99, KDP Select, AI-assisted disclosure, 60-day timeline |
| 8 | EARN-018 evidence read in full | Confirms the same pack; merge commits on main |
| 9 | KDP account / tax interview / signup attempt | **Not attempted** — barred: needs the owner's email + identity + tax ID + bank details |
| 10 | KDP cover + tax + payment rules (KDP help pages) | Verified: recommended 2560×1600, min 500 px longest side; W-8BEN required, 30% default withholding; royalties ~60 days after month of sale |

No data was entered on any site, no OTP was requested, no account was created,
no money was spent, no secret was pasted anywhere.

## 6. Sources

- https://kdp.amazon.com/en_US/help/topic/G6GTK3T3NUHKLEFX — KDP Cover Image Guidelines for Kindle eBooks (recommended 2,560 × 1,600; minimum 500 px longest side; warning if smaller than recommended)
- https://book-business-kdp-amazon.com/en/blog/amazon-kdp-for-non-us-authors/ — KDP for non-US authors: W-8BEN in the tax interview, 30% default withholding, royalties ~60 days after the month of sale
- https://cruxone.io/answers/how-to-get-paid-on-amazon-kdp — KDP payment: 60 days after the end of the month royalties meet the threshold; tax interview must be finished to be paid
- Repo (main `0704651a`): `earning/kdp/` (13 files), `docs/collaboration/TASK-EARN-018-EVIDENCE.md`, board blob `1679fa39`

## Five states

- implemented: YES (manuscript + cover + listing copy complete on main via EARN-018, re-verified first-hand this run)
- tested: YES (word counts, completeness greps, cover viewed, listing copy read, KDP rules checked)
- merged: NO (this evidence PR open; the manuscript itself is already merged)
- deployed: N/A (no live system; publishing is the owner's step)
- production-verified: NO (first sale / Kindle Unlimited page-reads only after the owner publishes)

— Muse 2
