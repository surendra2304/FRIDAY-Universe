"""Synthetic signed-account producer -> daemon pulse -> typed owner read.

No actual venue requests, account data or trade actions. Fixtures exercise
the real producer methods and mock only the transport and unrelated state.
"""
import copy
import datetime as dt
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import config
from autonomy.multi_venue_engine import MultiVenueEngine
from autonomy.run_daemon import StratexTradingEngine
from exchanges.binance_futures_adapter import BinanceFuturesAdapter
from api import demo_snapshot


def account(wallet="100.25"):
    return {
        "multiAssetsMargin": False, "totalWalletBalance": wallet,
        "totalMarginBalance": "110.00", "totalUnrealizedProfit": "9.75",
        "availableBalance": "50", "canTrade": True,
        "assets": [{"asset":"USDT","walletBalance":wallet},
                   {"asset":"USDC","walletBalance":"0"}],
        "positions": [{"symbol":"BTCUSDT","positionSide":"BOTH","positionAmt":"0.01"},
                      {"symbol":"ETHUSDT","positionSide":"BOTH","positionAmt":"0"}],
    }


class TestDemoAccountProducer(unittest.TestCase):
    def setUp(self):
        self.adapter = BinanceFuturesAdapter.__new__(BinanceFuturesAdapter)
        self.adapter.base_url = "https://demo-fapi.binance.com"
        self.adapter.environment = "demo"
        self.adapter.api_key = "fixture"
        self.adapter.secret_key = "fixture"
        self.adapter.key_type = "hmac"
        self.adapter._time_offset = 0
        self.adapter._has_credentials=lambda: True
        self.adapter._sign_params=lambda _: "fixture-signature"
        self.adapter.session=SimpleNamespace(verify=True,request=self.response)
        self.payload=account()
        self.status=200
        self.response_url="https://demo-fapi.binance.com/fapi/v2/account?fixture"
        self.history=[]
        self.calls=[]
        self.engine=MultiVenueEngine.__new__(MultiVenueEngine)
        self.engine.venues={"binance_futures":self.adapter}
        self.engine.venue_health={"binance_futures":{"ok":True}}
        self.engine.realized_pnl=0
        self.engine.daily_realized_pnl=0
        self.engine.daily_start_equity=100
        self.engine.max_total_positions=10
        self.engine.daily_loss_limit_hit=False
        self.engine._check_daily_reset=lambda:None
        self.engine._venue_account=lambda name,venue: (venue.get_account_summary(),110,True)
        self.engine.get_position_count=lambda venue=None: 7  # deliberately mismatched later read
        self.daemon=StratexTradingEngine.__new__(StratexTradingEngine)
        self.daemon.engine=self.engine
        self.daemon.scan_count=1
        self.daemon.scan_interval=10
        self.daemon._heartbeat_snapshot=None
        self.daemon._heartbeat_state=lambda: self.lock
        self.lock=threading.Lock()
        self.written=[]
        self.daemon._write_heartbeat_payload=lambda payload: self.written.append(payload) or True
        self.p1=patch.multiple(config,LIVE_TRADING_ENABLED=False,TRADING_MODE="FUTURES")
        self.p1.start()
        self.addCleanup(self.p1.stop)
        self.p2=patch.object(demo_snapshot.daemon_book,"read_forward_scorecard",return_value=None)
        self.p2.start();self.addCleanup(self.p2.stop)
        self.p3=patch.object(demo_snapshot,"_ledger",return_value={"status":"UNAVAILABLE"})
        self.p3.start();self.addCleanup(self.p3.stop)
        from measurement import fill_ledger
        self.p4=patch.object(fill_ledger,"active_alerts",return_value={})
        self.p4.start();self.addCleanup(self.p4.stop)

    def response(self, method, url, **kwargs):
        self.calls.append((method,url,kwargs))
        return SimpleNamespace(status_code=self.status,url=self.response_url,history=self.history,
                               json=lambda:copy.deepcopy(self.payload),text="fixture")

    def produce(self):
        self.daemon._last_risk_summary=self.engine.get_risk_summary()
        return self.daemon._build_daemon_heartbeat_payload()

    def read(self, heartbeat):
        with patch.object(demo_snapshot.daemon_book,"read_daemon_heartbeat",return_value=(heartbeat,0.0)):
            return demo_snapshot.read_demo_snapshot()

    def assert_denied(self, reason="DEMO_RISK_OBSERVATION_UNAVAILABLE"):
        heartbeat=self.produce()
        self.assertNotIn("demo_risk_observation",heartbeat)
        with self.assertRaisesRegex(demo_snapshot.DemoSnapshotUnavailable,reason):
            self.read(heartbeat)

    def test_actual_account_to_typed_snapshot(self):
        hb=self.produce()
        self.assertEqual(len(self.calls),1)
        method,url,kwargs=self.calls[0]
        self.assertEqual(method,"GET")
        self.assertTrue(url.startswith("https://demo-fapi.binance.com/fapi/v2/account?"))
        self.assertIs(kwargs["allow_redirects"],False)
        out=self.read(hb)
        self.assertEqual(out["balance"],100.25)
        self.assertEqual(out["currency_basis"],"USDT")
        self.assertEqual(out["open_positions_count"],1)
        self.assertEqual(out["legacy_headline_count"],7)
        self.assertEqual(hb["demo_risk_observation"]["evidence_source"],"binance_demo_authenticated_account")
        self.assertEqual(out["evidence_source"],hb["demo_risk_observation"]["evidence_source"])
        self.assertEqual(out["venues"],out["demo_venues"])
        self.assertEqual(out["venues"],["binance_futures"])
        self.assertIs(out["account_identity_verified"],False)
        self.assertEqual(out["reconciliation"]["status"],"UNVERIFIED")
        self.assertEqual(out["reconciliation"]["legacy_headline_count_status"],"COUNT_MISMATCH")
        self.assertIs(out["reconciliation"]["wallet_ledger_reconciled"],False)

    def test_pulse_never_refreshes_observation(self):
        hb=self.produce()
        obs=hb["demo_risk_observation"]
        old=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(seconds=90)).isoformat()
        obs["observed_at"]=old
        self.daemon._store_heartbeat_snapshot(hb)
        self.assertTrue(self.daemon._flush_heartbeat_snapshot())
        pulse=self.written[-1]
        self.assertEqual(pulse["demo_risk_observation"]["observed_at"],old)
        with self.assertRaisesRegex(demo_snapshot.DemoSnapshotUnavailable,"RISK_OBSERVATION_STALE"):
            self.read(pulse)

    def test_zero_wallet_and_flat_account_are_explicit(self):
        self.payload=account("0")
        self.payload["positions"]=[]
        # Legacy risk may call zero-wallet account unhealthy; exact account
        # observation still remains independently valid, never equity fallback.
        self.engine._venue_account=lambda name,venue:(venue.get_account_summary(),0,False)
        hb=self.produce()
        out=self.read(hb)
        self.assertEqual(out["balance"],0)
        self.assertEqual(out["open_positions_count"],0)

    def test_mixed_wallet_and_malformed_positions_rejected(self):
        for case in ("mixed_assets","mismatch","negative","multi_asset_mode","missing_position",
                     "duplicate_position","other_currency_position","hedge_mode","nonfinite"):
            with self.subTest(case=case):
                self.payload=account()
                if case=="mixed_assets": self.payload["assets"][1]["walletBalance"]="0.01"
                if case=="mismatch": self.payload["assets"][0]["walletBalance"]="99"
                if case=="negative": self.payload=account("-1")
                if case=="multi_asset_mode": self.payload["multiAssetsMargin"]=True
                if case=="missing_position": self.payload.pop("positions")
                if case=="duplicate_position": self.payload["positions"].append(self.payload["positions"][0])
                if case=="other_currency_position": self.payload["positions"][0]["symbol"]="BTCUSDC"
                if case=="hedge_mode": self.payload["positions"][0]["positionSide"]="LONG"
                if case=="nonfinite": self.payload["positions"][0]["positionAmt"]="NaN"
                self.assert_denied()

    def test_failed_transport_and_unattested_json_are_not_evidence(self):
        for case in ("redirect","wrong_origin","unverified_tls","http_error","raw_mock"):
            with self.subTest(case=case):
                self.response_url="https://demo-fapi.binance.com/fapi/v2/account?fixture"
                self.history=[];self.status=200;self.adapter.session.verify=True
                if case=="redirect": self.history=[object()]
                if case=="wrong_origin": self.response_url="https://other.invalid/fapi/v2/account"
                if case=="unverified_tls": self.adapter.session.verify=False
                if case=="http_error": self.status=403
                if case=="raw_mock":
                    with patch.object(self.adapter,"_get",return_value=account()):
                        self.assert_denied()
                else:
                    self.assert_denied()

    def test_mixed_venue_no_demo_projection(self):
        self.engine.venues["fixture-other"]=SimpleNamespace(get_account_summary=lambda:{})
        self.assert_denied()

    def test_daemon_error_does_not_publish_attestation(self):
        self.daemon._last_risk_summary=self.engine.get_risk_summary()
        self.assertIn("demo_risk_observation",self.daemon._last_risk_summary)
        for status,error in (("ERROR",RuntimeError("fixture")),("STOPPED",None)):
            self.assertNotIn("demo_risk_observation",self.daemon._build_daemon_heartbeat_payload(status=status,error=error))
