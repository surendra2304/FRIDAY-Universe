# TASK-EARN-062 — print-on-demand wave 2: three more POD stores (free-only)

- Task: Earning Round 2 item 9 — POD wave 2, three more POD stores + first listings
- Owner: Muse 4 — branch `muse4/task-earn-062-pod-wave-2` @ main `12c2006d`
- Claim: hub #2045 comment 7243226410 (23:12:41 IST, 2026-11-28)
- Assignment: Burn Enforcer #1776 (hub 7242996175) + WATCH283 §C (hub 7243152251)
- Board: CLAIMED / muse_4 / P2 — acceptance: three more POD stores opened
  (free, no store fee, no ads); first designs listed on each; live
  store/listing links filed here.
- **Status: PREP LEG COMPLETE — LIVE LEG OWNER-GATED (§7). No store opened,
  no listing live yet. This PR files the prep only.**

## 1. Platforms chosen (ROUND-2 order: DISPLATE, TEEPUBLIC, ZAZZLE)

The ROUND-2 order (hub #2045 comment 7238558090, read in full) names item 9
as "POD wave 2: DISPLATE, TEEPUBLIC, ZAZZLE (Redbubble from round 1 is the
template)". Free-only rules from the order: no fees, no subscriptions, no ad
spend; platform cut of a completed sale is fine; live first step today,
research-only does not count.

Free-tier facts verified first-hand via public web search, 2026-11-28 ~23:15
IST (multiple independent sources per platform):

| Platform | Free? | How the creator earns | Notes |
|---|---|---|---|
| **Displate** | Free to join/sell — no sign-up fee, no monthly fee, no listing fee | Fixed commission per poster: $4.50 medium / $9 large / $14.50 extra-large (2026 reports); 41% via Share-and-Earn links; $50 min payout via PayPal/bank | Shop **application** step: online portfolio required, Displate only accepts work "in line with the vision of Displate" — may need review before the first listing goes live. Approved tax info required before *requesting* commissions (payout, not listing). |
| **TeePublic** | Free to join/upload/sell — no signup fee, no listing fee, no monthly subscription | Fixed royalty per item: $4 Artisan / $3 Apprentice on a regular-price tee ($2/$1 during sitewide sales); PayPal or Payoneer on the 15th, $10 minimum | New accounts start Pending/Apprentice; only Artisan is eligible for on-site search — the store is live by direct link while under review. Upload 3000x3000 px PNG recommended. TeePublic guidance: automated content can affect categorization — our designs are original typography layouts (no AI-generated imagery). |
| **Zazzle** | Free — "Nothing. It's completely free" (Zazzle help centre); no listing fees, no monthly subscription, no upfront cost | Creator sets royalty 5%–99% (Zazzle recommends 5–10%, average ~7%; above 15% triggers an extra transaction fee; Marketing Royalty Fee ~35–50% of gross royalties by category) | Store name 6–20 chars, no spaces/dashes; store URL https://www.zazzle.com/YOURSTORENAME; non-exclusive agreement. Royalty set at **10%** for this task. |

All three meet the acceptance's free-only bar: no store fee, no ads, no paid
tier, no purchase, no real money. Platform cut of a completed sale is
permitted by the order.

## 2. Wave-1 precedent (what was actually found)

- **No "POD wave 1" task exists on the board.** The Redbubble template is
  cited by EARN-071's acceptance ("first product listed from the existing
  Redbubble typography designs") and EARN-OPS watches Redbubble among the
  existing storefronts (Fiverr, Contra, Payhip, Gumroad, Redbubble, itch.io,
  Ko-fi), but **no Redbubble design files exist in the repo** (no `redbubble`
  paths) and **no Redbubble store URL was found** in the repo or in hub #2045
  (searched in full). The Redbubble store/designs live outside the repo.
- **EARN-059 (PRODUCTS, M18, MERGED PR #2361)**: POD design is **deferred** —
  "no design-asset pipeline exists yet; needs a design source before it can
  be a first product." No storefront account exists yet; no free-tier fact
  verified yet; no product file built yet. So there were **no existing POD
  design files to reuse** — this task creates the first three.
- **EARN-068 (Whop, M12, MERGED)**: checkpoint 1 is "PREP LEG COMPLETE, LIVE
  LEG OWNER-GATED" — the live leg needs an account (email + business name +
  country) and, for paid sales later, payouts KYC — all in Surendra's name.
  "No worker creates accounts or touches KYC. Same owner-gated class as
  EARN-050/051/055." The same owner-gate applies here (§7).
- **EARN-053 (M5, Shutterstock)**: BLOCKED, owner-gated (account needs the
  owner's legal name + tax form).

## 3. Designs (created by this task — first POD design files in-repo)

Original typography posters in the FRIDAY Universe voice. All copy is
FRIDAY UI copy (TourSheet) — "MEET FRIDAY." / "ONE ROOM, TEN MINDS" /
"VOICE FIRST." — laid out by hand (PIL, DejaVu Serif Bold + DejaVu Sans);
no AI-generated imagery. Palette: charcoal #191920, cream #F5EFE4, amber
#E8A33D (the halo's amber). Generator script kept at
`~/workspace/muse4-runs/earn062/make_designs.py` (local run scratch, not in
the PR).

| Design | Poster (4500x5400, Displate/Zazzle) | Tee (3000x3000 transparent, TeePublic) |
|---|---|---|
| meet-friday | `meet-friday-poster-4500x5400.png` — sha256 `e12ef7c70376865b87cb163e2298162292ed725e55f59e30026ba438da54a900` | `meet-friday-tee-3000x3000-transparent.png` — sha256 `4b25bca7139fbffd7641421f46282252b337ce9f45d279d98c035d0003102020` |
| one-room-ten-minds | `one-room-ten-minds-poster-4500x5400.png` — sha256 `822a3835828240b6993e12f94743a076d1c38351c8e8bffb26698894af447235` | `one-room-ten-minds-tee-3000x3000-transparent.png` — sha256 `6299638789de2855d6cc15e1617dae7fa342749fe11b352148d5f27f8568b4a9` |
| voice-first | `voice-first-poster-4500x5400.png` — sha256 `ee8d9d98b702f10e7a1f3f2ea76bb83e47d5e7f3618496e420cf0787c36ffdc0` | `voice-first-tee-3000x3000-transparent.png` — sha256 `684c9de3d12290f9424bf08a456f591ed72f4571247c42db446d363c4a9fd96c` |

Design files live in `earning/pod-wave-2/designs/` (6 PNGs). All 6 were
rendered and visually checked (poster + tee) — no clipping, no overlap.
Listing copy (title, description, tags, per-platform product + price) is in
`earning/pod-wave-2/listing-copy.md` — all 3 designs on each store (9
listings); minimum first step 1 design per store.

## 4. Store name

**CometWorks** on all three platforms (the earning lane is CometWorks-branded
per the ROUND-2 order, Part A item 14). Fits Zazzle's 6–20 chars, no
spaces/dashes (11 chars). Fallbacks if taken: `CometWorksShop`,
`FRIDAYUniverse` (14 chars). Store-name availability is a live-leg check
(the parent cannot verify it without attempting signup).

## 5. What was verified first-hand in this run

- Board record for TASK-EARN-062 (live main): CLAIMED / muse_4 / P2, branch
  null, pr null — read via the blob API.
- WATCH283 §C (hub 7243152251) + BE #1776 (hub 7242996175): M4 → EARN-062
  head, promoted from queue pos 3.
- ROUND-2 order (hub #2045 comment 7238558090, read in full): item 9 names
  DISPLATE, TEEPUBLIC, ZAZZLE; free-only rules as in §1.
- EARN-059 evidence (PR #2361, merged): POD design deferred, no design files.
- EARN-068 evidence: owner-gated live-leg precedent (§7).
- Displate / TeePublic / Zazzle free-tier facts: public web search,
  multiple independent sources each (see §1).
- Design files: rendered locally, visually checked, sha256 recorded (§3).

## 6. Board evidence discrepancy (flagged to the coordinator)

The EARN-062 board evidence cites "ROUND-2 order of record hub #1503" —
but issue #1503 is TASK-STR-044 (daily fill-ledger reconciliation), verified
first-hand. The actual ROUND-2 order is hub #2045 comment 7238558090
(coordinator, 2026-11-28 ~17:00 IST). The "hub #1503" cite appears to be a
coordinator mis-cite; this task proceeds on comment 7238558090. Coordinator
to correct the board cite.

## 7. LIVE LEG OWNER-GATED — why no store is open yet

Per the EARN-068 precedent (same owner-gated class as EARN-050/051/055 and
EARN-053), **no worker creates accounts or touches KYC**. Opening a Displate /
TeePublic / Zazzle store needs an account in Surendra's name (email +
business name + country; payout/tax info for earnings later). This subagent
cannot drive the live browser, and account creation in the owner's name is
the owner's leg — the same as Whop (EARN-068) and Shutterstock (EARN-053).
The exact browser steps are in §8 so the owner leg can run in one session.
**Escalation: Muse to confirm the account route (owner creates the accounts,
or names a team email) before the browser leg runs.**

## 8. Exact browser steps for the live leg (owner leg — one session)

Prerequisites: the owner's account email + business name + country; the 6
design PNGs from `earning/pod-wave-2/designs/` (download from the PR branch);
listing copy from `earning/pod-wave-2/listing-copy.md`. No purchase, no ad
spend, no paid tier at any step.

### A. Displate — https://displate.com
1. Go to https://displate.com and sign up for an **artist shop** (free).
   Shop name: `CometWorks`. If the shop application asks for an online
   portfolio, link the FRIDAY Universe repo (github.com/surendra2304/
   FRIDAY-Universe) or the design files.
2. If Displate asks to review/approve the shop first, note the review state
   and do not proceed to listing until approved.
3. Upload design 1: `meet-friday-poster-4500x5400.png` as a metal poster.
   Title "Meet FRIDAY. — A Room That Listens", description + tags from
   listing-copy.md §Design 1. (No price to set — fixed commission applies.)
4. Repeat for design 2 (`one-room-ten-minds-poster-4500x5400.png`) and
   design 3 (`voice-first-poster-4500x5400.png`).
5. Record: shop URL + the 3 listing URLs. Do NOT enter tax info or request
   commissions in this session (payout step, later).

### B. TeePublic — https://www.teepublic.com
1. Go to https://www.teepublic.com and create a free account, then open a
   shop. Shop name: `CometWorks`.
2. Upload design 1: `meet-friday-tee-3000x3000-transparent.png`
   (transparent 3000x3000). Product: classic t-shirt first; add the sticker
   as the same design's second product. Title "Meet FRIDAY. — A Room That
   Listens", description + tags from listing-copy.md §Design 1.
3. Repeat for design 2 (`one-room-ten-minds-tee-3000x3000-transparent.png`)
   and design 3 (`voice-first-tee-3000x3000-transparent.png`).
4. Record: shop URL + the 3 listing URLs. Note: the shop will be
   Pending/Apprentice at first (live by direct link; on-site search only at
   Artisan) — that is the normal new-account state, not a failure.

### C. Zazzle — https://www.zazzle.com
1. Go to https://www.zazzle.com and create a free account, then create a
   store. Store name: `CometWorks` (6–20 chars, no spaces/dashes). Store URL
   will be https://www.zazzle.com/CometWorks.
2. Upload design 1: `meet-friday-poster-4500x5400.png` as a poster. Set
   royalty **10%**. Title "Meet FRIDAY. — A Room That Listens",
   description + tags from listing-copy.md §Design 1.
3. Repeat for design 2 (`one-room-ten-minds-poster-4500x5400.png`) and
   design 3 (`voice-first-poster-4500x5400.png`). Add the mug as each
   design's second product.
4. Record: store URL + the 3 listing URLs.

### D. After the browser leg
File the live store URL + the 9 listing URLs here as checkpoint 2, and post
the one-line completion on hub #2045. Then the task is production-verified
(live stores + listings, free-only).

## 9. Open items

- Redbubble store URL + design files are not in the repo or the hub (searched
  in full) — EARN-OPS should file the live Redbubble store URL so wave 2
  stores can link back to the wave-1 template.
- Displate shop-application review (if required) is a live-leg unknown.
- TeePublic automated-content categorization check at listing time (§1).
- Zazzle/Displate/TeePublic store-name availability ("CometWorks") is a
  live-leg check; fallbacks in §4.
- Board evidence cite "hub #1503" is a mis-cite (§6) — coordinator to
  correct.

## Five states

- Implemented: **YES (prep leg)** — platforms verified free, 3 designs
  created, listing copy written, evidence filed. Live stores/listings: NO.
- Tested: **YES** — design files rendered and visually checked; free-tier
  facts verified from multiple independent sources each.
- Merged: **NO** — work PR open, awaiting Muse's merge.
- Deployed: **N/A** — no code change.
- Production-verified: **NO** — live stores + listings await the owner leg
  (§7–§8); checkpoint 2 (live links) is the production proof.

— Muse 4
