import json
import math
import os
import threading
import time
import uuid

from paper_engine.config import (
    MAX_DAILY_LOSS,
    MAX_DRAWDOWN_PCT,
    MAX_PORTFOLIO_EXPOSURE,
    MAX_SIMULTANEOUS_POSITIONS,
    STARTING_PAPER_CAPITAL,
)


OPEN_POSITION_STATUSES = ("OPEN", "OPENING", "REDUCING")


def _finite_positive(value) -> float | None:
    """Return ``value`` as a float when it is a finite, strictly positive number."""
    if isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number > 0 else None


def _require_amount(what: str, value) -> float:
    number = _finite_positive(value)
    if number is None:
        raise ValueError(f"{what} amount must be a finite number > 0, got {value!r}")
    return number


_SNAPSHOT_NUMERIC_FIELDS = (
    "starting_capital", "cash", "realized_pnl", "used_margin",
    "cumulative_fees", "cumulative_slippage", "cumulative_spread",
    "cumulative_funding", "peak_equity", "daily_loss",
    "daily_realized_pnl", "daily_fees", "daily_funding", "last_day_ts",
)


def _parse_portfolio_snapshot(raw: str) -> dict:
    """Validate the persisted writer schema before restoring any accounting."""
    def finite_float(token: str) -> float:
        value = float(token)
        if not math.isfinite(value):
            raise ValueError("non-finite numeric value in portfolio snapshot")
        return value

    def reject_constant(token: str):
        raise ValueError("non-finite JSON constant in portfolio snapshot")

    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate JSON object key in portfolio snapshot")
            result[key] = value
        return result

    data = json.loads(raw, parse_float=finite_float, parse_constant=reject_constant,
                      object_pairs_hook=unique_object)
    if not isinstance(data, dict):
        raise ValueError("portfolio snapshot must be a JSON object")
    # The atomic writer always emits these fields. A partial object cannot
    # establish whether a missing balance, loss or replay marker was zero.
    for key in _SNAPSHOT_NUMERIC_FIELDS:
        value = data.get(key)
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError(f"missing or invalid portfolio snapshot field: {key}")
    positions = data.get("positions")
    if not isinstance(positions, dict) or any(
        not isinstance(position, dict) for position in positions.values()
    ):
        raise ValueError("missing or invalid portfolio snapshot positions")
    # The writer stores real position fields. Accepting an arbitrary nested
    # object can hide an open position, or make a missing/unknown direction
    # count as a short in subsequent accounting. Withhold recovery rather
    # than infer a status, symbol, direction, price or size from defaults.
    known_states = {*OPEN_POSITION_STATUSES, "CLOSED", "STALE"}
    for position_id, position in positions.items():
        if not isinstance(position_id, str) or not position_id.strip():
            raise ValueError("missing or invalid portfolio snapshot position ID")
        status = position.get("status")
        if not isinstance(status, str) or status not in known_states:
            raise ValueError("missing or invalid portfolio snapshot position status")
        if status not in OPEN_POSITION_STATUSES:
            # Historical closed/stale entries are not part of active equity.
            continue
        symbol = position.get("symbol")
        if not isinstance(symbol, str) or not symbol or symbol != symbol.strip():
            raise ValueError("missing or invalid portfolio snapshot position symbol")
        # Both open-position valuation and the existing close path need the
        # writer's direction field. Do not guess from an absent/unknown value.
        direction = position.get("direction")
        if not isinstance(direction, str) or direction not in {"LONG", "SHORT", "BUY", "SELL"}:
            raise ValueError("missing or invalid portfolio snapshot position direction")
        for key in ("entry_price", "quantity"):
            value = position.get(key)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"missing or invalid portfolio snapshot position {key}")
    ids = data.get("processed_event_ids")
    if (not isinstance(ids, list)
            or any(not isinstance(event_id, str) or not event_id.strip() for event_id in ids)
            or len(ids) != len(set(ids))):
        raise ValueError("missing or invalid portfolio snapshot replay IDs")
    return data


class PaperPortfolio:
    """
    Central Portfolio for Capital Accounting.
    Tracks Cash, Realized PnL, Used Margin, Unrealized PnL.
    """
    def __init__(self, filename="paper_portfolio.json", ledger_file=None, equity_file=None):
        self.filename = filename
        self._lock = threading.RLock()
        self.starting_capital = STARTING_PAPER_CAPITAL
        self.cash = STARTING_PAPER_CAPITAL
        self.realized_pnl = 0.0
        self.used_margin = 0.0
        
        # Cumulative Cost Tracking
        self.cumulative_fees = 0.0
        self.cumulative_slippage = 0.0
        self.cumulative_spread = 0.0
        self.cumulative_funding = 0.0
        
        self.positions: dict[str, dict] = {} # position_id -> details
        self.processed_event_ids = set()
        
        self.peak_equity = STARTING_PAPER_CAPITAL
        self.daily_loss = 0.0
        self.daily_realized_pnl = 0.0
        self.daily_fees = 0.0
        self.daily_funding = 0.0
        self.last_day_ts = self._get_day_start(time.time())
        
        if filename and os.path.dirname(filename):
            dir_path = os.path.dirname(filename)
            self.ledger_file = ledger_file or os.path.join(dir_path, "paper_trade_ledger.jsonl")
            self.equity_file = equity_file or os.path.join(dir_path, "paper_equity_curve.jsonl")
        else:
            self.ledger_file = ledger_file or os.getenv("PAPER_LEDGER_FILE", "paper_trade_ledger.jsonl")
            self.equity_file = equity_file or os.getenv("PAPER_EQUITY_FILE", "paper_equity_curve.jsonl")

        
        self._load()
        
    def _get_day_start(self, ts):
        return int(ts) // 86400 * 86400

    def get_equity(self, current_market_prices: dict[str, float]) -> float:
        """
        Equity = Cash + Used Margin + Unrealized PnL

        When positions are opened via allocate_margin(), the full notional is
        deducted from cash and tracked in used_margin. The correct equity
        formula adds used_margin back so that (cash + used_margin) represents
        the true capital base, and unrealized_pnl captures the P&L change
        since entry. Without this correction, equity is understated by the
        total open position notional for the entire duration of every trade.
        """
        unrealized = self.get_unrealized_pnl(current_market_prices)
        return self.cash + self.used_margin + unrealized

    def get_unrealized_pnl(self, current_market_prices: dict[str, float]) -> float:
        unrealized = 0.0
        for pos in self.positions.values():
            if pos['status'] in ["OPEN", "OPENING", "REDUCING"]:
                sym = pos['symbol']
                if sym in current_market_prices:
                    current_price = current_market_prices[sym]
                    direction = pos.get('direction') or pos.get('side', 'LONG')
                    if str(direction).upper() in ["LONG", "BUY"]:
                        unrealized += (current_price - pos['entry_price']) * pos['quantity']
                    else:
                        unrealized += (pos['entry_price'] - current_price) * pos['quantity']
        return unrealized

    def allocate_margin(self, amount: float, event_id: str):
        if event_id in self.processed_event_ids:
            return

        # A NaN amount passed ``cash - nan < 0`` and turned cash into NaN; a
        # negative amount *credited* cash.
        amount = _require_amount("margin allocation", amount)
        if self.cash - amount < 0:
            raise ValueError("Insufficient cash for margin allocation.")
            
        self.cash -= amount
        self.used_margin += amount
        self.processed_event_ids.add(event_id)
        self._save()

    def release_margin(self, amount: float, event_id: str):
        if event_id in self.processed_event_ids:
            return

        amount = _require_amount("margin release", amount)
        if amount > self.used_margin + 1e-9:
            raise ValueError(f"Cannot release {amount} margin; only {self.used_margin} is allocated.")
        self.used_margin -= amount
        self.cash += amount
        self.processed_event_ids.add(event_id)
        self._save()

    def _check_daily_rollover(self):
        now = time.time()
        if now - self.last_day_ts >= 86400:
            self.daily_loss = 0.0
            self.daily_realized_pnl = 0.0
            self.daily_fees = 0.0
            self.daily_funding = 0.0
            self.last_day_ts = self._get_day_start(now)
            
    def add_realized_pnl(self, pnl: float, event_id: str):
        if event_id in self.processed_event_ids:
            return

        if isinstance(pnl, bool) or not isinstance(pnl, (int, float)) or not math.isfinite(pnl):
            raise ValueError(f"Realized PnL must be a finite number, got {pnl!r}")
        self._check_daily_rollover()
            
        self.cash += pnl
        self.realized_pnl += pnl
        self.daily_realized_pnl += pnl
        
        if pnl < 0:
            self.daily_loss += abs(pnl)
            
        self.processed_event_ids.add(event_id)
        self._save()

    def add_position(
        self, pos_id: str, symbol: str, direction: str, entry_price: float,
        quantity: float, metadata: dict | None = None,
    ):
        if pos_id in self.positions:
            return
            
        self.positions[pos_id] = {
            "symbol": symbol,
            "direction": direction,
            "entry_price": entry_price,
            "quantity": quantity,
            "status": "OPEN",
            "open_time": time.time(),
            "last_update_time": time.time()
        }
        if metadata:
            self.positions[pos_id].update(metadata)
        self._save()

    def close_position(self, pos_id: str, exit_price: float, exit_fee: float = 0.0, exit_time: float | None = None, funding_pnl: float = 0.0) -> bool:
        """Close a position, append it to the trade ledger and persist the state.

        * Idempotent: closing an unknown or already CLOSED position is a no-op that
          returns ``False`` (no duplicate ledger row, no double margin release).
        * Margin recorded on the position at entry (``metadata["margin"]``) is
          released back to cash in the same persisted update, so callers can no
          longer forget it. Positions without a recorded margin keep the legacy
          contract (caller releases margin explicitly).
        * Realized PnL is still booked by the caller via ``add_realized_pnl``.
        """
        with self._lock:
            pos = self.positions.get(pos_id)
            if pos is None or pos.get('status') == "CLOSED":
                return False
            pos['status'] = "CLOSED"
            pos['close_time'] = exit_time or time.time()
            pos['last_update_time'] = time.time()
            
            entry_price = pos['entry_price']
            qty = pos['quantity']
            direction = pos['direction']
            
            if direction in ["LONG", "BUY"]:
                gross_pnl = (exit_price - entry_price) * qty
            else:
                gross_pnl = (entry_price - exit_price) * qty
                
            net_pnl = gross_pnl - exit_fee + funding_pnl
            self.cumulative_fees += exit_fee
            self.cumulative_funding += funding_pnl
            
            trade_record = {
                "trade_id": pos_id,
                "symbol": pos['symbol'],
                "direction": direction,
                "entry_time": pos.get('open_time', pos.get('entry_time')),
                "exit_time": pos['close_time'],
                "entry_price": entry_price,
                "exit_price": exit_price,
                "quantity": qty,
                "gross_pnl": gross_pnl,
                "exit_fee": exit_fee,
                "funding_pnl": funding_pnl,
                "net_pnl": net_pnl,
                "status": "CLOSED"
            }
            for key in ("strategy", "strategy_version", "signal_id", "evidence_status"):
                if key in pos:
                    trade_record[key] = pos[key]

            margin = _finite_positive(pos.get("margin"))
            if margin is not None and not pos.get("margin_released"):
                release = min(margin, max(self.used_margin, 0.0))
                self.used_margin -= release
                self.cash += release
                pos["margin_released"] = True
                trade_record["margin_released"] = release

            self.record_completed_trade(trade_record)
            self._save()
            return True

    @staticmethod
    def _margin_basis(pos: dict) -> float:
        """Best estimate of the margin a still-open position should be holding."""
        for key in ("margin", "notional"):
            value = _finite_positive(pos.get(key))
            if value is not None:
                return value
        try:
            basis = abs(float(pos.get("entry_price", 0.0)) * float(pos.get("quantity", 0.0)))
        except (TypeError, ValueError):
            return 0.0
        return basis if math.isfinite(basis) else 0.0

    def reconcile_margin(self, apply: bool = False, tolerance: float = 1e-6) -> dict:
        """Compare ``used_margin`` with the margin justified by open positions.

        Margin that no open position accounts for is orphaned (e.g. left behind by
        a close path that never released it) and permanently starves new entries of
        cash. With ``apply=True`` the orphaned amount is moved back to cash. Equity
        (cash + used_margin + unrealized) is unchanged by construction; an
        under-allocation is only reported, never "fixed" by inventing capital.
        """
        with self._lock:
            expected = sum(
                self._margin_basis(pos)
                for pos in self.positions.values()
                if pos.get("status") in OPEN_POSITION_STATUSES
            )
            difference = self.used_margin - expected
            result = {
                "used_margin": self.used_margin,
                "expected_margin": expected,
                "orphaned_margin": difference if difference > tolerance else 0.0,
                "under_allocated_margin": -difference if difference < -tolerance else 0.0,
                "repaired": False,
            }
            if apply and math.isfinite(difference) and difference > tolerance:
                self.cash += difference
                self.used_margin = expected
                result["repaired"] = True
                self._save()
            return result

    def record_completed_trade(self, trade_record: dict):
        """Append a closed trade to the durable JSONL ledger"""
        import json
        with open(self.ledger_file, "a") as f:
            f.write(json.dumps(trade_record) + "\n")
            
    def record_equity_snapshot(self, timestamp: float, current_market_prices: dict[str, float]):
        """Persist the equity curve to a JSONL file"""
        import json
        eq = self.get_equity(current_market_prices)
        ur_pnl = self.get_unrealized_pnl(current_market_prices)
        record = {
            "timestamp": timestamp,
            "cash": self.cash,
            "unrealized_pnl": ur_pnl,
            "realized_pnl": self.realized_pnl,
            "fees": self.cumulative_fees,
            "funding": self.cumulative_funding,
            "equity": eq
        }
        with open(self.equity_file, "a") as f:
            f.write(json.dumps(record) + "\n")
            
    def mark_position_stale(self, pos_id: str):
        if pos_id in self.positions:
            self.positions[pos_id]['status'] = "STALE"
            self._save()

    def check_risk_limits(self, current_equity: float, new_notional_exposure: float):
        """
        Throws exception if a risk limit is violated.

        Non-finite inputs are violations: a NaN equity made the drawdown NaN
        (``NaN >= limit`` is False) and a NaN/negative notional slipped under
        the exposure cap.
        """
        if _finite_positive(current_equity) is None:
            raise ValueError(f"Risk Block: current equity {current_equity!r} is not a finite positive number")
        if _finite_positive(new_notional_exposure) is None:
            raise ValueError(f"Risk Block: new exposure {new_notional_exposure!r} is not a finite positive number")
        if not math.isfinite(self.daily_loss) or self.daily_loss >= MAX_DAILY_LOSS:
            raise ValueError(f"Risk Block: Max daily loss exceeded ({self.daily_loss})")
            
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
            self._save() # Save the new peak equity
            
        if self.peak_equity > 0:
            dd = (self.peak_equity - current_equity) / self.peak_equity
            if dd >= MAX_DRAWDOWN_PCT:
                raise ValueError(f"Risk Block: Max drawdown exceeded ({dd*100:.1f}%)")
                
        open_count = len([p for p in self.positions.values() if p['status'] == "OPEN"])
        if open_count >= MAX_SIMULTANEOUS_POSITIONS:
            raise ValueError(f"Risk Block: Max simultaneous positions exceeded ({open_count})")
            
        total_exposure = sum([p['entry_price'] * p['quantity'] for p in self.positions.values() if p['status'] == "OPEN"])
        if total_exposure + new_notional_exposure > MAX_PORTFOLIO_EXPOSURE:
            raise ValueError(f"Risk Block: Max portfolio exposure exceeded ({total_exposure + new_notional_exposure})")
            
    def get_max_drawdown(self) -> float:
        """Calculate Max Drawdown by reading the persisted equity curve."""
        if not os.path.exists(self.equity_file):
            return 0.0
            
        peak = 0.0
        max_dd = 0.0
        try:
            with open(self.equity_file, 'r') as f:
                for line in f:
                    record = json.loads(line)
                    eq = record.get("equity", 0.0)
                    peak = max(peak, eq)
                    if peak > 0:
                        dd = (peak - eq) / peak
                        max_dd = max(max_dd, dd)
        except Exception:
            pass
        return max_dd

    def _save(self):
        with self._lock:
            try:
                data = {
                    "starting_capital": self.starting_capital,
                    "cash": self.cash,
                    "realized_pnl": self.realized_pnl,
                    "used_margin": self.used_margin,
                    "cumulative_fees": self.cumulative_fees,
                    "cumulative_slippage": self.cumulative_slippage,
                    "cumulative_spread": self.cumulative_spread,
                    "cumulative_funding": self.cumulative_funding,
                    "positions": self.positions,
                    "peak_equity": self.peak_equity,
                    "daily_loss": self.daily_loss,
                    "daily_realized_pnl": self.daily_realized_pnl,
                    "daily_fees": self.daily_fees,
                    "daily_funding": self.daily_funding,
                    "last_day_ts": self.last_day_ts,
                    "processed_event_ids": list(self.processed_event_ids)
                }
                tmp_file = f"{self.filename}.{uuid.uuid4().hex}.tmp"
                with open(tmp_file, "w") as f:
                    json.dump(data, f, indent=4)
                os.replace(tmp_file, self.filename)
            except Exception as e:
                from paper_engine.exceptions import PersistenceError
                raise PersistenceError(f"Failed to atomically save portfolio: {e}")

    def _load(self):
        try:
            try:
                with open(self.filename, 'r') as f:
                    raw = f.read().strip()
            except FileNotFoundError:
                return
            if not raw or raw in ("null", "[]", ""):
                from paper_engine.exceptions import StateCorruptionError
                raise StateCorruptionError(
                    f"Portfolio file '{self.filename}' is empty or null — "
                    "cannot distinguish between corruption and a genuine zero state."
                )
            data = _parse_portfolio_snapshot(raw)
            self.starting_capital = data["starting_capital"]
            self.cash = data["cash"]
            self.realized_pnl = data["realized_pnl"]
            self.used_margin = data["used_margin"]

            self.cumulative_fees = data["cumulative_fees"]
            self.cumulative_slippage = data["cumulative_slippage"]
            self.cumulative_spread = data["cumulative_spread"]
            self.cumulative_funding = data["cumulative_funding"]

            self.positions = data["positions"]
            self.peak_equity = data["peak_equity"]
            self.daily_loss = data["daily_loss"]
            self.daily_realized_pnl = data["daily_realized_pnl"]
            self.daily_fees = data["daily_fees"]
            self.daily_funding = data["daily_funding"]
            self.last_day_ts = data["last_day_ts"]
            self.processed_event_ids = set(data["processed_event_ids"])
        except (json.JSONDecodeError, ValueError, TypeError, OverflowError, OSError) as e:
            from paper_engine.exceptions import StateCorruptionError
            raise StateCorruptionError(
                f"Portfolio file '{self.filename}' is corrupted and cannot be loaded safely: {e}"
            ) from e
