"""Synthetic trade metrics: pooled returns are not portfolio equity."""
import unittest
import pandas as pd
from rigorous_backtest.simulator import Trade,trade_metrics

def trade(symbol,start,end,ret):
    return Trade(symbol,pd.Timestamp(start,tz="UTC"),pd.Timestamp(end,tz="UTC"),"LONG",100.,101.,ret,"TP")
class TestOverlapMetrics(unittest.TestCase):
    def test_overlapping_strategies_withhold_portfolio_like_path(self):
        result=trade_metrics([trade("A","2024-01-01","2024-01-04",.1),
                              trade("B","2024-01-02","2024-01-03",-.05)])
        self.assertIsNone(result["total_return_net"])
        self.assertIsNone(result["max_drawdown_net"])
        self.assertEqual(result["path_scope"],"OVERLAPPING_OR_AMBIGUOUS_TRADE_TIMES")
        self.assertEqual(result["overlap_or_ambiguous_trade_count"],1)
        self.assertAlmostEqual(result["expectancy_net"],.025)
        self.assertAlmostEqual(result["profit_factor_net"],2.)
        self.assertFalse(result["portfolio_performance_verified"])
    def test_equal_bar_timestamp_is_ambiguous(self):
        result=trade_metrics([trade("A","2024-01-01","2024-01-02",.1),
                              trade("B","2024-01-02","2024-01-03",-.1)])
        self.assertIsNone(result["total_return_net"])
        self.assertEqual(result["overlap_or_ambiguous_trade_count"],1)
    def test_nonoverlap_hypothetical_path_preserves_math_and_labels(self):
        result=trade_metrics([trade("B","2024-01-03","2024-01-04",.2),
                              trade("A","2024-01-01","2024-01-02",-.1)])
        self.assertAlmostEqual(result["total_return_net"],.08)
        self.assertAlmostEqual(result["max_drawdown_net"],-.1)
        self.assertEqual(result["path_scope"],"HYPOTHETICAL_SEQUENTIAL_FULL_NOTIONAL_CLOSED_TRADES")
        self.assertFalse(result["portfolio_performance_verified"])
    def test_nonpositive_hypothetical_wealth_factor_not_compounded(self):
        result=trade_metrics([trade("A","2024-01-01","2024-01-02",-1.2)])
        self.assertIsNone(result["total_return_net"])
        self.assertEqual(result["path_scope"],"NONPOSITIVE_HYPOTHETICAL_WEALTH_FACTOR")
        self.assertEqual(result["expectancy_net"],-1.2)
    def test_invalid_return_and_time_cannot_create_path(self):
        bad=trade_metrics([trade("A","2024-01-01","2024-01-02",float("nan"))])
        self.assertIsNone(bad["expectancy_net"]);self.assertIsNone(bad["max_drawdown_net"])
        self.assertEqual(bad["invalid_trade_return_count"],1)
        bad=trade_metrics([trade("A","2024-01-02","2024-01-01",.1)])
        self.assertIsNone(bad["total_return_net"])
        self.assertEqual(bad["path_scope"],"INVALID_TRADE_TIMESTAMPS")
    def test_empty_no_portfolio_claim(self):
        result=trade_metrics([])
        self.assertIsNone(result["total_return_net"]);self.assertFalse(result["portfolio_performance_verified"])
