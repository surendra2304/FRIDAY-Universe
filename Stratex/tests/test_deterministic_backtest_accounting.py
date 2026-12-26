import unittest
import pandas as pd
from backtest_engine import BacktestEngine,DataValidator

class OneSignal:
    def __init__(self):self.n=0
    def get_signal(self,window):
        self.n+=1
        return ("BUY",90.0,120.0,1.0) if self.n==1 else (None,None,None)

def bars():
    return pd.DataFrame({"timestamp":pd.date_range("2026-01-01",periods=5,freq="15min"),
      "open":[100.,100.,100.,101.,102.],"high":[101.,101.,101.,102.,103.],
      "low":[99.,99.,99.,100.,101.],"close":[100.,100.,100.,101.,102.],"volume":[10.]*5})

class TestDeterministicBacktestAccounting(unittest.TestCase):
    def test_final_liquidation_cost_and_next_bar_signal(self):
        df=bars()
        engine=BacktestEngine(df,OneSignal(),warmup=1,fee_rate=.001,slippage_rate=.0005,initial_balance=10000.)
        trades,curve=engine.run()
        self.assertEqual(len(trades),1)
        trade=trades[0]
        self.assertEqual(trade["signal_time"],df.iloc[1].timestamp)
        self.assertEqual(trade["entry_time"],df.iloc[2].timestamp)
        self.assertEqual(trade["reason"],"TIME_EXIT")
        self.assertGreater(trade["fees"],0)
        self.assertAlmostEqual(engine.balance-10000.,trade["net_pnl"],places=7)
        self.assertAlmostEqual(engine.equity,engine.balance,places=7)
        self.assertAlmostEqual(curve.iloc[-1].equity,engine.balance,places=7)
        self.assertFalse(engine.open_trades)
    def test_same_bar_conflict_conservative_stop(self):
        df=bars();df.loc[2,"high"]=125.;df.loc[2,"low"]=85.
        engine=BacktestEngine(df,OneSignal(),warmup=1,fee_rate=.001,slippage_rate=.0005)
        trades,curve=engine.run()
        self.assertEqual(len(trades),1);self.assertEqual(trades[0]["reason"],"SL_HIT")
        self.assertLess(trades[0]["net_pnl"],0)
        self.assertAlmostEqual(curve.iloc[-1].equity,engine.balance,places=7)
    def test_nonfinite_and_negative_data_never_simulated(self):
        for col,value in (("high",float("inf")),("low",0.),("open",-1.),("volume",-1.),("volume",float("inf"))):
            df=bars();df.loc[2,col]=value
            with self.assertRaises(ValueError):DataValidator.validate(df)
