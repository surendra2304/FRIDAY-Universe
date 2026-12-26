"""Synthetic chronological bar fills; no real market/account data."""
import unittest
import pandas as pd
from rigorous_backtest.simulator import Costs,simulate_module

def candles(rows):
    return pd.DataFrame(rows,columns=["open","high","low","close"],
                        index=pd.date_range("2024-01-01",periods=len(rows),freq="h",tz="UTC"))
class TestGapChronology(unittest.TestCase):
    def check(self,side,rows,sl,tp,price,reason,*,costs=Costs(0.,0.)):
        df=candles(rows)
        fills=simulate_module(df,[(0,side,sl,tp)],"FIXTURE",costs)
        self.assertEqual(len(fills),1)
        t=fills[0]
        self.assertEqual(t.entry_time,df.index[1])
        self.assertEqual((t.exit_price,t.exit_reason),(price,reason))
        return t
    def test_long_open_target_precedes_intrabar_stop(self):
        self.check("LONG",[(100,101,99,100),(100,105,95,100),(120,125,85,100)],90,110,120,"TP")
    def test_short_open_target_precedes_intrabar_stop(self):
        self.check("SHORT",[(100,101,99,100),(100,105,95,100),(80,115,75,100)],110,90,80,"TP")
    def test_entry_bar_target_gap_cannot_create_phantom_preentry_loss(self):
        t=self.check("LONG",[(100,101,99,100),(120,125,85,100)],90,110,120,"TP",costs=Costs())
        self.assertEqual(t.entry_price,t.exit_price)
        self.assertLess(t.net_return,0)
    def test_adverse_open_gap_precedes_intrabar_target(self):
        for side,rows,sl,tp,price in (
            ("LONG",[(100,101,99,100),(100,105,95,100),(80,120,75,100)],90,110,80),
            ("SHORT",[(100,101,99,100),(100,105,95,100),(120,125,80,100)],110,90,120)):
            self.check(side,rows,sl,tp,price,"SL")
    def test_unknown_intrabar_path_still_uses_stop_first(self):
        for side,sl,tp in (("LONG",90,110),("SHORT",110,90)):
            self.check(side,[(100,101,99,100),(100,120,80,100)],sl,tp,sl,"SL")
    def test_signal_close_enters_only_next_open_and_forced_exit_at_end(self):
        t=self.check("LONG",[(100,110,70,100),(102,105,95,103),(103,106,94,104)],90,110,104,"END_OF_DATA")
        self.assertEqual(t.entry_price,102)
