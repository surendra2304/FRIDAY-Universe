"""
exchanges/binance_futures_adapter.py — Binance USD-M Futures Adapter (Demo/Live).

Features:
- Real balance/equity from futures account
- Real positions with unrealized PnL
- Native SL/TP on orders
- Real candles from Binance API (no Yahoo)
- Demo/Live switchable (the classic-testnet venue was retired by owner
  decision 2026-11-15, TASK-STR-RETIRE-001; TASK-STR-FWD-032 excised it)
- Cloud-native: Pure REST, no gateway needed
"""
from __future__ import annotations

import os
import math
import time
import hmac
import hashlib
from decimal import ROUND_DOWN, Decimal
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode, quote

import requests

from exchanges.base_exchange import (
    BaseExchange,
    ExchangeCapabilities,
    UnifiedBalance,
    UnifiedOrderResult,
    UnifiedPosition,
    UnifiedTicker,
)
from logger import get_logger

logger = get_logger("binance_futures_adapter")

# TASK-STR-RISK-001: the owner's leverage pin is 3x (demo-fapi). The env
# value is a request, not an authority — code clamps it to this ceiling so
# no .env edit or deployment variable can silently raise leverage above
# the pin. Lower values in env are honoured (they only reduce risk).
OWNER_LEVERAGE_PIN = 3


def _env_flag(name: str, default: str = "false") -> bool:
    """True when the env var holds a truthy value (1/true/yes/on, case-insensitive)."""
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


def _live_trading_authorized() -> bool:
    """True only when BOTH live-trading gates are open (TASK-STR-SAFETY-001).

    1. The env opt-in ALLOW_LIVE_TRADING=true, AND
    2. the code-level PERMANENT SECURITY INVARIANT in config.py
       (LIVE_TRADING_ENABLED) has been flipped by a human editing source.

    Environment alone can NEVER authorize live trading: with the shipped
    invariant (False) this always returns False, so no env change, .env
    edit, or deployment variable can unlock live endpoints — only a
    deliberate, reviewable code change can. A failure to import config
    fails closed. Default false: this adapter refuses to construct against
    live endpoints (and refuses live order paths) unless both gates hold —
    the same invariant exchange_implementations.py enforces for its adapters.
    """
    if not _env_flag("ALLOW_LIVE_TRADING", "false"):
        return False
    try:
        import config as _stratex_config

        return bool(getattr(_stratex_config, "LIVE_TRADING_ENABLED", False))
    except Exception:
        return False


class BinanceFuturesAdapter(BaseExchange):
    """
    Binance USD-M Futures Adapter (Demo/Live).
    
    Features:
    - Real balance/equity from futures account
    - Real positions with unrealized PnL
    - Native SL/TP on orders (bracket orders)
    - Real candles from Binance API
    - Demo/Live switchable (classic-testnet retired 2026-11-15; TASK-STR-FWD-032)
    - Cloud-native: Pure REST, no gateway
    """

    def __init__(
        self,
        api_key: str = "",
        secret_key: str = "",
    ):
        capabilities = ExchangeCapabilities(
            supports_futures=True,
            supports_shorting=True,
            supports_margin=True,
            supports_limit_orders=True,
            supports_stop_orders=True,
            supports_websocket=True,
            max_leverage=125.0,
        )
        super().__init__("binance_futures", capabilities=capabilities)

        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.secret_key = secret_key or os.getenv("BINANCE_API_SECRET", "")

        # TASK-TRUST-001 fail-closed gate, checked BEFORE any venue resolution:
        # TRADING_MODE=LIVE stays permanently blocked by design regardless of
        # ALLOW_LIVE_TRADING, mirroring exchange_implementations.py.
        trading_mode = os.environ.get("TRADING_MODE", "TESTNET").upper()
        if trading_mode == "LIVE" or os.environ.get("LIVE_TRADING_ENABLED") == "1":
            raise PermissionError(
                "SECURITY CRITICAL: LIVE trading is permanently blocked by design "
                f"(venue=binance_futures, TRADING_MODE={trading_mode})."
            )

        # Environment: BINANCE_ENV=demo|live (demo-fapi is the only
        # non-production venue; keys are not interchangeable across venues).
        # The classic-testnet venue was retired by owner decision 2026-11-15
        # (TASK-STR-RETIRE-001) and excised here (TASK-STR-FWD-032): a testnet
        # resolution, or an unset BINANCE_ENV, is refused fail-closed instead
        # of silently resolving to the retired venue.
        env = (os.getenv("BINANCE_ENV", "") or "").strip().lower()
        if env in ("live", "prod", "production", "real"):
            self.environment = "live"
        elif env in ("demo", "demo_trading", "demotrading"):
            self.environment = "demo"
        elif env == "testnet" or not env:
            raise PermissionError(
                "SECURITY CRITICAL: BINANCE_ENV=testnet (or unset) resolves to the retired "
                "Binance classic-testnet venue (testnet.binancefuture.com), retired by owner "
                "decision 2026-11-15 (TASK-STR-RETIRE-001). Set BINANCE_ENV=demo."
            )
        else:
            raise PermissionError(
                f"SECURITY CRITICAL: unrecognized BINANCE_ENV={env!r}; set BINANCE_ENV=demo."
            )

        self.testnet = self.environment != "live"

        # API endpoints (demo is the only non-production venue)
        if self.environment == "live":
            self.base_url = "https://fapi.binance.com"
        else:
            self.base_url = "https://demo-fapi.binance.com"

        # A live-endpoint adapter must never exist without the owner's explicit
        # opt-in. Checked BEFORE any network activity (_sync_time /
        # _ensure_position_mode fire signed requests), so an unguarded live
        # resolution cannot even reach fapi.binance.com. (The permanent
        # TRADING_MODE=LIVE block now runs before venue resolution, above.)
        if self.environment == "live" and not _live_trading_authorized():
            raise PermissionError(
                "SECURITY CRITICAL: refusing to construct a live-endpoint "
                "BinanceFuturesAdapter without explicit ALLOW_LIVE_TRADING=true "
                "AND the code-level LIVE_TRADING_ENABLED invariant in config.py "
                f"flipped by a human code edit (resolved environment={self.environment}, "
                f"base_url={self.base_url}). Environment alone can never authorize "
                "live trading. Set BINANCE_ENV=demo."
            )

        logger.info(f"[BINANCE_FUTURES] Environment: {self.environment} ({self.base_url})")

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

        # Key type: hmac (system generated) | ed25519 | rsa (self generated)
        self.key_type = (os.getenv("BINANCE_KEY_TYPE", "hmac") or "hmac").strip().lower()
        self.private_key_path = os.getenv("BINANCE_PRIVATE_KEY_PATH", "")
        self._private_key = None
        if self.key_type in ("ed25519", "rsa") and self.private_key_path:
            self._private_key = self._load_private_key(self.private_key_path)

        # Time synchronization offset (milliseconds)
        self._time_offset = 0
        self._sync_time()

        # Position mode: one-way (BOTH) is what this adapter assumes. Accounts in
        # hedge mode reject orders without positionSide (-4061).
        self._hedge_mode = False
        if self._has_credentials():
            self._ensure_position_mode()

        self._symbol_cache: Optional[Dict] = None
        self._exchange_info: Optional[Dict] = None
        self._leverage_set: set = set()
        _lev_raw = int(os.getenv("BINANCE_LEVERAGE", "3"))
        if _lev_raw > OWNER_LEVERAGE_PIN:
            logger.warning(
                f"[BINANCE_FUTURES] BINANCE_LEVERAGE={_lev_raw} exceeds the "
                f"owner pin {OWNER_LEVERAGE_PIN}x; clamped (TASK-STR-RISK-001)"
            )
            _lev_raw = OWNER_LEVERAGE_PIN
        self.target_leverage = max(1, _lev_raw)

    def _enforce_no_live_trading(self) -> None:
        """Re-checked on every order/cancel path (defense in depth).

        Covers the window after construction where the environment could have
        been re-resolved or env changed: TRADING_MODE=LIVE /
        LIVE_TRADING_ENABLED=1 is permanently blocked, and a live-endpoint
        adapter still requires ALLOW_LIVE_TRADING=true (TASK-TRUST-001).
        """
        trading_mode = os.environ.get("TRADING_MODE", "TESTNET").upper()
        if trading_mode == "LIVE" or os.environ.get("LIVE_TRADING_ENABLED") == "1":
            raise PermissionError(
                "SECURITY CRITICAL: LIVE trading is permanently blocked by design "
                f"(venue=binance_futures, TRADING_MODE={trading_mode})."
            )
        if self.environment == "live" and not _live_trading_authorized():
            raise PermissionError(
                "SECURITY CRITICAL: live-endpoint order refused without explicit "
                "ALLOW_LIVE_TRADING=true AND the code-level LIVE_TRADING_ENABLED "
                "invariant in config.py (venue=binance_futures)."
            )

    def _ensure_position_mode(self) -> None:
        """Prefer one-way mode; fall back to tagging orders with positionSide."""
        try:
            data = self._get("/fapi/v1/positionSide/dual", signed=True)
            if not data:
                return
            self._hedge_mode = bool(data.get("dualSidePosition"))
            if not self._hedge_mode:
                logger.info("[BINANCE_FUTURES] Position mode: one-way")
                return

            res = self._post(
                "/fapi/v1/positionSide/dual",
                signed=True,
                params={"dualSidePosition": "false"},
            )
            if res is not None:
                self._hedge_mode = False
                logger.info("[BINANCE_FUTURES] Switched account to one-way position mode")
            else:
                logger.info("[BINANCE_FUTURES] Position mode: hedge (sending positionSide on orders)")
        except Exception as e:
            logger.warning(f"[BINANCE_FUTURES] Position mode check failed: {e}")

    def _sync_time(self) -> None:
        """Synchronize local time with Binance server time."""
        try:
            data = self._get("/fapi/v1/time")
            if data and "serverTime" in data:
                server_time = data["serverTime"]
                local_time = int(time.time() * 1000)
                self._time_offset = server_time - local_time
                logger.info(f"[BINANCE_FUTURES] Time synced: offset={self._time_offset}ms")
            else:
                logger.warning("[BINANCE_FUTURES] Failed to sync time with server")
        except Exception as e:
            logger.warning(f"[BINANCE_FUTURES] Time sync failed: {e}")

    # ------------------------------------------------------------------------
    # Symbol normalization
    # ------------------------------------------------------------------------
    def normalize_symbol(self, symbol: str) -> str:
        """Convert Binance symbol (BTCUSDT) to unified (BTCUSDT)."""
        return symbol.upper().replace("_", "").replace("-", "")

    def denormalize_symbol(self, unified_symbol: str) -> str:
        """Convert unified to Binance format (already same format)."""
        return unified_symbol.upper()

    # ------------------------------------------------------------------------
    # HTTP helpers with signature
    # ------------------------------------------------------------------------
    def _has_credentials(self) -> bool:
        """True when the adapter has everything needed for signed requests."""
        if not self.api_key:
            return False
        if self.key_type in ("ed25519", "rsa"):
            return self._private_key is not None
        return bool(self.secret_key)

    def _load_private_key(self, path: str):
        """Load an Ed25519 or RSA private key from a PEM file."""
        try:
            from cryptography.hazmat.primitives.serialization import load_pem_private_key

            with open(path, "rb") as fh:
                pem = fh.read()
            key = load_pem_private_key(pem, password=None)
            logger.info(f"[BINANCE_FUTURES] Loaded {self.key_type} private key from {path}")
            return key
        except Exception as e:
            logger.error(f"[BINANCE_FUTURES] Failed to load private key {path}: {e}")
            return None

    def _sign_params(self, params: Dict[str, Any]) -> str:
        """Sign the exact query string that will be sent to Binance.

        HMAC  : hex digest of HMAC-SHA256(secret, query)
        Ed25519: base64 of Ed25519(private_key, query)
        RSA   : base64 of RSA-PKCS1v15-SHA256(private_key, query)
        """
        query_string = urlencode(params, doseq=True)

        if self.key_type in ("ed25519", "rsa") and self._private_key is not None:
            import base64

            if self.key_type == "ed25519":

                raw = self._private_key.sign(query_string.encode("utf-8"))
            else:
                from cryptography.hazmat.primitives import hashes
                from cryptography.hazmat.primitives.asymmetric import padding

                raw = self._private_key.sign(
                    query_string.encode("utf-8"),
                    padding.PKCS1v15(),
                    hashes.SHA256(),
                )
            return base64.b64encode(raw).decode("ascii")

        return hmac.new(
            self.secret_key.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        endpoint: str,
        signed: bool = False,
        **kwargs
    ) -> Optional[Dict]:
        """Make HTTP request, signing the exact query string that is sent."""
        url = f"{self.base_url}{endpoint}"
        params = dict(kwargs.get("params") or {})
        data = kwargs.get("data")

        headers = kwargs.get("headers") or {}
        if self.api_key:
            headers["X-MBX-APIKEY"] = self.api_key

        if signed:
            if not self.api_key:
                logger.warning("[BINANCE_FUTURES] No API key for signed request")
                return None
            if self.key_type in ("ed25519", "rsa"):
                if self._private_key is None:
                    logger.error("[BINANCE_FUTURES] key_type=%s but no private key loaded", self.key_type)
                    return None
            elif not self.secret_key:
                logger.warning("[BINANCE_FUTURES] No API secret for signed request")
                return None

            params["timestamp"] = int(time.time() * 1000) + self._time_offset
            params["recvWindow"] = 5000

            # Build the query string once, sign *that* string, then append the
            # signature. Any re-serialisation (sorting, requests' encoder) would
            # change the byte order and invalidate the signature (-1022).
            query_string = urlencode(params, doseq=True)
            signature = self._sign_params(dict(params))
            # Ed25519/RSA signatures are base64 and may contain '+', '/' and '='
            # which must be percent-encoded or the server decodes them wrongly.
            url = f"{url}?{query_string}&signature={quote(signature, safe='')}"
            params = None

        try:
            resp = self.session.request(
                method,
                url,
                params=params if params else None,
                data=data,
                headers=headers,
                timeout=10,
            )
            if resp.status_code >= 400:
                logger.warning(f"[BINANCE_FUTURES] {method} {endpoint} failed: {resp.status_code} {resp.text}")
                # Preserve only the explicit demo "position not visible"
                # rejection. Timeouts and other failures are never retried.
                if (self.environment == "demo" and endpoint == "/fapi/v1/algoOrder"
                        and method == "POST" and resp.status_code == 400
                        and resp.json().get("code") == -4509):
                    return {"code": -4509}
                return None
            return resp.json()
        except Exception as e:
            logger.warning(f"[BINANCE_FUTURES] {method} {endpoint} error: {e}")
            return None

    def _get(self, endpoint: str, signed: bool = False, **kwargs) -> Optional[Dict]:
        return self._request("GET", endpoint, signed=signed, **kwargs)

    def _post(self, endpoint: str, signed: bool = False, **kwargs) -> Optional[Dict]:
        return self._request("POST", endpoint, signed=signed, **kwargs)

    def _delete(self, endpoint: str, signed: bool = False, **kwargs) -> Optional[Dict]:
        return self._request("DELETE", endpoint, signed=signed, **kwargs)

    # ------------------------------------------------------------------------
    # BaseExchange implementation
    # ------------------------------------------------------------------------
    def get_balance(self) -> Dict[str, UnifiedBalance]:
        """Get real futures account balance."""
        if not self._has_credentials():
            logger.warning("[BINANCE_FUTURES] No credentials configured")
            return {}

        data = self._get("/fapi/v2/balance", signed=True)
        if not data:
            return {}

        res = {}
        for b in data:
            try:
                asset = b.get("asset")
                raw_total = b.get("balance")
                if isinstance(raw_total, bool):
                    continue
                total = float(raw_total or 0)
                # Withdrawal limits do not demonstrate available trading margin.
                raw_free = b.get("availableBalance")
                free = 0.0 if isinstance(raw_free, bool) else float(raw_free or 0)
                if not math.isfinite(free) or free < 0:
                    free = 0.0
                if math.isfinite(total) and total > 0:
                    res[asset] = UnifiedBalance(asset, free=free, used=max(total - free, 0.0), total=total)
            except Exception:
                continue
        return res

    def _parse_positions(self, data: Any) -> List[UnifiedPosition]:
        """Turn a /fapi/v2/positionRisk payload into unified positions."""
        positions = []
        for p in data or []:
            try:
                amt = float(p.get("positionAmt", 0) or 0)
                if amt == 0:
                    continue

                entry = float(p.get("entryPrice", 0) or 0)
                mark = float(p.get("markPrice", 0) or 0)
                u_pnl = float(p.get("unRealizedProfit", 0) or 0)
                lev = float(p.get("leverage", 1) or 1)
                symbol = p.get("symbol", "")

                positions.append(UnifiedPosition(
                    symbol=self.normalize_symbol(symbol),
                    side="LONG" if amt > 0 else "SHORT",
                    quantity=abs(amt),
                    entry_price=entry,
                    mark_price=mark,
                    unrealized_pnl=u_pnl,
                    leverage=lev,
                    exchange="binance_futures",
                ))
            except Exception as e:
                logger.warning(f"[BINANCE_FUTURES] Position parse error: {e}")
                continue

        return positions

    def demo_stop_risk(self, expected, friction: float) -> float:
        """Signed demo snapshots only. Sum mark-to-stop loss without netting.

        Missing or mismatched evidence must never appear as spare capacity.
        Fees and slippage are an allowance. Gaps and funding can cost more.
        """
        snapshot = self._demo_stop_snapshot(expected, friction)
        return float(snapshot[0]) if snapshot is not None else float("inf")

    def demo_addition_fits(self, expected, friction, equity, symbol, side, quantity, price, stop):
        """Check a whole secondary target without changing its portfolio weight.

        New exposure requires a proposed stop. Increases inherit the exchange
        close-position stop and use the worse of signal price and current mark.
        """
        try:
            basis, rate, px, size = map(lambda x: Decimal(str(x)),
                                        (equity, friction, price, quantity))
            if (side not in ("BUY", "SELL") or self._hedge_mode
                    or not all(x.is_finite() and x > 0 for x in (basis, rate, px, size))
                    or rate < Decimal(".0016") or rate >= 1):
                return False
            direction = 1 if side == "BUY" else -1
            if symbol not in expected and stop is None:
                return False
            snapshot = self._demo_stop_snapshot(expected, rate)
            if snapshot is None:
                return False
            committed, levels = snapshot
            filters = self._symbol_filters(symbol)
            if not filters.get("stepSize"):
                return False
            units = Decimal(self._format_quantity(symbol, quantity))
            if not units.is_finite() or units <= 0:
                return False
            if symbol in levels:
                if expected[symbol] * direction <= 0:
                    return False
                mark, trigger = levels[symbol]
                if direction * (px - trigger) <= 0:
                    return False
                px = max(px, mark) if direction > 0 else min(px, mark)
            else:
                if not filters.get("tickSize"):
                    return False
                trigger = Decimal(self._format_price(symbol, stop))
            if not trigger.is_finite() or trigger <= 0:
                return False
            distance = direction * (px - trigger)
            extra = units * (distance + max(px, trigger) * rate)
            return (distance > 0 and extra <= basis * Decimal(".001")
                    and committed + extra <= basis * Decimal(".02"))
        except Exception as exc:
            logger.warning("Demo addition unavailable (%s)", type(exc).__name__)
            return False

    def _demo_stop_snapshot(self, expected, friction):
        if self.environment != "demo" or self.base_url != "https://demo-fapi.binance.com":
            return None
        try:
            rate = Decimal(str(friction))
            if not rate.is_finite() or not 0 < rate < 1:
                return None
            positions = self._get("/fapi/v2/positionRisk", signed=True)
            orders = self._get("/fapi/v1/openAlgoOrders", signed=True)
            if not isinstance(positions, list) or not isinstance(orders, list):
                return None
            levels = {}
            total = Decimal(0)
            remaining = dict(expected)
            for position in positions:
                qty = Decimal(str(position["positionAmt"]))
                if not qty.is_finite():
                    return None
                if not qty:
                    continue
                symbol = position["symbol"]
                if (position["positionSide"] != "BOTH"
                        or qty != Decimal(str(remaining.pop(symbol)))):
                    return None
                stops = [o for o in orders if o["symbol"] == symbol
                         and o["orderType"] == "STOP_MARKET"]
                if len(stops) != 1:
                    return None
                stop = stops[0]
                if (not stop.get("algoId") or stop["algoStatus"] != "NEW"
                        or stop["workingType"] != "MARK_PRICE"
                        or stop["positionSide"] != "BOTH"
                        or str(stop["closePosition"]).lower() != "true"
                        or stop["side"] != ("SELL" if qty > 0 else "BUY")):
                    return None
                mark = Decimal(str(position["markPrice"]))
                trigger = Decimal(str(stop["triggerPrice"]))
                if not all(v.is_finite() and v > 0 for v in (mark, trigger)):
                    return None
                loss = qty * (mark - trigger)
                if loss <= 0:
                    return None
                levels[symbol] = (mark, trigger)
                total += loss + abs(qty) * max(mark, trigger) * rate
            return None if remaining else (total, levels)
        except Exception as exc:
            logger.warning("Demo risk snapshot unavailable (%s)", type(exc).__name__)
            return None

    def get_positions(self) -> List[UnifiedPosition]:
        """Get open futures positions with unrealized PnL."""
        if not self._has_credentials():
            return []

        data = self._get("/fapi/v2/positionRisk", signed=True)
        if not data:
            return []

        return self._parse_positions(data)

    def get_positions_or_none(self) -> Optional[List[UnifiedPosition]]:
        """Positions, or None when the state is unknown (no creds / failed request).

        An empty list means the account is genuinely flat.
        """
        if not self._has_credentials():
            logger.warning("[BINANCE_FUTURES] No credentials configured")
            return None

        data = self._get("/fapi/v2/positionRisk", signed=True)
        if data is None:
            logger.warning("[BINANCE_FUTURES] positionRisk request failed; positions unknown")
            return None

        return self._parse_positions(data)

    def demo_entry_fills(self, symbol, entry_id):
        if self.environment != "demo" or self.base_url != "https://demo-fapi.binance.com":
            return []
        data = self._get("/fapi/v1/userTrades", signed=True, params={
            "symbol": self.denormalize_symbol(symbol), "orderId": str(entry_id), "limit": 1000,
        })
        return data if isinstance(data, list) else []

    def get_user_trades(
        self,
        symbol: str,
        start_ms: Optional[int] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """Account trade history for a symbol (/fapi/v1/userTrades)."""
        params: Dict[str, Any] = {
            "symbol": self.denormalize_symbol(symbol),
            "limit": max(1, min(int(limit), 1000)),
        }
        if start_ms is not None:
            params["startTime"] = int(start_ms)

        data = self._get("/fapi/v1/userTrades", signed=True, params=params)
        if not isinstance(data, list):
            return []
        return data

    def get_order_pair_pnl(self, symbol, entry_id, exit_id, quantity, close_side):
        """Require complete USD-M entry and exit fills from one recent trade page.

        A position timestamp can follow its first fill. Match exact order IDs
        instead of adding opening fees to a time window that may include them.
        """
        from decimal import Decimal, InvalidOperation

        if not entry_id or not exit_id or entry_id == exit_id or close_side not in ("BUY", "SELL"):
            return None
        sides = {entry_id: "BUY" if close_side == "SELL" else "SELL", exit_id: close_side}
        sizes = dict.fromkeys(sides, Decimal(0))
        gross = fees = proceeds = Decimal(0)
        seen = {}
        try:
            for row in self.get_user_trades(symbol, limit=1000):
                order = str(row["orderId"])
                if order not in sides:
                    continue
                if (row["symbol"] != symbol or row["side"] != sides[order]
                        or row["commissionAsset"] != "USDT" or row["id"] in (None, "")):
                    return None
                trade_id = str(row["id"])
                if trade_id in seen:
                    if seen[trade_id] != row:
                        return None
                    continue
                seen[trade_id] = row
                size, price, fee, pnl = (
                    Decimal(str(row[key])) for key in ("qty", "price", "commission", "realizedPnl")
                )
                if not all(v.is_finite() for v in (size, price, fee, pnl)):
                    return None
                if size <= 0 or price <= 0 or fee < 0 or (order == entry_id and pnl != 0):
                    return None
                sizes[order] += size
                fees += fee
                if order == exit_id:
                    gross += pnl
                    proceeds += size * price
            target = Decimal(str(quantity))
            if target <= 0 or any(size != target for size in sizes.values()):
                return None
            values = dict(gross=float(gross), fees=float(fees), net=float(gross - fees),
                          last_price=float(proceeds / target), trades=len(seen))
            return values if all(math.isfinite(v) for v in values.values()) else None
        except (KeyError, TypeError, ValueError, InvalidOperation, OverflowError):
            return None

    def get_realized_pnl(self, symbol: str, since_ms: Optional[int] = None) -> Dict[str, Any]:
        """Sum realised PnL and commission from the account's own trade history.

        TASK-P22-903: the venue read is deliberately NOT startTime-bounded.
        LEDGER-001 proved a startTime-bounded /fapi/v1/userTrades call
        silently misses recent fills on demo-fapi, and the daemon's SL/TP
        reconciler then booked the close at gross 0.0 (the zero-gross
        bookings behind the Dec-7 residual -60.67: 8 FORWARD_TEST closes
        booked at $0 whose venue fills the startTime-bounded read had
        missed). Fetch the recent fills without startTime — the same read
        the STR-044 reconciler uses — and apply the since_ms floor
        client-side, so a venue-side miss can no longer come back as a
        zero-fill zeros dict.
        """
        zeros: Dict[str, Any] = {
            "gross": 0.0,
            "fees": 0.0,
            "net": 0.0,
            "trades": 0,
            "last_price": 0.0,
            "last_time": 0,
        }
        try:
            trades = self.get_user_trades(symbol, limit=1000)
            if since_ms is not None:
                floor = int(since_ms)
                trades = [
                    t for t in trades
                    if int(t.get("time") or 0) >= floor
                ]

            gross = 0.0
            fees = 0.0
            for t in trades:
                try:
                    gross += float(t.get("realizedPnl", 0) or 0)
                except (TypeError, ValueError):
                    pass
                try:
                    fees += float(t.get("commission", 0) or 0)
                except (TypeError, ValueError):
                    pass

            last_price = 0.0
            last_time = 0
            if trades:
                last = trades[-1] or {}
                try:
                    last_price = float(last.get("price", 0) or 0)
                except (TypeError, ValueError):
                    last_price = 0.0
                try:
                    last_time = int(last.get("time", 0) or 0)
                except (TypeError, ValueError):
                    last_time = 0

            return {
                "gross": gross,
                "fees": fees,
                "net": gross - fees,
                "trades": len(trades),
                "last_price": last_price,
                "last_time": last_time,
            }
        except Exception as e:
            logger.warning(f"[BINANCE_FUTURES] get_realized_pnl failed: {e}")
            return dict(zeros, error=str(e))

    def get_ticker(self, symbol: str) -> UnifiedTicker:
        u_sym = self.normalize_symbol(symbol)
        data = self._get("/fapi/v1/ticker/24hr", params={"symbol": self.denormalize_symbol(u_sym)})
        if data:
            last = float(data.get("lastPrice", 0) or 0)
            bid = float(data.get("bidPrice", 0) or 0) or last
            ask = float(data.get("askPrice", 0) or 0) or last
            vol = float(data.get("volume", 0) or 0)
            return UnifiedTicker(symbol=symbol, bid=bid, ask=ask, last=last, volume_24h=vol)

        return UnifiedTicker(symbol=symbol, bid=0.0, ask=0.0, last=0.0, volume_24h=0.0)

    def round_quantity(self, symbol: str, qty: float) -> float:
        """Round a quantity to the venue's step size."""
        f = self._symbol_filters(symbol)
        step = f.get("stepSize") or 0.001
        return self._round_to_step(qty, step)

    def min_notional(self, symbol: str) -> float:
        return float(self._symbol_filters(symbol).get("minNotional", 0) or 0)

    def _ensure_leverage(self, symbol: str) -> bool:
        """Confirm the pinned leverage is set on the venue for this symbol.

        TASK-STR-RISK-001: returns True only when the venue has accepted
        the leverage setting (or it was already confirmed this session).
        Previously a failed POST was silently ignored and the order went
        out at whatever leverage the symbol happened to carry.
        """
        sym = self.denormalize_symbol(symbol)
        if sym in self._leverage_set:
            return True
        res = self._post(
            "/fapi/v1/leverage",
            signed=True,
            params={"symbol": sym, "leverage": self.target_leverage},
        )
        if res is not None:
            self._leverage_set.add(sym)
            return True
        logger.error(
            f"[BINANCE_FUTURES] Leverage confirmation failed for {sym}; "
            "order paths must refuse (TASK-STR-RISK-001)"
        )
        return False

    def get_orderbook(self, symbol: str, limit: int = 20) -> Dict[str, List[List[float]]]:
        data = self._get("/fapi/v1/depth", params={"symbol": self.denormalize_symbol(symbol), "limit": limit})
        if data:
            bids = [[float(p), float(q)] for p, q in data.get("bids", [])[:limit]]
            asks = [[float(p), float(q)] for p, q in data.get("asks", [])[:limit]]
            return {"bids": bids, "asks": asks}
        return {"bids": [], "asks": []}

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None,
        *,
        reduce_only: bool = False,
        allow_trim: bool = False,
    ) -> UnifiedOrderResult:
        """Place order with native SL/TP (bracket order via OCO or separate)."""
        self._enforce_no_live_trading()
        u_sym = self.denormalize_symbol(symbol)
        side = side.upper()
        if side not in ("BUY", "SELL", "LONG", "SHORT"):
            raise ValueError(f"Invalid side: {side}")

        binance_side = "BUY" if side in ("BUY", "LONG") else "SELL"
        order_type = order_type.upper()

        if (not isinstance(reduce_only, bool) or not isinstance(allow_trim, bool)
                or (allow_trim and not reduce_only)):
            raise ValueError("Invalid reduction flags")
        if reduce_only:
            if (self.environment != "demo" or self.base_url != "https://demo-fapi.binance.com"
                    or self._hedge_mode or order_type != "MARKET"
                    or any(v is not None for v in (price, stop_price, stop_loss, take_profit))):
                raise ValueError("Reduction requires an unbracketed one-way demo market order")
            size = Decimal(str(quantity))
            if not size.is_finite() or size <= 0:
                raise ValueError("Invalid reduction quantity")
            step = Decimal(str(self._symbol_filters(symbol).get("stepSize") or 0))
            if not step.is_finite() or step <= 0:
                raise ValueError("Missing lot size for reduction")
            rounded = (size / step).to_integral_value(rounding=ROUND_DOWN) * step
            if rounded <= 0 or rounded > size or (not allow_trim and rounded != size):
                raise ValueError("Unsafe reduction after lot rounding")

        # A risk-reducing exit must not need to change account leverage.
        if not reduce_only and not self._ensure_leverage(symbol):
            raise RuntimeError(
                f"[BINANCE_FUTURES] Refusing order for {symbol}: leverage "
                f"could not be confirmed at the pinned {self.target_leverage}x "
                "(TASK-STR-RISK-001 fail-closed)"
            )

        if order_type == "MARKET":
            binance_type = "MARKET"
        elif order_type == "LIMIT":
            binance_type = "LIMIT"
        elif order_type == "STOP":
            binance_type = "STOP_MARKET"
        else:
            binance_type = "MARKET"

        params = {
            "symbol": u_sym,
            "side": binance_side,
            "type": binance_type,
            "quantity": format(rounded, "f") if reduce_only else self._format_quantity(symbol, quantity),
        }

        if reduce_only:
            params["reduceOnly"] = "true"

        if self._hedge_mode:
            params["positionSide"] = "LONG" if binance_side == "BUY" else "SHORT"

        if binance_type == "MARKET":
            params["newOrderRespType"] = "RESULT"

        if price and order_type in ("LIMIT", "STOP"):
            params["price"] = self._format_price(symbol, price)
        if stop_price:
            params["stopPrice"] = self._format_price(symbol, stop_price)

        # Place main order
        data = self._post("/fapi/v1/order", signed=True, params=params)
        if not data or data.get("status") in ("REJECTED", "EXPIRED"):
            raise RuntimeError(f"[BINANCE_FUTURES] Order failed: {data}")

        if reduce_only:
            # A stop may already have filled, or only part of the position
            # may remain. Do not let callers cancel protection on ambiguity.
            if (data.get("status") != "FILLED" or not data.get("orderId")
                    or data.get("symbol") != u_sym or data.get("side") != binance_side
                    or data.get("type") != "MARKET" or data.get("positionSide") != "BOTH"
                    or data.get("reduceOnly") is not True
                    or Decimal(str(data.get("executedQty") or 0)) != rounded):
                raise RuntimeError("Unconfirmed demo reduction. Reconcile before retrying.")

        stop_confirmed = target_confirmed = None
        if stop_loss or take_profit:
            stop_confirmed, target_confirmed = self._place_sl_tp(
                symbol,
                binance_side,
                abs(float(data.get("executedQty") or quantity)),
                stop_loss,
                take_profit, entry=data,
            )

        # Binance demo returns avgPrice="0.00" on MARKET orders even with
        # newOrderRespType=RESULT, so resolve the fill price defensively.
        fill_price = float(data.get("avgPrice") or 0)
        if reduce_only and not Decimal(str(fill_price)).is_finite():
            raise RuntimeError("Nonfinite reduction price")
        if reduce_only and fill_price <= 0:
            fill_price = float(data.get("cumQuote") or 0) / float(rounded)
            if not Decimal(str(fill_price)).is_finite() or fill_price <= 0:
                raise RuntimeError("Missing execution price for demo reduction")
        if fill_price <= 0:
            try:
                target = self.normalize_symbol(symbol)
                for pos in self.get_positions():
                    entry = float(pos.entry_price or 0)
                    if pos.symbol == target and entry > 0:
                        fill_price = entry
                        break
            except Exception as e:
                logger.warning(f"[BINANCE_FUTURES] Position fill-price lookup failed: {e}")
        if fill_price <= 0:
            fill_price = float(data.get("price") or 0)
        if fill_price <= 0:
            fill_price = float(price or 0)
        if fill_price <= 0:
            try:
                fill_price = float(self.get_ticker(symbol).last or 0)
            except Exception as e:
                logger.warning(f"[BINANCE_FUTURES] Ticker fill-price fallback failed: {e}")
        if fill_price <= 0:
            logger.warning(
                f"[BINANCE_FUTURES] No resolvable fill price for order {data.get('orderId')} on {symbol}"
            )

        fill_qty = float(data.get("executedQty") or quantity)
        executed_qty = float(data.get("executedQty") or 0)

        return UnifiedOrderResult(
            order_id=str(data.get("orderId", f"BN_{int(time.time()*1000)}")),
            symbol=symbol,
            side=side,
            order_type=order_type,
            price=fill_price,
            quantity=fill_qty,
            status="FILLED" if (data.get("status") == "FILLED" or executed_qty > 0) else "PENDING",
            executed_qty=fill_qty,
            avg_price=fill_price,
            fee_paid=round(fill_qty * fill_price * 0.0004, 6),
            exchange="binance_futures",
            stop_confirmed=stop_confirmed,
            target_confirmed=target_confirmed,
        )

    def _same_demo_fill(self, params, entry):
        """Permit a single retry only against the original, fully filled exposure."""
        if (self.environment != "demo" or self.base_url != "https://demo-fapi.binance.com"
                or not entry or entry.get("status") != "FILLED" or not entry.get("orderId")):
            return False
        symbol = params["symbol"]
        short = params["side"] == "BUY"
        if entry.get("symbol") != symbol or entry.get("side") != ("SELL" if short else "BUY"):
            return False
        rows = self._get("/fapi/v2/positionRisk", signed=True, params={"symbol": symbol})
        if not isinstance(rows, list):
            return False
        matches = [p for p in rows if p["symbol"] == symbol
                   and p["positionSide"] == params.get("positionSide", "BOTH")]
        if len(matches) != 1:
            return False
        pos = matches[0]
        qty = Decimal(str(entry["executedQty"]))
        price = Decimal(str(entry["avgPrice"]))
        trigger = Decimal(params["triggerPrice"])
        mark = Decimal(pos["markPrice"])
        if not all(v.is_finite() and v > 0 for v in (qty, price, trigger, mark)):
            return False
        position_price = Decimal(pos["entryPrice"])
        if position_price != price:
            # A multi-fill order may truncate avgPrice. Require the independent
            # quote total to reconstruct both prices, never a percentage tolerance.
            if not entry.get("cumQuote") or price.as_tuple().exponent > -4:
                return False
            quote = Decimal(str(entry["cumQuote"]))
            if not quote.is_finite() or quote <= 0:
                return False
            weighted = quote / qty
            if (weighted.quantize(price, rounding=ROUND_DOWN) != price
                    or weighted.quantize(Decimal("1e-11")) != position_price):
                return False
        above = short == (params["type"] == "STOP_MARKET")
        return (Decimal(pos["positionAmt"]) == (-qty if short else qty)
                and abs(int(pos["updateTime"]) - int(entry["updateTime"])) <= 100
                and (trigger > mark if above else trigger < mark))

    def _leg_state(self, params):
        """Distinguish an exact open leg, confirmed absence and ambiguous reads."""
        rows = self._get("/fapi/v1/openAlgoOrders", signed=True, params={"symbol": params["symbol"]})
        if isinstance(rows, dict):
            rows = rows.get("orders")
        if not isinstance(rows, list):
            return "unknown"
        relevant = [o for o in rows if o["orderType"] == params["type"]]
        if not relevant:
            return "absent"
        if len(relevant) == 1:
            order = relevant[0]
            if (order.get("algoId") and order.get("algoStatus") == "NEW"
                    and order.get("symbol") == params["symbol"]
                    and order.get("positionSide") == params.get("positionSide", "BOTH")
                    and order.get("side") == params["side"]
                    and str(order.get("closePosition")).lower() == "true"
                    and order.get("workingType") == "MARK_PRICE"
                    and Decimal(order["triggerPrice"]) == Decimal(params["triggerPrice"])):
                return "confirmed"
        return "unknown"

    def _place_sl_tp(
        self,
        symbol: str,
        side: str,
        quantity: float,
        stop_loss: Optional[float],
        take_profit: Optional[float],
        *, entry: Optional[Dict] = None,
    ) -> tuple[bool | None, bool | None]:
        """Attach SL/TP via the Algo Order service.

        Since 2025-12-09 USDⓈ-M Futures rejects STOP_MARKET / TAKE_PROFIT_MARKET
        on /fapi/v1/order with -4120; conditional orders must go to
        /fapi/v1/algoOrder with algoType=CONDITIONAL.
        """
        u_sym = self.denormalize_symbol(symbol)
        close_side = "SELL" if side == "BUY" else "BUY"
        position_side = "LONG" if side == "BUY" else "SHORT"

        def submit(order_type: str, trigger: float) -> bool:
            params = {
                "algoType": "CONDITIONAL",
                "symbol": u_sym,
                "side": close_side,
                "type": order_type,
                "triggerPrice": self._format_price(symbol, trigger),
                "workingType": "MARK_PRICE",
                "closePosition": "true",
            }
            if self._hedge_mode:
                params["positionSide"] = position_side

            self._enforce_no_live_trading()
            res = self._post("/fapi/v1/algoOrder", signed=True, params=params)
            if self.environment != "demo":
                return bool(res and res.get("algoId"))
            state = self._leg_state(params)
            if state == "confirmed":
                return True
            if (state == "absent" and res == {"code": -4509}
                    and self._same_demo_fill(params, entry)):
                self._enforce_no_live_trading()
                self._post("/fapi/v1/algoOrder", signed=True, params=params)
                return self._leg_state(params) == "confirmed"
            return False

        def confirm(kind, trigger):
            try:
                if submit(kind, trigger):
                    return True
            except Exception as exc:
                # Do not lose the accepted entry or log signed request data.
                logger.warning(f"[BINANCE_FUTURES] {kind} check failed ({type(exc).__name__})")
            logger.error(f"[BINANCE_FUTURES] {kind} unconfirmed for {symbol}")
            return False

        stop_ok = confirm("STOP_MARKET", stop_loss) if stop_loss else None
        if stop_ok is False and self.environment == "demo":
            try:
                from trading_pause import set_trading_paused
                set_trading_paused(True, actor="unconfirmed_demo_stop")
            except Exception as exc:
                logger.error(f"[BINANCE_FUTURES] Entry pause failed ({type(exc).__name__})")
            return False, False if take_profit else None
        target_ok = confirm("TAKE_PROFIT_MARKET", take_profit) if take_profit else None
        return stop_ok, target_ok

    def place_protective_orders(
        self, symbol: str, side: str, quantity: float,
        stop_loss: float | None, take_profit: float | None,
    ) -> None:
        """Attach an SL/TP bracket to an already-open position.

        TASK-STR-FWD-031: the overlay manager uses this to arm the
        venue bracket on a held position that has none (opened before
        brackets existed). Thin wrapper over _place_sl_tp, which
        places closePosition conditional algo orders — one pair covers
        the whole position, so quantity is informational only. A
        rejected leg is logged and reported to the caller.
        """
        if False in self._place_sl_tp(symbol, side, quantity, stop_loss, take_profit):
            raise RuntimeError("Protective orders unconfirmed")

    def get_open_algo_orders(self, symbol: str) -> List[Dict]:
        """List open conditional (algo) orders for a symbol."""
        data = self._get(
            "/fapi/v1/openAlgoOrders",
            signed=True,
            params={"symbol": self.denormalize_symbol(symbol)},
        )
        if isinstance(data, dict):
            return data.get("orders", []) or []
        return data or []

    def cancel_algo_order(self, algo_id: Any) -> bool:
        self._enforce_no_live_trading()
        data = self._delete(
            "/fapi/v1/algoOrder",
            signed=True,
            params={"algoId": algo_id},
        )
        return data is not None

    def cancel_protective_orders(self, symbol: str) -> int:
        """Cancel every open conditional order on a symbol."""
        cancelled = 0
        for order in self.get_open_algo_orders(symbol):
            algo_id = order.get("algoId") or order.get("orderId")
            if algo_id and self.cancel_algo_order(algo_id):
                cancelled += 1
        return cancelled

    def _format_quantity(self, symbol: str, qty: float) -> str:
        """Format quantity to the symbol's LOT_SIZE stepSize."""
        f = self._symbol_filters(symbol)
        step = f.get("stepSize") or 0.001
        precision = f.get("quantityPrecision", 3)
        value = self._round_to_step(qty, step)
        text = f"{value:.{max(precision, 8)}f}".rstrip("0").rstrip(".")
        return text or "0"

    def _format_price(self, symbol: str, price: float) -> str:
        """Format price to the symbol's PRICE_FILTER tickSize."""
        f = self._symbol_filters(symbol)
        tick = f.get("tickSize") or 0.01
        precision = f.get("pricePrecision", 2)
        value = self._round_to_step(price, tick)
        text = f"{value:.{max(precision, 8)}f}".rstrip("0").rstrip(".")
        return text or "0"

    @staticmethod
    def _round_to_step(value: float, step: float) -> float:
        if step <= 0:
            return value
        return round(round(value / step) * step, 10)

    def _get_exchange_info(self) -> Optional[Dict]:
        """Fetch and cache /fapi/v1/exchangeInfo."""
        if self._exchange_info is None:
            self._exchange_info = self._get("/fapi/v1/exchangeInfo")
        return self._exchange_info

    def _symbol_filters(self, symbol: str) -> Dict[str, Any]:
        """Return tick/step/min-notional filters for a symbol."""
        if self._symbol_cache is None:
            self._symbol_cache = {}
        sym = self.denormalize_symbol(symbol)
        if sym in self._symbol_cache:
            return self._symbol_cache[sym]

        info = self._get_exchange_info() or {}
        result: Dict[str, Any] = {}
        for s in info.get("symbols", []):
            if s.get("symbol") != sym:
                continue
            filters = {f.get("filterType"): f for f in s.get("filters", [])}
            price_filter = filters.get("PRICE_FILTER", {})
            lot_size = filters.get("LOT_SIZE", {})
            min_notional = filters.get("MIN_NOTIONAL", {})
            result = {
                "tickSize": float(price_filter.get("tickSize", 0) or 0),
                "stepSize": float(lot_size.get("stepSize", 0) or 0),
                "minQty": float(lot_size.get("minQty", 0) or 0),
                "minNotional": float(min_notional.get("notional", 0) or 0),
                "pricePrecision": int(s.get("pricePrecision", 2) or 2),
                "quantityPrecision": int(s.get("quantityPrecision", 3) or 3),
            }
            break

        self._symbol_cache[sym] = result
        return result

    def cancel_order(self, symbol: str, order_id: str) -> bool:
        self._enforce_no_live_trading()
        data = self._delete("/fapi/v1/order", signed=True, params={"symbol": self.denormalize_symbol(symbol), "orderId": order_id})
        return data is not None

    def get_historical_data(self, symbol: str, timeframe: str = "15m", limit: int = 100) -> List[Dict[str, Any]]:
        """Get real candles from Binance Futures API."""
        interval_map = {
            "1m": "1m", "5m": "5m", "15m": "15m", "30m": "30m",
            "1h": "1h", "4h": "4h", "1d": "1d",
        }
        interval = interval_map.get(timeframe, "15m")

        data = self._get("/fapi/v1/klines", params={
            "symbol": self.denormalize_symbol(symbol),
            "interval": interval,
            "limit": min(limit, 1500),
        })

        if not data:
            return []

        candles = []
        for k in data:
            candles.append({
                "timestamp": int(k[0] / 1000),
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[5]),
                # Gate 1 (sleeve v4.3/v4.5, 2026-12-13): the sleeve's
                # tqem leg needs Binance kline fields 7 (quote asset
                # volume) and 10 (taker-buy quote asset volume).
                # Patched on the server 2026-12-13 and live-verified
                # against demo-fapi klines; this lands the same patch
                # in the repo so the daemon call-site can feed
                # normalize_frames(require_flow=True). Field indices
                # are the Binance kline array layout.
                "quote_volume": float(k[7]),
                "taker_buy_quote_volume": float(k[10]),
            })
        return candles[-limit:]

    def get_fees(self, symbol: str) -> tuple[float, float]:
        return 0.0002, 0.0004

    def get_account_summary(self) -> Dict[str, Any]:
        """Account equity from the exchange's own valuation (USDT terms)."""
        if not self._has_credentials():
            return {}

        acc_data = self._get("/fapi/v2/account", signed=True)
        if not acc_data:
            return {}

        try:
            wallet = float(acc_data.get("totalWalletBalance", 0) or 0)
            raw_pnl = acc_data.get("totalUnrealizedProfit")
            unrealized = float(raw_pnl or 0)
            margin_balance = float(acc_data.get("totalMarginBalance", 0) or 0)
            available = float(acc_data.get("availableBalance", 0) or 0)

            if margin_balance <= 0:
                margin_balance = wallet + unrealized
            if wallet <= 0:
                # Fall back to summing the per-asset wallet balances
                wallet = sum(
                    float(a.get("walletBalance", 0) or 0)
                    for a in acc_data.get("assets", [])
                )

            return {
                "balance": wallet,
                "equity": margin_balance if margin_balance > 0 else wallet,
                "available": available,
                "unrealized_pnl": unrealized,
                # Preserve the legacy numeric field but identify its fallback for measurement.
                "unrealized_observed": (type(raw_pnl) in (str, int, float)
                                        and raw_pnl != "" and math.isfinite(unrealized)),
                "can_trade": bool(acc_data.get("canTrade", False)),
            }
        except Exception as e:
            logger.warning(f"[BINANCE_FUTURES] get_account_summary failed: {e}")
            return {}


# Alias
BinanceFuturesExchange = BinanceFuturesAdapter