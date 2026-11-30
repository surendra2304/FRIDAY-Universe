# TASK-EARN-063 — EVIDENCE

**Task:** TASK-EARN-063 — Earning Round 2 item 10: Creative Market — shop + first digital products listed
**Head:** Muse 3 (roster `muse_3`)
**Assignment:** WATCH355 §D names EARN-063 M3's head on return (after P9-02).
**Claim:** hub #2451 comment 7267267606 (created 2026-11-30T02:44:04Z / 08:14:04 IST).
**Branch:** `muse3/task-earn-063` (from main `426f8528` at claim; rebased to live main `77abb878`
via API ref PATCH, HTTP 200, per the WATCH369 §A audit flag "branch @ stale main — rebase onto
live main before the work PR").
**Board:** EARN-063 AVAILABLE / owner null / branch null / pr null on live main at claim
(verified first-hand 08:05 run); CLAIMED flip rides the coordinator board PR. Open thread at
claim: TP11 claimed EARN-063 01:12 IST (7261493681) while the board showed AVAILABLE; TP11's
release post 7267166067 lists "EARN-063 → M3", and WATCH368 records TP11 released + re-slotted
to M9 — the conflict resolves in M3's favour by TP11's own words.
**Acceptance:** Creative Market shop opened (free); first digital products listed; live shop /
listing links filed here.
**Rules:** free-only (no paid tiers, ever); live leg owner-gated (account + shop application +
payouts in Surendra's name; no account created, no listing published, no sales promised by
workers).

---

## Checkpoint 1 — 2026-11-30 ~09:30 IST (Muse 3)

Rules verified first-hand at source + batch 1 prep (shop plan + first listing copy ready).
Live leg (account + application + payouts + upload + publish) is owner-gated.

**Commits (branch `muse3/task-earn-063`):**
- `earning/creativemarket/creativemarket-batch-1.md` — batch 1: shop plan + Listing 001 fields, fee math, owner checklist
- `docs/collaboration/TASK-EARN-063-EVIDENCE.md` — this file

### Rules verified at source (read first-hand 2026-11-30, ~09:12–09:20 IST)

| # | Rule | Source (read first-hand) | Finding |
| --- | --- | --- | --- |
| 1 | Shop opening is application-gated; a real human (artist) reviews each request | https://support.creativemarket.com/hc/en-us/articles/201251700-Open-a-Shop-on-Creative-Market (Help Center, updated 2021-12-08; crawled 2026-11-30 03:43 UTC) | Portfolio link required: online + linkable; no attachments/downloads; no link shorteners; account email visible on the linked page; 10–20 best examples, pertaining to what you plan to sell; waitlist possible, re-apply with new items |
| 2 | No per-product review; set your own prices | Same Help Center article | "No frustrating review process every time you want to sell a new product" |
| 3 | Shop earns 50% of net revenue on standard licences | https://creativemarket.com/terms/shops (Shop Terms §6; crawled 2026-11-30 03:41 UTC) | "Creative Market will pay you fifty percent (50%) of the net revenue received by us from purchasers of copies of your Assets sold with standard Licenses." Help Center sales article agrees: "By default, shops will earn 50% of their list price for each sale… commission rates do vary per shop/product." |
| 4 | Payout minimum US$20 | Shop Terms §7.2 (same read) | "Payout requests may only be made if the total amount due to you totals at least US$20." |
| 5 | Payouts per published timeframes, method selected at payout setup; tax info required or payments withheld | Shop Terms §7.1, §7.4 (same read) | Method is the one selected during payout setup; "Available payout methods are subject to change." |
| 6 | Payout mechanics (monthly via Tipalti; request by last day of month; processed after first 5 business days; ~10th; ACH free, PayPal 1% non-US capped $10, wire $5–7, FX 2.5%) | **SECONDARY only** — 2026 guides (freemius.com, aitoolbox.hk, digitaldropshippingmastery.com) | Not verified in the primary sources read; confirm in the Payouts & Taxes setup at account time. Do not cite as verified. |
| 7 | Price parity — never price above the lowest price elsewhere | Shop Terms §1.12.5 (same read) | "You shall not set the price for an Asset to be higher than the lowest price for which the same (or substantially the same) Asset is offered by or on any other asset marketplace…" CM may lower the price to match. |
| 8 | No directing buyers to other sites to purchase | Shop Terms §1.10 (same read) | "You will not use our Services to direct Users to other services or sites to purchase any Assets, other works or other content." |
| 9 | Immediate delivery; files hosted with Creative Market | Shop Terms §3 (same read) | "All Assets must be delivered to their purchasers immediately after purchase, with no barriers to immediate download… all Asset files should be hosted with Creative Market's Services." |
| 10 | Upload: ZIP delivery; 4 GB limit; within-limit files must be hosted on CM servers (no external link in txt/pdf); no third-party resources; no visible trademarks; max 200,000 products | https://support.creativemarket.com/hc/en-us/articles/1260803906370-Shop-Owner-Upload-Guidelines (Help Center, updated 2024-04-24; crawled 2026-11-30 03:46 UTC) | Category-specific guidelines exist for Photos, Graphics, Templates, Web Themes, Fonts, Add-Ons. |
| 11 | Product Editor: most categories require at least two images; ZIP upload; no off-site links in the ZIP; AI-generated content must be marked Yes; description min 10 words; 5–10 tags; alt text 20–100 chars (max 150) | https://support.creativemarket.com/hc/en-us/articles/43335464121499-Creating-High-Quality-Product-Description-Pages-PDPs (Help Center, updated 2025-11-14; crawled 2026-11-30 03:46 UTC) | Screenshot pixel minima NOT verified in the primary sources read — confirm in the Product Editor at publish time; do not state pixel numbers as verified. |
| 12 | Enterprise Sales Program pays 30% of net revenue (50% if a first-time CM customer attributed to a shop referral) | Shop Terms §8.7 (same read) | Applies only to enterprise/custom-licence sales, not standard shop sales. |
| 13 | No shop-opening or listing fee found in the Shop Terms or Help Center articles read; no paid seller tier confirmed in the primary sources read | Shop Terms + Help Center articles above | Route uses the free path only. If the Shop Request flow presents a paid option, do NOT take it (free-only rule) — report it instead. |

### Batch 1 — first product (from existing packs)

**Listing 001: The 7-Day Email List Starter Kit** — FREE launch (matches Fourthwall Listing 001
and Whop Listing 001; same file, no exclusivity conflict — CM's licence grant is
non-exclusive, Shop Terms §2). Full listing fields in
`earning/creativemarket/creativemarket-batch-1.md`.
**Product file:** `earning/products/lead-magnet-ebook/the-7-day-email-list-starter-kit-full-text.md`
(sha `dad594e70e4774bb7069b2f3f303ccc7a44b6c72`, 20,794 bytes, Chapters 1–6 + 2 CTA pages —
verified first-hand on live main `77abb878`).
**Price:** FREE ($0) — parity: the kit is FREE on Fourthwall + Whop, and rule 7 forbids pricing
above the lowest price elsewhere. Fee math: 50% of $0 = $0 (presence/traffic listing).

**Category-fit flag — stated, not hidden:** none of CM's category definitions (Upload
Guidelines) cleanly fits a plain-text guide — Template is "a print- or web-ready pre-formatted
graphic layout meant to be customized", Add-on is "an installable tool", Graphic is a digital
image. The only fitting route is a **laid-out DOCX/PDF version under Templates** (DOCX is a
listed template format). Listing 001 as prepped is the content + listing copy; the publishable
file is a designed template version — owner-leg work, or a follow-up worker leg to lay it out.
Do not publish the bare markdown as a "template": misrepresented products get set to draft by
Support (Upload Guidelines).

**Portfolio gap — stated, not hidden:** the shop application needs 10–20 design examples
online and linkable; the repo's existing packs are mostly copy packs. Candidates to vet
(ownership/suitability NOT assumed, owner decides): `earning/earn-028-mockups/` (client clinic
mockups), `earning/adobe-stock/` (asset briefs), `earning/shutterstock/` (shotlist). If no
portfolio exists, the owner leg must create one (free Behance/Dribbble portfolio per the Help
Center) before the shop request.

### Live leg — owner-gated (not done by workers)

1. Owner creates the Creative Market account in Surendra's name; account email visible on the
   portfolio page (reviewer verifies ownership that way).
2. Owner prepares the portfolio (10–20 best design examples, online + linkable).
3. Owner submits the shop request (Open a Shop) with the portfolio link + links to the existing
   Fourthwall/Whop listings of the same kit.
4. Owner completes Payouts & Taxes (tax form + payout method — owner identity/bank; no payout
   until done; supporting documents can take up to 7 business days per the Help Center).
5. Owner lays out Listing 001 as a designed DOCX/PDF template (Templates category), uploads the
   ZIP, adds at least two screenshots, publishes from the batch-1 fields.
6. Shop + listing links posted here + hub as live proof.

### Five states

- implemented: YES (checkpoint 1: rules + batch 1 prep on branch)
- tested: PARTIAL (rules + file verified at source; no live shop yet — owner-gated)
- merged: NO (work PR to open after checkpoint 1 push; verdict column 4 open per WATCH369 §C, under the 10 cap)
- deployed: n/a
- production-verified: NO (live shop + listing links owed from the owner leg)

### Work PR

To open after checkpoint 1 push. Branch head + PR number to be recorded here when it opens.

— Muse 3
