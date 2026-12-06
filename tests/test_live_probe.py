"""TASK-REL-104 — tests for scripts/live_probe.py (hermetic, stdlib stub gateway).

No live host is touched: a local HTTP server mimics the Inference gateway
(GET /v1/health, POST /v1/mesh/ping/{agent_id}, POST /v1/task/execute)
with the exact response shapes the live code returns, so the probe's
parsing, pass/fail logic and exit codes are exercised end to end.
"""

import importlib.util
import io
import json
import os
import threading
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "live_probe.py")


def load_live_probe():
    spec = importlib.util.spec_from_file_location("live_probe", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StubGateway:
    """In-process fake Inference gateway. Knobs: fail_ping, fail_execute,
    gateway_down — each a set of agent ids (or 'gateway' for /v1/health)."""

    def __init__(self, fail_ping=frozenset(), fail_execute=frozenset(), gateway_down=False,
                 require_key_for_health=False):
        self.fail_ping = set(fail_ping)
        self.fail_execute = set(fail_execute)
        self.gateway_down = gateway_down
        # TASK-REL-122: the live gateway 401s GET /v1/health without the
        # Inference key (verified 2026-11-28). Opt-in knob so the new
        # tests model that behaviour without changing the other tests.
        self.require_key_for_health = require_key_for_health
        self.execute_calls = []
        self.ping_calls = []
        handler = self._make_handler()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    def _make_handler(self):
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):  # keep test output clean
                pass

            def _send(self, status, payload):
                body = json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/v1/health":
                    if stub.gateway_down:
                        self._send(503, {"status": "unhealthy", "service": "inference"})
                    elif stub.require_key_for_health and not self.headers.get("X-Inference-API-Key"):
                        self._send(401, {"status": "unauthorized", "service": "inference"})
                    else:
                        self._send(200, {
                            "status": "healthy",
                            "service": "inference",
                            "version": "stub",
                            "registered_roles": [],
                        })
                else:
                    self._send(404, {"detail": "not found"})

            def do_POST(self):
                length = int(self.headers.get("Content-Length", 0))
                raw = self.rfile.read(length) if length else b"{}"
                try:
                    payload = json.loads(raw.decode())
                except json.JSONDecodeError:
                    payload = {}
                if self.path.startswith("/v1/mesh/ping/"):
                    agent = self.path.rsplit("/", 1)[-1]
                    stub.ping_calls.append(agent)
                    if agent in stub.fail_ping:
                        self._send(200, {
                            "agent_id": agent,
                            "target_url": f"http://stub/{agent}/health",
                            "reachable": False,
                            "status_code": None,
                            "latency_ms": 2.0,
                            "authenticated_ping": True,
                        })
                    else:
                        self._send(200, {
                            "agent_id": agent,
                            "target_url": f"http://stub/{agent}/health",
                            "reachable": True,
                            "status_code": 200,
                            "latency_ms": 12.3,
                            "authenticated_ping": True,
                        })
                elif self.path == "/v1/task/execute":
                    target = payload.get("target_agent", "?")
                    stub.execute_calls.append(target)
                    if target in stub.fail_execute:
                        self._send(200, {
                            "task_id": payload.get("task_id"),
                            "target_agent": "inference",
                            "status": "ERROR",
                            "result": {},
                            "summary": "",
                            "error": "stub provider failure",
                            "execution_time_ms": 45,
                        })
                    else:
                        self._send(200, {
                            "task_id": payload.get("task_id"),
                            "target_agent": "inference",
                            "status": "SUCCESS",
                            "result": {
                                "response": "OK",
                                "confidence": 0.0,
                                "model_used": "stub-model",
                                "provider_used": "stub",
                            },
                            "summary": "Execution completed via stub/stub-model",
                            "execution_time_ms": 87,
                            "receipt": {
                                "requested_action": payload.get("action"),
                                "target": "inference",
                                "authorization_decision": "AUTHORIZED",
                                "execution_timestamp": "2026-11-27T00:00:00+00:00",
                                "result": {
                                    "model_used": "stub-model",
                                    "provider_used": "stub",
                                },
                                "verification_evidence": {
                                    "source": "inference.v1.task.execute",
                                    "task_id": payload.get("task_id"),
                                    "model_used": "stub-model",
                                    "provider_used": "stub",
                                    "token_usage": {},
                                    "latency_ms": 87,
                                },
                                "failure_reason": None,
                            },
                        })
                else:
                    self._send(404, {"detail": "not found"})

        return Handler


def run_probe(monkeypatch, gateway, extra_args=None):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--gateway", gateway] + (extra_args or []))
    return code, json.loads(buf.getvalue())


@pytest.fixture()
def stub():
    gateway = StubGateway()
    yield gateway
    gateway.stop()


def test_all_agents_pass(monkeypatch, stub):
    code, evidence = run_probe(monkeypatch, stub.url)
    assert code == 0
    assert evidence["ok"] is True
    assert evidence["passed"] == 10 and evidence["failed"] == 0
    assert {r["agent"] for r in evidence["agents"]} == {
        "friday", "inference", "memora", "stratex", "futuris",
        "intelx", "forge", "sentinel", "cortex", "vyralx",
    }
    for record in evidence["agents"]:
        assert record["pass"] is True
        assert record["health"]["reachable"] is True
        # Leg B receipt always names target "inference" (in-gateway reasoning).
        assert record["execute"]["receipt_target"] == "inference"
        assert record["execute"]["result_status"] == "SUCCESS"
        assert record["execute"]["content_receipt"] == "OK"
    # One execute call per agent, one ping per peer (9), inference via /v1/health.
    assert len(stub.execute_calls) == 10
    assert len(stub.ping_calls) == 9


def test_one_agent_ping_down_fails_run(monkeypatch, stub):
    stub.fail_ping = {"stratex"}
    code, evidence = run_probe(monkeypatch, stub.url)
    assert code == 1
    assert evidence["ok"] is False
    assert evidence["passed"] == 9 and evidence["failed"] == 1
    failed = [r for r in evidence["agents"] if not r["pass"]]
    assert [r["agent"] for r in failed] == ["stratex"]
    assert failed[0]["health"]["reachable"] is False


def test_execute_error_fails_agent(monkeypatch, stub):
    stub.fail_execute = {"memora"}
    code, evidence = run_probe(monkeypatch, stub.url)
    assert code == 1
    memora = next(r for r in evidence["agents"] if r["agent"] == "memora")
    assert memora["pass"] is False
    assert memora["execute"]["result_status"] == "ERROR"


def test_health_only_skips_execute(monkeypatch, stub):
    code, evidence = run_probe(monkeypatch, stub.url, ["--health-only"])
    assert code == 0
    assert evidence["ok"] is True
    assert stub.execute_calls == []
    for record in evidence["agents"]:
        assert record["execute"] is None


def test_gateway_down_exits_2(monkeypatch):
    stub = StubGateway(gateway_down=True)
    try:
        code, evidence = run_probe(monkeypatch, stub.url)
    finally:
        stub.stop()
    assert code == 2
    assert evidence["ok"] is False
    assert evidence["agents"] == []
    assert evidence["gateway_health"]["reachable"] is False


def test_unknown_agent_exits_2(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--gateway", stub.url, "--agents", "friday,nope"])
    assert code == 2
    assert buf.getvalue() == ""  # usage error goes to stderr, no JSON emitted


def test_no_api_key_skips_execute_leg(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.delenv("INFERENCE_API_KEY", raising=False)
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--gateway", stub.url, "--agents", "friday,memora"])
    evidence = json.loads(buf.getvalue())
    assert code == 1  # health passes, execute skipped without a key
    for record in evidence["agents"]:
        assert record["health"]["reachable"] is True
        assert record["execute"]["result_status"] == "SKIPPED"


def test_agent_subset(monkeypatch, stub):
    code, evidence = run_probe(monkeypatch, stub.url, ["--agents", "friday,inference"])
    assert code == 0
    assert [r["agent"] for r in evidence["agents"]] == ["friday", "inference"]
    assert len(stub.ping_calls) == 1  # only friday is a peer; inference uses /v1/health


# --- TASK-REL-122: GET /v1/health requires the key on the live gateway ---
# Verified live 2026-11-28 on Server 1: no key -> 401 (correlation
# 98f95228-c1a6-4845-8390-84624791ea34), with key -> 200 healthy. The
# probe therefore sends the key on the gateway gate and on inference's
# health leg whenever one is set; without a key the gate 401s and the
# run exits 2 with no per-agent probes.


def test_v1_health_with_key_passes_when_key_required(monkeypatch):
    stub = StubGateway(require_key_for_health=True)
    try:
        code, evidence = run_probe(monkeypatch, stub.url)
    finally:
        stub.stop()
    assert code == 0
    assert evidence["ok"] is True
    assert evidence["gateway_health"]["status_code"] == 200
    assert evidence["passed"] == 10


def test_v1_health_without_key_exits_2_when_key_required(monkeypatch):
    stub = StubGateway(require_key_for_health=True)
    try:
        module = load_live_probe()
        monkeypatch.delenv("INFERENCE_API_KEY", raising=False)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = module.main(["--gateway", stub.url])
        evidence = json.loads(buf.getvalue())
    finally:
        stub.stop()
    assert code == 2
    assert evidence["ok"] is False
    assert evidence["agents"] == []
    assert evidence["gateway_health"]["status_code"] == 401
    assert evidence["gateway_health"]["reachable"] is False


# --- TASK-REL-119: public mode (no key, GET /{agent}/health + one real GET) ---

class PublicStubGateway:
    """In-process fake public gateway. Knobs: fail_health, fail_real (agent
    ids), gateway_down. Serves GET /health, GET /{agent}/health and the
    leg-B paths from the module's PUBLIC_REAL_REQUEST map."""

    def __init__(self, fail_health=frozenset(), fail_real=frozenset(), gateway_down=False):
        self.fail_health = set(fail_health)
        self.fail_real = set(fail_real)
        self.gateway_down = gateway_down
        self.health_calls = []
        self.real_calls = []
        handler = self._make_handler()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server.server_address[1]}"

    def stop(self):
        self.server.shutdown()
        self.server.server_close()

    def _make_handler(self):
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def _send(self, status, payload, ctype="application/json"):
                body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                module = load_live_probe()
                if self.path == "/health":
                    if stub.gateway_down:
                        self._send(503, {"overall": "degraded"})
                    else:
                        self._send(200, {"overall": "healthy"})
                    return
                parts = self.path.strip("/").split("/")
                if len(parts) == 2 and parts[1] == "health":
                    agent = parts[0]
                    stub.health_calls.append(agent)
                    if agent in stub.fail_health:
                        self._send(503, {"status": "degraded", "service": agent})
                    else:
                        self._send(200, {"status": "healthy", "service": agent})
                    return
                real = {a: p for a, p in module.PUBLIC_REAL_REQUEST.items()}
                for agent, path in real.items():
                    if self.path == path:
                        stub.real_calls.append(agent)
                        if agent in stub.fail_real:
                            self._send(404, {"detail": "not found"})
                        elif path.endswith("/"):
                            if agent == "vyralx":
                                self._send(200, b"<html><title>VyralX Control Room</title></html>", "text/html; charset=utf-8")
                            else:
                                self._send(200, {"status": "ok", "service": agent})
                        else:
                            self._send(200, {"status": "ok", "service": agent})
                        return
                self._send(404, {"detail": "not found"})

        return Handler


def run_public_probe(monkeypatch, gateway, extra_args=None):
    module = load_live_probe()
    monkeypatch.delenv("INFERENCE_API_KEY", raising=False)
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--public", "--gateway", gateway] + (extra_args or []))
    return code, json.loads(buf.getvalue())


@pytest.fixture()
def public_stub():
    gateway = PublicStubGateway()
    yield gateway
    gateway.stop()


def test_public_all_agents_pass_no_key(monkeypatch, public_stub):
    code, evidence = run_public_probe(monkeypatch, public_stub.url)
    assert code == 0
    assert evidence["ok"] is True
    assert evidence["mode"] == "public"
    assert evidence["task"] == "TASK-REL-119"
    assert evidence["passed"] == 10 and evidence["failed"] == 0
    assert {r["agent"] for r in evidence["agents"]} == {
        "friday", "inference", "memora", "stratex", "futuris",
        "intelx", "forge", "sentinel", "cortex", "vyralx",
    }
    for record in evidence["agents"]:
        assert record["pass"] is True
        assert record["health"]["reachable"] is True
        assert record["health"]["via"].startswith("GET /")
        assert record["execute"]["result_status"] == "SUCCESS"
    assert len(public_stub.health_calls) == 10
    assert len(public_stub.real_calls) == 10


def test_public_one_agent_degraded_fails_run(monkeypatch, public_stub):
    public_stub.fail_health = {"stratex"}
    code, evidence = run_public_probe(monkeypatch, public_stub.url)
    assert code == 1
    assert evidence["ok"] is False
    assert evidence["passed"] == 9 and evidence["failed"] == 1
    failed = [r for r in evidence["agents"] if not r["pass"]]
    assert [r["agent"] for r in failed] == ["stratex"]
    assert failed[0]["health"]["status_code"] == 503
    assert failed[0]["health"]["reachable"] is False


def test_public_real_request_failure_fails_agent(monkeypatch, public_stub):
    public_stub.fail_real = {"intelx"}
    code, evidence = run_public_probe(monkeypatch, public_stub.url)
    assert code == 1
    intelx = next(r for r in evidence["agents"] if r["agent"] == "intelx")
    assert intelx["pass"] is False
    assert intelx["health"]["reachable"] is True
    assert intelx["execute"]["result_status"] == "FAILED"


def test_public_health_only_skips_real_request(monkeypatch, public_stub):
    code, evidence = run_public_probe(monkeypatch, public_stub.url, ["--health-only"])
    assert code == 0
    assert evidence["ok"] is True
    assert public_stub.real_calls == []
    for record in evidence["agents"]:
        assert record["execute"] is None


def test_public_gateway_down_exits_2(monkeypatch):
    stub = PublicStubGateway(gateway_down=True)
    try:
        code, evidence = run_public_probe(monkeypatch, stub.url)
    finally:
        stub.stop()
    assert code == 2
    assert evidence["ok"] is False
    assert evidence["agents"] == []
    assert evidence["gateway_health"]["reachable"] is False


# --- TASK-P22-456: per-agent CLI slice (positional agent, --list-agents,
# --format md, schema_version + per-record command) ---


def test_positional_single_agent(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["memora", "--gateway", stub.url])
    evidence = json.loads(buf.getvalue())
    assert code == 0
    assert evidence["ok"] is True
    assert len(evidence["agents"]) == 1
    record = evidence["agents"][0]
    assert record["agent"] == "memora"
    assert record["pass"] is True
    assert record["command"] == "python scripts/live_probe.py memora"
    assert stub.ping_calls == ["memora"]
    assert stub.execute_calls == ["memora"]


def test_positional_and_agents_conflict_exits_2(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(
            ["memora", "--gateway", stub.url, "--agents", "friday"]
        )
    assert code == 2
    assert buf.getvalue() == ""  # usage error goes to stderr, no JSON emitted
    assert stub.ping_calls == []
    assert stub.execute_calls == []


def test_unknown_positional_agent_exits_2(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["nope", "--gateway", stub.url])
    assert code == 2
    assert buf.getvalue() == ""
    assert stub.ping_calls == []
    assert stub.execute_calls == []


def test_agents_deduped_preserving_order(monkeypatch, stub):
    code, evidence = run_probe(
        monkeypatch, stub.url, ["--agents", "friday,friday,memora"]
    )
    assert code == 0
    assert evidence["ok"] is True
    assert [r["agent"] for r in evidence["agents"]] == ["friday", "memora"]
    assert stub.ping_calls == ["friday", "memora"]
    assert stub.execute_calls == ["friday", "memora"]


def test_list_agents_no_network(monkeypatch, stub):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--list-agents", "--gateway", stub.url])
    out = buf.getvalue()
    assert code == 0
    for agent in module.AGENTS:
        assert agent in out
        assert f"python scripts/live_probe.py {agent}" in out
        assert f"python scripts/live_probe.py {agent} --public" in out
    assert stub.ping_calls == []
    assert stub.execute_calls == []


def test_markdown_format(monkeypatch, stub):
    stub.fail_ping = {"stratex"}
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--gateway", stub.url, "--format", "md"])
    out = buf.getvalue()
    assert code == 1
    assert "passed 9" in out
    assert "failed 1" in out
    stratex_rows = [line for line in out.splitlines() if "stratex" in line]
    assert stratex_rows and any("FAIL" in line for line in stratex_rows)
    assert any("PASS" in line for line in out.splitlines() if "memora" in line)
    assert "| Agent | Health | Real request | Verdict |" in out
    with pytest.raises(json.JSONDecodeError):
        json.loads(out)


def test_markdown_output_file(monkeypatch, stub, tmp_path):
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    output_path = tmp_path / "probe.md"
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(
            [
                "--gateway",
                stub.url,
                "--agents",
                "friday,memora",
                "--format",
                "md",
                "--output",
                str(output_path),
            ]
        )
    assert code == 0
    file_text = output_path.read_text(encoding="utf-8")
    assert file_text == buf.getvalue()
    assert file_text.startswith("# live_probe.py evidence")
    assert "| friday |" in file_text


def test_schema_version_and_command_fields(monkeypatch, stub, public_stub):
    code, evidence = run_probe(monkeypatch, stub.url, ["--agents", "friday,memora"])
    assert code == 0
    assert evidence["schema_version"] == 2
    for record in evidence["agents"]:
        assert record["command"] == (
            f"python scripts/live_probe.py {record['agent']}"
        )
    code, public_evidence = run_public_probe(
        monkeypatch, public_stub.url, ["forge"]
    )
    assert code == 0
    assert public_evidence["schema_version"] == 2
    assert len(public_evidence["agents"]) == 1
    public_record = public_evidence["agents"][0]
    assert public_record["agent"] == "forge"
    assert public_record["command"].endswith("--public")
    assert public_record["command"] == "python scripts/live_probe.py forge --public"


def test_public_positional_single_agent(monkeypatch, public_stub):
    module = load_live_probe()
    monkeypatch.delenv("INFERENCE_API_KEY", raising=False)
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(["--public", "forge", "--gateway", public_stub.url])
    evidence = json.loads(buf.getvalue())
    assert code == 0
    assert evidence["ok"] is True
    assert evidence["mode"] == "public"
    assert [r["agent"] for r in evidence["agents"]] == ["forge"]
    assert public_stub.health_calls == ["forge"]
    assert public_stub.real_calls == ["forge"]


def test_markdown_gateway_down(monkeypatch):
    stub = StubGateway(gateway_down=True)
    try:
        module = load_live_probe()
        monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = module.main(["--gateway", stub.url, "--format", "md"])
        out = buf.getvalue()
    finally:
        stub.stop()
    assert code == 2
    assert "no per-agent probes" in out
    assert "gateway" in out.lower()
    assert "unreachable" in out.lower()
    with pytest.raises(json.JSONDecodeError):
        json.loads(out)


def test_health_only_command_suffix(monkeypatch, stub):
    code, evidence = run_probe(
        monkeypatch, stub.url, ["--agents", "memora", "--health-only"]
    )
    assert code == 0
    record = evidence["agents"][0]
    assert record["command"] == "python scripts/live_probe.py memora --health-only"
    assert record["execute"] is None


def test_render_markdown_escapes_pipes():
    module = load_live_probe()
    evidence = {
        "tool": "live_probe.py",
        "schema_version": 1,
        "task": "TASK-REL-104",
        "mode": "gateway",
        "gateway": "http://stub",
        "started_at": "2026-12-03T00:00:00+00:00",
        "finished_at": "2026-12-03T00:00:01+00:00",
        "gateway_health": {
            "via": "GET /v1/health",
            "status_code": 200,
            "reachable": True,
            "latency_ms": 1.5,
        },
        "agents": [
            {
                "agent": "memora",
                "command": "python scripts/live_probe.py memora",
                "health": {
                    "via": "POST /v1/mesh/ping/memora|extra",
                    "status_code": 200,
                    "latency_ms": 12.3,
                    "reachable": True,
                },
                "execute": {
                    "via": "POST /v1/task/execute",
                    "status_code": 200,
                    "result_status": "SUCCESS",
                },
                "pass": True,
            }
        ],
        "passed": 1,
        "failed": 0,
        "ok": True,
        "caveat": "Leg B reasons in-gateway.",
    }
    out = module.render_markdown(evidence)
    assert "memora\\|extra" in out
    assert "| memora |" in out
    assert "PASS" in out
    assert out.rstrip().endswith("Leg B reasons in-gateway.")


# --- TASK-P22-500: slice 4 — the 3 FAIL agents' health paths --------------
# Slice 3 (TASK-P22-489) left stratex/futuris/intelx FAIL on the keyed
# health leg: stratex's mesh ping returns null (direct health ~7 s, past
# the ~2 s ping bound), futuris/intelx return 503 degraded on both paths.
# The keyed probe now takes a no-key direct-health second opinion whenever
# the mesh ping does NOT prove an agent reachable, and records
# health_second_opinion + health_class. The verdict rule is unchanged: a
# second opinion never flips a FAIL to PASS.


def run_keyed_with_second_opinion(monkeypatch, gateway, opinion_base, extra_args=None):
    """Keyed probe with --second-opinion-base pointed at a stub."""
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(
            ["--gateway", gateway, "--second-opinion-base", opinion_base]
            + (extra_args or [])
        )
    return code, json.loads(buf.getvalue())


def test_classify_health_unit():
    module = load_live_probe()
    classify = module._classify_health
    assert classify(True, None) == "healthy"
    assert classify(True, {"reachable": False}) == "healthy"
    assert classify(False, None) == "unreachable"
    assert classify(False, {"reachable": True, "status_code": 200}) == "slow"
    assert classify(False, {"reachable": False, "status_code": 503}) == "degraded"
    assert classify(False, {"reachable": False, "status_code": None}) == "unreachable"
    assert classify(False, {"reachable": False, "status_code": 404}) == "unreachable"


def test_keyed_second_opinion_slow(monkeypatch, stub, public_stub):
    # Slice-3 stratex class: mesh ping null, direct health 200 healthy.
    stub.fail_ping = {"stratex"}
    code, evidence = run_keyed_with_second_opinion(
        monkeypatch, stub.url, public_stub.url, ["--agents", "stratex,memora"]
    )
    assert code == 1
    assert evidence["schema_version"] == 2
    stratex = next(r for r in evidence["agents"] if r["agent"] == "stratex")
    assert stratex["pass"] is False  # verdict still follows the mesh ping
    assert stratex["health"]["reachable"] is False
    assert stratex["health_class"] == "slow"
    second = stratex["health_second_opinion"]
    assert second["via"] == "GET /stratex/health"
    assert second["status_code"] == 200
    assert second["reachable"] is True
    assert "slow" in " ".join(stratex["notes"])
    # Healthy memora took no second opinion at all.
    memora = next(r for r in evidence["agents"] if r["agent"] == "memora")
    assert memora["pass"] is True
    assert memora["health_class"] == "healthy"
    assert memora["health_second_opinion"] is None
    assert public_stub.health_calls == ["stratex"]


def test_keyed_second_opinion_degraded(monkeypatch, stub, public_stub):
    # Slice-3 futuris/intelx class: mesh ping null AND direct health 503.
    stub.fail_ping = {"futuris"}
    public_stub.fail_health = {"futuris"}
    code, evidence = run_keyed_with_second_opinion(
        monkeypatch, stub.url, public_stub.url, ["--agents", "futuris"]
    )
    assert code == 1
    futuris = evidence["agents"][0]
    assert futuris["pass"] is False
    assert futuris["health_class"] == "degraded"
    second = futuris["health_second_opinion"]
    assert second["status_code"] == 503
    assert second["reachable"] is False
    assert second["body_status"] == "degraded"


def test_keyed_second_opinion_unreachable(monkeypatch, stub):
    # Both paths fail: mesh ping null, second-opinion base refuses.
    stub.fail_ping = {"intelx"}
    code, evidence = run_keyed_with_second_opinion(
        monkeypatch, stub.url, "http://127.0.0.1:1", ["--agents", "intelx"]
    )
    assert code == 1
    intelx = evidence["agents"][0]
    assert intelx["pass"] is False
    assert intelx["health_class"] == "unreachable"
    second = intelx["health_second_opinion"]
    assert second["status_code"] is None
    assert second["reachable"] is False


def test_keyed_healthy_takes_no_second_opinion(monkeypatch, stub, public_stub):
    code, evidence = run_keyed_with_second_opinion(
        monkeypatch, stub.url, public_stub.url, ["--agents", "friday,memora"]
    )
    assert code == 0
    assert evidence["ok"] is True
    for record in evidence["agents"]:
        assert record["health_class"] == "healthy"
        assert record["health_second_opinion"] is None
    assert public_stub.health_calls == []


def test_public_health_class(monkeypatch, public_stub):
    public_stub.fail_health = {"futuris"}
    code, evidence = run_public_probe(monkeypatch, public_stub.url)
    assert code == 1
    by_agent = {r["agent"]: r for r in evidence["agents"]}
    assert by_agent["friday"]["health_class"] == "healthy"
    assert by_agent["futuris"]["health_class"] == "degraded"
    assert by_agent["futuris"]["pass"] is False
    assert by_agent["futuris"]["health_second_opinion"] is None


def test_markdown_shows_health_class(monkeypatch, stub, public_stub):
    stub.fail_ping = {"stratex"}
    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(
            [
                "--gateway",
                stub.url,
                "--second-opinion-base",
                public_stub.url,
                "--agents",
                "stratex,memora",
                "--format",
                "md",
            ]
        )
    out = buf.getvalue()
    assert code == 1
    stratex_rows = [line for line in out.splitlines() if "stratex" in line]
    assert stratex_rows and any("FAIL" in line for line in stratex_rows)
    assert any("class slow" in line for line in stratex_rows)
    assert any("2nd opinion" in line for line in stratex_rows)
    assert any("class healthy" in line for line in out.splitlines() if "memora" in line)


# --- TASK-P22-688: slice 5 — --baseline compare mode -----------------------
# --baseline <path> compares the finished run against a previous
# schema_version 2 evidence record: PASS->FAIL regression, FAIL->PASS
# recovery, health_class changes, latency deltas where both records
# carry a comparable latency, added/removed agents never dropped.
# Additive only (baseline_compare key / md section); a regression
# forces exit 1; a missing/unreadable/malformed baseline exits 2 and
# writes no partial compare.


def baseline_record(agent, passed, health_class="healthy", health_ms=2.3, execute_ms=37):
    return {
        "agent": agent,
        "command": f"python scripts/live_probe.py {agent}",
        "health": {"via": "stub", "status_code": 200, "latency_ms": health_ms,
                   "reachable": passed},
        "health_second_opinion": None,
        "health_class": health_class,
        "execute": {"via": "stub", "status_code": 200, "latency_ms": execute_ms,
                    "result_status": "SUCCESS" if passed else "FAILED"},
        "pass": passed,
        "notes": [],
    }


def write_baseline(tmp_path, records, **overrides):
    baseline = {
        "tool": "live_probe.py",
        "schema_version": 2,
        "task": "TASK-REL-104",
        "mode": "gateway",
        "gateway": "http://stub",
        "started_at": "2026-12-03T00:00:00+00:00",
        "finished_at": "2026-12-03T00:00:05+00:00",
        "generated_at": "2026-12-03T00:00:05+00:00",
        "agents": records,
        "passed": sum(1 for r in records if r.get("pass")),
        "failed": sum(1 for r in records if not r.get("pass")),
        "ok": all(r.get("pass") for r in records),
    }
    baseline.update(overrides)
    path = tmp_path / "baseline.json"
    path.write_text(json.dumps(baseline), encoding="utf-8")
    return str(path)


def run_probe_capture(monkeypatch, gateway, extra_args=None):
    """run_probe variant that also returns stderr (baseline errors)."""
    from contextlib import redirect_stderr

    module = load_live_probe()
    monkeypatch.setenv("INFERENCE_API_KEY", "dummy-key-for-test")
    out_buf, err_buf = io.StringIO(), io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        code = module.main(["--gateway", gateway] + (extra_args or []))
    return code, out_buf.getvalue(), err_buf.getvalue()


def test_compare_baseline_unit():
    module = load_live_probe()
    baseline = {"generated_at": "2026-12-03T00:00:05+00:00", "agents": [
        baseline_record("memora", True, health_ms=2.3, execute_ms=37),
        baseline_record("stratex", True, health_class="slow"),
        baseline_record("futuris", False, health_class="degraded"),
        baseline_record("forge", True),
    ]}
    current = [
        baseline_record("memora", True, health_ms=12.3, execute_ms=87),
        baseline_record("stratex", False, health_class="degraded"),
        baseline_record("futuris", True, health_class="healthy"),
        baseline_record("vyralx", True),
    ]
    compare = module.compare_baseline(baseline, current, "/tmp/base.json")
    assert compare["baseline_path"] == "/tmp/base.json"
    assert compare["baseline_generated_at"] == "2026-12-03T00:00:05+00:00"
    by_agent = {t["agent"]: t for t in compare["transitions"]}
    assert by_agent["memora"]["transition"] == "unchanged_pass"
    assert by_agent["memora"]["health_latency_delta_ms"] == 10.0
    assert by_agent["memora"]["execute_latency_delta_ms"] == 50.0
    assert by_agent["memora"]["health_class_changed"] is False
    assert by_agent["stratex"]["transition"] == "regression"
    assert by_agent["stratex"]["health_class_changed"] is True
    assert by_agent["futuris"]["transition"] == "recovery"
    assert by_agent["futuris"]["health_class_changed"] is True
    assert by_agent["vyralx"]["transition"] == "added"
    assert by_agent["vyralx"]["baseline_pass"] is None
    assert by_agent["forge"]["transition"] == "removed"
    assert by_agent["forge"]["current_pass"] is None
    summary = compare["summary"]
    assert summary["compared"] == 3
    assert summary["regressions"] == 1 and summary["recoveries"] == 1
    assert summary["health_class_changes"] == 2
    assert summary["added"] == 1 and summary["removed"] == 1
    assert summary["unchanged_pass"] == 1 and summary["unchanged_fail"] == 0


def test_compare_latency_delta_needs_both_sides():
    module = load_live_probe()
    base = baseline_record("memora", True)
    base["health"] = {"latency_ms": None}
    base["execute"] = None
    current = baseline_record("memora", True)
    compare = module.compare_baseline({"agents": [base]}, [current], "b.json")
    entry = compare["transitions"][0]
    assert entry["health_latency_delta_ms"] is None
    assert entry["execute_latency_delta_ms"] is None
    # generated_at falls back to finished_at/started_at, else None.
    assert compare["baseline_generated_at"] is None


def test_load_baseline_rejects_malformed(tmp_path):
    module = load_live_probe()
    with pytest.raises(module.BaselineError):
        module.load_baseline(str(tmp_path / "missing.json"))
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(module.BaselineError):
        module.load_baseline(str(bad))
    with pytest.raises(module.BaselineError):
        module.load_baseline(write_baseline(tmp_path, [], agents="nope"))
    with pytest.raises(module.BaselineError):
        module.load_baseline(write_baseline(tmp_path, [], schema_version=3))
    no_pass = baseline_record("memora", True)
    del no_pass["pass"]
    with pytest.raises(module.BaselineError):
        module.load_baseline(write_baseline(tmp_path, [no_pass]))
    dup = [baseline_record("memora", True), baseline_record("memora", False)]
    with pytest.raises(module.BaselineError):
        module.load_baseline(write_baseline(tmp_path, dup))


def test_baseline_regression_forces_exit_1(monkeypatch, stub, tmp_path):
    stub.fail_ping = {"stratex"}
    path = write_baseline(tmp_path, [
        baseline_record("memora", True),
        baseline_record("stratex", True),
    ])
    code, evidence = run_probe(
        monkeypatch, stub.url,
        ["--agents", "memora,stratex", "--baseline", path],
    )
    assert code == 1
    assert evidence["schema_version"] == 2
    compare = evidence["baseline_compare"]
    assert compare["baseline_path"] == path
    assert compare["baseline_generated_at"] == "2026-12-03T00:00:05+00:00"
    by_agent = {t["agent"]: t for t in compare["transitions"]}
    assert by_agent["stratex"]["transition"] == "regression"
    assert by_agent["memora"]["transition"] == "unchanged_pass"
    assert compare["summary"]["regressions"] == 1
    # Stub ping latency is 12.3 ms; baseline health was 2.3 ms.
    assert by_agent["memora"]["health_latency_delta_ms"] == 10.0
    # Stub execute latency is 87 ms; baseline execute was 37 ms.
    assert by_agent["memora"]["execute_latency_delta_ms"] == 50.0


def test_baseline_recovery_and_class_change_exit_0(monkeypatch, stub, tmp_path):
    path = write_baseline(tmp_path, [
        baseline_record("memora", True, health_class="slow"),
        baseline_record("stratex", False, health_class="degraded"),
    ])
    code, evidence = run_probe(
        monkeypatch, stub.url,
        ["--agents", "memora,stratex", "--baseline", path],
    )
    assert code == 0
    assert evidence["ok"] is True
    by_agent = {t["agent"]: t for t in evidence["baseline_compare"]["transitions"]}
    assert by_agent["stratex"]["transition"] == "recovery"
    assert by_agent["stratex"]["health_class_changed"] is True
    assert by_agent["memora"]["transition"] == "unchanged_pass"
    assert by_agent["memora"]["health_class_changed"] is True
    assert by_agent["memora"]["baseline_health_class"] == "slow"
    assert by_agent["memora"]["current_health_class"] == "healthy"
    assert evidence["baseline_compare"]["summary"]["recoveries"] == 1
    assert evidence["baseline_compare"]["summary"]["health_class_changes"] == 2


def test_baseline_added_removed_agents(monkeypatch, stub, tmp_path):
    path = write_baseline(tmp_path, [
        baseline_record("memora", True),
        baseline_record("forge", True),
    ])
    code, evidence = run_probe(
        monkeypatch, stub.url,
        ["--agents", "memora,vyralx", "--baseline", path],
    )
    assert code == 0
    by_agent = {t["agent"]: t for t in evidence["baseline_compare"]["transitions"]}
    assert by_agent["vyralx"]["transition"] == "added"
    assert by_agent["forge"]["transition"] == "removed"
    assert by_agent["forge"]["baseline_pass"] is True
    summary = evidence["baseline_compare"]["summary"]
    assert summary["added"] == 1 and summary["removed"] == 1
    assert summary["compared"] == 1


def test_malformed_baseline_exits_2_no_partial_compare(monkeypatch, stub, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    code, out, err = run_probe_capture(
        monkeypatch, stub.url, ["--agents", "memora", "--baseline", str(bad)]
    )
    assert code == 2
    assert "baseline" in err.lower()
    evidence = json.loads(out)
    assert "baseline_compare" not in evidence
    # The probe itself still ran and is reported.
    assert evidence["agents"][0]["agent"] == "memora"
    assert evidence["agents"][0]["pass"] is True


def test_missing_baseline_exits_2(monkeypatch, stub, tmp_path):
    code, out, err = run_probe_capture(
        monkeypatch, stub.url,
        ["--agents", "memora", "--baseline", str(tmp_path / "nope.json")],
    )
    assert code == 2
    assert "baseline" in err.lower()
    assert "baseline_compare" not in json.loads(out)


def test_no_baseline_no_compare_key(monkeypatch, stub):
    code, evidence = run_probe(monkeypatch, stub.url, ["--agents", "memora"])
    assert code == 0
    assert "baseline_compare" not in evidence


def test_markdown_baseline_compare_section(monkeypatch, stub, tmp_path):
    stub.fail_ping = {"stratex"}
    path = write_baseline(tmp_path, [
        baseline_record("memora", True),
        baseline_record("stratex", True, health_class="slow"),
        baseline_record("forge", False, health_class="degraded"),
    ])
    code, out, _err = run_probe_capture(
        monkeypatch, stub.url,
        ["--agents", "memora,stratex", "--baseline", path, "--format", "md"],
    )
    assert code == 1
    assert "## Baseline compare" in out
    assert "regressions 1" in out
    stratex_rows = [line for line in out.splitlines()
                    if "stratex" in line and "regression" in line]
    assert stratex_rows and any("slow" in line for line in stratex_rows)
    forge_rows = [line for line in out.splitlines()
                  if "forge" in line and "removed" in line]
    assert forge_rows
    with pytest.raises(json.JSONDecodeError):
        json.loads(out)
