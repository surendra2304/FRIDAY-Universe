"""Demo-only adapter tests. All transport functions are local no-ops."""
import os
import unittest
from unittest.mock import Mock, patch

from exchanges.binance_futures_adapter import BinanceFuturesAdapter, DEMO_BASE_URL


class BinanceFuturesDemoBoundaryTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        session = patch("exchanges.binance_futures_adapter.requests.Session", return_value=Mock())
        self.http = session.start()
        self.addCleanup(session.stop)
        sync = patch.object(BinanceFuturesAdapter, "_sync_time")
        self.sync = sync.start()
        self.addCleanup(sync.stop)
        position_mode = patch.object(BinanceFuturesAdapter, "_ensure_position_mode")
        position_mode.start()
        self.addCleanup(position_mode.stop)

    def test_retired_and_unset_venues_never_construct_transport(self):
        for venue in (None, "testnet"):
            with self.subTest(venue=venue):
                if venue is not None:
                    os.environ["BINANCE_ENV"] = venue
                with self.assertRaisesRegex(PermissionError, "retired"):
                    BinanceFuturesAdapter()
        self.http.assert_not_called()
        self.sync.assert_not_called()

    def test_non_demo_aliases_never_construct_even_with_legacy_opt_in(self):
        os.environ["ALLOW_LIVE_TRADING"] = "true"
        for venue in ("live", "prod", "production", "real", "unknown"):
            with self.subTest(venue=venue):
                os.environ["BINANCE_ENV"] = venue
                with self.assertRaisesRegex(PermissionError, "demo-only"):
                    BinanceFuturesAdapter()
        self.http.assert_not_called()

    def test_explicit_demo_reaches_only_mock_transport(self):
        os.environ["BINANCE_ENV"] = "demo"
        adapter = BinanceFuturesAdapter()
        self.assertEqual(adapter.environment, "demo")
        self.assertEqual(adapter.base_url, DEMO_BASE_URL)
        self.http.assert_called_once()
        self.sync.assert_called_once()

    def test_inconsistent_runtime_setting_is_denied_before_network(self):
        os.environ["BINANCE_ENV"] = "demo"
        adapter = BinanceFuturesAdapter()
        os.environ["TRADING_MODE"] = "LIVE"
        with self.assertRaisesRegex(PermissionError, "permanently blocked"):
            adapter._request("GET", "/fixture")
        os.environ.pop("TRADING_MODE")
        adapter.environment = "not-demo"
        with self.assertRaisesRegex(PermissionError, "demo-only"):
            adapter._request("GET", "/fixture")
        adapter.environment = "demo"
        adapter.base_url = "https://unexpected.invalid"
        with self.assertRaisesRegex(PermissionError, "demo-only"):
            adapter._request("GET", "/fixture")
        adapter.session.request.assert_not_called()

    def test_explicit_live_mode_and_live_flag_are_both_denied(self):
        os.environ["BINANCE_ENV"] = "demo"
        for name, value in (("TRADING_MODE", "LIVE"), ("LIVE_TRADING_ENABLED", "1")):
            with self.subTest(name=name), patch.dict(os.environ, {name: value}):
                with self.assertRaisesRegex(PermissionError, "permanently blocked"):
                    BinanceFuturesAdapter()
        self.http.assert_not_called()

    def test_order_and_cancel_entry_points_deny_runtime_drift(self):
        os.environ["BINANCE_ENV"] = "demo"
        adapter = BinanceFuturesAdapter()
        adapter.environment = "not-demo"
        with self.assertRaisesRegex(PermissionError, "demo-only"):
            adapter.place_order("FIXTURE", "BUY", "MARKET", 0.01)
        with self.assertRaisesRegex(PermissionError, "demo-only"):
            adapter.cancel_order("FIXTURE", "fixture-order")
        with self.assertRaisesRegex(PermissionError, "demo-only"):
            adapter.cancel_algo_order("fixture-order")
        adapter.session.request.assert_not_called()
