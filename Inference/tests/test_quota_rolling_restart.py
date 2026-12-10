"""No provider calls: check rolling usage at the daily ledger boundary."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from app.providers.quota_ledger import QuotaLedger


class RollingQuotaRestartTests(unittest.TestCase):
    def test_midnight_restart_preserves_recent_usage_not_yesterdays_totals(self):
        # 08:00 UTC is midnight Pacific in December.
        midnight = datetime(2026, 12, 10, 8, tzinfo=timezone.utc).timestamp()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            with patch("app.providers.quota_ledger.time.time", return_value=midnight - 75):
                before = QuotaLedger(folder)
            before.record(provider="groq", model="fixture", ts=midnight - 75, total_tokens=999)
            before.record(provider="groq", model="fixture", ts=midnight - 20, total_tokens=120)
            before.record(provider="groq", model="fixture", ts=midnight - 15)
            before.record(provider="gemini", model="fixture", ts=midnight - 10, total_tokens=50)
            now = midnight + 5
            with patch("app.providers.quota_ledger.time.time", return_value=now):
                after = QuotaLedger(folder)
            snapshot = after.snapshot(now=now)
            groq = snapshot["providers"]["groq"]
            self.assertEqual(groq["requests_today"], 0)
            self.assertEqual(groq["rolling_minute"]["requests_in_window"], 2)
            self.assertEqual(groq["rolling_minute"]["measured_requests_in_window"], 1)
            self.assertEqual(groq["rolling_minute"]["measured_tokens"], 120)
            self.assertNotIn("gemini", snapshot["providers"])
            self.assertNotIn("groq", after.snapshot(now=midnight + 50)["providers"])

    def test_daily_file_replay_still_counts_current_day(self):
        now = datetime(2026, 12, 10, 12, tzinfo=timezone.utc).timestamp()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            with patch("app.providers.quota_ledger.time.time", return_value=now):
                before = QuotaLedger(folder)
                before.record(provider="gemini", model="fixture", total_tokens=25)
                after = QuotaLedger(folder)
            snapshot = after.snapshot(now=now)
            self.assertEqual(snapshot["providers"]["gemini"]["requests_today"], 1)
            self.assertEqual(snapshot["coverage"]["events_replayed_on_start"], 1)
