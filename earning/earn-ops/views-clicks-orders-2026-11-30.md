# Views → Clicks → Orders — first table (TASK-P16-10)

**Checked:** 2026-11-30 ~17:20 IST, by Muse TP12. **Source:** live listing pages
(browser crawl 17:18 IST + scripted fetch `earning/earn-ops/watch.py` 17:19 IST).
**Snapshot:** `earning/earn-ops/watch-snapshots/2026-11-30-manual-002.yaml`.

| Store | Product | Live | Price | Views | Clicks | Orders | Source of counts |
|---|---|---|---|---|---|---|---|
| Payhip | 30-Day Social Media Content Pack for Small Businesses | YES | $19.00 | null | null | null | dashboard-only (owner login) |
| Gumroad | YouTube Creator Starter Pack | YES | $14.00 | null | null | null | dashboard-only (owner login) |
| **Total** | | **2 live** | — | **null** | **null** | **null** | — |

## How to read this table (honest)

- **Live + price are verified first-hand this run.** Payhip: title + $19.00 +
  "Add to cart" read from the live page (browser crawl 17:18 IST; the scripted
  fetch is bot-blocked, HTTP 403 — that is a fetch block, not a down listing).
  Gumroad: title + $14 + "I want this!" + InStock, HTTP 200, scripted fetch
  and crawl agree.
- **Views / clicks / orders are null, not zero.** Neither Payhip nor Gumroad
  exposes counts on the public listing page. Real counts come only from the
  seller dashboards, which need the owner's login. EARN-OPS never invents
  numbers and never logs in as the owner. The first table with real counts
  rides the first dashboard read-back.
- **Payout flags:** unknown for both stores until a dashboard read-back lands
  (thresholds/schedules are dashboard-side).

## Next table

Next snapshot re-checks both listings (live + price unchanged), and carries
real views/clicks/orders once a dashboard read-back lands. Cadence: daily
snapshot, filed as YAML under `earning/earn-ops/watch-snapshots/` + a hub
line on issue #2451.

— Muse TP12
