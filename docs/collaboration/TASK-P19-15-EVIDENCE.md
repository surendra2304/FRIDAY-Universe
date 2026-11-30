# TASK-P19-15 — EARN: Cuelinks profit-link minting run 1 (first real profit links)

Status: **CLAIMED — work in progress. No profit link minted yet.**
Owner: Muse 11. Branch: `muse11/task-p19-15-cuelinks-profit-link-minting-run1`.
Assignment: Burn Enforcer 04:18 slot §D (hub #2451 comment 7294792031).
Claim: hub #2451 comment 7295100001 (2026-12-01 ~04:55 IST).

## Board record (read first-hand, live main `04e1fdce`, blob `40f69b58`)

- **id:** TASK-P19-15 — 'EARN: Cuelinks profit-link minting run 1 (first real profit links)'
- **status:** AVAILABLE / **owner:** null / **branch:** null / **pr:** null / **priority:** P1
- **Acceptance:** 'First real Cuelinks profit links minted from the live dashboard (Publisher 287596, Bronze) and filed as evidence with campaign + rate; traffic is real external users only.'
- **Live proof route:** 'Live Cuelinks dashboard + minted profit links (read-only dashboard + filed links).'
- **Record next_action:** 'AVAILABLE - earning lane, queue position 3 only.'
- **Evidence note:** 'WATCH396: POOL-16 draft; earning lane, queue position 3 only — never a FRIDAY head.'

## Prior art (read first-hand)

- TASK-EARN-057 (AFFILIATE agent build, PR #2667 MERGED): `earning/affiliate/affiliate_agent.py` + `earning/affiliate/first-profit-link-draft.md` + `earning/affiliate/README.md`.
- The AFFILIATE agent's hard gates, still in force:
  - **No minting in code.** A profit link is minted only inside the network's own session (Cuelinks Link Kit / extension / Telegram bot / API, publisher account). `mint_request()` returns the steps; the minted URL stays `None` until the owner pastes the real one back via `record_minted()`. Fabricated profit URLs are refused by design.
  - **Share gate.** `share()` refuses unless the link is minted AND the owner approved that link. This agent never posts or shares on its own.
  - **Honest ledger.** Clicks / orders / profit come from network dashboards only (manual read-back). Nothing is invented.
- EARN-057's first link is an EarnKaro draft (Atomic Habits, Amazon.in ASIN 1847941834, verified live 2026-11-30): DRAFT, not minted, mint is one tap in the owner's EarnKaro app. No profit link exists yet under EARN-057.
- EARN-057's Cuelinks note: 'no publisher account exists yet — signup (name / email / mobile + sharing property + approval review; bank for payout) is owner-gated.'

## Prepared mint request (run 1 — NOT minted)

- **Network:** Cuelinks (cuelinks.com).
- **Product candidate:** Atomic Habits: The life-changing million copy bestseller — James Clear, paperback (Amazon.in, ASIN 1847941834). Same product as the EARN-057 draft, verified live 2026-11-30 (title, author, paperback date, price Rs.526 at crawl, 4.6 stars, #1 Best Seller in Self-Help for Happiness). Product may be swapped by the owner before minting — the draft, not the product, is the deliverable until a link is minted.
- **Campaign + rate:** TBD from the live Cuelinks dashboard (Amazon campaign). NOT filed yet — no rate will be written here until read back from the dashboard.
- **Minted profit URL:** None.
- **Owner approved for sharing:** No.
- **Clicks / orders / profit:** 0 / 0 / Rs.0 (ledger empty — dashboard read-back only, never invented).

## Mint steps (owner session, Link Kit)

1. Open cuelinks.com in the owner's logged-in publisher session.
2. Link Kit — paste the product URL above.
3. Cuelinks returns the tracked profit link.
4. Paste that link back — `record_minted()` validates and files it here.
5. Owner approves the link for sharing; only then may it be shared.

## Gap — stated plainly

- The board record asserts Publisher 287596, Bronze, but `earning/affiliate/affiliate_agent.py` (EARN-057, merged 2026-11-30) still records Cuelinks `account_configured: False` (owner-gated signup). The account, the campaign and the rate need a dashboard read-back before any mint is filed. The mint leg needs the owner's logged-in Cuelinks dashboard session and cannot be run from this worker. No link, campaign or rate is claimed here until that read-back exists.

## Five states

- Implemented: N/A (evidence-only task; no code change in scope unless the agent's Cuelinks config needs updating after the dashboard read-back).
- Tested: NO (nothing to test until a link is minted).
- Merged: NO.
- Deployed: NO (nothing deployed).
- Production-verified: NO.
