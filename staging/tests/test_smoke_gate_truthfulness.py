"""Staging smoke verdicts use read-only probe evidence, not a liveness shortcut."""

from contextlib import ExitStack, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, Mock, patch

smoke_path = Path(__file__).resolve().parents[1] / "smoke_gate.py"
spec = importlib.util.spec_from_file_location("smoke_gate_fixture", smoke_path)
assert spec is not None and spec.loader is not None
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class SmokeGateTruthfulness(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.run_dir = self.root / "run"
        self.agent = {
            "name": "Inference", "dir": "Inference", "port": 18701,
            "mem_cap_mb": 180, "health_path": "/health", "probe_path": "/v1/models",
            "argv": ["-m", "fixture"], "pythonpath": "Inference",
        }
        (self.root / "Inference").mkdir()
        for override in (
            patch.object(gate, "RUN_DIR", self.run_dir),
            patch.object(gate.fleet, "RUN_DIR", self.run_dir),
            patch.object(gate.fleet, "REPO_ROOT", self.root),
        ):
            override.start()
            self.addCleanup(override.stop)

    def run_gate(self, code, *, args=(), exempt=False, dummy="staging-dummy-test-key", leftover=False):
        agent = {**self.agent}
        if exempt:
            agent["staging_exempt"] = "fixture deliberately not booted"
        manifest = {"common_env": {"INFERENCE_API_KEY": dummy}, "agents": [agent]}
        proc = Mock(pid=120001, returncode=None)
        proc.poll.side_effect = lambda: proc.returncode

        def stop(_pid, _signal):
            proc.returncode = 0

        with ExitStack() as stack:
            stack.enter_context(redirect_stdout(io.StringIO()))
            stack.enter_context(patch.object(gate, "time", SimpleNamespace(
                time=gate.time.time, monotonic=gate.time.monotonic, strftime=gate.time.strftime,
                sleep=lambda _: None,
            )))
            stack.enter_context(patch.object(gate.sys, "argv", ["smoke_gate.py", *args]))
            stack.enter_context(patch.object(gate.fleet, "load_manifest", return_value=manifest))
            stack.enter_context(patch.object(gate.fleet, "resolve_python", return_value="fixture-python"))
            stack.enter_context(patch.object(gate, "port_in_use", side_effect=[False, leftover]))
            stack.enter_context(patch.object(gate.fleet, "enforce_caps_once"))
            stack.enter_context(patch.object(gate.fleet, "tree_rss_mb", return_value=51))
            stack.enter_context(patch.object(gate.fleet, "kill_tree", side_effect=stop))
            stack.enter_context(patch.object(gate, "wait_health", return_value=(200, 0.1)))
            spawned = stack.enter_context(patch.object(gate.fleet, "spawn_agent", return_value=proc))
            touched = stack.enter_context(patch.object(gate, "http_get", return_value=(code, 1.0)))
            exit_code = gate.main()
        path = self.run_dir / "smoke_report.json"
        return exit_code, json.loads(path.read_text()) if path.exists() else None, spawned.call_count, touched.call_count

    def test_auth_missing_and_redirect_do_not_pass_a_healthy_process(self):
        for code in (302, 401, 403, 404, 429, 503, None):
            with self.subTest(code=code):
                status, report, spawned, probes = self.run_gate(code)
                self.assertEqual((status, spawned, probes), (1, 1, 1))
                self.assertEqual(report["gate_result"], "FAIL")
                self.assertEqual(report["evidence_level"], "liveness_only")
                row = report["rows"][0]
                self.assertEqual((row["health"], row["probe_http_status"]), (200, code))
                self.assertEqual(row["evidence_level"], "liveness_only")
                self.assertFalse(row["workflow_verified"])

    def test_success_overwrites_previous_report_but_does_not_claim_workflow(self):
        self.run_gate(401)
        status, report, _, _ = self.run_gate(204)
        self.assertEqual(status, 0)
        self.assertEqual(report["gate_result"], "PASS")
        self.assertEqual(report["rows"][0]["probe_http_status"], 204)
        self.assertEqual(report["rows"][0]["evidence_level"], "read_only_smoke")
        self.assertFalse(report["workflow_verified"])

    def test_exempt_only_is_inconclusive_and_unknown_selector_does_not_start(self):
        status, report, spawned, probes = self.run_gate(200, exempt=True)
        self.assertEqual((status, spawned, probes), (2, 0, 0))
        self.assertEqual(report["gate_result"], "INCONCLUSIVE")
        self.assertEqual(report["evidence_level"], "none")
        self.assertEqual(report["rows"][0]["verdict"], "EXEMPT")
        status, _, spawned, probes = self.run_gate(200, args=("--only", "owned-unknown"))
        self.assertEqual((status, spawned, probes), (2, 0, 0))

    def test_probe_remains_on_loopback_and_never_follows_redirect(self):
        response = MagicMock(status=302)
        response.__enter__.return_value = response
        connection = MagicMock()
        connection.getresponse.return_value = response
        with patch.object(gate.http.client, "HTTPConnection", return_value=connection) as constructor:
            code, _ = gate.http_get("http://127.0.0.1:18701/stage?probe=1", {"X-API-Key": "staging-dummy-fixture"})
            self.assertEqual(code, 302)
            constructor.assert_called_once_with("127.0.0.1", 18701, timeout=10.0)
            connection.request.assert_called_once_with("GET", "/stage?probe=1", headers={"X-API-Key": "staging-dummy-fixture"})
            with self.assertRaises(ValueError):
                gate.http_get("https://outside.invalid/stage")
            self.assertEqual(constructor.call_count, 1)

    def test_child_does_not_inherit_environment_and_checkout_guard_prevents_spawn(self):
        manifest = {"common_env": {"INFERENCE_API_KEY": "staging-dummy-owned"}}
        with patch.dict(os.environ, {
            "PATH": "/usr/bin", "HOME": "/sample/private-home",
            "SECONDARY_PROVIDER_TOKEN": "fixture-must-not-cross",
            "ORACLE_CORE_ASYNC_URL": "fixture-must-not-cross",
            "HTTP_PROXY": "fixture-must-not-cross",
            "PYTHONPATH": "/sample/foreign-python",
        }, clear=True):
            env = gate.fleet.agent_env(manifest, self.agent)
        self.assertEqual(env["INFERENCE_API_KEY"], "staging-dummy-owned")
        for blocked in ("SECONDARY_PROVIDER_TOKEN", "ORACLE_CORE_ASYNC_URL", "HTTP_PROXY"):
            self.assertNotIn(blocked, env)
        self.assertNotIn("/sample/foreign-python", env["PYTHONPATH"])
        self.assertEqual(Path(env["HOME"]), self.run_dir / "home" / "Inference")
        (self.root / "Inference" / ".env").touch()
        status, _, spawned, probes = self.run_gate(200)
        self.assertEqual((status, spawned, probes), (2, 0, 0))

    def test_report_failure_is_not_success(self):
        with patch.object(gate, "write_report", return_value=False):
            status, _, _, _ = self.run_gate(200)
        self.assertEqual(status, 2)

    def test_leftover_listener_keeps_gate_inconclusive(self):
        status, report, _, _ = self.run_gate(204, leftover=True)
        self.assertEqual(status, 2)
        self.assertEqual(report["gate_result"], "INCONCLUSIVE")
        self.assertEqual(report["teardown"], "incomplete")
        self.assertEqual(report["ports_still_bound"], ["Inference:18701"])

    def test_real_looking_probe_key_refuses_before_spawn(self):
        status, _, spawned, probes = self.run_gate(200, dummy="fixture-without-dummy-prefix")
        self.assertEqual((status, spawned, probes), (2, 0, 0))
