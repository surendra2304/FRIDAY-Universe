import time
import uuid

from numeric_safety import require_finite, require_positive
from paper_engine.market_data import MarketDataFeed
from paper_engine.portfolio import PaperPortfolio
from paper_engine.simulator import PaperSimulator
from research_phase9.cost_engine import CostEngine


class FundingPaperSimulator(PaperSimulator):
    """
    Extends PaperSimulator for explicit Funding Arbitrage support.
    Tracks spot and perpetual positions separately, allowing funding rate income accumulation.
    """
    def __init__(self, portfolio: PaperPortfolio, market_data: MarketDataFeed, cost_engine: CostEngine):
        super().__init__(portfolio, market_data, cost_engine)
        self.funding_trades: dict[str, dict] = {}
        
    def submit_funding_arbitrage(self, symbol: str, spot_quantity: float, perp_quantity: float, signal_time: float) -> str:
        """
        Submits Long Spot + Short Perp
        Handles leg failures and explicit notional mapping.
        """
        trade_id = str(uuid.uuid4())
        
        order_spot_id = None
        order_perp_id = None
        spot_filled = False
        perp_filled = False
        
        try:
            order_spot_id = self.submit_market_order(symbol, "BUY", spot_quantity, signal_time)
            spot_filled = True
        except Exception:
            pass
            
        try:
            order_perp_id = self.submit_market_order(symbol, "SELL", perp_quantity, signal_time)
            perp_filled = True
        except Exception:
            pass
            
        if spot_filled and perp_filled:
            status = "OPEN"
        elif spot_filled or perp_filled:
            status = "UNHEDGED"
        else:
            status = "FAILED"
            return trade_id
            
        spot_price = self.orders[order_spot_id]['fill_price'] if (spot_filled and order_spot_id) else 0.0
        perp_price = self.orders[order_perp_id]['fill_price'] if (perp_filled and order_perp_id) else 0.0
            
        self.funding_trades[trade_id] = {
            "symbol": symbol,
            "order_spot_id": order_spot_id,
            "order_perp_id": order_perp_id,
            "spot_quantity": spot_quantity,
            "perp_quantity": perp_quantity,
            "spot_notional": spot_quantity * spot_price,
            "perp_notional": perp_quantity * perp_price,
            "hedge_ratio": (perp_quantity * perp_price) / (spot_quantity * spot_price) if spot_filled and spot_price > 0 else 0.0,
            "status": status,
            "accumulated_funding": 0.0,
            "open_time": time.time()
        }
        
        return trade_id

    def apply_funding_payment(self, symbol: str, funding_rate: float, mark_price: float, event_id: str):
        """
        Calculates and applies funding payment to any open Perp Short positions.
        Short pays funding if rate < 0, receives if rate > 0.
        """
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("funding event_id must be a non-empty string")
        rate = require_finite("funding_rate", funding_rate)
        price = require_positive("mark_price", mark_price)
        # Consult durable idempotency keys before touching the trade accumulator.
        with self.portfolio._lock:
            for trade_id, trade in self.funding_trades.items():
                if trade['status'] != "OPEN" or trade['symbol'] != symbol:
                    continue
                order_perp = self.orders.get(trade['order_perp_id'])
                if not order_perp or order_perp['status'] != "FILLED":
                    continue
                booking_id = f"fund_{event_id}_{trade_id}"
                if booking_id in self.portfolio.processed_event_ids:
                    continue
                qty = require_positive("perp_quantity", order_perp['quantity'])
                payment = require_finite("funding_payment", qty * price * rate)
                accumulated = require_finite(
                    "accumulated_funding", trade['accumulated_funding'] + payment
                )
                self.portfolio.add_realized_pnl(payment, booking_id)
                trade['accumulated_funding'] = accumulated


    def close_funding_arbitrage(self, trade_id: str, signal_time: float):
        if trade_id not in self.funding_trades:
            return False
            
        trade = self.funding_trades[trade_id]
        if trade['status'] == "CLOSED":
            return False
            
        # Close Spot (Sell)
        order_spot = self.orders[trade['order_spot_id']]
        self.submit_market_order(order_spot['symbol'], "SELL", order_spot['quantity'], signal_time)
        
        # Close Perp (Buy)
        order_perp = self.orders[trade['order_perp_id']]
        self.submit_market_order(order_perp['symbol'], "BUY", order_perp['quantity'], signal_time)
        
        trade['status'] = "CLOSED"
        trade['close_time'] = time.time()
        return True
