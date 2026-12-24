"""Read-only evidence from the existing authenticated Binance demo account read.

No caller-supplied timestamp, quote-to-USDT conversion, wallet fallback, or
cached position count qualifies. The narrow supported scope is one-way,
single-asset USDT Binance Futures. Other modes remain unavailable.
"""
from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import math
import re
from urllib.parse import urlsplit

DEMO_ORIGIN = "https://demo-fapi.binance.com"
ACCOUNT_PATH = "/fapi/v2/account"
VENUE = "binance_futures"
EVIDENCE_SOURCE = "binance_demo_authenticated_account"


class ObservedDemoAccount(dict):
    """Internal transport receipt; ordinary exchange JSON cannot assert it."""
    def __init__(self, payload, observed_at):
        super().__init__(payload)
        self.observed_at = observed_at


def observed_demo_account(payload, response, *, base_url, environment, verify):
    """Convert the authenticated existing response to a transport receipt."""
    try:
        target = urlsplit(response.url)
        if (type(payload) is not dict or base_url != DEMO_ORIGIN or environment != "demo"
                or verify is not True or response.status_code != 200 or response.history
                or target.scheme != "https" or target.netloc != "demo-fapi.binance.com"
                or target.path != ACCOUNT_PATH or target.fragment):
            return payload
    except (AttributeError, TypeError, ValueError):
        return payload
    return ObservedDemoAccount(payload, datetime.now(timezone.utc))


def _decimal(value):
    if type(value) not in (str, int, float) or len(str(value)) > 80:
        raise ValueError("invalid decimal")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError("invalid decimal") from None
    if not result.is_finite():
        raise ValueError("nonfinite decimal")
    return result


def build_demo_risk_observation(payload, *, config, base_url, environment):
    """Project exact observed wallet and position count, otherwise None."""
    if (not isinstance(payload, ObservedDemoAccount)
            or base_url != DEMO_ORIGIN or environment != "demo"
            or getattr(config, "LIVE_TRADING_ENABLED", None) is not False
            or getattr(config, "TRADING_MODE", None) not in {"TESTNET", "FUTURES", "PAPER"}
            or payload.get("multiAssetsMargin") is not False):
        return None
    assets, positions = payload.get("assets"), payload.get("positions")
    if not isinstance(assets, list) or not assets or not isinstance(positions, list):
        return None
    try:
        wallet = _decimal(payload["totalWalletBalance"])
        balances = {}
        for row in assets:
            asset = row["asset"]
            if not isinstance(asset, str) or not re.fullmatch(r"[A-Z0-9]{1,20}", asset) or asset in balances:
                return None
            balances[asset] = _decimal(row["walletBalance"])
        if wallet < 0 or balances.get("USDT") != wallet or any(value != 0 for asset,value in balances.items() if asset != "USDT"):
            return None
        seen, active = set(), set()
        for row in positions:
            symbol, side = row["symbol"], row["positionSide"]
            if (not isinstance(symbol, str) or not re.fullmatch(r"[A-Z0-9_]{1,40}", symbol)
                    or side != "BOTH" or symbol in seen):
                return None
            seen.add(symbol)
            amount = _decimal(row["positionAmt"])
            if amount != 0:
                if not symbol.endswith("USDT"):
                    return None
                active.add(symbol)
        balance = float(wallet)
        if not math.isfinite(balance):
            return None
        return {
            "demo_attested": True, "live_trading_enabled": False,
            "live_money_permanently_blocked": True, "trading_mode": "DEMO",
            "currency_basis": "USDT", "venues": [VENUE], "demo_venues": [VENUE],
            "observed_at": payload.observed_at.isoformat(), "balance": balance,
            "open_positions_count": len(active),
            "evidence_source": EVIDENCE_SOURCE,
        }
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError):
        return None
