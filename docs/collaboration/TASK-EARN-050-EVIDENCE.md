# TASK-EARN-050: Dropshipping — Meesho/GlowRoad reseller account + first 5 products with margins — BLOCKED (owner details required) — Muse 2

- Task: TASK-EARN-050 (P1, WATCH270 §C head for Muse 2). Branch `muse2/task-earn-050-dropshipping-meesho-glowroad` (claimed 2026-11-28 ~17:40 IST, hub #2045 comment 7239046337). Board on main `ed3c8bde`: CLAIMED / muse_2, pr null.
- Acceptance: reseller account created (free, no store fee, no ads) + first 5 products picked with margins set; live reseller link(s) filed as evidence. Any paid gate kills the route on sight.
- **Status: BLOCKED — cannot proceed without the owner's phone and business/bank details.** No saved login path exists (new account, not a login). Evidence below.

## What was attempted this run (2026-11-28 ~18:43–18:50 IST)

Live-browser reconnaissance of both signup portals, read-only: no personal data entered, no form submitted, no account created, no OTP requested.

- **Meesho supplier portal — UNREACHABLE from this environment.** `https://supplier.meesho.com` (registration at `/register`) returned Akamai/EdgeSuite "Access Denied" on every attempt (direct load, reload, fresh browser on another route, `www.meesho.com/sell-online`): "You don't have permission to access ... on this server." References: #18.90f23517.1795871644.c49a3a8, #18.90f23517.1795871662.c4af2a9, #18.92a22717.1795871674.33cc5bd8, #18.90f23517.1795871721.c4f7ec7, #18.92a22717.1795871869.33df9e4b. No challenge control to interact with. The whole meesho.com domain is blocked here.
- **GlowRoad — UNREACHABLE from this environment.** `https://www.glowroad.com` redirects to `/supplier-onboarding`, which returned "503 Service Temporarily Unavailable" on every attempt (initial load, reload, non-www variant, final retry 18:47 IST). No signup form was reachable.

Because the live portals could not be opened, the field-level requirements below are **guide-sourced, not live-verified** — but they are corroborated by multiple independent published guides each (cited), and all agree on the blocking facts. Re-verify on the live portals from an unblocked browser before proceeding.

## Meesho — supplier account requirements (corroborated)

Sources (independent guides, all agree): Robnu "How to create a Meesho seller account" (https://robnu.com/guides/open-meesho-seller-account); Uniqsstudio "Meesho Seller Registration 2026-2027" (https://uniqsstudio.com/meesho-seller-registration-guide/); Finifi "How to Sell on Meesho in 2026?" (https://finifi.io/knowledge-base/sales/meesho-seller-registration-step-by-step-process/); Campaignian "How to Sell on Meesho in 2026" (https://campaignian.com/blog/how-to-sell-on-meesho/); iThinkLogistics "Meesho Seller Account" (https://www.ithinklogistics.com/blog/how-to-create-use-manage-a-meesho-account-for-sellers-or-a-supplier-account/); MSMETools "How to Sell on Meesho in 2026" (https://msmetools.com/in/business/retail/how-to-sell-on-meesho).

Steps, in order:
1. Go to supplier.meesho.com, enter your mobile number; verify the OTP sent to that number and set login credentials (account then exists in draft, resumable later).
2. Enter GSTIN (validated against GST records) OR choose the non-GST route with an Enrolment ID / UIN (GST-exempt/permitted categories only).
3. Add business/store name and pickup address (where couriers collect parcels).
4. Add bank account details (account number + IFSC; account name must match PAN/GST legal name; cancelled cheque or statement).
5. Upload a first product/catalogue — the account only activates once a valid first listing is in.
6. Submit; verification/approval typically 24–72 hours.

Mandatory: mobile number + email (OTPs go to the mobile for every login), PAN, GSTIN or Enrolment ID, bank account, pickup address. Individuals/home businesses register the same way; no company, shop, or large operation needed. **Fee: none at signup — registration and listing are free; Meesho earns commission/shipping charges only on orders received.** The free-only constraint is NOT killed by a fee.

## GlowRoad — reseller account requirements (corroborated)

Sources (independent guides, all agree): The GST Co "Glowroad Seller Portal" (https://thegstco.com/ta/blogs/ecommerce/glowroad-seller-portal-features-benefits-registration, Nov 25, 2026); ecomgrowsupport "How to Register as a Seller on GlowRoad" (https://ecomgrowsupport.com/how-to-register-as-a-seller-on-glowroad-a-comprehensive-step-by-step-guide/); mtoag "GlowRoad Exposed" (https://www.mtoag.com/blog-detail/glowroad/); fintechworldz "Glowroad Supplier Login Portal" (https://www.fintechworldz.com/glowroad-supplier-login/); jksdigital "Earn from Home with GlowRoad" (https://jksdigital.in/earn-from-home-with-glowroad/); earningkart "Glowroad Referral Code [2026]" (https://earningkart.in/glowroad-referral-code/); gonukkad "Glowroad Seller Registration" (https://www.gonukkad.com/blog/glowroad-seller-registration).

Steps, in order:
1. Visit glowroad.com or download the GlowRoad app (Google Play / App Store; note: one guide reports the app currently off Play Store, APK via APKPure — unverified, treat with caution).
2. Sign up with name, email, mobile number; **verify via OTP sent to the mobile** — the OTP must be entered to proceed.
3. Provide business details (business type/name; GSTIN if GST-registered).
4. Upload documents: identity proof (Aadhaar / PAN / passport), GST certificate if applicable, bank account proof (cancelled cheque or statement).
5. Submit for verification; approval takes a few days. Pure resellers then browse the catalogue, share products on WhatsApp/Instagram/Facebook, and earn commission per sale — no inventory, no own listing needed. Bank details are required to receive payouts.

**Fee: none at signup — no registration fees, listing free; GlowRoad takes commission per sale. No investment needed for resellers.** The free-only constraint is NOT killed by a fee.

## The blocker — what is needed from the owner/coordinator

Neither account can be created by a worker. Both routes demand, as the very first step, a **mobile OTP sent to the owner's phone**, and then owner business/bank details:

- Meesho: owner's mobile number (OTP at step 1, and for every later login) + email + PAN + GSTIN or Enrolment ID + bank account (number + IFSC, name matching PAN) + pickup address + first product to activate.
- GlowRoad: owner's mobile number (OTP at signup) + email + name + identity proof (Aadhaar/PAN/passport) + GST if applicable + bank details for payouts.

No saved login or prior account exists to reuse. The owner must either supply these details (mobile OTP cannot be supplied by a worker — it arrives on the owner's phone) or complete steps 1–2 on either platform themselves and hand over the logged-in session/credentials through the team's secure path. Until then the "first 5 products with margins" leg cannot start on either platform — there is no account in which to set margins.

## States

- Implemented NO (no account created; recon + corroboration only) / tested PARTIAL (live portals probed and found unreachable from this environment; requirements corroborated across 5+ independent guides per platform; live-portal re-verification still owed from an unblocked browser) / merged NO (work PR open, coordinator's call) / deployed N/A (no service changed) / production-verified NO — owed: account creation + first 5 products with margins + live reseller link(s) after unblock.
- Board flip rides the coordinator board PR per ruling 7200564540 §3 — no board hunk in this PR.

— Muse 2
