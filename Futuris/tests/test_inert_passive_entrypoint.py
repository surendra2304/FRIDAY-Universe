"""Native inert-entrypoint checks. All environments use synthetic local fixtures."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

import httpx
import pytest

FUTURIS_ROOT = Path(__file__).resolve().parents[1]

RECEIPT = {
    "role": "passive",
    "authority": False,
    "storage_read_only": False,
    "storage_initialized": False,
    "providers_initialized": False,
    "background_tasks_started": False,
}


def isolated_env(home, **roles):
    return {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "PYTHONPATH": str(FUTURIS_ROOT),
        "PYTHONDONTWRITEBYTECODE": "1",
        **roles,
    }


def python_probe(tmp_path, code, **roles):
    return subprocess.run(
        [sys.executable, "-c", code],
        env=isolated_env(tmp_path, **roles), cwd=tmp_path,
        capture_output=True, text=True, timeout=10,
    )


def test_passive_import_has_no_business_or_storage_modules(tmp_path):
    probe = python_probe(tmp_path, """
import asyncio
import sys
from futuris.api.entrypoint import app, InertPassiveApp
assert isinstance(app, InertPassiveApp)
assert not any(
    name == prefix or name.startswith(prefix + ".")
    for name in sys.modules
    for prefix in ("futuris.api.app", "futuris.infra.config", "futuris.storage",
                   "futuris.infra.scheduler", "futuris.integrations",
                   "oracledb", "sqlalchemy")
)
async def check():
    sent = []
    async def receive():
        raise AssertionError("passive websocket must not accept or consume work")
    async def send(message):
        sent.append(message)
    await app({"type": "websocket", "path": "/fixture"}, receive, send)
    assert sent == [{"type": "websocket.close", "code": 1013}]
asyncio.run(check())
""", FUTURIS_BACKGROUND_ROLE="passive")
    assert probe.returncode == 0, probe.stderr


def test_native_passive_server_lifecycle_and_all_business_routes_blocked(tmp_path):
    sock = tmp_path / "f.sock"
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "futuris.api.entrypoint:app",
         "--uds", str(sock), "--lifespan", "on", "--log-level", "info"],
        cwd=tmp_path, env=isolated_env(tmp_path, FUTURIS_BACKGROUND_ROLE="passive"),
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    try:
        with httpx.Client(transport=httpx.HTTPTransport(uds=str(sock)), timeout=1.0,
                          base_url="http://fixture") as client:
            deadline = time.monotonic() + 12
            role = None
            while time.monotonic() < deadline and process.poll() is None:
                try:
                    role = client.get("/_background-role")
                    break
                except (httpx.ConnectError, httpx.ReadError, httpx.TimeoutException):
                    time.sleep(0.05)
            assert role is not None and role.status_code == 200
            assert role.json() == RECEIPT
            for method, path in [
                ("GET", "/health"), ("GET", "/ready"), ("GET", "/status"),
                ("GET", "/v1/friday/forecasts/latest"), ("GET", "/openapi.json"),
                ("POST", "/v1/friday/forecast"), ("POST", "/_background-role"),
                ("GET", "/"), ("OPTIONS", "/v1/friday/forecasts/latest"),
            ]:
                response = client.request(method, path)
                assert response.status_code == 503
                assert response.json() == {"error": "passive_background_role"}
    finally:
        if process.poll() is None:
            process.terminate()
        try:
            output, _ = process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            output, _ = process.communicate(timeout=5)
            pytest.fail("passive server did not shut down cleanly")
    assert process.returncode in (0, -signal.SIGTERM), output
    assert "Application startup complete" in output
    assert "Application shutdown complete" in output


@pytest.mark.parametrize("roles", [{}, {"FUTURIS_BACKGROUND_ROLE": "legacy"},
                                   {"BACKGROUND_ROLE": "legacy"}])
def test_default_and_explicit_legacy_delegate_same_application(tmp_path, roles):
    probe = python_probe(tmp_path, """
import sys, types
legacy = types.ModuleType("futuris.api.app")
legacy.app = object()
sys.modules[legacy.__name__] = legacy
from futuris.api.entrypoint import app
assert app is legacy.app
""", **roles)
    assert probe.returncode == 0, probe.stderr


@pytest.mark.parametrize("roles", [
    {"FUTURIS_BACKGROUND_ROLE": "active"},
    {"FUTURIS_BACKGROUND_ROLE": ""},
    {"FUTURIS_BACKGROUND_ROLE": "passive", "BACKGROUND_ROLE": "legacy"},
])
def test_unknown_or_conflicting_role_fails_before_legacy_import(tmp_path, roles):
    probe = python_probe(tmp_path, """
import sys, types
legacy = types.ModuleType("futuris.api.app")
legacy.app = object()
sys.modules[legacy.__name__] = legacy
from futuris.api.entrypoint import app
""", **roles)
    assert probe.returncode != 0
    assert ("Unsupported Futuris background role" in probe.stderr
            or "Conflicting Futuris background roles" in probe.stderr)


def test_local_dotenv_passive_and_explicit_environment_precedence(tmp_path):
    (tmp_path / ".env").write_text("FUTURIS_BACKGROUND_ROLE=passive\n")
    probe = python_probe(tmp_path, """
from futuris.api.entrypoint import app, InertPassiveApp
assert isinstance(app, InertPassiveApp)
""")
    assert probe.returncode == 0, probe.stderr
    (tmp_path / ".env").write_text("FUTURIS_BACKGROUND_ROLE=legacy\nBACKGROUND_ROLE=passive\n")
    conflict = python_probe(tmp_path, "from futuris.api.entrypoint import app")
    assert conflict.returncode != 0 and "Conflicting Futuris background roles" in conflict.stderr
    explicit = python_probe(tmp_path, """
from futuris.api.entrypoint import app, InertPassiveApp
assert isinstance(app, InertPassiveApp)
""", FUTURIS_BACKGROUND_ROLE="passive")
    assert explicit.returncode == 0, explicit.stderr
