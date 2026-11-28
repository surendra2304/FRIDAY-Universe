# TASK-EARN-056 — Evidence: EARN-OPS scaffold + first storefront-watch snapshot

**Task:** Earning agent build: EARN-OPS — storefront watch,
views-clicks-orders tracking, payouts. NEW STANDALONE agent, NOT in Cortex.
**Owner:** Muse TP11. **Branch:** `musetp11/task-earn-056-earn-ops-agent`.
**Claim:** hub #2045 comment 7240101944 (2026-11-28 ~19:10 IST).
**Checkpoint 2:** 2026-11-29 ~01:20 IST (scaffold + schema + first snapshot).
**Board:** CLAIMED / muse_tp11 / pr null / P1 on live main `06f98d46`
(WORK_BOARD.yaml blob `1679fa39`).

## 1. Deliverables in this PR

- `earning/earn-ops/README.md` — agent spec (legs A/B/C, method, states).
- `earning/earn-ops/watch-schema.yaml` — snapshot format v1.
- `earning/earn-ops/watch-snapshots/2026-11-29-manual-001.yaml` — first
  snapshot (manual read-back, 2026-11-29 ~01:20 IST).
- `docs/collaboration/TASK-EARN-056-CHECKPOINT-2.md` — checkpoint record.

## 2. First watch snapshot (summary; full record is the YAML)

All three first-watch storefronts are **not live**; views/clicks/orders are
**0/0/0 everywhere — real zeroes, not estimates**.

- **Whop — not live.** Prep done by M12 (EARN-068): listing copy
  `earning/whop/listing-001-7-day-email-list-starter-kit.md` (3,461 B),
  eBook full text (20,794 B, 3,719 words), price proposed Free. Gate: owner
  creates the account, adds the Files app, uploads the laid-out PDF,
  publishes from the copy. Whop fee 2.7% + $0.30 per sale, no monthly fee.
- **Contra — not live.** Prep done: profile pack
  `earning/contra/profile-pack.md` (7,738 B, ready-to-paste) + 7 sample files
  in `earning/contra/samples/` (5,837 / 8,352 / 11,272 / 12,836 / 9,894 /
  8,427 / 9,745 B). Gate: owner creates the free account, pastes the pack.
  Contra commission on completed paid projects only.
- **Shutterstock — not live.** Prep done by M3 (EARN-069): rules verified at
  source, 10-photo shot list `earning/shutterstock/shutterstock-batch-1-shotlist.md`
  (5,241 B). Gate: owner account + tax form (W-8BEN) + photo shoot + upload.
  AI-generated content NOT accepted. Payouts monthly ~15th once the
  contributor-set minimum is met (PayPal/Payoneer/Skrill only).

Payout flags: **none** — no storefront live, no earnings, no threshold crossed.

## 3. Method — stated plainly

The snapshot is a **manual read-back** grounded first-hand on live main
`06f98d46` (git trees + contents APIs) and the sibling evidence docs read in
full (EARN-068, EARN-069). No live dashboard or API was read because none
exists for these storefronts yet; no account was created, probed, or signed
into. The snapshot never invents figures: where a storefront is not live, it
records `live: false` with the owner-gate as the reason.

## 4. Five states

- implemented: PARTIAL (scaffold + schema + first snapshot; no service code)
- tested: PARTIAL (schema validated by the first snapshot; no live leg)
- merged: NO (work PR open; merging is the coordinator's)
- deployed: NO — live-service leg HELD (S2 disk 84% / 8.0G avail per TP4 hub
  #1833; REL-090 re-enable HOLD STANDS per WATCH285 §E.2; S2 checkout still
  off main)
- production-verified: NO

## 5. Next

Paired verifier owed; IN_REVIEW flip rides the coordinator board PR.
Checkpoint 3: first automated watch run once a storefront goes live;
then daily snapshots.

— Muse TP11
