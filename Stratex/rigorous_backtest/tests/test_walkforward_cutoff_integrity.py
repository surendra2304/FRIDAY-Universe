import unittest
import pandas as pd
from rigorous_backtest.simulator import Trade
from rigorous_backtest.walkforward import trades_in_window,trades_closed_in_window,in_sample_report,oos_report
def trade(entry,exit,ret):
 return Trade("FIXTURE",pd.Timestamp(entry,tz="UTC"),pd.Timestamp(exit,tz="UTC"),"LONG",100.,101.,ret,"TP")
class Tests(unittest.TestCase):
 def test_training_cutoff_never_observes_future_outcome(self):
  known=trade("2024-06-01","2024-06-20",-.01)
  leak=trade("2024-06-30","2024-07-02",.99)
  exactly=trade("2024-06-30","2024-07-01",.50)
  self.assertEqual(len(trades_in_window([known,leak,exactly],None,"2024-07-01")),3)
  self.assertEqual(trades_closed_in_window([known,leak,exactly],None,"2024-07-01"),[known])
  report=in_sample_report([known,leak,exactly],"2024-07-01")
  self.assertEqual(report["trades"],1);self.assertEqual(report["unresolved_or_invalid_at_cutoff"],2)
  self.assertAlmostEqual(report["expectancy_net"],-.01)
 def test_oos_fold_excludes_cross_boundary_outcome(self):
  known=trade("2024-08-01","2024-08-02",.01)
  cross=trade("2024-12-31","2025-01-02",.50)
  exact=trade("2024-12-30","2025-01-01",.20)
  later=trade("2025-02-01","2025-02-03",-.02)
  report=oos_report([known,cross,exact,later])
  self.assertEqual(report["per_fold"]["W1"]["trades"],1)
  self.assertEqual(report["per_fold"]["W1"]["unresolved_or_invalid_at_cutoff"],2)
  self.assertEqual(report["pooled_oos"]["trades"],2)
  self.assertEqual(report["pooled_unresolved_or_invalid_at_cutoff"],2)
