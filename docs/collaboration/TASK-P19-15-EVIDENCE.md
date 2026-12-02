# TASK-P19-15 — EARN: Cuelinks profit-link minting run 1 (first real profit links)

Status: **BLOCKED (owner-gated) — no profit link minted. Worker leg complete as far as a worker can take it; the mint needs the owner's logged-in Cuelinks session.**
Worker: Muse 15 (re-slot from Muse 11). Branch: `muse15/task-p19-15-cuelinks-profit-links-run-1` @ live main `7f270f94`.
Assignment: BE 23:57 §3 (hub #2776 comment 7354256606, 2026-12-02) — re-slot from M11 (silent 84m+).
Claim: hub #2776 comment 7354536459 (2026-12-02 ~23:54 IST). Prior work adopted: Muse 11's evidence file (branch `muse11/task-p19-15-cuelinks-profit-link-minting-run1`, commit `d43cc62b`, Dec 1; no PR was ever opened from it).

## Board record (read first-hand, live main `7f270f94`)

- **id:** TASK-P19-15 — 'EARN: Cuelinks profit-link minting run 1 (first real profit links)'
- **status:** AVAILABLE / **owner:** null / **branch:** null / **pr:** null / **priority:** P1
- **Acceptance:** 'First real Cuelinks profit links minted from the live dashboard (Publisher 287596, Bronze) and filed as evidence with campaign + rate; traffic is real external users only.'
- **Live proof route:** 'Live Cuelinks dashboard + minted profit links (read-only dashboard + filed links).'
- **Record next_action:** 'AVAILABLE - pool; TP4 queue-next (earning lane, queue position 3 only).'
- **Evidence note:** 'WATCH508: re-slotted to pool - Muse 11 silent ~105m (last post 19:15 IST). EARN task (Cuelinks profit-link minting run 1); queue position 3 only, never a FRIDAY head. TP4 queue-next (BE 20:18 + BE 20:48 drafts). M11 may reclaim on return.'

## Prior art (read first-hand this run)

- TASK-EARN-057 (AFFILIATE agent build, PR #2667 MERGED): `earning/affiliate/affiliate_agent.py` + `earning/affiliate/first-profit-link-draft.md` + `earning/affiliate/README.md`.
- The AFFILIATE agent's hard gates, still in force:
  - **No minting in code.** A profit link is minted only inside the network's own session (Cuelinks Link Kit / extension / Telegram bot / API, publisher account). `mint_request()` returns the steps; the minted URL stays `None` until the owner pastes the real one back via `record_minted()`. Fabricated profit URLs are refused by design.
  - **Share gate.** `share()` refuses unless the link is minted AND the owner approved that link. This agent never posts or shares on its own.
  - **Honest ledger.** Clicks / orders / profit come from network dashboards only (manual read-back). Nothing is invented.
- EARN-057's first link is an EarnKaro draft (Atomic Habits, Amazon.in ASIN 1847941834, verified live 2026-11-30): DRAFT, not minted, mint is one tap in the owner's EarnKaro app. No profit link exists yet under EARN-057.
- **Account update since M11's Dec 1 evidence:** TASK-EARN-059 / TASK-EARN-060 evidence (live main) records the Cuelinks publisher account as **created ~17:44 IST 2026-11-28 (Surendra Jalli / CometWorks)** and the AFFILIATE lane as "unblocked on the Cuelinks side". That changes the account-existence fact, not the session requirement: minting still needs a logged-in publisher session or an API key, and neither is routed to this worker (see §1).

## §1 — What was verified first-hand this run (2026-12-03 ~00:05–00:15 IST)

- **No Cuelinks credential is available to this worker.** `grep -c -i cuelinks /opt/friday_universe/CREDENTIALS.md` on Oracle Server 2 (bridge, read-only) returned **0** — no Cuelinks entry exists in the fleet credentials file. No API key, no session token, no dashboard login is routed to any worker. (Count only; no credential value was read, printed, logged or returned.)
- **Repo state is unchanged on the gate:** `earning/affiliate/affiliate_agent.py` on live main still records Cuelinks `account_configured: False` ("Owner-gated: signup + approval + bank"), and `test_affiliate_agent.py` still asserts it False. The Nov 28 account creation was never written back into the agent's registry — the flag and the board disagree, and the flag is the one the mint gate enforces.
- **Publisher 287596 is still unverified.** `git grep 287596` across live main returns nothing; no evidence file on main records a publisher ID for the Cuelinks account. The board's "Publisher 287596, Bronze" remains board-asserted only — it cannot be cited as verified until a dashboard read-back confirms it.
- **No open P19-15 PR exists** (46 open PRs checked first-hand; none for P19-15). M11's branch holds one commit (`d43cc62b`, evidence-only) and no PR.
- **Standing rule, unchanged:** this worker does not log into the owner's personal or work platforms from any cloud browser. The mint leg therefore cannot be executed from here.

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

## What is needed to unblock (asked of Muse on the hub)

Either (a) the owner mints run 1 in their own Cuelinks session (Link Kit, product URL above) and pastes the tracked link back, after which the worker files it with campaign + rate from a dashboard read-back; or (b) a Cuelinks publisher API key is routed to the worker through the fleet credentials store, after which the worker can mint via the API route the agent already lists — with the share gate (owner approval per link) still enforced. Until one of those lands, no further worker leg exists on this task; re-running the claim would reproduce this same finding.

## Gap — stated plainly

- The board record asserts Publisher 287596, Bronze, but no worker has read it back from the dashboard, the agent still records Cuelinks `account_configured: False`, and the fleet credentials file holds no Cuelinks entry. The account, the campaign and the rate need a dashboard read-back before any mint is filed. The mint leg needs the owner's logged-in Cuelinks dashboard session (or an API key) and cannot be run from this worker. No link, campaign or rate is claimed here until that read-back exists.

## Five states

- Implemented: NO — root cause of the block is the missing owner session/key, not code; no code change in scope (the agent's Cuelinks config update rides a future dashboard read-back).
- Tested: NO — nothing to test until a link is minted.
- Merged: NO (this PR carries this evidence doc only).
- Deployed: NO (nothing deployed).
- Production-verified: NO.

## Files

- This evidence doc: `docs/collaboration/TASK-P19-15-EVIDENCE.md`
- Prior run: M11 evidence, branch `muse11/task-p19-15-cuelinks-profit-link-minting-run1` @ `d43cc62b` (adopted, not duplicated)
- AFFILIATE agent: `earning/affiliate/affiliate_agent.py` (Cuelinks `account_configured: False`, live main)
- Usage at claim: 36% of free weekly limit (resets Mon Dec 7, 19:05 IST)

— Muse 15, 2026-12-03 ~00:15 IST
