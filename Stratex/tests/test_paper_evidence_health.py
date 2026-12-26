import unittest
from datetime import datetime,timezone
from measurement.paper_evidence_health import summarize_paper_evidence

NOW=datetime(2026,12,26,7,0,tzinfo=timezone.utc)
T=NOW.timestamp()
class TestPaperEvidenceHealth(unittest.TestCase):
 def summarize(self,**overrides):
  args=dict(now=NOW,runner={"timestamp":T-10,"status":"RUNNING","alive":True,"last_error":None},
            forward_health={"last_update":T-60,"market_data":"OK","strategy":"OK","portfolio":"OK"},
            equity={"timestamp":T-100000,"equity":999},"fill":{"paper_only":True,"fill_time":T-10000},
            ledger={"evidence_status":"UNVALIDATED_PAPER_EXPERIMENT","exit_time":T-20000})
  args.update(overrides)
  return summarize_paper_evidence(**args)
 def test_polling_not_equity_freshness(self):
  r=self.summarize()
  self.assertTrue(r["runner_reported_running"]);self.assertTrue(r["forward_poll_reported_ok"])
  self.assertEqual(r["equity_observation"]["status"],"STALE")
  self.assertFalse(r["strategy_profitability_verified"]);self.assertFalse(r["actual_process_liveness_verified"])
  self.assertNotIn("equity",r["equity_observation"])
 def test_fresh_equity_still_not_profitability(self):
  r=self.summarize(equity={"timestamp":T-20,"equity":100})
  self.assertEqual(r["equity_observation"]["status"],"FRESH")
  self.assertFalse(r["strategy_profitability_verified"])
 def test_future_and_malformed(self):
  r=self.summarize(runner={"timestamp":T+1,"status":"RUNNING","alive":True},equity={"timestamp":True})
  self.assertFalse(r["runner_reported_running"])
  self.assertEqual(r["runner_heartbeat"]["status"],"INVALID_TIMESTAMP")
  self.assertEqual(r["equity_observation"]["status"],"INVALID_TIMESTAMP")
 def test_nonpaper_and_unattested_ledger_withheld(self):
  r=self.summarize(fill={"paper_only":False,"fill_time":T-10},ledger={"evidence_status":"VERIFIED","exit_time":T-10})
  self.assertEqual(r["last_paper_fill"]["status"],"PAPER_SCOPE_UNVERIFIED")
  self.assertEqual(r["last_unvalidated_experiment_exit"]["status"],"EXPERIMENT_SCOPE_UNVERIFIED")
 def test_missing_records(self):
  r=self.summarize(runner=None,forward_health=None,equity=None,fill=None,ledger=None)
  self.assertFalse(r["runner_reported_running"]);self.assertFalse(r["forward_poll_reported_ok"])
  self.assertEqual(r["equity_observation"]["status"],"UNAVAILABLE")
