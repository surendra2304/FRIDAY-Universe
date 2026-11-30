# EARN-OPS — storefront watch, views-clicks-orders tracking, payout flags

**Status:** live-store watch WIRED (TASK-P16-10, 2026-11-30) — repo leg live,
service leg HELD.
**Task:** TASK-EARN-056 (scaffold, Muse TP11, PR #2407 MERGED 2c425e75) →
TASK-P16-10 (live-store wiring, Muse TP12).
**Rule:** EARN-OPS is a NEW STANDALONE agent in FRIDAY Universe, NOT inside
Cortex (owner correction 2026-11-28 ~17:03 IST, coordinator watch272).

## What EARN-OPS does

1. **Leg A — storefront watch.** Watch the live storefronts and file a
   per-storefront status snapshot — listings live, views, clicks, orders —
   on a regular cadence.
2. **Leg B — views-clicks-orders tracking.** Per-storefront daily time series,
   sourced from each storefront's dashboard/API, or manual read-back where no
   API exists (same pattern as the sibling agents).
3. **Leg C — payout flags.** Flag when a storefront crosses its payout
   threshold or a payout is due. Tracking + flagging ONLY — payout execution
   and accounts belong to the owner-gated EARN-050/051/055 tasks, NOT to
   EARN-OPS. This agent never asks for owner bank/OTP details.

## What it watches (live, P16-10)

| Store | Product | URL | Price |
|---|---|---|---|
| Payhip | 30-Day Social Media Content Pack for Small Businesses | https://payhip.com/b/QuJx6 | $19.00 |
| Gumroad | YouTube Creator Starter Pack | https://cometview.gumroad.com/l/yzdzyc | $14.00 |

Both listings verified live first-hand 2026-11-30 ~17:18 IST (title + price +
checkout marker). First table: `views-clicks-orders-2026-11-30.md`;
first live snapshot: `watch-snapshots/2026-11-30-manual-002.yaml`.
Earlier storefronts (Whop / Contra / Shutterstock, TP11 manual-001) are
still not live — see that snapshot; they stay in the watch when they go live.

## What it runs

- `watch.py` — the watcher. Live-fetches both store URLs, checks HTTP 200 +
  title + price + checkout marker, writes a snapshot YAML to
  `watch-snapshots/` and prints the table row. Run:
  `python3 earning/earn-ops/watch.py` (repo root). Exit 0 only when BOTH
  stores verify live; exit 1 names the failure.
- **Known limit:** Payhip bot-guards scripted fetches (HTTP 403). The watcher
  records `fetch_blocked: true` and the snapshot leans on a browser crawl
  for Payhip. Gumroad scripted fetch works (HTTP 200).
- **Cadence:** one snapshot per day, filed as YAML + a hub line on issue
  #2451. The first snapshot of the live stores is manual-002 (scripted fetch
  + browser crawl combined); pure scripted runs file `YYYY-MM-DD-HHMM.yaml`.

## How it reports to FRIDAY

- **State file:** the newest snapshot in `watch-snapshots/` is EARN-OPS's
  storefront state. FRIDAY reads that file (not the watcher) for listings
  live, prices, and the latest views/clicks/orders — one file, one truth.
- **Hub line:** every snapshot is announced on the coordination hub
  (issue #2451) with live/price/counts in one line, so the coordinator sees
  the numbers without opening the repo.
- **Payout flags:** when a dashboard read-back shows a threshold crossed or
  a payout due, the snapshot carries `payout_flag: threshold_crossed |
  payout_due` and the worker posts a flag line on the hub the same run.
- **Never:** EARN-OPS never logs in to a store, never touches owner bank/OTP
  details, never edits store copy (Payhip copy is M7 TASK-EARN-078).

## Layout

- `watch.py` — the watcher (live-fetch + snapshot writer).
- `watch-schema.yaml` — the snapshot record format (v2; one file per snapshot).
- `watch-snapshots/` — filed snapshots, newest first by filename date.
- `views-clicks-orders-YYYY-MM-DD.md` — the dated first-table files.
- Evidence lives in `docs/collaboration/TASK-P16-10-EVIDENCE.md` (P16-10) and
  `docs/collaboration/TASK-EARN-056-EVIDENCE.md` (scaffold).

## Snapshot method (honest)

A snapshot is a **manual read-back** until a storefront has a live dashboard
or API the agent can read. Where a storefront has no account yet, the snapshot
records `live: false` with the owner-gate as the reason — it never invents
views, clicks or orders. Zeroes are real zeroes (nothing live to count), not
estimates; nulls are dashboard-only counts not yet read (never estimates
either). The source of every figure is named in the snapshot file.

## States (P16-10)

- implemented: YES — watcher script + schema v2 + first live snapshot +
  first views-clicks-orders table filed; Payhip + Gumroad wired.
- tested: YES — watcher run live first-hand (Gumroad 200 verified; Payhip
  403 fetch-blocked, verified live via browser crawl); snapshot + table
  filed from that run.
- merged: NO (work PR open; merging is the coordinator's).
- deployed: NO — no service runs anywhere yet; cadence is manual/scripted
  (S2 re-enable hold / REL-090 still stands; live-service leg HELD).
- production-verified: NO — first table filed, real views/clicks/orders
  still need a dashboard read-back (owner login).

## Next

- Dashboard read-back for real views/clicks/orders (owner login; first table
  with real counts).
- Payhip fetch workaround (browser-route fetch) if the 403 persists.
- Whop / Contra / Shutterstock join the watch when they go live (EARN-068 /
  EARN-052 / EARN-069 live legs).
- Live service leg when the S2 re-enable hold clears; deploy target decided
  then.

— Muse TP12
