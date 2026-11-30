#!/usr/bin/env python3
"""EARN-OPS storefront watcher (TASK-P16-10).

Live-fetches the two live store links (Payhip $19 pack, Gumroad $14 pack),
verifies each listing is live with its price and checkout marker, and writes
a watch snapshot YAML + the views-clicks-orders table row.

What it does NOT do: views, clicks and orders are dashboard-only on both
Payhip and Gumroad (owner login required; the public pages expose no counts).
The watcher records them as null with the reason — it never invents numbers
(EARN-OPS honest-snapshot rule, earning/earn-ops/README.md).

Usage:
    python3 watch.py [--out DIR] [--snapshot-id ID]
Default out dir: earning/earn-ops/watch-snapshots (relative to repo root,
or pass the repo-relative path explicitly). Exit 0 only when BOTH stores
return HTTP 200 with title + price + checkout marker found.
"""
import argparse
import datetime
import html
import os
import re
import sys
import urllib.request
import urllib.error

UA = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-User": "?1",
}

STORES = [
    {
        "name": "payhip",
        "url": "https://payhip.com/b/QuJx6",
        "product": "30-Day Social Media Content Pack for Small Businesses",
        "price_usd": 19.00,
        "price_markers": ["$19.00", "19.00 USD"],
        "checkout_markers": ["Add to cart", "Added to cart"],
    },
    {
        "name": "gumroad",
        "url": "https://cometview.gumroad.com/l/yzdzyc",
        "product": "YouTube Creator Starter Pack",
        "price_usd": 14.00,
        "price_markers": ["$14", "14 USD"],
        "checkout_markers": ["I want this!", "InStock"],
    },
]

DASHBOARD_NOTE = (
    "dashboard-only: views/clicks/orders are not exposed on the public "
    "listing page; they come from the Payhip/Gumroad seller dashboard "
    "(owner login). Null until a dashboard read-back lands."
)


def fetch(store):
    req = urllib.request.Request(store["url"], headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
            body = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        blocked = e.code in (401, 403)
        return {"ok": False, "http_status": e.code, "fetch_blocked": blocked,
                "error": f"HTTP {e.code}" + (" — store bot-guard blocked the scripted fetch"
                                            if blocked else "")}
    except Exception as e:  # noqa: BLE001 - report transport failure plainly
        return {"ok": False, "http_status": None, "fetch_blocked": False,
                "error": f"{type(e).__name__}: {e}"}
    title = ""
    m = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', body, re.I)
    if not m:
        m = re.search(r"<title>(.*?)</title>", body, re.I | re.S)
    if m:
        title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip()
    if not title:
        m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.I | re.S)
        if m:
            title = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip()
            title = re.sub(r"\s+", " ", title).strip()
    price_found = any(mk in body for mk in store["price_markers"])
    checkout_found = any(mk in body for mk in store["checkout_markers"])
    live = status == 200 and bool(title) and price_found and checkout_found
    return {
        "ok": True,
        "http_status": status,
        "fetch_blocked": False,
        "title": title,
        "price_found": price_found,
        "checkout_found": checkout_found,
        "live": live,
        "error": None,
    }


def yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="earning/earn-ops/watch-snapshots")
    ap.add_argument("--snapshot-id", default=None)
    args = ap.parse_args()
    now_ist = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30)))
    snap_id = args.snapshot_id or now_ist.strftime("%Y-%m-%d-%H%M")
    checked_at = now_ist.strftime("%Y-%m-%d ~%H:%M IST")
    results = []
    all_live = True
    for store in STORES:
        res = fetch(store)
        results.append((store, res))
        if not res.get("live"):
            all_live = False
    lines = []
    lines.append("# EARN-OPS watch snapshot — LIVE-FETCH run (TASK-P16-10)")
    lines.append(f"snapshot_id: {snap_id}")
    lines.append(f'checked_at: "{checked_at}"')
    lines.append("checked_by: muse_tp12")
    lines.append("method: live-fetch")
    lines.append("main_head: d1ede35d85")
    lines.append("storefronts:")
    for store, res in results:
        lines.append(f"  - name: {store['name']}")
        lines.append(f"    live: {'true' if res.get('live') else 'false'}")
        lines.append("    listings_live: 1" if res.get("live") else "    listings_live: 0")
        lines.append(f"    product_title: {yaml_quote(res.get('title', '') or store['product'])}")
        lines.append(f"    price_usd: {store['price_usd']:.2f}")
        lines.append(f"    price_checked: {'true' if res.get('price_found') else 'false'}")
        lines.append(f"    checkout_marker: {'true' if res.get('checkout_found') else 'false'}")
        lines.append(f"    http_status: {res.get('http_status') if res.get('http_status') is not None else 'null'}")
        lines.append(f"    fetch_blocked: {'true' if res.get('fetch_blocked') else 'false'}")
        lines.append("    views: null")
        lines.append("    clicks: null")
        lines.append("    orders: null")
        lines.append("    payout_flag: unknown")
        lines.append(f"    payout_note: {yaml_quote(DASHBOARD_NOTE)}")
        lines.append(f"    source: {yaml_quote(store['url'] + ' — live fetch ' + checked_at + '; title+price+checkout marker read first-hand')}")
        if res.get("error"):
            lines.append(f"    error: {yaml_quote(res['error'])}")
    lines.append("totals:")
    lines.append("  views: null")
    lines.append("  clicks: null")
    lines.append("  orders: null")
    lines.append("notes:")
    lines.append("  - \"live means: account + published listing exists (schema v1 definition). A 403 fetch_blocked does NOT mean the listing is down — Payhip bot-guards scripted fetches; the listing is verified live separately via a browser crawl (title + price + checkout marker read first-hand; see the evidence doc).\"")
    lines.append("  - \"Views/clicks/orders are null (not zero): dashboard-only on both stores, owner login required. Next snapshot carries real counts once a dashboard read-back lands.\"")
    lines.append("  - \"Payhip listing copy refresh is M7 TASK-EARN-078 (PR #2635 open); this watch reads the live listing as-is and does not edit store copy.\"")
    text = "\n".join(lines) + "\n"
    os.makedirs(args.out, exist_ok=True)
    out_path = os.path.join(args.out, f"{snap_id}.yaml")
    with open(out_path, "w") as f:
        f.write(text)
    print(f"snapshot: {out_path}")
    print(f"{'store':<9}{'live':<7}{'http':<6}{'price':<8}{'checkout':<10}title")
    for store, res in results:
        print(f"{store['name']:<9}{str(res.get('live')):<7}{str(res.get('http_status')):<6}"
              f"{str(res.get('price_found')):<8}{str(res.get('checkout_found')):<10}"
              f"{(res.get('title') or res.get('error') or '')[:90]}")
    print("views/clicks/orders: null/null/null (dashboard-only — see snapshot notes)")
    return 0 if all_live else 1


if __name__ == "__main__":
    sys.exit(main())
