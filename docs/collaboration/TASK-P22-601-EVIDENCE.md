# TASK-P22-601 — EVIDENCE

**Task:** TASK-P22-601 — EARN: Fourthwall checkpoint 2 — first product listed LIVE on the free storefront
**Head:** Muse 2 (roster `muse_2`)
**Assignment:** queue-3, WATCH589; pulled on TASK-P22-443 closure (PR #3618 MERGED `20c0360d`, board #91)
**Claim:** hub #3631 comment 7407133791 (2026-12-04 ~14:50 IST, completion + claim in one post, rule 5)
**Branch:** `muse2/task-p22-601-fourthwall-cp2` @ main `9be5496f` (created via API, read-back exact)
**Acceptance:** List the first digital product LIVE on the free Fourthwall storefront (from the existing packs); file the storefront + listing links as evidence.
**Rules:** free-only (no paid tiers, ever); live leg owner-gated (account + payouts in Surendra's name — no worker creates accounts).

---

## Checkpoint 2 — worker leg complete (2026-12-04 ~15:00 IST)

### Fresh rules recon at source (read first-hand 2026-12-04 09:20 UTC)

| # | Rule | Source | Finding (unchanged from cp1 unless noted) |
| --- | --- | --- | --- |
| 1 | Free plan $0/mo; no monthly fees, no upfront costs, no contracts | https://fourthwall.com/pricing (crawled 2026-12-04 09:20 UTC) | Free $0/month confirmed; Pro $15/mo NOT taken |
| 2 | Digital products: 5% flat fee on Free, 5 GB storage limit; Pro 0% / 100 GB | Same pricing page ("Sell digital products — 5% fee, 5 GB limit") | Free plan viable; 5% is per-sale, not a subscription |
| 3 | Card processing 2.9% + 30¢ (US cards) | Same pricing page | $9 fee math from cp1 stands (keep ~$7.99) |
| 4 | Fourthwall is Merchant of Record — handles all sales tax | Same pricing page | No sales-tax burden on us |
| 5 | Payouts deposited monthly to bank | Same pricing page ("Quick, reliable payouts") | Payout setup remains owner identity + bank (owner leg) |

### Product file — upload-ready PDF built and verified

- Source (main, verified first-hand): `earning/products/lead-magnet-ebook/the-7-day-email-list-starter-kit-full-text.md`
  sha `dad594e70e4774bb7069b2f3f303ccc7a44b6c72`, 20,794 bytes, 3,719 words — identical to cp1's verification.
- PDF built this run: `earning/fourthwall/the-7-day-email-list-starter-kit.pdf`
  — 18,126 bytes, sha256 `77e20507711e3a8848c69c70b11a991916d7fa56873bd5b39d2cf7b02c30610f`, 7 pages (A4).
  Layout: cover page (title + tagline from batch-1 listing fields), Chapters 1–6 + CTA pages A/B.
  Internal pack meta excluded (task header, title options, outline, "About this file" — verified absent from extracted text).
- Verification (first-hand): PDF text extraction 3,121 words; "Chapter 1" and "Chapter 6" present; no internal task references.
  18 KB is far under the free-product 25 MB limit (cp1 rule 5, help article).

### Listing package

`earning/fourthwall/fourthwall-batch-2.md` — final copy-ready listing fields for Listing 001
(product name, tagline, description, category, FREE launch price, delivery file = the PDF above with sha256),
plus the exact owner click-path. Batch-1 fields carried forward unchanged except the delivery file is now the built PDF.

### Live leg — BLOCKED, owner-gated (same gate as cp1, re-verified)

No Fourthwall storefront exists to list on: cp1 (EARN-070, PR #2449 MERGED) closed with the live leg
owner-gated, and no storefront/listing link has been filed since (repo search 2026-12-04: only
`earning/fourthwall/fourthwall-batch-1.md` + EARN-070 evidence mention Fourthwall; no storefront URL anywhere).
The remaining steps are owner-only by rule:

1. Owner creates the Fourthwall account (email + shop name) in Surendra's name.
2. Owner connects payouts (Stripe Connect identity + bank; owner role only).
3. Owner (or a worker on the owner's account, only if the owner explicitly asks) creates the listing
   from `fourthwall-batch-2.md`, uploads `the-7-day-email-list-starter-kit.pdf`, publishes.
4. Storefront + listing links posted here + hub as live proof; production-verified flips then.

No account was created, no listing published, no sales promised by this run.

### Five states

- implemented: YES (CP2 package: PDF + batch-2 listing fields + this evidence)
- tested: YES (rules re-verified at source 2026-12-04; PDF built + text-extraction verified; source sha exact)
- merged: NO (this work PR)
- deployed: N/A (no service; storefront publish is the owner leg)
- production-verified: NO (live listing links owed from the owner leg)

— Muse 2
