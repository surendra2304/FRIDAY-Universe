"""TASK-LAP-001 — laptop bridge control surface.

Covers: client/server allowlist parity, the screenshot_data attachment
channel in the server registry (passthrough, oversize drop, wrong-command
drop), the new client command handlers (with fake input backends), and the
laptop_* agent tools (with a stub bridge registry).
"""

from __future__ import annotations

import asyncio
import base64
import importlib.util
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

# NOTE: friday.remote.__init__ re-exports the `laptop_bridge` singleton under
# the same name as the submodule, shadowing the attribute — import_module is
# the reliable way to get the module itself.
lb = importlib.import_module("friday.remote.laptop_bridge")

REPO_ROOT = Path(__file__).resolve().parents[2]
CLIENT_PATH = REPO_ROOT / "FRIDAY" / "scripts" / "laptop_bridge_client.py"


def _load_client():
    spec = importlib.util.spec_from_file_location("laptop_bridge_client_under_test", CLIENT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


client = _load_client()


# ---------------------------------------------------------------------------
# Allowlist parity
# ---------------------------------------------------------------------------


def test_allowlist_parity_between_client_and_server():
    assert set(client.ALLOWED_COMMANDS) == set(lb.ALLOWED_LAPTOP_COMMANDS)
    for new_command in ("open_app", "type_text", "click", "screenshot_data", "media_key", "media_status", "freefall_status"):
        assert new_command in lb.ALLOWED_LAPTOP_COMMANDS


# ---------------------------------------------------------------------------
# Server registry: attachment channel
# ---------------------------------------------------------------------------


class FakeWebSocket:
    def __init__(self) -> None:
        self.sent: list[dict] = []

    async def send_json(self, frame: dict) -> None:
        self.sent.append(frame)


async def _execute_with_result(bridge: lb.LaptopBridge, command: str, result_payload: dict):
    ws = FakeWebSocket()
    await bridge.register("lap-test", ws)
    task = asyncio.create_task(bridge.execute("lap-test", command, 5.0, {}))
    await asyncio.sleep(0.05)
    frame = ws.sent[-1]
    assert frame["type"] == "command"
    assert frame["command"] == command
    payload = {"request_id": frame["request_id"], "ok": True, "output": "{}", "error": None}
    payload.update(result_payload)
    assert await bridge.resolve_result("lap-test", payload)
    return await task


@pytest.mark.asyncio
async def test_screenshot_data_attachment_passes_through():
    bridge = lb.LaptopBridge()
    attachment = {
        "kind": "image",
        "format": "jpeg",
        "width": 1280,
        "height": 720,
        "base64": base64.b64encode(b"\xff\xd8\xff fake-jpeg").decode("ascii"),
    }
    evidence = await _execute_with_result(bridge, "screenshot_data", {"attachment": attachment})
    assert evidence["ok"] is True
    assert evidence["attachment"]["base64"] == attachment["base64"]
    assert evidence["attachment"]["width"] == 1280


@pytest.mark.asyncio
async def test_oversize_attachment_is_dropped_not_trusted():
    bridge = lb.LaptopBridge()
    attachment = {
        "kind": "image",
        "format": "jpeg",
        "base64": "A" * (lb.MAX_ATTACHMENT_BYTES + 1),
    }
    evidence = await _execute_with_result(bridge, "screenshot_data", {"attachment": attachment})
    assert evidence["ok"] is True
    assert "attachment" not in evidence


@pytest.mark.asyncio
async def test_attachment_on_other_commands_is_dropped():
    bridge = lb.LaptopBridge()
    attachment = {"kind": "image", "format": "jpeg", "base64": "AAAA"}
    evidence = await _execute_with_result(bridge, "system_info", {"attachment": attachment})
    assert "attachment" not in evidence


@pytest.mark.asyncio
async def test_new_commands_dispatch_and_unknown_still_refused():
    bridge = lb.LaptopBridge()
    evidence = await _execute_with_result(bridge, "open_app", {})
    assert evidence["command"] == "open_app"
    with pytest.raises(ValueError):
        await bridge.execute("lap-test", "definitely_not_a_command", 5.0, {})


# ---------------------------------------------------------------------------
# Client handlers
# ---------------------------------------------------------------------------


def test_client_screenshot_data_returns_real_jpeg_attachment(monkeypatch):
    from PIL import Image, ImageGrab

    source = Image.new("RGB", (1600, 900), color=(10, 20, 30))
    monkeypatch.setattr(ImageGrab, "grab", lambda: source)
    ok, output, error, attachment = client._cmd_screenshot_data({}, 5.0)
    assert ok, error
    assert attachment["kind"] == "image"
    assert attachment["format"] == "jpeg"
    assert attachment["width"] == 1280  # downscaled from 1600
    decoded = Image.open(io.BytesIO(base64.b64decode(attachment["base64"])))
    assert decoded.format == "JPEG"
    assert decoded.size == (1280, 720)
    summary = json.loads(output)
    assert summary["bytes"] > 0


def _fake_pyautogui(calls: list) -> SimpleNamespace:
    return SimpleNamespace(
        FAILSAFE=True,
        write=lambda text, interval=0.0: calls.append(("write", text)),
        click=lambda x, y, button, clicks: calls.append(("click", x, y, button, clicks)),
    )


def test_client_type_and_click_via_pyautogui(monkeypatch):
    calls: list = []
    monkeypatch.setitem(sys.modules, "pyautogui", _fake_pyautogui(calls))
    ok, _out, error = client._cmd_type_text({"text": "hello"}, 5.0)
    assert ok, error
    ok, _out, error = client._cmd_click({"x": 10, "y": 20, "button": "right"}, 5.0)
    assert ok, error
    assert calls == [("write", "hello"), ("click", 10, 20, "right", 1)]


def test_client_type_without_backend_is_an_honest_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "pyautogui", None)  # import raises ImportError
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    ok, _out, error = client._cmd_type_text({"text": "hello"}, 5.0)
    assert not ok
    assert "pyautogui" in error


def test_client_open_app_linux_path_lookup(monkeypatch):
    launched: list = []
    monkeypatch.setattr(shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(
        subprocess, "Popen", lambda argv, **kw: launched.append(argv)
    )
    ok, output, error = client._cmd_open_app({"app": "fakeapp"}, 5.0)
    assert ok, error
    assert launched == [["/usr/bin/fakeapp"]]
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    ok, _out, error = client._cmd_open_app({"app": "no-such-app"}, 5.0)
    assert not ok
    assert "not found" in error


def test_client_execute_command_carries_attachment():
    record = client._execute_command("lap-test", "req-1", "screenshot_data", {}, 5.0)
    # No display/Pillow guarantee in CI: either a real capture with an
    # attachment, or an honest failure record — never a malformed frame.
    assert record["request_id"] == "req-1"
    assert record["command"] == "screenshot_data"
    if record["ok"]:
        assert record["attachment"]["kind"] == "image"
    else:
        assert record["error"]


# ---------------------------------------------------------------------------
# Agent tools (stub bridge registry)
# ---------------------------------------------------------------------------


class StubBridge:
    def __init__(self, devices, evidence=None, raises=None) -> None:
        self._devices = devices
        self._evidence = evidence
        self._raises = raises
        self.calls: list = []

    async def list_devices(self):
        return self._devices

    async def execute(self, laptop_id, command, timeout, args=None):
        self.calls.append((laptop_id, command, args))
        if self._raises is not None:
            raise self._raises
        return self._evidence


def _online_device(laptop_id="lap-test"):
    return [{"laptop_id": laptop_id, "online": True, "connected_at": "t", "last_seen": "t", "pending_requests": 0}]


def test_tool_open_app_no_laptop_connected(monkeypatch):
    from friday.tools.builtin import laptop_control

    monkeypatch.setattr(laptop_control, "laptop_bridge", StubBridge([]))
    result = laptop_control.LaptopOpenAppTool().execute(application="notepad")
    assert result.is_error
    assert "No laptop is connected" in result.content


def test_tool_open_app_dispatches_to_the_one_online_laptop(monkeypatch):
    from friday.tools.builtin import laptop_control

    evidence = {"ok": True, "laptop_id": "lap-test", "command": "open_app", "output": "", "error": None}
    stub = StubBridge(_online_device(), evidence=evidence)
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    result = laptop_control.LaptopOpenAppTool().execute(application="notepad")
    assert not result.is_error
    assert stub.calls == [("lap-test", "open_app", {"app": "notepad"})]


def test_tool_screenshot_saves_attachment_and_ocr(monkeypatch, tmp_path):
    from friday.tools.builtin import laptop_control
    from friday.tools.builtin import screen_ocr

    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (64, 32), color=(200, 200, 200)).save(buffer, format="JPEG")
    raw = buffer.getvalue()
    evidence = {
        "ok": True,
        "laptop_id": "lap-test",
        "command": "screenshot_data",
        "output": "{}",
        "error": None,
        "attachment": {
            "kind": "image",
            "format": "jpeg",
            "width": 1280,
            "height": 720,
            "base64": base64.b64encode(raw).decode("ascii"),
        },
    }
    stub = StubBridge(_online_device(), evidence=evidence)
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    monkeypatch.setenv("FRIDAY_LAPTOP_SCREEN_DIR", str(tmp_path))
    monkeypatch.setattr(screen_ocr, "_run_ocr", lambda image: [("hello", (0, 0, 1, 1)), ("screen", (0, 0, 1, 1))])
    result = laptop_control.LaptopScreenshotTool().execute()
    assert not result.is_error
    saved = Path(result.metadata["image_path"])
    assert saved.read_bytes() == raw
    assert "hello screen" in result.content


def test_tool_run_command_surfaces_shell_gate_refusal(monkeypatch):
    from friday.tools.builtin import laptop_control

    stub = StubBridge(
        _online_device(),
        raises=ValueError("run_shell is disabled; set FRIDAY_LAPTOP_ALLOW_SHELL=true on the FRIDAY host and on the laptop before using it."),
    )
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    result = laptop_control.LaptopRunCommandTool().execute(command="echo hi")
    assert result.is_error
    assert "run_shell is disabled" in result.content


def test_tools_are_registered_in_the_default_registry():
    from friday.tools.builtin import (
        LaptopClickTool,
        LaptopFreefallStatusTool,
        LaptopListDevicesTool,
        LaptopOpenAppTool,
        LaptopOpenUrlTool,
        LaptopSearchWebTool,
        LaptopRunCommandTool,
        LaptopScreenshotTool,
        LaptopTypeTextTool,
    )

    names = {
        LaptopListDevicesTool().name,
        LaptopOpenAppTool().name,
        LaptopOpenUrlTool().name,
        LaptopSearchWebTool().name,
        LaptopScreenshotTool().name,
        LaptopTypeTextTool().name,
        LaptopClickTool().name,
        LaptopFreefallStatusTool().name,
        LaptopRunCommandTool().name,
    }
    assert names == {
        "laptop_list_devices",
        "laptop_open_app",
        "laptop_open_url",
        "laptop_search_web",
        "laptop_screenshot",
        "laptop_type_text",
        "laptop_click",
        "laptop_freefall_status",
        "laptop_run_command",
    }
    # Schemas must survive the Gemini strictness audit (no empty enum values).
    for tool_cls in (
        LaptopListDevicesTool,
        LaptopFreefallStatusTool,
        LaptopOpenAppTool,
        LaptopOpenUrlTool,
        LaptopSearchWebTool,
        LaptopScreenshotTool,
        LaptopTypeTextTool,
        LaptopClickTool,
        LaptopRunCommandTool,
    ):
        schema = tool_cls().to_openai_schema()
        assert schema["function"]["name"].startswith("laptop_")


@pytest.mark.asyncio
@pytest.mark.parametrize("payload", [
    {"ok": "false"}, {"ok": 1}, {"ok": True, "error": "no browser"},
    {"ok": True, "command": "open_app"}, {"ok": True, "laptop_id": "wrong"},
])
async def test_laptop_bridge_does_not_promote_malformed_action_receipt(payload):
    evidence = await _execute_with_result(lb.LaptopBridge(), "open_url", payload)
    assert evidence["ok"] is False
    assert evidence["error"]


@pytest.mark.parametrize("target", [
    "javascript:alert(1)", "file:///tmp/file", "https://user:pass@example.com/",
    "https://example.com/\nabc", "https://example.com\\evil", "https://example.com:99999/",
])
def test_laptop_url_rejects_untrusted_target_before_dispatch(monkeypatch, target):
    from friday.tools.builtin import laptop_control

    stub = StubBridge(_online_device())
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    assert laptop_control.LaptopOpenUrlTool().execute(url=target).is_error
    assert stub.calls == []


@pytest.mark.parametrize("search,accepted", [(False, True), (True, True), (False, False)])
def test_laptop_browser_roundtrip_uses_actual_client_handler(monkeypatch, search, accepted):
    from friday.tools.builtin import laptop_control
    from urllib.parse import parse_qs, urlsplit

    bridge = lb.LaptopBridge()
    opened = []

    def open_mock(url, new=2):
        opened.append(url)
        return accepted

    monkeypatch.setattr(client.webbrowser, "open", open_mock)

    class WS(FakeWebSocket):
        async def send_json(self, frame):
            await super().send_json(frame)
            ok, output, error = client._cmd_open_url(frame["args"], frame["timeout"])
            await bridge.resolve_result(frame["laptop_id"], {
                "request_id": frame["request_id"], "laptop_id": frame["laptop_id"],
                "command": frame["command"], "ok": ok, "output": output, "error": error,
            })

    ws = WS()
    asyncio.run(bridge.register("lap-test", ws))
    monkeypatch.setattr(laptop_control, "laptop_bridge", bridge)
    if search:
        result = laptop_control.LaptopSearchWebTool().execute(query="Python C++ & Fedora")
        assert parse_qs(urlsplit(opened[0]).query) == {"q": ["Python C++ & Fedora"]}
        assert "not been inspected" in result.content
    else:
        result = laptop_control.LaptopOpenUrlTool().execute(url="https://www.youtube.com/")
        assert opened == ["https://www.youtube.com/"]
        if accepted:
            assert "rendering is not verified" in result.content
    assert len(ws.sent) == 1
    assert result.is_error is not accepted
    if accepted:
        assert result.metadata["request_id"] == ws.sent[0]["request_id"]
        assert result.metadata["evidence_class"] == "laptop_client_ack"


@pytest.mark.parametrize("devices,expected", [
    ([], "disconnected"),
    (_online_device(), "single_connected"),
    (_online_device() + _online_device("lap-2"), "choose_device"),
])
def test_laptop_device_discovery_reports_honest_capabilities(monkeypatch, devices, expected):
    from friday.tools.builtin import laptop_control

    stub = StubBridge(devices)
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    result = laptop_control.LaptopListDevicesTool().execute()
    record = json.JSONDecoder().raw_decode(result.content)[0]
    assert record["bridge_state"] == expected
    assert record["effect_verified"] is False
    names = {item["tool"] for item in record["registered_local_actions"]}
    assert {"laptop_open_url", "laptop_search_web", "laptop_open_app"} <= names
    assert stub.calls == []


def test_laptop_search_refuses_empty_or_disconnected_without_action(monkeypatch):
    from friday.tools.builtin import laptop_control

    stub = StubBridge([])
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    tool = laptop_control.LaptopSearchWebTool()
    assert tool.execute(query=" ").is_error
    assert tool.execute(query="Python").is_error
    assert stub.calls == []


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Freefall v0.3.0 Linux AppImage adapter")
@pytest.mark.parametrize("mode,expected", [
    ("missing", "not_installed"), ("corrupt", "unverified_install"),
    ("binary_symlink", "unverified_install"), ("no_exec", "unverified_install"),
    ("no_socket", "no_session"), ("directory_perms", "control_unavailable"),
    ("offline", "no_session"), ("attached", "session_attached"),
    ("ambiguous", "session_ambiguous"), ("invalid", "control_unavailable"),
    ("oversized", "control_unavailable"), ("socket_symlink", "control_unavailable"),
    ("contradictory", "control_unavailable"), ("nonlist", "control_unavailable"),
])
def test_freefall_status_uses_only_verified_install_and_private_metadata_socket(
    tmp_path, monkeypatch, mode, expected
):
    import hashlib
    import socket
    import threading

    monkeypatch.setattr(client.Path, "home", staticmethod(lambda: tmp_path))
    synthetic = b"fixture-freefall"
    monkeypatch.setattr(client, "_FREEFALL_APPIMAGE_SHA256", hashlib.sha256(synthetic).hexdigest())
    binary = tmp_path / ".local/bin/freefall"
    binary.parent.mkdir(parents=True)
    if mode != "missing":
        binary.write_bytes(b"changed" if mode == "corrupt" else synthetic)
        binary.chmod(0o755)
    if mode == "binary_symlink":
        moved = binary.with_name("original")
        binary.rename(moved)
        binary.symlink_to(moved)
    if mode == "no_exec":
        binary.chmod(0o644)
    directory = tmp_path / ".freefall"
    responses = {
        "offline": b'{"offline":true}\n',
        "attached": b'{"value":[{"text":"SYNTHETIC_PRIVATE_MARKER","id":77}]}\n',
        "ambiguous": b'{"error":"connect only one app for MCP control"}\n',
        "invalid": b'not-json\n',
        "oversized": b"X" * 70000,
        "contradictory": b'{"offline":true,"value":[]}\n',
        "nonlist": b'{"value":true}\n',
    }
    if mode in responses or mode in {"directory_perms", "socket_symlink"}:
        directory.mkdir(mode=0o700)
    if mode == "directory_perms":
        directory.chmod(0o755)
    endpoint = directory / "control-8765.sock"
    server = worker = None
    requests = []
    if mode == "socket_symlink":
        endpoint.symlink_to(directory / "missing.sock")
    elif mode in responses:
        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(endpoint))
        server.listen(1)

        def serve():
            try:
                with server.accept()[0] as conn:
                    requests.append(conn.recv(256))
                    conn.sendall(responses[mode])
            except OSError:
                pass

        worker = threading.Thread(target=serve, daemon=True)
        worker.start()
    try:
        ok, result, error = client._cmd_freefall_status({}, 0.5)
        assert ok and error is None
        assert result["status"] == expected
        assert result["action_execution_verified"] is False
        assert result["private_session_verified"] is False
        assert "SYNTHETIC_PRIVATE_MARKER" not in json.dumps(result)
        if mode in responses:
            assert requests == [b'{"op":"tasks"}\n']
    finally:
        if server is not None:
            server.close()
        if worker is not None:
            worker.join(timeout=1)


def test_freefall_status_rejects_arbitrary_operations():
    ok, _, error = client._cmd_freefall_status({"op": "act"}, 1)
    assert not ok
    assert "no arguments" in error


def test_freefall_status_tool_redacts_and_does_not_claim_action(monkeypatch):
    from friday.tools.builtin import laptop_control

    receipt = {
        "ok": True, "laptop_id": "lap-test", "command": "freefall_status",
        "output": json.dumps({
            "status": "session_attached", "installed_verified": True,
            "session_attached": True, "private_session_verified": True,
            "action_execution_verified": True, "screen": "SYNTHETIC_PRIVATE_MARKER",
        }), "error": None,
    }
    stub = StubBridge(_online_device(), evidence=receipt)
    monkeypatch.setattr(laptop_control, "laptop_bridge", stub)
    result = laptop_control.LaptopFreefallStatusTool().execute()
    assert not result.is_error
    data = json.loads(result.content)
    assert data["session_attached"] is True
    assert data["action_execution_verified"] is False
    assert data["private_session_verified"] is False
    assert "SYNTHETIC_PRIVATE_MARKER" not in result.content
    assert stub.calls == [("lap-test", "freefall_status", {})]
    receipt["output"] = json.dumps({"status": "session_attached", "installed_verified": False,
                                    "session_attached": True})
    assert laptop_control.LaptopFreefallStatusTool().execute().is_error


def _scoped_welcome(policy, capabilities=None, app_ids=None, expiry=None):
    import time
    return {"type": "welcome", "protocol": "friday-device-v1", "device_id": policy.laptop_id,
            "capabilities": sorted(policy.capabilities) if capabilities is None else capabilities,
            "app_ids": sorted(policy.app_ids) if app_ids is None else app_ids,
            "session_expires_at": time.time() + 120 if expiry is None else expiry}


def _scoped_command(command, args, request_id="request-1", device_id="lap"):
    return {"type": "command", "protocol": "friday-device-v1", "device_id": device_id,
            "request_id": request_id, "command": command, "args": args}


@pytest.mark.parametrize("command", [
    "read_file", "list_files", "run_shell", "screenshot", "screenshot_data",
    "click", "type_text", "storage_repair", "pc_cleanup", "hotkey",
])
def test_scoped_local_policy_never_allows_sensitive_legacy_commands(command):
    policy = client.ScopedLaptopPolicy("lap", allow_browser=True, app_ids=("kcalc",))
    assert policy.accept_welcome(_scoped_welcome(policy))
    clean, error = policy.authorize(_scoped_command(command, {}))
    assert clean is None and error


def test_scoped_local_policy_default_and_replay_expiry():
    import time
    policy = client.ScopedLaptopPolicy("lap")
    assert policy.hello()["capabilities"] == ["freefall_status"]
    assert policy.hello()["app_ids"] == []
    assert policy.authorize(_scoped_command("freefall_status", {}))[0] is None
    assert not policy.accept_welcome(_scoped_welcome(policy, capabilities=["freefall_status", "run_shell"]))
    assert not policy.accept_welcome(_scoped_welcome(policy, expiry=time.time() - 1))
    assert policy.accept_welcome(_scoped_welcome(policy))
    assert policy.authorize(_scoped_command("freefall_status", {}, "allowed")) == ({}, None)
    assert policy.authorize(_scoped_command("freefall_status", {}, "allowed"))[0] is None
    assert policy.authorize(_scoped_command("freefall_status", {}, "wrong", "wrong-laptop"))[0] is None
    assert policy.authorize(_scoped_command("open_url", {"url": "https://example.com/"}, "web"))[0] is None
    policy.expires = time.monotonic() - 1
    assert policy.authorize(_scoped_command("freefall_status", {}, "expired"))[0] is None


@pytest.mark.parametrize("url", [
    "http://localhost/", "http://192.168.0.1/", "http://[::1]/", "http://224.0.0.1/",
    "file:///tmp/x", "https://a:b@example.com/", "https://example.com\\evil",
    "http://router.local/", "https://example.com/\nabc",
])
def test_scoped_public_browser_refuses_unsafe_target_before_dns(monkeypatch, url):
    def forbidden(*args, **kwargs):
        pytest.fail("Invalid target must not reach DNS")
    monkeypatch.setattr(client.socket, "getaddrinfo", forbidden)
    policy = client.ScopedLaptopPolicy("lap", allow_browser=True)
    assert policy.accept_welcome(_scoped_welcome(policy))
    assert policy.authorize(_scoped_command("open_url", {"url": url}))[0] is None


@pytest.mark.parametrize("ips,allowed", [
    (["8.8.8.8"], True),
    (["8.8.8.8", "127.0.0.1"], False),
    (["192.168.0.1"], False),
    ([], False),
])
def test_scoped_browser_requires_all_local_dns_addresses_public(monkeypatch, ips, allowed):
    def lookup(*args, **kwargs):
        return [(client.socket.AF_INET, client.socket.SOCK_STREAM, 6, "", (ip, 443)) for ip in ips]
    monkeypatch.setattr(client.socket, "getaddrinfo", lookup)
    policy = client.ScopedLaptopPolicy("lap", allow_browser=True)
    assert policy.accept_welcome(_scoped_welcome(policy))
    clean, error = policy.authorize(_scoped_command("open_url", {"url": "https://www.example.com/"}))
    assert (clean is not None) is allowed
    assert bool(error) is not allowed


def test_scoped_owner_app_requires_both_local_and_server_approval(monkeypatch):
    monkeypatch.setattr(client, "_scoped_app_path", lambda app: "/usr/bin/" + app)
    policy = client.ScopedLaptopPolicy("lap", app_ids=("kcalc", "firefox"))
    assert policy.accept_welcome(_scoped_welcome(policy, app_ids=["kcalc"]))
    assert policy.authorize(_scoped_command("open_app", {"app_id": "kcalc"}, "ok")) == (
        {"app": "/usr/bin/kcalc"}, None,
    )
    for request_id, args in [("not-granted", {"app_id": "firefox"}),
                             ("path", {"app_id": "/bin/bash"}),
                             ("extra", {"app_id": "kcalc", "args": ["arbitrary"]})]:
        assert policy.authorize(_scoped_command("open_app", args, request_id))[0] is None


def test_scoped_token_is_header_only_and_default_never_uses_legacy(monkeypatch):
    synthetic_token = "fdt1." + "A" * 43
    auth = []
    def connect(uri, additional_headers=None, **kwargs):
        auth.append((uri, additional_headers))
    monkeypatch.setattr(client.websockets, "connect", connect)
    uri = client._scoped_bridge_url("lap", None)
    client._connect(uri, "", None, device_token=synthetic_token)
    assert auth == [(uri, {"X-Friday-Device-Token": synthetic_token})]
    assert "?" not in uri
    with pytest.raises(ValueError):
        client._connect(uri, "synthetic-broad", None, device_token=synthetic_token)
    with pytest.raises(ValueError):
        client._scoped_bridge_url("lap", "wss://wrong.invalid/")
    monkeypatch.delenv("FRIDAY_DEVICE_TOKEN", raising=False)
    monkeypatch.delenv("FRIDAY_BRIDGE_URL", raising=False)
    monkeypatch.setenv("FRIDAY_API_KEY", "synthetic-broad-key")
    monkeypatch.setattr(client.sys, "stdin", SimpleNamespace(isatty=lambda: False))
    calls = []
    async def scoped_session(uri, api_key, laptop_id, control_token=None, **kwargs):
        calls.append((uri, api_key, control_token, kwargs["device_token"]))
    async def legacy(*args, **kwargs):
        pytest.fail("Must not fall back to legacy credentials")
    monkeypatch.setattr(client, "_run_session", scoped_session)
    monkeypatch.setattr(client, "_run_forever", legacy)
    assert client.main(["--laptop-id", "lap"]) == 2
    monkeypatch.setenv("FRIDAY_DEVICE_TOKEN", synthetic_token)
    assert client.main(["--laptop-id", "lap"]) == 0
    assert calls == [(uri, "", None, synthetic_token)]
    assert client.main(["--legacy-broad-control", "--laptop-id", "lap"]) == 2


@pytest.mark.asyncio
async def test_scoped_websocket_sends_hello_and_correlated_receipt(monkeypatch):
    policy = client.ScopedLaptopPolicy("lap")
    sent = []
    class FakeWS:
        async def __aenter__(self):
            return self
        async def __aexit__(self, *args):
            pass
        async def send(self, raw):
            sent.append(json.loads(raw))
        async def recv(self):
            return json.dumps(_scoped_welcome(policy))
        async def __aiter__(self):
            yield json.dumps(_scoped_command("freefall_status", {}, "receipt"))

    def connect(uri, api_key, control_token, *, device_token):
        assert not api_key and control_token is None and device_token == "fdt1." + "A" * 43
        return FakeWS()
    monkeypatch.setattr(client, "_connect", connect)
    def execute(laptop_id, request_id, command, args, timeout):
        assert command == "freefall_status" and args == {}
        return client._evidence_record(laptop_id, request_id, command, ok=True, output="fixture", error=None)
    monkeypatch.setattr(client, "_execute_command", execute)
    await client._run_session(client._scoped_bridge_url("lap", None), "", "lap",
                              scoped_policy=policy, device_token="fdt1." + "A" * 43)
    assert sent[0] == policy.hello()
    assert sent[1]["type"] == "result" and sent[1]["protocol"] == "friday-device-v1"
    assert sent[1]["device_id"] == "lap" and sent[1]["command"] == "freefall_status"
    assert sent[1]["request_id"] == "receipt" and sent[1]["ok"] is True
    assert "attachment" not in sent[1]
