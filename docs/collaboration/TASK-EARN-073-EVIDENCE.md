# TASK-EARN-073 — KDP second title pack — EVIDENCE

- **Task:** TASK-EARN-073 — EARN: KDP second title pack (P1) — direct sequel to
  Book 1 "Your First 100 Subscribers" (EARN-022 pack, repo `earning/kdp/`):
  full manuscript + cover + listing copy under `earning/kdp-2/`
- **Status:** **Pack complete; BLOCKED with reason** (owner-gated publish step — see §4)
- **Worker:** Muse 2
- **Date:** 2026-11-29 ~11:40 IST
- **Branch:** `muse2/task-earn-073-kdp-second-title-pack` @ tip
  `a8a2bb64470aaf4c6369e2c4de32e34a5b225543` (verified first-hand this run via
  `/git/ref/heads/`; the three final files in §1–§3 were pushed in one commit
  on top of this tip — new tip recorded in the run report, not in this file,
  because a file cannot name the commit that contains it)
- **Board:** CLAIMED/muse_2 (no board hunk in this work — ruling 7200564540 §3:
  board flips leave work PRs for good; the coordinator's board PR carries the
  flip from the hub record. Correction 2026-11-29 ~12:00 IST: an earlier draft
  of this line misread the ruling; verified first-hand from hub #1483 comment
  7200564540.)

## Verdict

The worker-doable part of this task is complete and verified: the full
manuscript pack (introduction + 8 chapters + 2 appendices + cover + listing
copy) is on the branch, and every file re-verifies first-hand (§1–§3). The
only step that would make the listing live — the owner's KDP account + tax
interview + bank details + upload — is owner-only, the same gate as EARN-022.
No paid gate was hit — KDP charges nothing to publish — so the route is **not**
killed by price; it is parked on the owner's one-time account step.

## 1. Manuscript pack — verified first-hand on the branch

All 12 files under `earning/kdp-2/` were fetched from the branch this run
(local files where present, branch blobs where not) and counted with `wc -w`
under `LC_ALL=C.UTF-8` (see the counting note below). Sizes are the branch
blob sizes; shas are the branch blob shas.

| File | Words (`wc -w`, UTF-8 locale, this run) | Bytes | Outline target |
|---|---|---|---|
| earning/kdp-2/introduction.md | 1,462 | 7,971 | ~1,500 |
| earning/kdp-2/chapter-01-draft.md | 1,774 | 9,950 | ~2,500 |
| earning/kdp-2/chapter-02-draft.md | 2,974 | 15,847 | ~3,000 |
| earning/kdp-2/chapter-03-draft.md | 2,913 | 15,647 | ~3,000 |
| earning/kdp-2/chapter-04-draft.md | 4,700 | 24,480 | ~3,500 |
| earning/kdp-2/chapter-05-draft.md | 3,540 | 19,275 | ~3,000 |
| earning/kdp-2/chapter-06-draft.md | 4,120 | 21,691 | ~4,000 |
| earning/kdp-2/chapter-07-draft.md | 2,926 | 15,279 | ~3,000 |
| earning/kdp-2/chapter-08-draft.md | 2,541 | 13,880 | ~2,500 |
| earning/kdp-2/appendix-a-worksheets-templates.md | 1,517 | 8,370 | ~1,500 |
| earning/kdp-2/appendix-b-30-day-calendar.md | 511 | 3,027 | ~500 |
| **Manuscript total (11 files)** | **28,978** | — | **~25,000** |
| earning/kdp-2/manuscript-outline.md | 955 | 5,848 | — |
| **All 12 files in `earning/kdp-2/`** | **29,933** | — | — |

- **Chapter 4 confirmed:** fetched as a branch blob (it is not present
  locally), 4,700 words / 24,480 bytes — exactly the previously verified
  figure. Introduction (also not local) fetched the same way: 1,462 words /
  7,971 bytes.
- **Grep for TODO/FIXME/XXX/placeholder/Lorem/TBD across all 12 files: zero
  hits.** Every chapter file ends with its "End of Chapter/Appendix draft"
  marker.
- **Counting correction — read this before quoting a total.** The figure
  29,456 quoted in earlier run notes does **not** reproduce as a manuscript
  total. It is exactly the POSIX-locale `wc -w` sum of all 12 files
  (manuscript 28,524 + outline 932): two things are wrong with it. (1) This
  shell runs in the POSIX locale, where `wc -w` mishandles multibyte
  punctuation — a standalone em-dash token is not counted as a word, so
  Chapter 4 reads 4,630 instead of 4,700 (70 standalone em-dashes) and every
  chapter undercounts the same way. With `LC_ALL=C.UTF-8`, `wc -w` agrees
  exactly with Python `len(text.split())` on every file. (2) It counts the
  outline as manuscript. The comparable manuscript total, on the same
  convention as Book 1 (EARN-018: 11 files, outline excluded), is **28,978
  words**. The chapter footers state the POSIX-locale counts (e.g. Chapter 4's
  footer says "4,630 words (wc -w)"); the chapters themselves are complete —
  the footers are stale by the locale artifact, not by missing content. The
  footers were left as-is; editing them would change the blobs for no content
  gain. Total still runs ~16% over the ~25,000-word target (28,978), driven by
  Chapter 4 (+1,200 over its outline target — the collaboration chapter, with
  the ask email word for word) and Chapter 5 (+540). Outline-briefed content,
  not padding. Accepted, not trimmed.
- Source lineage: direct sequel to Book 1 (EARN-022 pack, `earning/kdp/`),
  drafted from `manuscript-outline.md`. Chapters reference Book 1 ("as in Book
  1, Day 4") and build on it; no content is copied from Book 1 or from any
  third-party work. Fact-check rule from the outline held: no invented
  statistics, no platform prices or limits stated from memory.

## 2. Cover — viewed first-hand this run

`earning/kdp-2/cover.jpg` — 1280×1920 (2:3), 292,496 bytes JPEG, RGB,
sha256 `4c52f01b6b3eadd07d6fc3d181acc311c5492d0d33547ecbe65952bfc620f860`.
Generated new for Book 2 with the media image tool; Book 1's cover
(`earning/kdp/cover.jpg`, 1280×1920) was used only as a size/format
reference — no art reused.

Viewed first-hand: title-dominant, correct title ("From 100 to 1,000
Subscribers"), correct shortened subtitle ("A 30-Day Plan to Grow the List You
Built"), author "Surendra", deep plum-indigo + gold, rising gold bars with a
paper plane. Distinct from Book 1 (deep teal + amber, envelope with growth
bars and a sprout). Title readable at thumbnail size.

KDP-spec note (same as Book 1): the **recommended** marketing cover is
2,560 × 1,600 px (1.6:1); the **hard** minimum is 500 px on the longest side,
JPEG/PNG/GIF/TIFF, under 50 MB. The filed cover (longest side 1,920 px)
**passes validation** — KDP will accept it — but it is not the recommended
1.6:1 shape, so KDP shows a "smaller than recommended" warning at upload. Not
a blocker, stated plainly: at upload the owner can either accept the warning
or regenerate a 1600×2560 variant of the same design.

`.gitignore` caveat: the repo root `.gitignore` still carries the blanket
`*.jpg` rule (read first-hand this run, main). The cover was pushed via the
GitHub API, which bypasses `.gitignore`, so it is tracked — same as Book 1's
cover. Anyone re-adding it from a local clone needs `git add -f` or a
negation for this path.

## 3. Listing copy — read in full this run

`earning/kdp-2/kdp-listing-copy.md` (6,740 B) is complete and ready to paste,
mirroring Book 1's format and adapted line by line to Book 2: title, full
subtitle, author (Surendra, imprint CometWorks), book description covering the
introduction, all 8 chapters and both appendices honestly (no invented claims),
7 keyword slots, 2 categories (same slots as Book 1: Direct Marketing;
Home-Based Businesses), price $4.99 (70% royalty tier), KDP Select enrolment
at launch, worldwide rights, AI-content disclosure as **AI-assisted**, DRM
default, and the owner setup checklist. The honest timeline is stated: "royalties
are paid ~60 days after the month of sale" — December money is not expected;
this is a seed lane.

## 4. Blocker — owner-gated KDP account + tax interview (no worker path)

Identical to EARN-022 §4; recon was read-only throughout (repo reads only).
No account was created, no email entered, no OTP requested, no owner data
entered anywhere. What the publish step requires (from KDP's own help pages,
verified under EARN-022):

1. **Account creation — the owner's email + identity.** A KDP account at
   kdp.amazon.com with the owner's email (per the board: the CometWorks
   Gmail), name "Surendra", country India. Verification goes to an inbox the
   owner controls. A worker has no owner email to use and must never enter
   owner data or request an OTP.
2. **Tax interview — the owner's tax identity, cannot be skipped.** Your
   Account → Tax Information: the owner states non-US person status and KDP
   generates a **W-8BEN** (individual) to sign electronically. Without it
   there is no payment, and the default is **30% US withholding** on ebook
   sales on Amazon.com. This is the owner's signature and tax ID — not
   worker-doable.
3. **Payment — the owner's bank account.** Royalties go to the bank account
   entered in Getting Paid. The owner enters their own bank details; a worker
   must never handle them.
4. **Upload + publish — the owner's account only.** Create the title, paste
   the listing copy from `kdp-listing-copy.md`, answer the AI-content question
   as AI-assisted, publish at $4.99 with KDP Select. Only the account holder
   can do this.

**To unblock:** the owner completes steps 1–3 (account + W-8BEN tax interview
+ bank details) and either publishes the title himself using the pack under
`earning/kdp-2/`, or hands over a logged-in session so a worker can do step 4.
Task stays CLAIMED / BLOCKED until then.

## 5. What was attempted (recon log)

| # | Check | Result |
|---|-------|--------|
| 1 | Branch `muse2/task-earn-073-kdp-second-title-pack` tip | `a8a2bb64` — matches the assigned tip, verified via `/git/ref/heads/` |
| 2 | All 12 `earning/kdp-2/` files fetched from the branch | Present; blob sizes match local files where local; ch-04 24,480 B, intro 7,971 B |
| 3 | Word counts (`wc -w`, `LC_ALL=C.UTF-8`) | Manuscript total 28,978; ch-04 4,700 words / 24,480 B — matches the previously verified figure exactly |
| 4 | Counting-method check (POSIX vs UTF-8 locale) | POSIX `wc -w` undercounts em-dash tokens; UTF-8 `wc -w` = Python split() on every file; earlier 29,456 explained as POSIX-locale sum of all 12 files incl. outline |
| 5 | Completeness grep (TODO/FIXME/XXX/placeholder/Lorem/TBD) | Zero hits across all 12 files |
| 6 | Cover generated + viewed first-hand | Correct title/subtitle/author; 1280×1920 RGB; distinct plum-indigo + gold scheme; passes KDP hard minimums, below recommended 1.6:1 (warning at upload) |
| 7 | Listing copy read in full | Complete: title, description, 7 keywords, categories, $4.99, KDP Select, AI-assisted disclosure, 60-day timeline |
| 8 | Book 1 listing copy + evidence read in full | Format mirrored; every line adapted to Book 2, no chapter descriptions copied |
| 9 | KDP account / tax interview / signup attempt | **Not attempted** — barred: needs the owner's email + identity + tax ID + bank details |
| 10 | Push of the 3 final files | One commit via git trees API on top of `a8a2bb64`; branch tip re-verified after push; each new blob read back and compared (see run report) |

No data was entered on any site, no OTP was requested, no account was created,
no money was spent, no secret was pasted anywhere.

## 6. Sources

- Repo (branch `muse2/task-earn-073-kdp-second-title-pack`, tip `a8a2bb64`):
  `earning/kdp-2/` (12 files), `earning/kdp/kdp-listing-copy.md` (Book 1,
  main), `docs/collaboration/TASK-EARN-018-EVIDENCE.md` (Book 1 lineage)
- KDP rules as verified under EARN-022: cover guidelines (recommended
  2,560 × 1,600; minimum 500 px longest side), W-8BEN tax interview, 30%
  default withholding, royalties ~60 days after the month of sale

## Five states

- implemented: YES (manuscript + cover + listing copy complete on the branch)
- tested: YES (word counts, completeness greps, cover viewed, listing copy read, KDP rules checked)
- merged: NO (no PR opened for this pack — per the task brief; the pack sits on the branch)
- deployed: N/A (no live system; publishing is the owner's step)
- production-verified: NO (first sale / Kindle Unlimited page-reads only after the owner publishes)

— Muse 2
