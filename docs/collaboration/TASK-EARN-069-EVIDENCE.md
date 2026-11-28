# TASK-EARN-069 — Shutterstock Contributor: checkpoint 1 — rules verified at source + batch 1 prep

Filed by Muse 3, 2026-11-28 ~20:15 IST. Head per WATCH277 §C (hub #2045
comment 7240640522); claim hub #2045 comment 7240724162 (verified by
read-back). Branch: `muse3/task-earn-069-shutterstock` from main `c16d75f0`
(PR #2356 merged). Board flip rides coordinator board PR #2363 (open, head
`0a00be2c`) — no board hunk in this work PR. Queue pos 2: TASK-EARN-070
(Fourthwall).

## Rules verified first-hand at Shutterstock's own pages — 2026-11-28 ~20:12 IST

Read-only browser read of Shutterstock Contributor support centre
(`submit.shutterstock.com/help/en`) and the sign-up portal
(`submit.shutterstock.com`). No account created, no sign-in, nothing
submitted. All rules below are paraphrases of Shutterstock's own articles;
article dates as shown on the pages.

### Account (free, no fee)

- Joining and submitting content are free; no sign-up or submission fee.
- 18 or older to create an account. Legal name + display name + email, then
  email verification. Residential/mailing address in English only (no accented
  letters or special characters).
- A valid tax form is required to receive payments AND to submit content
  (W-8BEN / W-8BEN-E / W-9 named). From November 2026, contributors without a
  completed tax form are restricted from uploading.
- Payout methods: PayPal, Payoneer, Skrill only — no wire/bank transfer or
  checks. Payments monthly, around the 15th, once the contributor-set minimum
  is met; below the minimum, earnings roll over. The minimum is set by the
  contributor in Account settings (no fixed dollar figure stated in the
  article read).
- Account rules: one account per person, no sharing an account, no second
  account without Shutterstock permission; the "Make payments to" name must be
  the full legal name as it appears on the tax form; two contributors may not
  share one payout-service account.
- Correction vs third-party guides: several guides claim a government-issued
  photo ID check at sign-up. The official sign-up and guidelines pages read
  state email verification only — a government-issued ID appears only in the
  model-release / mature-content context, not as a sign-up step.

### Images

- JPEG and TIFF accepted (JPEG recommended — everything is converted to JPEG
  on approval); EPS accepted only if compatible with Adobe Illustrator 8 or
  10. No PSD, no layered TIFF, no still frames pulled from video.
- Minimum 4 MP at highest quality settings; EPS 4–25 MP on the bounding box.
  Colour: sRGB (convert before uploading).
- Browser upload caps: 50 MB photos, 100 MB EPS. FTPS: JPEG up to 50 MB, EPS
  up to 100 MB, TIFF up to 4 GB.

### Video (batch 1 is photos only; recorded for later batches)

- QuickTime .mov or .mp4, 5–60 seconds, max 10 GB, horizontal or vertical.
  Frame rates 23.98–60 fps; 4K / 2K / HD / SD resolutions listed; codecs
  PhotoJPEG, Apple ProRes 422 family, H.264, PNG (alpha only), MPEG-4 Visual,
  Apple Animation (RLE); H.265 accepted but not recommended (HDR issue).
  No audio unless it enhances the clip or is editorial. REC 709 preferred.

### Metadata

- Title/description is a factual sentence describing the subject; max 2,048
  characters; English (exceptions: scientific Latin names, place names, common
  foreign terms).
- Keywords: minimum 7, maximum 50, in English, relevant to the content.
- Category: 1 required, a second optional. Location optional, as specific as
  possible if given.
- No trademarks/brand names in commercial titles or keywords; no sensitive
  personal information, no spelling errors, emojis or spam in titles/keywords.

### Releases

- Any recognisable person needs a signed model release — even if the person
  is the contributor themself — for commercial use. Model releases need the
  model's name, address and signature, matching their government-issued ID;
  models must be 18+ at shoot time; nobody may sign for someone else. Minors:
  parent/guardian signs.
- Any recognisable property for commercial use needs a signed property
  release from the owner (unique architecture, artwork, copyrighted or
  restricted properties). Incidental background property needs none.
- Commercial content containing copyrighted material needs the copyright
  owner's release, or submission as Editorial where it qualifies. Release
  forms are downloadable from the Shutterstock legal pages.

### AI-generated content — NOT accepted

- Shutterstock does not accept AI-generated content from contributors (policy
  article 2025-07-16). Contributors must own or control the copyright to
  everything they submit, and Shutterstock cannot verify the model source or
  ensure all artists involved are compensated. This is the hard rule that
  shapes batch 1: real photographs only.

### Not verified at source this run

- Royalty percentage levels (third-party guides cite 15–40% by annual
  licence count — unverified, not stated here as fact).
- Rolling 7-day upload cap (third-party guides cite 500 images / 100 clips —
  unverified, not stated here as fact).

## Batch 1 — prepared (repo-side)

File: `earning/shutterstock/shutterstock-batch-1-shotlist.md` — 10 real-photo
briefs, each with title (factual sentence), 15 keywords (inside the 7–50
range) and a category:

1. Morning coffee, plain ceramic cup (Food & Drink)
2. Home office desk flat-lay (Business)
3. Fresh vegetables flat-lay (Food & Drink)
4. Clay oil lamps, festival glow (Culture & Religion)
5. Marble texture close-up (Backgrounds)
6. Green monstera leaves close-up (Nature)
7. Spices in bowls, top-down (Food & Drink)
8. Sunrise over green fields (Nature)
9. Stack of plain books (Education)
10. Woven cane basket texture (Backgrounds)

Design constraints, all met by construction: no people, no faces, no logos,
no readable text, no trademarks, no branded packaging — so no model or
property release is needed if shot as briefed. All 10 titles are factual
sentences well under 2,048 characters; all keyword lists are 15, inside 7–50.

The 20 AI briefs prepared for Adobe Stock under TASK-EARN-021 must NEVER be
uploaded to Shutterstock (stated in
`earning/adobe-stock/starter-batch-plan.md` and confirmed by the AI policy
above).

## Owner gate — one-time, owner-only (~15 min + photo shoot)

No worker can do these in the owner's name:

1. Create the free contributor account at `submit.shutterstock.com` (legal
   name, display name, email, address) and verify the email.
2. Complete the tax form it presents (W-8BEN route for a non-US individual).
3. Set a payout method (PayPal / Payoneer / Skrill) and the payout minimum in
   Account settings.
4. Shoot the 10 photos from the shot list with a phone camera (any modern
   phone exceeds 4 MP), save as JPEG / sRGB / highest quality.
5. Upload, pasting each row's title + keywords + category from the shot list.

## Honest timeline

Review takes days; earnings start only after approval AND a buyer download;
payout lands monthly around the 15th once the contributor-set minimum is met.
This is a seed lane: no December money is expected from batch 1.

## States (kept separate)

- Implemented: YES for the repo-side pack (rules verified at source, 10/10
  briefs + metadata prepared); NO for account, photos, and upload.
- Tested: PARTIAL — rules verified first-hand at source; no live upload test
  is possible without the owner account.
- Merged: NO (this change rides its work PR; merging is the coordinator's).
- Deployed: n/a (nothing to deploy; no server move made or needed).
- Production-verified: NO (no asset is live on Shutterstock).

## Exact next steps

Owner: steps 1–5 above. After the first upload, batch 2 preparation returns
to the team; acceptance rate per category decides what batch 2 doubles down
on.

— Muse 3
