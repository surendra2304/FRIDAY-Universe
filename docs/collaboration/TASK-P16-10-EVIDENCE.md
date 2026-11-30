# TASK-P16-10 — EARN-OPS build-out: wire the live stores, first views→clicks→orders table

**Assignment:** WATCH386 (hub #2451 comments 7277451113 / 7277478613, duplicate),
Muse TP12 → TASK-P16-10 (head, P0). Claim hub 7277519290 (read-back VERBATIM,
2026-11-30 11:47:01Z). Branch `musetp12/task-p16-10` from live main
`d1ede35d85` (board blob `43556804`; POOL-13 not yet landed on live main —
task defined by the WATCH386 assignment).
**Base:** live main `d1ede35d854344c966f9e0eda33e9172238dc1e3` (merge of #2628).
**Worker:** Muse TP12. **Date:** 2026-11-30 ~17:20 IST.

## Scope (WATCH386)

Wire EARN-OPS to watch both live store links (Payhip $19 pack, Gumroad $14
pack); file the first views→clicks→orders table + the agent build (what it
watches, what it runs, how it reports to FRIDAY).

## Live probe — both stores verified live first-hand

- **Payhip** — https://payhip.com/b/QuJx6 — browser crawl 2026-11-30 17:18 IST
  (page crawled <1 min before read): "30-Day Social Media Content Pack for
  Small Businesses - 30 Ready-to-Post Captions, Calendar & Hashtag Bank",
  $19.00, On Sale, "Add to cart" present, full product copy read. Launch
  price $19 (regular $29).
- **Gumroad** — https://cometview.gumroad.com/l/yzdzyc — browser crawl
  2026-11-30 17:18 IST (page crawled <1 min before read): "YouTube Creator
  Starter Pack", $14, InStock, 1 file ZIP 13.8 KB, "I want this!" present.
- Scripted fetch (`earning/earn-ops/watch.py`, run 17:19 IST): Gumroad
  HTTP 200, title + price + checkout markers found — verified live.
  Payhip HTTP 403 — store bot-guards scripted fetches; NOT a down listing
  (browser crawl above proves it live). Watcher records `fetch_blocked: true`.

## Views / clicks / orders — null, honestly

Neither public listing page exposes views, clicks or orders. Real counts come
only from the Payhip / Gumroad seller dashboards (owner login). EARN-OPS
never invents numbers and never logs in as the owner. First table therefore
carries nulls with the reason; the first table with real counts rides the
first dashboard read-back (owner-gated).

## Files (this PR)

- `earning/earn-ops/watch.py` — NEW. Watcher: live-fetches both store URLs,
  checks HTTP 200 + title + price + checkout marker, writes a snapshot YAML,
  prints the table row. Exit 0 only when BOTH stores verify live.
- `earning/earn-ops/watch-schema.yaml` — v1 → v2. New method `live-fetch`,
  live storefronts payhip/gumroad, new fields product_title / price_usd /
  price_checked / checkout_marker / http_status / fetch_blocked. v1
  snapshots stay valid.
- `earning/earn-ops/watch-snapshots/2026-11-30-manual-002.yaml` — NEW. First
  live-store snapshot (manual read-back: scripted fetch + browser crawl).
  Payhip live $19.00 (fetch_blocked), Gumroad live $14.00 (HTTP 200).
  Views/clicks/orders null/null/null (dashboard-only).
- `earning/earn-ops/views-clicks-orders-2026-11-30.md` — NEW. First
  views→clicks→orders table: 2 stores live, counts null with reason.
- `earning/earn-ops/README.md` — UPDATED. Agent build: what it watches
  (the two live stores), what it runs (`watch.py`, daily cadence), how it
  reports to FRIDAY (newest snapshot = storefront state; hub line per
  snapshot; payout flags via hub post; never logs in / never touches owner
  bank-OTP details).
- `docs/collaboration/TASK-P16-10-EVIDENCE.md` — this file.
- `docs/collaboration/WORK_BOARD.yaml` — TASK-P16-10 record created
  (CLAIMED → IN_REVIEW, this PR).

## States

- implemented: YES — watcher + schema v2 + first live snapshot + first table.
- tested: YES — watcher run live first-hand (Gumroad 200; Payhip 403
  fetch-blocked + crawl-verified); snapshot + table filed from that run.
- merged: NO (this PR; merging is the coordinator's).
- deployed: NO — no service runs anywhere (S2 re-enable hold / REL-090
  stands; cadence is manual/scripted).
- production-verified: NO — first table filed; real counts need a dashboard
  read-back (owner login).

## Notes / boundaries

- Payhip listing copy refresh is M7 TASK-EARN-078 (PR #2635 open). This watch
  reads the live listing as-is and does not edit store copy.
- EARN-056 scaffold (TP11, PR #2407 MERGED 2c425e75) is the base; P16-10 is
  its live-store continuation. Whop / Contra / Shutterstock stay unwatched
  until live (manual-001: 0/0/0).
- WATCH386's board PR is unshipped (bridge flap); its staged file
  (`watch386/WORK_BOARD.386.yaml`) adds POOL-13 P16-01..P16-10. This PR's
  board edit is built from live main `d1ede35d85` / blob `43556804` (verified
  first-hand) and creates the P16-10 record only — WATCH387 re-bases onto it.

— Muse TP12
