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

 def test_actual_factory_selection_cannot_rank_future_exit(self):
  from unittest.mock import patch
  from types import SimpleNamespace
  import numpy as np
  from rigorous_backtest import factory_eval
  from rigorous_backtest.simulator import Costs
  variants=[{"id":i,"name":str(i),"type":"fixture","timeframe":"1h","params":{"id":i},"exits":{"sl_atr":1,"tp_atr":2}} for i in (1,2)]
  dataset=SimpleNamespace(symbol="FIXTURE",df=pd.DataFrame({"close":[100.]}))
  outcomes={1:[trade("2024-06-30","2024-07-02",.99)],
            2:[trade("2024-06-01","2024-06-20",.01),
               trade("2024-08-01","2024-08-02",.02),
               trade("2024-12-31","2025-01-02",.99)]}
  def signals(df,kind,params):
   return np.array([params["id"]]),np.array([False])
  def simulated(df,ls,ss,atr,sl,tp,symbol,costs):
   return outcomes[int(ls[0])]
  with patch.object(factory_eval,"FOLDS",[("ONE","2024-07-01","2025-01-01")]),patch.object(factory_eval,"variant_signals",side_effect=signals),patch.object(factory_eval,"compute_atr",return_value=pd.Series([1.])),patch.object(factory_eval,"simulate_variant",side_effect=simulated):
   report=factory_eval.evaluate_factory(variants,{"1h":{"FIXTURE":dataset}},Costs(0.,0.))
  fold=report["folds"][0]
  self.assertEqual(fold["is_variants_with_trades"],1)
  self.assertEqual([row["id"] for row in fold["selected_top5"]],[2])
  self.assertEqual(fold["selected_top5"][0]["oos_metrics"]["trades"],1)
  self.assertEqual(fold["selected_top5"][0]["oos_metrics"]["unresolved_or_invalid_at_cutoff"],1)
  self.assertEqual(report["procedure_pooled_oos"]["trades"],1)
