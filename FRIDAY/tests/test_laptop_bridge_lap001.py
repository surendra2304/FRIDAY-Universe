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
