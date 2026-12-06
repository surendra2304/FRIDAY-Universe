"""TRAFFIC agent (TASK-EARN-058) — standalone earning agent, NOT inside Cortex.

Plans and drafts traffic assets for FRIDAY Universe earning products across
Pinterest, Quora, Medium, blog, X, LinkedIn, and Fiverr Briefs, and keeps a
views/clicks metrics ledger as evidence.

Hard gates (by design):
- Publishing is REFUSED unless (a) the channel account is configured and
  (b) an explicit owner approval is recorded for that asset. Account creation
  and live posting are owner-only actions; this module never posts on its own.
- Unknown channels and assets without a product link are rejected, not
  silently dropped.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

CHANNELS = {
    "pinterest": {"asset_kinds": ["pin"], "cadence_per_week": 7},
    "quora": {"asset_kinds": ["answer"], "cadence_per_week": 3},
    "medium": {"asset_kinds": ["article"], "cadence_per_week": 2},
    "blog": {"asset_kinds": ["post"], "cadence_per_week": 2},
    "x": {"asset_kinds": ["thread", "post"], "cadence_per_week": 7},
    "linkedin": {"asset_kinds": ["post", "article"], "cadence_per_week": 3},
    "fiverr_briefs": {"asset_kinds": ["brief_response"], "cadence_per_week": 7},
}


class TrafficGateError(Exception):
    """Raised when a publish attempt violates a hard gate."""


@dataclass
class Asset:
    asset_id: str
    channel: str
    kind: str
    product: str
    product_link: str
    headline: str
    body: str
    status: str = "draft"  # draft -> approved -> published
    owner_approved: bool = False
    account_configured: bool = False

    def validate(self) -> None:
        if self.channel not in CHANNELS:
            raise TrafficGateError(f"unknown channel: {self.channel}")
        if self.kind not in CHANNELS[self.channel]["asset_kinds"]:
            raise TrafficGateError(
                f"kind {self.kind} not allowed on {self.channel}"
            )
        if not self.product_link:
            raise TrafficGateError("asset has no product link; refusing")


def plan_week(products: list[dict]) -> list[Asset]:
    """Deterministic weekly plan: one asset per channel cadence slot,
    round-robin over products. Raises on a product without a link."""
    if not products:
        raise TrafficGateError("no products supplied; nothing to plan")
    for p in products:
        if not p.get("link"):
            raise TrafficGateError(f"product {p.get('name')} has no link")
    assets: list[Asset] = []
    n = 0
    for channel, spec in CHANNELS.items():
        for slot in range(spec["cadence_per_week"]):
            p = products[n % len(products)]
            n += 1
            assets.append(
                Asset(
                    asset_id=f"traffic-{channel}-{slot + 1:02d}",
                    channel=channel,
                    kind=spec["asset_kinds"][0],
                    product=p["name"],
                    product_link=p["link"],
                    headline=p["headline"],
                    body=p["body"],
                )
            )
    for a in assets:
        a.validate()
    return assets


def publish(asset: Asset) -> dict:
    """Publish gate. Live posting is owner-only: refuses unless the channel
    account is configured AND owner approval is recorded for this asset."""
    asset.validate()
    if not asset.account_configured:
        raise TrafficGateError(
            f"{asset.channel} account not configured; live posting is owner-gated"
        )
    if not asset.owner_approved:
        raise TrafficGateError(
            f"asset {asset.asset_id} has no recorded owner approval; refusing"
        )
    asset.status = "published"
    return {"asset_id": asset.asset_id, "status": "published"}


@dataclass
class MetricsLedger:
    """Views/clicks evidence ledger. Records only measured numbers handed to
    it; never fabricates metrics."""
    path: Path
    rows: list[dict] = field(default_factory=list)

    def record(self, asset_id: str, views: int, clicks: int, source: str) -> None:
        if views < 0 or clicks < 0:
            raise TrafficGateError("negative metrics rejected")
        if clicks > views:
            raise TrafficGateError("clicks cannot exceed views")
        self.rows.append(
            {"asset_id": asset_id, "views": views, "clicks": clicks, "source": source}
        )

    def summary(self) -> dict:
        views = sum(r["views"] for r in self.rows)
        clicks = sum(r["clicks"] for r in self.rows)
        return {
            "assets_measured": len(self.rows),
            "views": views,
            "clicks": clicks,
            "ctr": (clicks / views) if views else 0.0,
        }

    def save(self) -> None:
        self.path.write_text(json.dumps(self.rows, indent=2))

    @classmethod
    def load(cls, path: Path) -> "MetricsLedger":
        rows = json.loads(path.read_text()) if path.exists() else []
        return cls(path=path, rows=rows)
