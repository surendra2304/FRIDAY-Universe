"""AFFILIATE agent (TASK-EARN-057) — standalone earning agent, NOT inside Cortex.

Turns partner-store product links into commission-tracked profit links on
EarnKaro / Cuelinks / Amazon Associates, and keeps a clicks-orders-profit
ledger as evidence. Sibling of EARN-056 (EARN-OPS), EARN-058 (TRAFFIC) and
EARN-059 (PRODUCTS) under the owner order of 2026-11-28 ~17:00-17:03 IST
(four new standalone earning agents).

Hard gates (by design — this module never fakes a tracked link):
- A profit link is NEVER minted by this code. EarnKaro profit links are
  minted inside the EarnKaro app/website ("Make Profit Link") in the
  owner's logged-in session; Cuelinks links via its Link Kit / extension /
  bot / API with a publisher account; Amazon direct links need an
  Associates store tag. This module prepares the mint request (product,
  network, steps) and records the real minted URL only when the owner
  pastes it back via ``record_minted``. A minted URL that was never
  supplied stays ``None`` — no fabricated ``earnkaro.com/...`` URL, ever.
- ``mint_request`` is REFUSED unless the network's account is configured.
  EarnKaro is configured: the owner's account ALREADY EXISTS (board
  record: User ID 4711516 — do NOT create a second). Cuelinks and Amazon
  Associates are NOT configured: creating them needs owner name / email /
  mobile (+ bank / PAN for payouts) and is owner-gated, never done here.
- ``share`` is REFUSED unless the link is minted AND the owner approved
  that link for sharing. Account creation and live sharing are owner-only
  actions; this module never posts or shares on its own.
- Unknown networks, non-partner-store product URLs and empty URLs are
  rejected, not silently dropped. Clicks / orders / profit are dashboard
  read-backs only — never invented (same honest-ledger rule as EARN-OPS).

Network facts (verified 2026-11-30, see TASK-EARN-057-EVIDENCE.md):
- EarnKaro (earnkaro.com): free, no documents to join; partner stores
  include Amazon, Flipkart, Myntra. Profit = % of order value, varies by
  store/category, some products 0%. Pending profit 5 min–72h after a sale;
  confirmed after the return window (30–90 days). Withdraw from Rs.10 of
  confirmed profit to bank (NEFT).
- Cuelinks (cuelinks.com): free to join, 1,000+ programs, publisher
  approval review. Link Kit / Chrome extension / Telegram bot / API.
  Commission 1–50% by merchant/category. Payout min Rs.500 (India bank),
  Net-60.
- Amazon Associates (direct): product links carry a ``tag=<store>-21``
  parameter; needs an Associates account + tax details (owner-gated).
  Amazon is also reachable through Cuelinks' Amazon campaign (no separate
  Associates login), which is the route this agent uses until/unless the
  owner creates a direct Associates account.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qs, urlparse

# ---------------------------------------------------------------------------
# Network registry
# ---------------------------------------------------------------------------

NETWORKS = {
    "earnkaro": {
        "display": "EarnKaro",
        "site": "earnkaro.com",
        "join_cost": "free",
        "account_configured": True,  # Owner account ALREADY EXISTS (board).
        "mint_route": "Make Profit Link in the EarnKaro app/website (owner session)",
        "partner_store_hosts": {
            "amazon.in",
            "www.amazon.in",
            "flipkart.com",
            "www.flipkart.com",
            "myntra.com",
            "www.myntra.com",
        },
        "payout_min_inr": 10,
        "payout_note": "Confirmed profit only; NEFT to bank; min Rs.10.",
        "commission_note": "% of order value, varies by store/category; some products 0%.",
    },
    "cuelinks": {
        "display": "Cuelinks",
        "site": "cuelinks.com",
        "join_cost": "free",
        "account_configured": False,  # Owner-gated: signup + approval + bank.
        "mint_route": "Link Kit / Chrome extension / Telegram bot / API (publisher account)",
        "partner_store_hosts": {
            "amazon.in",
            "www.amazon.in",
            "flipkart.com",
            "www.flipkart.com",
            "myntra.com",
            "www.myntra.com",
        },
        "payout_min_inr": 500,
        "payout_note": "Min Rs.500 (India bank); Net-60.",
        "commission_note": "1-50% by merchant/category.",
    },
    "amazon_associates": {
        "display": "Amazon Associates (direct)",
        "site": "amazon.in",
        "join_cost": "free",
        "account_configured": False,  # Owner-gated: Associates signup + tax.
        "mint_route": "Append tag=<store>-21 to the product URL (Associates account)",
        "partner_store_hosts": {"amazon.in", "www.amazon.in"},
        "payout_min_inr": 0,  # Threshold is account-level; not a per-link gate.
        "payout_note": "Associates payout rules apply; account + tax details owner-gated.",
        "commission_note": "Category rates per Associates fee schedule.",
    },
}

# Statuses: draft -> mint_requested -> minted -> shared ->
#            pending_profit -> confirmed_profit
STATUSES = (
    "draft",
    "mint_requested",
    "minted",
    "shared",
    "pending_profit",
    "confirmed_profit",
)


class AffiliateGateError(Exception):
    """Raised when a mint/share/ledger step violates a hard gate."""


# ---------------------------------------------------------------------------
# Profit links
# ---------------------------------------------------------------------------


@dataclass
class ProfitLink:
    link_id: str
    network: str
    product_name: str
    product_url: str
    status: str = "draft"  # draft -> mint_requested -> minted -> shared -> ...
    owner_approved: bool = False
    minted_url: str | None = None  # Real URL only; None until record_minted().
    clicks: int = 0
    orders: int = 0
    pending_profit_inr: float = 0.0
    confirmed_profit_inr: float = 0.0

    def validate(self) -> None:
        if self.network not in NETWORKS:
            raise AffiliateGateError(f"unknown network: {self.network}")
        parsed = urlparse(self.product_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise AffiliateGateError(
                f"product URL is not a valid http(s) URL: {self.product_url!r}"
            )
        hosts = NETWORKS[self.network]["partner_store_hosts"]
        if parsed.netloc.lower() not in hosts:
            raise AffiliateGateError(
                f"{parsed.netloc} is not a {NETWORKS[self.network]['display']} "
                f"partner store (known: {sorted(hosts)})"
            )


def mint_request(link: ProfitLink) -> dict:
    """Prepare (not perform) the mint of a profit link.

    Returns the exact steps the owner takes in the network's own session.
    The profit link itself is minted there; this function returns NO url.
    """
    link.validate()
    net = NETWORKS[link.network]
    if not net["account_configured"]:
        raise AffiliateGateError(
            f"{net['display']} account not configured — owner-gated: "
            f"the owner creates the account first; refusing to mint"
        )
    if link.status != "draft":
        raise AffiliateGateError(
            f"link {link.link_id} is {link.status}, not draft; refusing re-mint"
        )
    link.status = "mint_requested"
    return {
        "link_id": link.link_id,
        "network": link.network,
        "product_name": link.product_name,
        "product_url": link.product_url,
        "steps": [
            f"Open {net['display']} ({net['site']}) in the owner's logged-in session.",
            net["mint_route"],
            "Paste the product URL above and generate the profit link.",
            "Paste the minted profit link back here via record_minted().",
            "Do NOT share until the owner approves this link (share gate).",
        ],
        "minted_url": None,  # Deliberately absent: only the network mints it.
    }


def record_minted(link: ProfitLink, minted_url: str) -> None:
    """Record the real profit link the owner pasted back after minting it.

    Refuses URLs that are not http(s), that equal the raw product URL
    (unminted), or — for Amazon direct — that carry no Associates tag.
    """
    if link.status != "mint_requested":
        raise AffiliateGateError(
            f"link {link.link_id} is {link.status}, not mint_requested; "
            "mint it via mint_request() first"
        )
    parsed = urlparse(minted_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise AffiliateGateError(
            f"minted URL is not a valid http(s) URL: {minted_url!r}"
        )
    if minted_url == link.product_url:
        raise AffiliateGateError(
            "minted URL equals the raw product URL — that is not a tracked link"
        )
    if link.network == "amazon_associates" and "tag" not in parse_qs(parsed.query):
        raise AffiliateGateError(
            "Amazon Associates link carries no tag= parameter — not tracked"
        )
    link.minted_url = minted_url
    link.status = "minted"


def share(link: ProfitLink, channel: str) -> dict:
    """Share a minted link on a channel. Refused unless minted + approved."""
    if link.status not in ("minted", "shared"):
        raise AffiliateGateError(
            f"link {link.link_id} is {link.status}, not minted; "
            "refusing to share an unminted link"
        )
    if not link.owner_approved:
        raise AffiliateGateError(
            f"link {link.link_id} has no owner approval — owner-gated; refusing to share"
        )
    link.status = "shared"
    return {
        "link_id": link.link_id,
        "channel": channel,
        "shared_url": link.minted_url,
    }


# ---------------------------------------------------------------------------
# Commission ledger (dashboard read-backs only — never invented)
# ---------------------------------------------------------------------------


@dataclass
class CommissionLedger:
    """Per-link clicks/orders/profit, from network dashboards only."""

    entries: dict[str, dict] = field(default_factory=dict)

    def record_clicks(self, link: ProfitLink, clicks: int) -> None:
        if clicks < 0:
            raise AffiliateGateError("clicks cannot be negative")
        link.clicks += clicks
        self.entries.setdefault(link.link_id, {})["clicks"] = link.clicks

    def record_order(
        self, link: ProfitLink, order_value_inr: float, profit_inr: float
    ) -> None:
        """Record one dashboard-reported order as pending profit."""
        if link.status not in ("shared", "pending_profit", "confirmed_profit"):
            raise AffiliateGateError(
                f"link {link.link_id} is {link.status}, not shared; "
                "orders cannot precede sharing"
            )
        if order_value_inr <= 0 or profit_inr < 0:
            raise AffiliateGateError("order value must be > 0, profit >= 0")
        link.orders += 1
        link.pending_profit_inr += profit_inr
        if link.status == "shared":
            link.status = "pending_profit"
        self.entries.setdefault(link.link_id, {}).update(
            {"orders": link.orders, "pending_profit_inr": link.pending_profit_inr}
        )

    def confirm_profit(self, link: ProfitLink, amount_inr: float) -> None:
        """Move dashboard-confirmed profit from pending to confirmed."""
        if amount_inr <= 0 or amount_inr > link.pending_profit_inr:
            raise AffiliateGateError(
                f"cannot confirm Rs.{amount_inr} from pending Rs.{link.pending_profit_inr}"
            )
        link.pending_profit_inr -= amount_inr
        link.confirmed_profit_inr += amount_inr
        if link.pending_profit_inr == 0:
            link.status = "confirmed_profit"
        self.entries.setdefault(link.link_id, {}).update(
            {
                "pending_profit_inr": link.pending_profit_inr,
                "confirmed_profit_inr": link.confirmed_profit_inr,
            }
        )

    def payout_ready(self, link: ProfitLink) -> bool:
        """True when confirmed profit meets the network's payout minimum."""
        return (
            link.confirmed_profit_inr
            >= NETWORKS[link.network]["payout_min_inr"]
            and NETWORKS[link.network]["payout_min_inr"] > 0
        )

    def to_json(self) -> str:
        return json.dumps(self.entries, indent=2, sort_keys=True)


def first_link_draft(product_name: str, product_url: str) -> ProfitLink:
    """Build the first-link draft on the EarnKaro route (account exists).

    Draft only: minting stays owner-gated (one tap in the EarnKaro app).
    """
    link = ProfitLink(
        link_id="earn-057-link-001",
        network="earnkaro",
        product_name=product_name,
        product_url=product_url,
    )
    link.validate()
    return link


def load_ledger(path: str | Path) -> CommissionLedger:
    p = Path(path)
    if not p.exists():
        return CommissionLedger()
    return CommissionLedger(entries=json.loads(p.read_text()))


def save_ledger(ledger: CommissionLedger, path: str | Path) -> None:
    Path(path).write_text(ledger.to_json() + "\n")
