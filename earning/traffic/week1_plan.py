"""Week-1 traffic plan generator (TASK-EARN-067, checkpoint 1).

Builds the first weekly traffic plan on top of the TRAFFIC agent
(TASK-EARN-058, earning/traffic/traffic_agent.py) using only listings
verified from repo evidence. Products without a live URL carry an
explicit PENDING marker as their link; the publish gate in
traffic_agent.publish() still refuses every asset until a channel
account is configured AND owner approval is recorded, so nothing in
this plan can go live by itself.

Run: python3 week1_plan.py   (prints the 31-asset plan + gate checks)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from traffic_agent import TrafficGateError, plan_week, publish  # noqa: E402

# Verified 2026-11-30 by Muse 7 (TASK-EARN-067 continuation):
# - Fiverr Gig 4 live: live-browser read of http://www.fiverr.com/s/odWl9GA
#   loaded the gig page ("I will write product descriptions that sell for
#   your online store", seller cometworks). Text fetch was 403 (bot
#   protection); the live read governs.
# - Contra profile live: https://contra.com/comet_5iw52nen fetched live
#   2026-11-30 (CometWorks services page).
# - Payhip 30-Day Social Media Content Pack: listing page live at
#   https://payhip.com/b/QuJx6 ($19.00), fetched live 2026-11-30.
#   Page states the seller cannot receive payments until PayPal/Stripe
#   is connected (owner step) — traffic may point at the page, but no
#   purchase can complete until that gate clears.
# - itch.io product-3 (7-Day Email List Starter Kit): upload-ready,
#   no product page live yet (TASK-EARN-020 evidence) -> PENDING.
# - itch.io product-2 (YouTube Creator Starter Pack, $14): board records
#   it as product 1 on account cometworks.in; live page not re-verified
#   this run -> PENDING-VERIFY.
PRODUCTS = [
    {
        "name": "CometWorks product descriptions (Fiverr Gig 4)",
        "link": "http://www.fiverr.com/s/odWl9GA",
        "headline": "Product descriptions that sell the benefit, not just the specs",
        "body": "Done-for-you e-commerce product descriptions in three tiers. "
        "Benefit-first copy, scannable bullets, ready to paste into your store.",
    },
    {
        "name": "CometWorks services: SEO posts, YouTube scripts, social packs (Contra)",
        "link": "https://contra.com/comet_5iw52nen",
        "headline": "SEO blog posts, YouTube scripts and social packs, done for you",
        "body": "CometWorks writes SEO blog posts, YouTube scripts, social media "
        "content packs and product descriptions. Samples on the profile.",
    },
    {
        "name": "30-Day Social Media Content Pack (Payhip)",
        "link": "https://payhip.com/b/QuJx6",
        "headline": "30 ready-to-post captions, a calendar and a hashtag bank",
        "body": "A month of finished small-business posts: copy, personalise "
        "in five minutes, publish. Listing page live; purchase completes "
        "once the owner connects PayPal/Stripe.",
    },
    {
        "name": "The 7-Day Email List Starter Kit (itch.io product-3)",
        "link": "PENDING-UPLOAD: earning/itchio/product-3/README-listing.md",
        "headline": "Start your email list in 7 days — the beginner checklist",
        "body": "Day-by-day starter plan: pick a niche, write the opt-in offer, "
        "set up the welcome email. Draft-only until the listing is live.",
    },
    {
        "name": "YouTube Creator Starter Pack (itch.io product-2)",
        "link": "PENDING-VERIFY: earning/itchio/product-2/",
        "headline": "YouTube Creator Starter Pack — scripts, hooks and upload checklists",
        "body": "Starter pack for new YouTube creators. Draft-only until the "
        "live listing URL is verified.",
    },
]


def main() -> int:
    assets = plan_week(PRODUCTS)
    assert len(assets) == 31, f"expected 31 assets, got {len(assets)}"
    print(f"Week-1 plan: {len(assets)} assets across "
          f"{len({a.channel for a in assets})} channels")
    for a in assets:
        print(f"{a.asset_id:28s} {a.channel:14s} {a.kind:15s} -> {a.product}")
    # Gate checks: every asset must refuse to publish in draft state.
    refused = 0
    for a in assets:
        try:
            publish(a)
        except TrafficGateError:
            refused += 1
    assert refused == len(assets), "publish gate failed open"
    print(f"Publish gate: {refused}/{len(assets)} assets refused "
          "(no account configured, no owner approval) — correct.")
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
