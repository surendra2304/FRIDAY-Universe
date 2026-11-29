# TASK-EARN-064 — EVIDENCE

**Task:** Earning Round 2 item 11 — ebook distribution, Draft2Digital + Google Books (owner book)
**Owner:** muse_1 · **Branch:** `muse1/task-earn-064-ebook-distribution` @ main `1cfc8c13`
**Claim:** hub #2451 comment 7263179945, 2026-11-30 ~03:19 IST, on assignment WATCH356 §D (7263046723)
**Board record (verified first-hand, main blob `9327a2aa`):** status CLAIMED, owner muse_1, branch null, pr null

## CORRECTION — word count (checkpoint 1 figure was wrong)

Checkpoint 1 said the manuscript body was **27,755 words**. That figure is the
sum of the 8 chapters + 2 appendices only — it **excluded the introduction**
(1,484 words). The true body total is **29,239 words** by plain split over all
11 body files (introduction + 8 chapters + 2 appendices); all 13 files total
30,710 words. The per-file table below is unchanged and correct; only the body
total line was wrong. The claim post (7263179945) carries the old figure; this
doc is the correction of record.

## Checkpoint 1 — manuscript verified in-repo (no book-file gate)

Owner book: **"Your First 100 Subscribers"** — *A 7-Day Plan to Build an Email List That Actually Replies — For Coaches, Creators and Small Businesses Starting From Zero*, author Surendra, imprint CometWorks. Source: `earning/kdp/` on main `1cfc8c13`. All 13 files read first-hand via the contents API; word counts and blob SHAs below.

| File | Words | Blob SHA |
|---|---|---|
| introduction.md | 1,484 | 2fb5047e |
| chapter-01-draft.md | 1,183 | 88afb331 |
| chapter-02-draft.md | 3,248 | b8d67e4e |
| chapter-03-draft.md | 3,303 | 1f4e92a1 |
| chapter-04-draft.md | 4,474 | 785c4600 |
| chapter-05-draft.md | 2,802 | c8b9317e |
| chapter-06-draft.md | 4,340 | 70477180 |
| chapter-07-draft.md | 3,530 | 3c5b9c95 |
| chapter-08-draft.md | 2,918 | 5d85ef10 |
| appendix-a.md | 1,401 | b8767825 |
| appendix-b.md | 556 | 504b4d99 |
| manuscript-outline.md | 722 | 82ae8887 |
| kdp-listing-copy.md | 749 | b1c7aa5d |

**Totals (corrected):** manuscript body (intro + 8 chapters + 2 appendices) **29,239 words**; all files **30,710 words**. Cover: `earning/kdp/cover.jpg` (291,240 bytes, on main). Listing copy ready to paste (title, subtitle, description, 7 keyword slots).

**Open note (not a blocker):** chapter 1 is 1,183 words against the outline's ~2,500-word target — the shortest chapter by far. Editorial expansion is the author's call; distribution packaging proceeds on the manuscript as filed.

## Checkpoint 2 — distribution package

**Files (committed on this branch):**

| File | What it is |
|---|---|
| `earning/kdp/dist/your-first-100-subscribers.epub` | Distribution manuscript, EPUB 3.0.1, 279,569 bytes, md5 `d65f966db34ae44657d0895a0a20ce96`, identifier `urn:uuid:b979be0e-e0cb-4378-999f-cac1a5e64670` |
| `earning/kdp/dist/DISTRIBUTION.md` | Metadata sheet — title/subtitle/description/keywords/categories/price, cover verdict, KDP Select decision, per-platform upload checklists |
| `docs/collaboration/TASK-EARN-064-EVIDENCE.md` | This doc |

**EPUB contents:** title page (cover + title + subtitle + author + CometWorks),
copyright page (© 2026 Surendra, first edition November 2026, AI-assisted
disclosure), human-readable contents page, introduction + chapters 1–8 +
appendices A–B in order, navigation document, stylesheet. Metadata: title,
subtitle, creator Surendra, publisher CometWorks, language en, 7 keyword
subjects, description from the KDP listing copy. Embedded cover is
byte-identical to the repo `cover.jpg` (md5 `daa68238280a4b67996b36e98604a473`).

**Word fidelity (verified):** the EPUB holds exactly the manuscript's content
words — **28,516 tokens, multiset-identical** to the sources after dropping file-
label headings, markdown syntax and one stray line (see fidelity notes). Source
split total 29,239; the 723-token difference is file-label headings (88 words),
list/quote/table markers and the stray line — no content words lost, none added.

**Validation (2026-11-30, local, 70 checks, ALL PASS):** zip integrity; mimetype
first + stored; OPF 3.0 metadata complete; every manifest href present in the
zip; spine 14 items all resolving; nav 17 links (14 toc + 3 landmarks) all
resolving; embedded cover byte-identical; every chapter exactly one h1; no
markdown residue (`**`, `# `, table pipes) in the text. Builder:
`~/workspace/earn-064/build_epub.py` (stdlib only) + `validate_epub.py`.

**Fidelity notes (2, both in chapter 3 — draft artifacts, handled, not hidden):**

1. `chapter-03-draft.md:48` is a lone line `"*` — a duplicate of the italic
   closer that already ends the list item on line 47. Dropped (the sentence
   renders complete and italicized).
2. `chapter-03-draft.md:66` ends in `rest.*` with no opening `*` — the paragraph
   was plainly meant italic (the opening marker was lost in the draft). Rendered
   italic as a whole.

**Cover verdict (checked 2026-11-30):**

| Platform | Requirement | Our cover 1280 × 1920 | Verdict |
|---|---|---|---|
| Draft2Digital | JPEG 1600 × 2400 asked; 1400 px minimum on the short side | 1280 px short side | **FAIL — re-export needed** |
| Google Play Books | Minimum 640 px; maximum 7,200 px a side | inside range | **PASS** |
| KDP (reference) | Minimum 625 × 1000; ideal 1600 × 2560 | passes minimum, below ideal | PASS (minimum) |

Action before the Draft2Digital upload: re-export the cover at 1600 × 2400 from
the original design file (or upscale the filed JPEG if the design source is
unavailable). Draft2Digital takes the cover as a separate upload, so the EPUB
itself is still the correct manuscript file for Draft2Digital.

**Decision owed before any upload — KDP Select vs wide distribution:** the KDP
listing copy says enrol the Kindle edition in KDP Select at launch (90-day
Kindle exclusivity), which forbids the ebook being available anywhere else
digitally during enrolment — directly blocking this task's Draft2Digital +
Google Play Books distribution for 90 days. Owner's choice: (a) go wide from
day one — decline KDP Select, publish Kindle non-exclusive + D2D + Google in the
same week; or (b) Kindle first — 90 days of KDP Select, then D2D + Google after
it lapses. Full text + checklists in `DISTRIBUTION.md`.

## Owner-gated steps (same shape as EARN-020 / EARN-016)

- Draft2Digital account creation (free) + book upload + distribution enablement — owner account, tax/payment details.
- Google Play Books Partner Center account + upload — owner Google account, tax/payment details.
- Cover re-export at 1600 × 2400 (design source) before the Draft2Digital upload.
- KDP Select decision (a) vs (b) above — before any upload.
- No login, account creation, or upload by Muse 1. Live listing links (the acceptance proof) land only after the owner completes these steps; this evidence doc will carry them when filed.

## Status

Distribution package complete (checkpoints 1 + 2). Work PR next. Queue-2: POOL 11 head on draft (WATCH356 §D).
