"""Exercise the OCI MCP gateway over its real HTTP handler with a fake SDK."""
import importlib.util
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

TOKEN = "synthetic-test-gateway-token-keep-private"
A = "ocid1.instance.oc1.ap-hyderabad-1.aaa"
B = "ocid1.instance.oc1.ap-hyderabad-1.bbb"
OUTSIDE = "ocid1.instance.oc1.ap-hyderabad-1.outside"


def _load_gateway(monkeypatch):
    monkeypatch.setenv("ORACLE_MCP_TOKEN", TOKEN)
    monkeypatch.delenv("OCI_MCP_REGION", raising=False)
    monkeypatch.delenv("OCI_MCP_ALLOWED_INSTANCE_IDS", raising=False)
    spec = importlib.util.spec_from_file_location(
        "oci_gateway_under_test", Path(__file__).resolve().parents[1] / "scripts/oracle_cloud_mcp.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Deny any attempt by the historical IMDS path to contact a real endpoint.
    monkeypatch.setattr(module.urllib.request, "urlopen",
                        lambda *args, **kwargs: (_ for _ in ()).throw(TimeoutError("fixture")))
    monkeypatch.setattr(module, "get_dokploy_key", lambda: "synthetic-dokploy-secret")
    return module


class FakeSocket:
    def __init__(self, request):
        self.request = io.BytesIO(request)
        self.response = bytearray()

    def makefile(self, *args):
        return self.request

    def sendall(self, data):
        self.response.extend(data)


def _request(module, tool="oci_list_instances", args=None, headers=None, path="/mcp", method="POST"):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": tool, "arguments": args or {}}}).encode()
    header = f"{method} {path} HTTP/1.0\r\nContent-Length: {len(body)}\r\n"
    for key, value in (headers or {}).items():
        header += f"{key}: {value}\r\n"
    socket = FakeSocket(header.encode() + b"\r\n" + body)
    module.GatewayHandler(socket, ("127.0.0.1", 1234), None)
    head, content = bytes(socket.response).split(b"\r\n\r\n", 1)
    return int(head.split(b" ")[1]), json.loads(content)


def _tool(module, name, args=None):
    status, payload = _request(module, name, args,
                               headers={"Authorization": f"Bearer {TOKEN}"})
    assert status == 200
    return json.loads(payload["result"]["content"][0]["text"])


class ProviderError(Exception):
    def __init__(self, status):
        self.status = status
        super().__init__("fixture provider error with private diagnostic")


def _sdk(monkeypatch, *, errors=None, wrong_id=False):
    calls = []
    errors = errors or {}

    class Compute:
        def __init__(self, config, **kwargs):
            calls.append(("client", config, kwargs))

        def get_instance(self, cid):
            calls.append(("get_instance", cid))
            if cid in errors:
                raise errors[cid]
            data = SimpleNamespace(
                id=OUTSIDE if wrong_id else cid, display_name="verified-fixture",
                shape="VM.Standard.A1.Flex", lifecycle_state="STOPPED" if cid == B else "RUNNING",
                shape_config=SimpleNamespace(ocpus=2.0, memory_in_gbs=12.0),
                availability_domain="fixture-ad", fault_domain="fixture-fd",
                time_created=datetime(2026, 1, 1, tzinfo=timezone.utc),
                metadata={"private": "never-return"},
            )
            return SimpleNamespace(status=200, data=data)

    def signer(**kwargs):
        calls.append(("principal", kwargs))
        return object()

    fake = SimpleNamespace(
        retry=SimpleNamespace(NoneRetryStrategy=object),
        auth=SimpleNamespace(signers=SimpleNamespace(InstancePrincipalsSecurityTokenSigner=signer)),
        core=SimpleNamespace(ComputeClient=Compute),
    )
    monkeypatch.setitem(sys.modules, "oci", fake)
    return calls


def _approve(monkeypatch, ids):
    monkeypatch.setenv("OCI_MCP_REGION", "ap-hyderabad-1")
    monkeypatch.setenv("OCI_MCP_ALLOWED_INSTANCE_IDS", ",".join(ids))


def test_auth_only_accepts_configured_bearer_or_api_key(monkeypatch):
    module = _load_gateway(monkeypatch)
    for headers in ({"Authorization": f"Bearer {TOKEN}"}, {"x-api-key": TOKEN}):
        status, _ = _request(module, headers=headers)
        assert status == 200
    denied = [
        ({}, "/mcp"),
        ({"Authorization": "Bearer " + "x" * 100}, "/mcp"),
        ({"x-api-key": "synthetic-dokploy-secret"}, "/mcp"),
        ({}, f"/mcp?token={TOKEN}"),
        ({"Authorization": "Basic " + TOKEN}, "/mcp"),
    ]
    for headers, path in denied:
        status, _ = _request(module, headers=headers, path=path)
        assert status == 401


def test_missing_scope_never_claims_active_or_calls_sdk(monkeypatch):
    module = _load_gateway(monkeypatch)
    calls = _sdk(monkeypatch)
    for tool in ("oci_check_auth", "oci_list_instances", "oci_get_instance_details"):
        row = _tool(module, tool)
        assert row["status"] == "not_configured"
        assert row["authentication"] == "UNVERIFIED"
    assert not calls


def test_allowlisted_provider_read_reflects_real_response_not_static_inventory(monkeypatch):
    module = _load_gateway(monkeypatch)
    calls = _sdk(monkeypatch)
    _approve(monkeypatch, [A, A, B])
    result = _tool(module, "oci_list_instances")
    assert result["status"] == "verified"
    assert result["scope"] == "approved_instance_ids_only"
    assert result["configured_count"] == result["verified_count"] == 2
    assert [r["lifecycleState"] for r in result["instances"]] == ["RUNNING", "STOPPED"]
    assert [c[1] for c in calls if c[0] == "get_instance"] == [A, B]
    assert len([c for c in calls if c[0] == "principal"]) == 1
    assert "arm_a1_allocation_status" not in result
    assert "never-return" not in json.dumps(result)
    auth = _tool(module, "oci_check_auth")
    assert auth["authentication"] == "VERIFIED_SCOPED_READ"
    assert auth["checked_instance_id"] == A


def test_details_rejects_outside_allowlist_before_provider_contact(monkeypatch):
    module = _load_gateway(monkeypatch)
    calls = _sdk(monkeypatch)
    _approve(monkeypatch, [A, B])
    for value in ("", OUTSIDE, "anything"):
        denied = _tool(module, "oci_get_instance_details", {"instance_id": value})
        assert denied["status"] == "invalid_scope"
    assert calls == []
    row = _tool(module, "oci_get_instance_details", {"instance_id": B})
    assert row["ocid"] == B and row["lifecycleState"] == "STOPPED"
    assert [c[1] for c in calls if c[0] == "get_instance"] == [B]


def test_provider_denial_and_partial_inventory_never_claim_all_healthy(monkeypatch):
    module = _load_gateway(monkeypatch)
    _sdk(monkeypatch, errors={B: ProviderError(403)})
    _approve(monkeypatch, [A, B])
    result = _tool(module, "oci_list_instances")
    assert result["status"] == "partial"
    assert result["verified_count"] == result["failed_count"] == 1
    assert result["failures"][0]["status"] == "access_denied_or_not_found"
    denied = _tool(module, "oci_get_instance_details", {"instance_id": B})
    assert denied["authentication"] == "UNVERIFIED"
    assert "private diagnostic" not in json.dumps(denied)
    _sdk(monkeypatch, errors={A: ProviderError(404)})
    _approve(monkeypatch, [A])
    assert _tool(module, "oci_check_auth")["status"] == "access_denied_or_not_found"


def test_mismatched_instance_and_sdk_unavailable_are_unverified(monkeypatch):
    module = _load_gateway(monkeypatch)
    _sdk(monkeypatch, wrong_id=True)
    _approve(monkeypatch, [A])
    assert _tool(module, "oci_get_instance_details")["status"] == "unavailable"
    monkeypatch.setitem(sys.modules, "oci", None)
    result = _tool(module, "oci_check_auth")
    assert result["status"] == "not_configured"
    assert result["authentication"] == "UNVERIFIED"


def test_public_gateway_health_is_liveness_not_provider_health(monkeypatch):
    module = _load_gateway(monkeypatch)
    status, result = _request(module, path="/health", method="GET")
    assert status == 200
    assert result["evidence_class"] == "gateway_process_liveness"
    assert result["external_provider_checked"] is False


def test_rejected_query_credential_is_not_logged(monkeypatch):
    module = _load_gateway(monkeypatch)
    messages = []
    monkeypatch.setattr(module.GatewayHandler, "log_message",
                        lambda self, fmt, *args: messages.append(fmt % args))
    status, _ = _request(module, path=f"/mcp?token={TOKEN}")
    assert status == 401
    assert messages and all(TOKEN not in m for m in messages)


def test_invalid_operator_scope_never_constructs_sdk_client(monkeypatch):
    module = _load_gateway(monkeypatch)
    calls = _sdk(monkeypatch)
    _approve(monkeypatch, [A, "bad-id"])
    assert _tool(module, "oci_list_instances")["status"] == "not_configured"
    _approve(monkeypatch, [f"ocid1.instance.oc1.region.fixture{i}" for i in range(11)])
    assert _tool(module, "oci_list_instances")["status"] == "not_configured"
    _approve(monkeypatch, [A])
    monkeypatch.setenv("OCI_MCP_REGION", "invalid/url")
    assert _tool(module, "oci_check_auth")["status"] == "not_configured"
    assert calls == []
