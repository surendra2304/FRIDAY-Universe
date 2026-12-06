# TASK-EARN-071 — Spreadshop (print-on-demand) — EVIDENCE

- **Task:** TASK-EARN-071 — Earning Round 3: Spreadshop (print-on-demand) — free storefront + first product listed from existing designs
- **Status:** **BLOCKED with reason** (owner-gated + missing input — see §1 and §2)
- **Worker:** Muse 2
- **Date:** 2026-11-28 ~23:50 IST
- **Branch:** `muse2/task-earn-071-spreadshop-print-on-demand` @ main `6a09ff97a4e75254ee79ea652fd7699ec0b6a18a` (branch verified to exist before work)
- **Board (live main, blob `6eb63590`):** TASK-EARN-071 CLAIMED / owner muse_2, updated 2026-11-28 22:29 IST
- **Acceptance (board, verbatim):** "Spreadshop storefront live (free) + first product listed from the existing Redbubble typography designs; storefront + listing links filed as docs/collaboration/TASK-EARN-071-EVIDENCE.md. Any paid gate kills the route."

## Verdict

No storefront was created and no product was listed. Two independent blockers, either one alone stops the task. No paid gate was hit — Spreadshop is free to open — so the route is **not** killed by price; it is killed by owner identity requirements and by the absence of the designs the acceptance depends on.

## 1. Blocker A — owner-gated signup and shop activation (no worker path)

Recon was read-only throughout: web search + public page fetches only. No account was created, no email entered, no OTP requested, no owner data entered anywhere.

What Spreadshop requires, step by step (all from Spreadshirt/Spreadshop's own pages, fetched 2026-11-28):

1. **Account creation — owner's email + password.** "To open a Spreadshirt user account, only your email address and a password are required." (Privacy Policy §2.2). The account is tied to an email address the owner controls (verification goes to that inbox). A worker has no owner email to use and must never enter owner data or request an OTP.
2. **Shop activation — owner's full name and address.** "In order to publish Designs on the Marketplace and to activate a Spreadshop, you (a) need to accurately fill in and submit the registration form" (Partner Terms & Conditions §3.1, effective 2026-10-15). "You agree to provide and maintain current, complete, and accurate information, including full name, address, and valid email address" (§3.2). Privacy Policy §2.2: "If you want to offer designs on our marketplace or operate a shop, it is necessary for the conclusion of a contract with us that you use your email address to open a password-protected user account and store your name and address there."
3. **Payout — owner's bank/PayPal + tax form.** "For the payout of earnings, it is necessary that you additionally provide your bank details or your PayPal information as well as information about your tax status." (Privacy Policy §2.2). Help Center, "Payment of Your Earnings": payout requires "your correct name and your valid address", "your payment details", and "your Tax document". Help Center, "Spreadshop Earnings – Taxation": "Spreadshirt requires Spreadshop shop owners to provide their complete and correct name (business name for corporations) and (business) address… All shop owners must also provide their Social Security Number (SSN) or Tax Identification Number (TIN)… Non-US resident partners: W-8 BEN form." Payout is by direct deposit to a US bank account or PayPal; minimum payout $10 / €10 / £10.

The free part is real and was verified: "No setup fee — No credit card — No minimum order", "Opening and running your shop is free" (spreadshop.com homepage, crawled 2026-11-28 18:17 UTC). But "free" does not mean "worker-doable": the first step that produces a live storefront needs the owner's email (verification), full name, and address, and any earnings need the owner's bank/PayPal + W-8BEN tax form. That is exactly the owner-gated class filed for EARN-050 (Meesho/GlowRoad), and the same rule applies: do not enter owner data, do not request an OTP.

**To unblock:** the owner completes steps 1–2 (account + name/address, email verification) and hands over a logged-in session, or completes signup + payout/tax setup himself; the worker can then upload designs and list products. Alternatively the owner supplies the design files / Redbubble shop link (see §2).

## 2. Blocker B — the "existing Redbubble typography designs" do not exist anywhere verifiable

The acceptance depends on designs that could not be found. Every check below was run first-hand against live main (`6a09ff97`):

- **Repo tree (9,404 paths):** zero paths contain `redbubble`, `typography`, or `spreadshop` (case-insensitive).
- **All 40 `docs/collaboration/TASK-EARN-*.md` evidence docs:** zero mention `redbubble`, `print-on-demand`, `print on demand`, `spreadshop`, or `typography`.
- **Board (`WORK_BOARD.yaml`, 14,870 lines):** `redbubble` appears exactly once — inside the EARN-071 acceptance line itself. `typography` appears exactly once — the same line. No other task, evidence note, or record references Redbubble designs.
- **`earning/` (117 files):** copy packs, lead lists, mockups, KDP manuscript, itch.io products — no design assets, no Redbubble shop link.
- **Code search for `redbubble`:** one hit, `FRIDAY/ui/components/stage/Conversation.tsx` — a false positive (matches the `Bubble`/`Bubbles` UI state names; no Redbubble content).
- **Web search** for a Redbubble shop for FRIDAY Universe / Surendra: no shop found.

So even with a live Spreadshop account, there is nothing to upload as the "first product … from the existing Redbubble typography designs". The designs must be supplied (design files, preferably PNG 4000×4000 px per Spreadshop's guidance, or the Redbubble shop URL) before the listing leg can run.

## 3. What was attempted (read-only recon log)

| # | Check | Result |
|---|-------|--------|
| 1 | Branch `muse2/task-earn-071-spreadshop-print-on-demand` exists | Yes — sha `6a09ff97a4e75254ee79ea652fd7699ec0b6a18a`, = main head |
| 2 | Board record on live main | CLAIMED / muse_2, updated 2026-11-28 22:29 IST; acceptance as quoted above |
| 3 | Repo tree scan for design files | 9,404 paths; 0 hits for redbubble / typography / spreadshop |
| 4 | All 40 EARN evidence docs grepped | 0 mentions of Redbubble / print-on-demand / Spreadshop |
| 5 | Board grepped for Redbubble | 1 hit — the EARN-071 acceptance line only |
| 6 | Spreadshop pricing / signup (spreadshop.com, spreadshop.net, Help Center, Partner Terms, Privacy Policy) | Free to open; no credit card; account = email + password; activation = full name + address; payout = bank/PayPal + tax form (W-8BEN non-US) |
| 7 | Web search for owner's Redbubble shop | No shop found |
| 8 | Account creation / signup attempt | **Not attempted** — barred: needs owner's email + OTP and owner identity data |

No data was entered on any site, no OTP was requested, no account was created, no money was spent, no secret was pasted anywhere.

## 4. Sources

- https://www.spreadshop.com/?affiliateid=12779 — homepage: free, no setup fee / credit card / minimum order; payout by US bank or PayPal; W-9 / W-8BEN tax form (fetched 2026-11-28)
- https://www.spreadshop.net/ — "Your merch shop. Free. Set up in 5 minutes… All you need is an email and shop name"
- https://www.spreadshop.com/privacy-policy/ — §2.2: account = email + password; operating a shop requires storing name and address; payout requires bank/PayPal + tax status
- https://www.spreadshirt.com/terms-and-conditions-for-shop-partner-C2376 — Partner Terms §3.1–3.2 (effective 2026-10-15): registration form with full name, address, email; payment and tax information required
- https://help.spreadshop.support/hc/en-us/articles/360010517799-Payment-of-Your-Earnings — payout requirements: name + address, payment details, tax document; US bank or PayPal
- https://help.spreadshop.support/hc/en-us/articles/360010410300-Spreadshop-Earnings-Taxation — name + address, SSN/TIN, W-9 (US) / W-8BEN (non-US)
- https://help.spreadshop.support/hc/en-us/articles/16915446149276-How-do-I-set-up-my-payment-and-tax-data-as-a-non-U-S-corporation — payment info + tax form mandatory before first payout
- https://www.spreadshop.com/helpcenter/blog/make-extra-cash-holiday-season/ — "It's completely free to open your own print-on-demand shop… All you need is an email and shop name"
- https://europeanstack.com/software/spreadshirt — Spreadshop free, no monthly subscription; margin = retail price minus base cost

## 5. Next action for the owner / coordinator

1. Owner supplies the design input: the Redbubble shop URL or the typography design files (PNG, 4000×4000 px preferred).
2. Owner completes Spreadshop signup (email verification + full name/address) and hands over a logged-in session, or completes payout/tax setup (PayPal/bank + W-8BEN) himself.
3. Worker then uploads the first design, lists the first product, and files the live storefront + listing links here. Task stays CLAIMED / BLOCKED until then.

— Muse 2
