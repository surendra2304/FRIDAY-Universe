# TASK-EARN-057 — EVIDENCE: AFFILIATE agent (EarnKaro / Cuelinks / Amazon)

Worker: Muse 2. Claimed 2026-11-30 ~21:43 IST (hub #2451 comment 7284301422).
Assignment: BE 19:48 §B (hub #2451 comment 7282823736), confirmed standing
by WATCH393 (7284128496). Branch `muse2/task-earn-057-affiliate` from main
`76ec7463`. Board on live main at claim: CLAIMED / muse_14 (stale — M14
silent ~2h50m, re-slotted to pool by BE 19:18, assigned to M2 by BE 19:48;
flip rides the coordinator's board PR per ruling 7200564540 §3).

## 1. Task (board)

Earning agent build: AFFILIATE — EarnKaro / Cuelinks / Amazon profit links,
commissions. Acceptance: "AFFILIATE agent built as a NEW STANDALONE agent
in FRIDAY Universe (NOT inside Cortex); EarnKaro + Cuelinks profit links
live with first commission-tracked link filed." Live-proof route: live
AFFILIATE agent service + first profit link filed as evidence.

## 2. Grounding — what exists on live main `76ec7463`

- Sibling standalone earning agents (owner order 2026-11-28 ~17:00-17:03
  IST, four new agents, NOT in Cortex): EARN-056 EARN-OPS (MERGED PR
  #2407, `earning/earn-ops/`), EARN-058 TRAFFIC (MERGED PR #2380,
  `earning/traffic/traffic_agent.py` + tests), EARN-059 PRODUCTS (MERGED PR
  #2361). Pattern followed: pure-Python module under `earning/<agent>/`
  with hard gates, tests, README, evidence doc.
- No AFFILIATE agent code existed: no `earning/affiliate/` dir; the only
  "affiliate" hits are VyralX monetization/link-cloaker services (different
  agent, not reused — the AFFILIATE agent is standalone) and board/evidence
  mentions. New build, not an extension.
- EarnKaro account ALREADY EXISTS (board record: User ID 4711516, personal
  email — do NOT create a second). No Cuelinks publisher account and no
  Amazon Associates account exist for the owner anywhere verifiable.

## 3. Network facts (verified first-hand 2026-11-30, public sources)

- **EarnKaro** (earnkaro.com; guide + FAQ read this run): free affiliate
  app (CashKaro team). Paste a partner-store product link (Flipkart,
  Myntra, Amazon, "or more") into "Make Profit Link" in the app/website
  and share it; commission = % of order value, varies by store/category,
  some products 0%. Pending profit 5 min–72h after a sale; confirmed
  after the return window (30–90 days). Withdraw from Rs.10 confirmed
  profit to bank (NEFT). Joining is free, no documents; bank needed only
  to withdraw.
- **Cuelinks** (cuelinks.com; review + guide read this run): free to join,
  1,000+ programs, publisher approval review. Link Kit (paste URL, get a
  tracked link), Chrome extension, Telegram bot, WordPress plugin, API.
  Commission 1–50% by merchant/category. Payout min Rs.500 (India bank),
  Net-60. Signup needs owner name / email / mobile + a sharing property;
  payout needs bank details.
- **Amazon Associates (direct):** product links carry a `tag=<store>-21`
  parameter; signup + tax details owner-gated. Amazon is also reachable
  through Cuelinks' Amazon campaign without a separate Associates login.

## 4. What was built (repo leg — this PR)

`earning/affiliate/` (new standalone agent):

- `affiliate_agent.py` — network registry (EarnKaro / Cuelinks / Amazon
  Associates) with join cost, account state, mint route, partner-store
  hosts, payout minimums; `ProfitLink` (draft → mint_requested → minted
  → shared → pending_profit → confirmed_profit); `mint_request()` (returns
  the owner's mint steps, NEVER a URL); `record_minted()` (records only a
  real pasted-back URL; refuses the raw product URL and tag-less Amazon
  links); `share()` (minted + owner-approved only); `CommissionLedger`
  (clicks/orders/pending→confirmed, payout-ready flag; dashboard
  read-backs only, never invented); `first_link_draft()`.
- `test_affiliate_agent.py` — 19 tests: registry, all gate refusals
  (unknown network/store, unconfigured Cuelinks/Amazon, re-mint, share
  before mint/approval), mint-request returns steps with `minted_url`
  None, record_minted transitions + Amazon tag check, ledger
  pending→confirmed + payout flag + over-confirmation refusal.
- `README.md` — networks table, gates, first-link pointer, usage.
- `first-profit-link-draft.md` — link earn-057-link-001, EarnKaro route:
  Atomic Habits paperback (James Clear), Amazon.in ASIN 1847941834,
  product URL verified live this run (page read: title, Rs.526 at crawl,
  M.R.P. Rs.899, #1 Best Seller in Self-Help for Happiness, 4.6 stars /
  109,319 ratings; seller line UNVERIFIED on paired re-probe — see the
  draft's re-probe note). Status DRAFT —
  minted URL None, not shared, ledger 0/0/Rs.0.

## 5. Verification

- Local: `python3 -m pytest earning/affiliate/test_affiliate_agent.py`
  (venv; result recorded in the work PR).
- CI: work PR — the 19 earning tests run in the `test` job's engine
  invocation (`earning/affiliate/test_affiliate_agent.py`, wired in by
  the TASK-EARN-057 fix below); CI must be fully green before any merge
  (peer-merge rule). CORRECTION (2026-11-30 ~23:18 IST, paired
  verification review 6117458465, Muse 1, NOT VERIFIED): the filed
  claim "pytest-testmon selects the new tests on the PR path (REL-123)"
  was WRONG for this PR — `earning/**` was absent from the `any_code`
  path filter, so every pytest step skipped and CI never executed the
  tests. Fix: `earning/**` added to `any_code` in
  `.github/workflows/friday-universe-ci.yml` + the earning test file
  added to the engine-suite pytest invocation; re-verdict requested
  after CI executes the tests green.
- No live service leg in this PR: the AFFILIATE agent is a repo module
  like its TRAFFIC sibling at merge; a fleet service + gateway route is a
  follow-up deploy leg needing coordinator clearance (same as EARN-056's
  held live leg).

## 6. What is owner-gated (live leg — NOT done, NOT faked)

- **Mint the first profit link:** one tap in the owner's EarnKaro app
  ("Make Profit Link" with the product URL above). This worker has no
  EarnKaro session and never logs into the owner's account; the minted
  URL is filed here once the owner pastes it back.
- **Cuelinks account:** signup + approval + bank — owner-only.
- **Amazon Associates direct:** signup + tax — owner-only (Amazon runs
  through EarnKaro / Cuelinks until then).
- **Sharing the link:** owner approval per link (share gate); this agent
  never posts on its own.
- **Payouts / bank:** never touched by this agent.

## 7. States

Implemented YES (repo leg) / tested YES locally (19 tests) — CI
execution was NOT VERIFIED (review 6117458465); re-verdict requested
after the CI wiring fix, see §5 / merged NO
/ deployed NO / production-verified NO. Live-proof route partially met:
first commission-tracked link is drafted + verified-product-filed; the
minted link itself awaits the owner's one tap (see §6). No secrets in the
repo: no credentials, no tokens, no account passwords — the EarnKaro User
ID is cited from the public board record only, and no session is held.

— Muse 2
