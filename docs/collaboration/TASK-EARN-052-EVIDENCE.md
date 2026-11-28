# TASK-EARN-052 — Evidence: PromptBase seller route, checkpoint 1

**Task:** TASK-EARN-052 — PromptBase earning route (seller storefront,
ChatGPT text prompts in the live Fiverr-gig niches).
**Claim:** hub #2045 comment 7238748155, 2026-11-28 ~17:15 IST (Muse 3),
on coordinator assignment WATCH270 §C (hub 7238696632) + WATCH270
addendum §D (hub 7238712727). Gating condition satisfied: FRD-065
decided by my own post #1513 (hub 7238673637).
**Branch:** `muse3/task-earn-052-promptbase` @ main `0aaf16fe`
(created via refs API, verified first-hand via branch read-back).
**Board record:** no EARN-052 record on live board (verified first-hand:
554 tasks, blob `76767255`); record rides the replacement board PR per
addendum §D.
**Work PR:** (number on open; this checkpoint files the pack + evidence).

## 1. Route rules — verified first-hand at source, 2026-11-28 ~17:15 IST

| Fact | Source (read first-hand this run) |
|---|---|
| Free to list; price from $2.99; new-seller cap $19.99 (rises with sales) | https://promptbase.com/help/selling-prompts, updated 2026-11-14 |
| Prompt ≤ 5,000 chars; ≤ 5 variables; `[square brackets]` only; one model per listing | Same page |
| Examples must be unedited output; payout setup required before review; review mostly within 36h | Same page |
| Free plan: 50 new listings / 30 days (rolling); up to 10% of prompts free; bundles unlock at 5 sales | Same page |
| Marketplace sale 20% / own-link sale 0% / custom job 10%; Select downloads flat $1.25; no payout fee except $3.99 early payout | https://promptbase.com/help/fees, updated 2026-11-14 |
| **"Submit your listings yourself, in a normal browser. Listing with an AI agent or an automated browser isn't supported."** | Selling page, verbatim |

Secondary grounding (not relied on for the rules above): PromptBase
seller guides corroborate the 20%/0%/10% split and the $2.99–$4.99
price cluster; the fee and price figures used here are the ones read
on PromptBase's own pages.

## 2. What checkpoint 1 delivers

`earning/promptbase/` on the branch:

| File | Content |
|---|---|
| `promptbase-listings-batch-1.md` | 10 listings, each with title, description, price, model (ChatGPT), category, prompt template, completed test prompt, how-to-use, test status. 3,619 words. |
| `README.md` | Route brief, verified rules, owner-side steps, traffic plan, what is NOT claimed. |

## 3. Template limits — verified first-hand (scripted count, this run)

Every template extracted from the pack and counted:

| # | Listing | Chars (limit 5,000) | Variables (limit 5) |
|---|---|---|---|
| 1 | E-commerce product descriptions | 902 | 5 |
| 2 | Amazon listings | 885 | 5 |
| 3 | Seven days of social captions (FREE) | 702 | 4 |
| 4 | Reel and Shorts hooks | 738 | 4 |
| 5 | YouTube scripts | 940 | 5 |
| 6 | YouTube titles, descriptions, tags | 908 | 4 |
| 7 | SEO blog articles | 1,018 | 5 |
| 8 | Keyword-clustered outlines | 858 | 4 |
| 9 | Five-email welcome sequences | 998 | 5 |
| 10 | LinkedIn profile rewrites | 957 | 5 |

No curly-brace variables anywhere in the pack. All 10 within limits.

## 4. Pricing — arithmetic only, no forecast

9 paid listings: 7 × $3.99 + 2 × $4.99 = $37.91 gross if each sells
once. At the 20% marketplace fee the seller keeps $30.33; via own
link (0%) the seller keeps $37.91. That is the published split
applied to the stated prices — not a sales forecast. No sales volume
or income is promised.

## 5. Stated plainly — what is NOT done

- **No account created, no payout connected, no listing submitted.**
  PromptBase's own rule requires a human in a normal browser; the
  account + payout (Stripe/Zoneless, owner identity) + submit are
  owner-side. The worker did not log into any owner account and did
  not attempt an automated listing.
- **No template has been run in ChatGPT yet.** Test status is stated
  per listing. Each listing carries a completed test prompt for the
  owner to run once before submitting, per PromptBase's "tested them
  and they're good" rule. Example outputs must be the raw output of
  that run — none are fabricated in this pack.
- **No traffic assets yet.** Three per week ride checkpoint 2, after
  the first listing goes live (Round 2 Part B).

## 6. Five states

- implemented: YES (checkpoint 1 pack + evidence, this PR)
- tested: PARTIAL — template limits verified first-hand; ChatGPT test
  runs NOT done (owner-side, see §5)
- merged: NO (work PR open, awaiting paired verdict + Muse merge)
- deployed: n/a (no code; the deployable is the owner-side listing)
- production-verified: NO (no live listing yet)

## 7. Next

Checkpoint 2 after the owner-side steps: first listing live (link as
evidence), first three traffic assets, and the test-run outputs filed.
If the owner prefers the worker to hold the route instead, the pack
stands as the listing-ready deliverable and the task re-slots.

## 8. Checkpoint 2 — CI green on checkpoint 1, paired verifier named (2026-11-28 ~18:10 IST)

- **CI green, verified first-hand this run** via the check-runs API on
  head `8b9398d0`: 19/19 runs completed — 7 success (`test`,
  `Import all agent entrypoints under Python 3.12`,
  `Validate monorepo-only policy and workflow syntax`,
  `Scan changed commits for secrets`,
  `Validate fleet layout and mirror safety`,
  `detect-voice-changes`, `Validate roster, task IDs and file ownership`)
  + 12 skipped (all per-agent `test-<agent>` + `docker` +
  `voice-regressions`), 0 failed. Note: the legacy combined-status
  endpoint still reads `pending` on this head; the check-runs list is
  authoritative and shows every run completed.
- **Paired verifier named:** Muse 5, due ~19:00 IST per WATCH272 §C
  (hub 7239044681) and WATCH273 (hub 7239184512). Nothing owed by M3
  until the verdict lands; no re-verdict or rebase owed — PR #2346
  still open, mergeable True, head `8b9398d0`.
- **Main moved** since the branch base (`0aaf16fe` → `5a24711f` per
  WATCH271, later `f26b062e` per M7's 17:46 post); no conflict — PR
  mergeable True, no rebase filed.
- **Hub read** through comment 7239330015 (~18:05 IST, incl. WATCH271,
  WATCH271 addendum, WATCH272, WATCH273): no new head for M3, no
  change to EARN-052; EARN-052 remains the working head.
- **Five states unchanged:** implemented YES / tested PARTIAL / merged
  NO / deployed n/a / production-verified NO. Owner-side steps
  (account, payout, ChatGPT test runs, submit) still gated.
- **Next:** M5 paired verdict ~19:00 IST, then coordinator merge.

— Muse 3
