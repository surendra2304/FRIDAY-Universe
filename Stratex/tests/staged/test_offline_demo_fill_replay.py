"""Read-only Stratex demo reconciliation against a fixture export, never a venue."""

import importlib.util
import json
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

_PATH = Path(__file__).resolve().parents[2] / "scripts" / "daily_fill_ledger_reconciliation.py"
_SPEC = importlib.util.spec_from_file_location("stratex_demo_replay_fixture_job", _PATH)
assert _SPEC is not None and _SPEC.loader is not None
job = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(job)


class OfflineDemoFillReplay(unittest.TestCase):
    start = job.GLOBAL_FORWARD_START
    symbol = "ETHUSDT"

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / "state"
        self.output = self.root / "local-reports"
        self.state.mkdir()
        self.ledger_path = self.state / "fill_ledger.jsonl"
        self.ledger_path.write_text(json.dumps({
            "venue": "binance_futures", "engine": "owned-fixture", "symbol": self.symbol,
            "side": "LONG", "qty": 0.5, "entry_price": 2000, "exit_price": 2010,
            "entry_time": self.start - 300, "exit_time": self.start + 300,
            "gross_pnl": 5.0, "fees": 0.3, "net_pnl": 4.7, "exit_reason": "FIXTURE",
            "order_id": "102", "entry_order_id": "101",
        }) + "\n")
        self.ledger_before = self.ledger_path.read_bytes()

    def trade(self, ident, order, is_entry, fee, **kwargs):
        return {
            "id": ident, "orderId": order, "symbol": self.symbol,
            "price": "2000" if is_entry else "2010", "qty": "0.5",
            "realizedPnl": "0" if is_entry else "5.0",
            "commission": fee, "commissionAsset": "USDT",
            "side": "BUY" if is_entry else "SELL",
            "time": int((self.start + (-300 if is_entry else 300)) * 1000),
            **kwargs,
        }

    def report(self, exported, *, fail=False, offline=False):
        symbol = self.symbol
        start = self.start

        class OwnedDemoReader:
            def __init__(self, ignored):
                pass

            def account(self):
                return {"totalMarginBalance": "100", "assets": []}

            def open_positions(self):
                return []

            def all_orders(self, requested):
                return []

            def user_trades(self, requested):
                assert requested == symbol
                if fail:
                    raise OSError("owned fixture export missing")
                return exported

            def income(self, start_time):
                return [{"symbol": symbol, "incomeType": "REALIZED_PNL", "income": "5.0" if exported else "0",
                         "time": int((start + 300) * 1000), "asset": "USDT"}]

        with patch.object(job, "DemoFuturesReader", OwnedDemoReader), patch.object(
            job.time, "sleep", return_value=None,
        ), patch.object(job, "latch_alert") as sink, patch.object(
            socket.socket, "connect", side_effect=AssertionError("no venue sockets"),
        ):
            report, code = job.run(state_dir=self.state, out_dir=self.output,
                                   date_str="2026-12-10", venue_offline=offline)
        self.assertEqual(self.ledger_path.read_bytes(), self.ledger_before)
        self.assertEqual(json.loads((self.output / "daily_2026-12-10.json").read_text()), report)
        return report, code, sink

    def test_delayed_demo_execution_observed_once_even_when_export_repeats_it(self):
        entry = self.trade(1, 101, True, "0.1")
        exit_fill = self.trade(2, 102, False, "0.2")
        waiting, _, _ = self.report([entry])
        self.assertEqual(waiting["matching"]["unresolved_rows"], 1)
        self.assertIsNone(waiting["forward_window"]["closes_on_venue"])
        self.assertIsNone(waiting["forward_window"]["venue_true_net_pnl"])
        return_once, _, _ = self.report([entry, exit_fill])
        replay, _, _ = self.report([entry, exit_fill, {**exit_fill, "commission": "0.2000"}])
        self.assertEqual(replay["matching"], return_once["matching"])
        self.assertEqual(replay["matching"]["unresolved_rows"], 0)
        self.assertEqual(replay["forward_window"], return_once["forward_window"])
        self.assertEqual(replay["venue_fills"]["usable_count"], 2)
        self.assertEqual(replay["venue_fills"]["repeat_deliveries_ignored"], 1)
        self.assertEqual(replay["matching"]["matched_exit_realized_pnl"], 5.0)
        self.assertEqual(replay["forward_window"]["closes_on_venue"], 1)
        clean, evidence = job.normalize_venue_fills({self.symbol: [entry, exit_fill, exit_fill]})
        self.assertEqual(evidence["conflicts"], [])
        groups = job.group_venue_orders(clean, {})
        self.assertEqual(groups[f"{self.symbol}:102"]["commission"], 0.2)
        self.assertEqual([fill["id"] for fill in groups[f"{self.symbol}:102"]["fills"]], [2])

    def test_conflicting_duplicate_blocks_affected_order_and_venue_total(self):
        entry = self.trade(1, 101, True, "0.1")
        close = self.trade(2, 102, False, "0.2")
        sibling = self.trade(3, 102, False, "0.04", qty="0.1")
        report, code, sink = self.report([entry, close, sibling, {**close, "commission": "0.25"}])
        self.assertEqual((report["status"], code), ("INCOMPLETE", 2))
        self.assertEqual(report["venue_fills"]["usable_count"], 1)
        self.assertEqual(report["venue_fills"]["conflicts"], [
            {"symbol": self.symbol, "fill_id": "2", "reason": "conflicting economics for the same fill ID"},
        ])
        self.assertIsNone(report["forward_window"]["venue_true_net_pnl"])
        sink.assert_not_called()

    def test_empty_export_does_not_mean_unavailable_or_skipped(self):
        empty, _, _ = self.report([])
        self.assertEqual(empty["venue_fills"]["status"], "available")
        self.assertEqual(empty["venue_fills"]["usable_count"], 0)
        self.assertIsNone(empty["forward_window"]["closes_on_venue"])
        missing, code, _ = self.report([], fail=True)
        self.assertEqual(missing["venue_fills"]["status"], "incomplete")
        self.assertEqual(code, 2)
        self.assertIsNone(missing["forward_window"]["closes_on_venue"])
        offline, code, sink = self.report([], offline=True)
        self.assertEqual(offline["venue_fills"]["status"], "unavailable")
        self.assertEqual(code, 0)
        self.assertIsNone(offline["forward_window"]["venue_true_net_pnl"])
        sink.assert_not_called()

    def test_signed_demo_read_reconciliation_over_owned_loopback(self):
        import base64
        import time
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
        from threading import Thread
        from urllib.parse import unquote, urlsplit

        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        signer = Ed25519PrivateKey.generate()
        key_path = self.root / "disposable-demo.key"
        key_path.write_bytes(signer.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ))
        credential = self.root / "disposable-demo.env"
        config = (
            f"BINANCE_ENV=demo\nBINANCE_KEY_TYPE=ed25519\nTRADING_MODE=DEMO\n"
            f"LIVE_TRADING_ENABLED=0\nBINANCE_API_KEY=fixture-only\n"
            f"BINANCE_PRIVATE_KEY_PATH={key_path}\n"
        )
        credential.write_text(config)
        entry = self.trade(1, 101, True, "0.1")
        exit_fill = self.trade(2, 102, False, "0.2")
        fills = [entry]
        calls, auth_failures = [], []
        owner_start = self.start
        replies = {
            "/fapi/v2/account": {"totalMarginBalance": "100", "assets": []},
            "/fapi/v2/positionRisk": [],
            "/fapi/v1/userTrades": fills,
            "/fapi/v1/allOrders": [],
            "/fapi/v1/income": [{"asset": "USDT", "income": "5.0",
                                "incomeType": "REALIZED_PNL", "time": int((owner_start + 300) * 1000)}],
        }

        class OwnedDemo(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                calls.append(("POST", self.path))
                self.send_error(405)

            def do_GET(self):
                url = urlsplit(self.path)
                calls.append(("GET", url.path))
                if url.path == "/fapi/v1/time":
                    response = {"serverTime": int(time.time() * 1000)}
                elif url.path in replies:
                    try:
                        query, encoded = url.query.rsplit("&signature=", 1)
                        if self.headers.get("X-MBX-APIKEY") != "fixture-only":
                            raise ValueError("fixture key missing")
                        signer.public_key().verify(base64.b64decode(unquote(encoded)), query.encode())
                    except Exception as exc:
                        auth_failures.append(type(exc).__name__)
                        self.send_error(403)
                        return
                    response = replies[url.path]
                else:
                    self.send_error(404)
                    return
                body = json.dumps(response).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        reader_class = job.DemoFuturesReader
        with ThreadingHTTPServer(("127.0.0.1", 0), OwnedDemo) as fixture:
            thread = Thread(target=fixture.serve_forever, kwargs={"poll_interval": 0.025}, daemon=True)
            thread.start()
            url = f"http://127.0.0.1:{fixture.server_port}"
            try:
                with patch.object(job, "DemoFuturesReader", lambda env: reader_class(env, base_url=url)), \
                     patch.object(job, "latch_alert") as notification:
                    def run():
                        return job.run(state_dir=self.state, env_file=credential, out_dir=self.output,
                                       date_str="2026-12-10")

                    first, _ = run()
                    self.assertIsNone(first["forward_window"]["closes_on_venue"])
                    fills.extend([exit_fill, exit_fill.copy()])
                    second, _ = run()
                    self.assertEqual(second["forward_window"]["closes_on_venue"], 1)
                    self.assertEqual(second["venue_fills"]["repeat_deliveries_ignored"], 1)
                    self.assertEqual(json.loads(
                        (self.output / "daily_2026-12-10.json").read_text()), second)
                    notification.assert_not_called()
                self.assertEqual(self.ledger_path.read_bytes(), self.ledger_before)
                self.assertEqual(auth_failures, [])
                self.assertEqual({method for method, _ in calls}, {"GET"})
                self.assertIn(("GET", "/fapi/v1/userTrades"), calls)
                previous = len(calls)
                for changed in (config.replace("BINANCE_ENV=demo", "BINANCE_ENV=live"),
                                config.replace("TRADING_MODE=DEMO", "TRADING_MODE=LIVE")):
                    credential.write_text(changed)
                    with self.assertRaises(PermissionError):
                        reader_class(credential, base_url=url)
                    self.assertEqual(len(calls), previous)
            finally:
                fixture.shutdown()
                thread.join(timeout=2)
