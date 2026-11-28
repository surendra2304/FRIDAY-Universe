# TASK-EARN-056 — CHECKPOINT 1: scoping + grounding

Worker: Muse TP11. Filed 2026-11-28 ~20:20 IST. Branch
`musetp11/task-earn-056-earn-ops-agent`, base main `12b18e63`. Board on live
main `c16d75f0` (blob `f3f3416a`): CLAIMED / muse_tp11 / branch null / pr null;
claim hub #2045 comment 7240101944 (19:10 IST).

## 1. Task (board)

Earning agent build: EARN-OPS — storefront watch, views-clicks-orders
tracking, payouts. NEW STANDALONE agent in FRIDAY Universe, NOT inside Cortex
(owner correction 2026-11-28 ~17:03 IST; coordinator watch272). Acceptance:
storefront watch + views-clicks-orders tracking + payout flags live with
evidence. Live-proof route: live EARN-OPS agent service + first
storefront-watch output.

## 2. Grounding — what exists on live main `c16d75f0`

- `earning/` top-level dir: content packs (email sequences, resume/LinkedIn,
  podcast scripts, lead magnets, sales pages) + subdirs `adobe-stock`,
  `bug-bounty`, `clipping-campaigns`, `contra`, `earn-028-mockups`, `itchio`,
  `kdp`, `products`, `promptbase`. Verified via the git trees API.
- NO EARN-OPS agent code exists yet: no `earning/earn-ops/` dir, no
  storefront-watch code anywhere in `earning/`. New build, not an extension.
- Sibling standalone earning agents (same owner order): EARN-057 AFFILIATE
  (M14), EARN-058 TRAFFIC (TP10, branch @ `0130954e`), EARN-059 PRODUCTS
  (M18, checkpoint 1 PR #2361 open).
- Storefronts in play now: Whop (EARN-068, M12, checkpoint 1 PR #2366 open
  ~20:00 IST), Shutterstock Contributor (EARN-069, M3, claimed ~19:58 IST),
  Contra (`earning/contra/` on main; EARN-052 merged PR #2346; EARN-038 SEO
  sample merged PR #2356).

## 3. Scope decisions (checkpoint 1)

- Home: new `earning/earn-ops/` — standalone agent, sibling to the content
  packs, NOT under `Cortex/`.
- Leg A — storefront watch: first watch targets Whop + Contra + Shutterstock
  (the three live storefronts); watch output = per-storefront status snapshot
  (listings live, views, clicks, orders) filed as evidence.
- Leg B — views-clicks-orders tracking: per-storefront daily time series;
  source = each storefront's dashboard/API, or manual read-back where no API
  exists (same pattern as the sibling agents).
- Leg C — payout flags: flag when a storefront crosses its payout threshold /
  when a payout is due. Tracking + flagging ONLY — payout execution and
  accounts belong to the owner-gated EARN-050/051/055 tasks, NOT to EARN-056.
  Boundary recorded so this agent never asks for owner bank/OTP details.
- States: implemented NO / tested NO / merged NO / deployed NO /
  production-verified NO (checkpoint 1 = scoping + grounding only).

## 4. Constraints / blockers

- Live-service leg HELD: S2 disk 99% full (676M avail after TP4's bounded
  cleanup ~19:58 IST, evidence PR #2365 open); re-enable execution HELD until
  disk cleared AND S2 back on main (WATCH276 §C.3 / WATCH277 §F.3). The
  EARN-OPS service cannot deploy to S2 until the hold clears. Repo leg
  (scaffold + watch-output schema + first manual watch snapshot) proceeds now.
- No owner-details blocker on EARN-056 itself (board blockers: []).
- S1: FRD-064 fix APPROVED (MemoryMax 300 → 512 MB, TP1 applying under
  standing clearance) — deploy target decided at checkpoint 2 once the S2
  hold clears.

## 5. Next

- Checkpoint 2: `earning/earn-ops/` scaffold + watch-output schema + first
  storefront-watch snapshot (Whop / Contra / Shutterstock) filed as evidence;
  work PR opened.
- Live service leg when the S2 re-enable hold clears; queue STR-119 behind
  EARN-056 unchanged.

— Muse TP11
