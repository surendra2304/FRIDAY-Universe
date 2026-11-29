"""TASK-REL-158 — bridge/gateway watchdog tests (local stub server, no network)."""
import importlib.util
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "bridge_gateway_watchdog",
    Path(__file__).resolve().parents[1] / "scripts" / "bridge_gateway_watchdog.py",
)
wd = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = wd
SPEC.loader.exec_module(wd)


class _Handler(BaseHTTPRequestHandler):
    mode = "ok"  # ok | unhealthy | error500 | mcp_error500

    def do_GET(self):  # noqa: N802
        if self.mode == "error500":
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"boom")
            return
        body = json.dumps(
            {"status": "unhealthy" if self.mode == "unhealthy" else "healthy"}
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        if self.mode == "mcp_error500":
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"boom")
            return
        try:
            method = json.loads(raw or b"{}").get("method", "")
        except ValueError:
            method = ""
        if method == "initialize":
            payload = {"jsonrpc": "2.0", "id": 1, "result": {
                "protocolVersion": "2025-06-18",
                "serverInfo": {"name": "stub-bridge", "version": "9.9"},
                "capabilities": {}}}
        elif method == "tools/list":
            payload = {"jsonrpc": "2.0", "id": 2, "result": {
                "tools": [{"name": "run_shell"}, {"name": "read_text"}]}}
        else:
            payload = {"jsonrpc": "2.0", "id": 0, "result": {}}
        body = ("event: message\ndata: " + json.dumps(payload) + "\n\n").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Mcp-Session-Id", "stub-session-1")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # silence
        pass


@pytest.fixture()
def stub():
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    _Handler.mode = "ok"
    yield f"http://127.0.0.1:{server.server_port}/health"
    server.shutdown()


def test_healthy_probe_ok(stub):
    res = wd.probe("stub", stub)
    assert res.ok and res.http_status == 200


def test_self_reported_unhealthy_fails(stub):
    _Handler.mode = "unhealthy"
    res = wd.probe("stub", stub)
    assert not res.ok and "unhealthy" in res.detail


def test_http500_fails(stub):
    _Handler.mode = "error500"
    res = wd.probe("stub", stub)
    assert not res.ok and res.http_status == 500


def test_unreachable_fails():
    res = wd.probe("dead", "http://127.0.0.1:1/health", timeout=2)
    assert not res.ok and res.error


def test_threshold_then_alert_then_recovery(stub):
    state = {"endpoints": {}, "alerts": []}
    eps = [("stub", stub)]
    # healthy: no alert, exit 0
    assert wd.run_cycle(eps, state, 2, None) == 0
    assert state["alerts"] == []
    # one failure: degraded (2), no alert yet
    _Handler.mode = "error500"
    assert wd.run_cycle(eps, state, 2, None) == 2
    assert state["alerts"] == []
    # second consecutive failure: alert (1) with latency recorded
    assert wd.run_cycle(eps, state, 2, None) == 1
    assert len(state["alerts"]) == 1
    assert state["alerts"][0]["kind"] == "down"
    assert state["alerts"][0]["detection_latency_s"] >= 0
    # still down: no duplicate alert
    assert wd.run_cycle(eps, state, 2, None) == 1
    assert len(state["alerts"]) == 1
    # recovery: one recovery alert, back to 0
    _Handler.mode = "ok"
    assert wd.run_cycle(eps, state, 2, None) == 0
    assert state["alerts"][-1]["kind"] == "recovery"


def test_alert_command_fires_on_down_and_recovery(stub, tmp_path):
    # TASK-P9-11: the wired FLEET_ALERT_COMMAND (fleet_alert_notify.py)
    # must be invoked once on the down alert AND once on recovery,
    # with FLEET_ALERT_TEXT / FLEET_ALERT_JSON carrying the watchdog
    # payload shape (endpoint/kind) the forwarder keys on.
    sink = tmp_path / "alerts.log"
    cmd = (
        f'printf "%s\\n%s\\n" "$FLEET_ALERT_TEXT" "$FLEET_ALERT_JSON" >> {sink}'
    )
    state = {"endpoints": {}, "alerts": []}
    eps = [("stub", stub)]
    assert wd.run_cycle(eps, state, 2, cmd) == 0
    assert not sink.exists()  # healthy: command never invoked
    _Handler.mode = "error500"
    assert wd.run_cycle(eps, state, 2, cmd) == 2
    assert not sink.exists()  # below threshold: still silent
    assert wd.run_cycle(eps, state, 2, cmd) == 1
    lines = sink.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("[CRITICAL] stub DOWN")
    payload = json.loads(lines[1])
    assert payload["kind"] == "down" and payload["endpoint"] == "stub"
    _Handler.mode = "ok"
    assert wd.run_cycle(eps, state, 2, cmd) == 0
    lines = sink.read_text(encoding="utf-8").splitlines()
    assert lines[2].startswith("[RECOVERED] stub healthy again")
    payload = json.loads(lines[3])
    assert payload["kind"] == "recovery" and payload["endpoint"] == "stub"


def test_transient_blip_never_alerts(stub):
    state = {"endpoints": {}, "alerts": []}
    eps = [("stub", stub)]
    _Handler.mode = "error500"
    wd.run_cycle(eps, state, 2, None)
    _Handler.mode = "ok"
    assert wd.run_cycle(eps, state, 2, None) == 0
    assert state["alerts"] == []
    assert state["endpoints"]["stub"]["consecutive_failures"] == 0


def _mcp_url(stub: str) -> str:
    return stub.replace("/health", "/bridge/mcp")


def test_mcp_probe_ok(stub):
    res = wd.probe_mcp("mcp", _mcp_url(stub))
    assert res.ok and res.http_status == 200
    assert "stub-bridge" in res.detail and "2 tools" in res.detail


def test_mcp_probe_http500_fails(stub):
    _Handler.mode = "mcp_error500"
    res = wd.probe_mcp("mcp", _mcp_url(stub))
    assert not res.ok and res.http_status == 500


def test_mcp_cycle_alerts_then_recovers(stub):
    state = {"endpoints": {}, "alerts": []}
    eps = [("mcp", _mcp_url(stub))]
    assert wd.run_cycle(eps, state, 2, None) == 0
    assert state["alerts"] == []
    _Handler.mode = "mcp_error500"
    assert wd.run_cycle(eps, state, 2, None) == 2
    assert state["alerts"] == []
    assert wd.run_cycle(eps, state, 2, None) == 1
    assert len(state["alerts"]) == 1
    assert state["alerts"][0]["kind"] == "down"
    _Handler.mode = "ok"
    assert wd.run_cycle(eps, state, 2, None) == 0
    assert state["alerts"][-1]["kind"] == "recovery"
