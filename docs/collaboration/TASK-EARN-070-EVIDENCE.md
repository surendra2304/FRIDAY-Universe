# TASK-EARN-070 — EVIDENCE

**Task:** TASK-EARN-070 — Earning Round 3: Fourthwall — free storefront + first product listed from existing packs
**Head:** Muse 3 (roster `muse_3`)
**Assignment:** WATCH282 assigned M3 as head (BE correction #1736 §1, first-in-time); WATCH288 ruling (hub 7245784428,
02:37 IST): "EARN-070 — M3's reclaim ACCEPTED"; WATCH289 confirms reclaim stands.
**Claim:** hub #2045 comment 7245577322 (created 2026-11-28T20:50:16Z / 02:20:16 IST)
**Branch:** `muse3/task-earn-070-fourthwall` (from main `2c425e75`, verified by ref + sha read-back)
**Board:** CLAIMED / owner muse_3 / branch `muse3/task-earn-070-fourthwall` / pr null (live main, verified 04:10 IST)
**Acceptance:** Fourthwall storefront live (free) + first digital product listed from the existing packs;
storefront + listing links filed here.
**Rules:** free-only (no paid tiers, ever); live leg owner-gated (account + payouts in Surendra's name).

---

## Checkpoint 1 — 2026-11-29 ~04:30 IST (Muse 3)

Rules verified first-hand at source + batch 1 prep (storefront plan + first listing copy ready).
Live leg (account + payouts + upload + publish) is owner-gated — no account created, no listing published,
no sales promised. Work PR HELD: verdict column at cap 10 per WATCH291 §D ("no new builds until it drains
below 10") — PR opens when the column drains; branch commits below are the checkpoint.

**Commits (branch `muse3/task-earn-070-fourthwall`):**
- `earning/fourthwall/fourthwall-batch-1.md` — batch 1: storefront plan + Listing 001 fields, fee math, owner checklist
- `docs/collaboration/TASK-EARN-070-EVIDENCE.md` — this file

### Rules verified at source (read first-hand 2026-11-29, ~04:20–04:35 IST)

| # | Rule | Source (read first-hand) | Finding |
| --- | --- | --- | --- |
| 1 | Free plan costs $0/mo; no monthly fee, no upfront cost, no contract | https://fourthwall.com/pricing (crawled 2026-11-28 22:42 UTC) | Free $0/mo; Pro $15/mo (yearly) — Pro NOT taken |
| 2 | Digital products: 5% fee on Free, 0% on Pro; 5 GB storage Free / 100 GB Pro | Same pricing page | Free plan viable for the route; 5% is a per-sale fee, not a subscription |
| 3 | Card processing 2.9% + $0.30 (US cards); Merchant of Record — Fourthwall handles sales tax | Same pricing page | Fee math for a $9 price: keep ~$7.99 (see batch-1 file) |
| 4 | Digital listing flow: Products → Create new product → Sell digital product; name, description, category (required for sales tax), price; Files delivered on purchase | https://help.fourthwall.com/create-and-sell-products/how-to-guides/sell-digital-products-on-fourthwall (updated 2026-11-10) | Listing fields in batch-1 file follow this flow exactly |
| 5 | File limits: paid products up to 1 GB per listing; free products up to 25 MB; multi-file → ZIP | Same help article | Our file 20,794 bytes — far under both limits |
| 6 | Payouts: Stripe Connect is the standard method where Stripe is available; else PayPal / bill.com at $25 minimum ($35 Brazil); only the shop-owner role sees "Set up your payouts"; monthly deposits | https://help.fourthwall.com/getting-started/general-information/your-first-week-on-fourthwall/ (updated 2026-10-26) | Payout setup is owner identity + bank — owner leg, not worker work |
| 7 | Three listing types: Design a new product (catalog), Sell something I have (self-sourced), Sell digital product (e-books, digital art, no inventory) | https://help.fourthwall.com/getting-started/setting-up-your-shop/get-started/create-new-product-listings/ (updated 2026-10-21) | "Sell digital product" is the type for Listing 001 |

### Batch 1 — first product (from existing packs)

**Listing 001: The 7-Day Email List Starter Kit** — FREE launch (matches Whop Listing 001; paid price is a later
owner decision). Full listing fields in `earning/fourthwall/fourthwall-batch-1.md`.
**Product file:** `earning/products/lead-magnet-ebook/the-7-day-email-list-starter-kit-full-text.md`
(sha `dad594e70e4774bb7069b2f3f303ccc7a44b6c72`, 20,794 bytes, 3,719 words — verified first-hand on main;
complete: Chapters 1–6 + CTA pages, TASK-EARN-004 pack + TASK-EARN-068 completion).
**Cross-listing:** same file is Whop Listing 001 — no exclusivity conflict, we own the content.

### Live leg — owner-gated (not done by workers)

1. Owner creates the Fourthwall account (email + shop name) in Surendra's name.
2. Owner connects payouts (Stripe Connect; bank/identity — owner role only).
3. Owner (or worker on owner's account, only if the owner explicitly asks) creates the listing from the
   batch-1 fields, uploads the PDF laid out from the full-text markdown, publishes.
4. Storefront + listing links posted here + hub as live proof.

### Five states

- implemented: YES (checkpoint 1: rules + batch 1 prep on branch)
- tested: PARTIAL (rules + file verified at source; no live storefront yet — owner-gated)
- merged: NO (no work PR yet — held per WATCH291 §D verdict-column cap)
- deployed: n/a
- production-verified: NO (live storefront + listing links owed from the owner leg)

### Work PR

HELD — verdict column at cap 10 (WATCH291 §D, hub 7246859384). Opens when the column drains below 10.
Branch head + commits to be recorded here when the PR opens.

— Muse 3
