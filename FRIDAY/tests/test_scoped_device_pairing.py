"""Scoped device pairing contract tests; no local device, shell, browser or provider."""
from __future__ import annotations

from datetime import datetime, timezone
import unittest

from fastapi import FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

from friday.remote.device_pairing import (
    DevicePairingAuthority, DevicePairingDenied, build_device_pairing_router,
)

NOW = 1_800_000_000
DEVICE = "fedora-laptop"
OWNER = "synthetic-owner-only"


def resolver(host):
    return ["8.8.8.8", "2606:4700:4700::1111"]


def authority():
    return DevicePairingAuthority(resolve_addresses=resolver)


def issue(registry, device=DEVICE, caps=None, apps=None, now=NOW):
    return registry.issue(device, caps if caps is not None else ["freefall_status", "open_url", "open_app"],
                          apps if apps is not None else ["calculator", "browser"], owner_authenticated=True, now=now)


def hello(device=DEVICE, caps=None, apps=None):
    return {"type":"hello", "protocol":"friday-device-v1", "device_id":device,
            "capabilities":caps if caps is not None else ["freefall_status","open_url","open_app"],
            "app_ids":apps if apps is not None else ["calculator"]}


def connected(registry):
    code = issue(registry)
    token = registry.redeem(DEVICE, code["pairing_code"], now=NOW)["device_token"]
    return registry.connect(DEVICE, token, hello(), now=NOW)


class TestScopedPairing(unittest.TestCase):
    def test_issue_requires_owner_and_strict_subset(self):
        registry = authority()
        with self.assertRaises(DevicePairingDenied):
            registry.issue(DEVICE, ["freefall_status"], [], owner_authenticated=False, now=NOW)
        for caps, apps in [(["run_shell"], []), (["screenshot_data"], []), (["read_file"], []),
                           (["click"], []), (["open_app"], []), (["open_app"], ["/usr/bin/sh"]),
                           (["freefall_status"], ["calculator"]), ([], []), (["open_url","open_url"], [])]:
            with self.subTest(caps=caps,apps=apps), self.assertRaises(DevicePairingDenied):
                issue(registry, caps=caps, apps=apps)
        with self.assertRaises(DevicePairingDenied):
            issue(DevicePairingAuthority(), caps=["open_url"], apps=[])
        code = issue(registry, caps=["freefall_status"], apps=[])
        self.assertTrue(code["pairing_code"].startswith("fdp1."))
        self.assertEqual(code["expires_at"], NOW+300)

    def test_pairing_code_cross_device_expiry_and_single_use(self):
        registry = authority()
        code = issue(registry)
        with self.assertRaises(DevicePairingDenied):
            registry.redeem("other-device", code["pairing_code"], now=NOW)
        pair = registry.redeem(DEVICE, code["pairing_code"], now=NOW)
        self.assertTrue(pair["device_token"].startswith("fdt1."))
        self.assertEqual(pair["expires_at"], NOW+1800)
        with self.assertRaises(DevicePairingDenied):
            registry.redeem(DEVICE, code["pairing_code"], now=NOW)
        with self.assertRaises(DevicePairingDenied):
            issue(registry)
        stale = issue(registry, device="other-device")
        with self.assertRaises(DevicePairingDenied):
            registry.redeem("other-device", stale["pairing_code"], now=NOW+300)
        devices = registry.status(owner_authenticated=True, now=NOW)
        self.assertNotIn("token", repr(devices))
        self.assertFalse(devices[0]["online_verified"])
        self.assertFalse(devices[0]["session_bound"])

    def test_exact_hello_intersection_and_token_one_connection_only(self):
        registry = authority()
        code = issue(registry)
        token = registry.redeem(DEVICE, code["pairing_code"], now=NOW)["device_token"]
        for bad in [None, {}, hello(device="other-device"), hello(caps=["run_shell"]), hello(apps=["/bin/sh"])]:
            with self.subTest(hello=bad), self.assertRaises(DevicePairingDenied):
                registry.connect(DEVICE, token, bad, now=NOW)
        binding = registry.connect(DEVICE, token, hello(), now=NOW)
        self.assertEqual(binding.app_ids, frozenset({"calculator"}))
        self.assertEqual(registry.welcome(binding, now=NOW)["session_expires_at"], NOW+1800)
        with self.assertRaises(DevicePairingDenied):
            registry.connect(DEVICE, token, hello(), now=NOW)
        self.assertTrue(registry.disconnect(binding))
        with self.assertRaises(DevicePairingDenied):
            registry.connect(DEVICE, token, hello(), now=NOW)

    def test_missing_local_app_availability_removes_app_scope(self):
        registry = authority()
        code = issue(registry)
        token = registry.redeem(DEVICE, code["pairing_code"], now=NOW)["device_token"]
        with self.assertRaises(DevicePairingDenied):
            registry.connect(DEVICE, token, hello(caps=[], apps=[]), now=NOW)
        binding = registry.connect(DEVICE, token, hello(apps=["unapproved"]), now=NOW)
        self.assertNotIn("open_app", binding.capabilities)
        self.assertEqual(binding.app_ids, frozenset())

    def test_explicit_operation_authorization_and_exact_immutable_typed_arguments(self):
        registry = authority()
        binding = connected(registry)
        with self.assertRaises(DevicePairingDenied):
            registry.issue_operation_grant(binding, "open_app", {"app_id":"calculator"},
                                           owner_operation_authorized=False, now=NOW)
        for command, args in [("run_shell", {"command":"x"}), ("read_file", {"path":"secret"}),
                              ("screenshot_data", {}), ("open_app", {"application":"/bin/sh"}),
                              ("open_app", {"app_id":"browser"}), ("freefall_status", {"screen":True}),
                              ("open_url", {"url":"file:///etc/passwd"}), ("open_url", {"url":"https://user:pass@example.com"})]:
            with self.subTest(command=command,args=args), self.assertRaises(DevicePairingDenied):
                registry.issue_operation_grant(binding, command, args, owner_operation_authorized=True, now=NOW)
        grant = registry.issue_operation_grant(binding, "open_app", {"app_id":"calculator"},
                                               owner_operation_authorized=True, now=NOW)
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding, grant, "open_url", {"url":"https://example.com"}, now=NOW)
        authorized = registry.consume_operation_grant(binding, grant, "open_app", {"app_id":"calculator"}, now=NOW)
        frame = authorized.frame()
        self.assertEqual(frame["protocol"], "friday-device-v1")
        self.assertEqual(frame["args"], {"app_id":"calculator"})
        frame["args"]["app_id"] = "browser"
        self.assertEqual(authorized.frame()["args"], {"app_id":"calculator"})
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding, grant, "open_app", {"app_id":"calculator"}, now=NOW)

    def test_url_literal_local_and_dns_rebinding_denied(self):
        answers = ["8.8.8.8"]
        registry = DevicePairingAuthority(resolve_addresses=lambda host: list(answers))
        binding = connected(registry)
        for url in ["http://localhost", "https://127.0.0.1", "https://[::1]", "http://127.1",
                    "https://10.0.0.1", "https://example.local", "https://example.com:8080", "https://example.com\\evil",
                    "https://224.0.0.1", "https://192.168.1.1"]:
            with self.subTest(url=url), self.assertRaises(DevicePairingDenied):
                registry.issue_operation_grant(binding, "open_url", {"url":url}, owner_operation_authorized=True, now=NOW)
        grant = registry.issue_operation_grant(binding, "open_url", {"url":"https://example.com/search?q=fixture"},
                                               owner_operation_authorized=True, now=NOW)
        answers[:] = ["8.8.8.8", "127.0.0.1"]
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding, grant, "open_url", {"url":"https://example.com/search?q=fixture"}, now=NOW)
        answers[:] = ["8.8.8.8"]
        frame = registry.consume_operation_grant(binding, grant, "open_url", {"url":"https://example.com/search?q=fixture"}, now=NOW).frame()
        self.assertEqual(frame["args"]["url"], "https://example.com/search?q=fixture")

    def test_expiry_and_revocation_invalidate_existing_binding_and_grants(self):
        registry = authority()
        binding = connected(registry)
        grant = registry.issue_operation_grant(binding, "freefall_status", {}, owner_operation_authorized=True, now=NOW)
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding, grant, "freefall_status", {}, now=NOW+30)
        new_grant = registry.issue_operation_grant(binding, "freefall_status", {}, owner_operation_authorized=True, now=NOW)
        with self.assertRaises(DevicePairingDenied):
            registry.revoke(DEVICE, owner_authenticated=False)
        self.assertTrue(registry.revoke(DEVICE, owner_authenticated=True))
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding, new_grant, "freefall_status", {}, now=NOW)
        self.assertEqual(registry.status(owner_authenticated=True, now=NOW), [])

    def test_ack_requires_exact_pending_device_request_command_and_never_proves_effect(self):
        registry = authority()
        binding = connected(registry)
        grant = registry.issue_operation_grant(binding,"freefall_status",{},owner_operation_authorized=True,now=NOW)
        frame = registry.consume_operation_grant(binding,grant,"freefall_status",{},now=NOW).frame()
        at = datetime.fromtimestamp(NOW, timezone.utc).isoformat()
        receipt = {"type":"result","protocol":"friday-device-v1","device_id":DEVICE,"laptop_id":DEVICE,
                   "request_id":frame["request_id"],"command":"freefall_status","started_at":at,"finished_at":at,
                   "ok":True,"output":"fixture acknowledgement","error":None}
        for changed in [{"request_id":"0"*32},{"device_id":"other"},{"command":"open_app"},
                        {"attachment":"forged"}, {"ok":"true"}, {"output":"a"*16385}]:
            with self.subTest(changed=list(changed)), self.assertRaises(DevicePairingDenied):
                registry.accept_result(binding, {**receipt, **changed}, now=NOW)
        observed = registry.accept_result(binding, receipt, now=NOW)
        self.assertTrue(observed["acknowledged"])
        self.assertFalse(observed["effect_verified"])
        self.assertEqual(observed["evidence_class"], "laptop_client_ack")
        with self.assertRaises(DevicePairingDenied):
            registry.accept_result(binding, receipt, now=NOW)

    def test_real_http_pairing_router_has_no_command_route_and_requires_owner(self):
        registry = authority()
        app = FastAPI()
        async def require_explicit_owner(x_owner_key: str = Header(default="")):
            if x_owner_key != OWNER:
                raise HTTPException(401)
        app.include_router(build_device_pairing_router(registry, require_explicit_owner))
        client = TestClient(app)
        body = {"device_id":DEVICE,"capabilities":["freefall_status"],"app_ids":[]}
        self.assertEqual(client.post("/api/laptop/scoped/pairing-code", json=body).status_code,401)
        self.assertEqual(client.post("/api/laptop/scoped/pairing-code", json={**body,"owner_authenticated":True}).status_code,401)
        granted = client.post("/api/laptop/scoped/pairing-code", json=body, headers={"X-Owner-Key":OWNER})
        self.assertEqual(granted.status_code,200)
        self.assertIn("no-store",granted.headers["cache-control"])
        code = granted.json()["pairing_code"]
        self.assertEqual(client.post("/api/laptop/scoped/pair", json={"device_id":"other","pairing_code":code}).status_code,401)
        pair = client.post("/api/laptop/scoped/pair", json={"device_id":DEVICE,"pairing_code":code})
        self.assertEqual(pair.status_code,200)
        self.assertTrue(pair.json()["device_token"].startswith("fdt1."))
        self.assertEqual(client.post("/api/laptop/scoped/pair", json={"device_id":DEVICE,"pairing_code":code}).status_code,401)
        self.assertEqual(client.get("/api/laptop/scoped/devices").status_code,401)
        devices = client.get("/api/laptop/scoped/devices", headers={"X-Owner-Key":OWNER}).json()["devices"]
        self.assertFalse(devices[0]["online_verified"])
        self.assertNotIn("token",repr(devices))
        self.assertEqual(client.post("/api/laptop/scoped/" + DEVICE + "/command", json={"command":"run_shell"}).status_code,404)
        self.assertEqual(client.delete("/api/laptop/scoped/devices/"+DEVICE).status_code,401)
        self.assertTrue(client.delete("/api/laptop/scoped/devices/"+DEVICE, headers={"X-Owner-Key":OWNER}).json()["revoked"])

    def test_connection_expiry_and_forged_binding_fail_closed(self):
        import dataclasses
        registry = authority()
        binding = connected(registry)
        counterfeit = dataclasses.replace(binding)
        with self.assertRaises(DevicePairingDenied):
            registry.issue_operation_grant(counterfeit,"freefall_status",{},owner_operation_authorized=True,now=NOW)
        with self.assertRaises(DevicePairingDenied):
            registry.welcome(counterfeit,now=NOW)
        with self.assertRaises(DevicePairingDenied):
            registry.issue_operation_grant(binding,"freefall_status",{},owner_operation_authorized=True,now=NOW+1800)
        self.assertEqual(registry.status(owner_authenticated=True,now=NOW+1800),[])

    def test_revocation_during_dns_verification_prevents_new_command(self):
        registry = None
        revoke_during_resolution = False
        def check_host(host):
            if revoke_during_resolution:
                registry.revoke(DEVICE, owner_authenticated=True)
            return ["8.8.8.8"]
        registry = DevicePairingAuthority(resolve_addresses=check_host)
        binding = connected(registry)
        grant = registry.issue_operation_grant(binding,"open_url",{"url":"https://example.com"},
                                                owner_operation_authorized=True,now=NOW)
        revoke_during_resolution = True
        with self.assertRaises(DevicePairingDenied):
            registry.consume_operation_grant(binding,grant,"open_url",{"url":"https://example.com"},now=NOW)
        self.assertEqual(registry.status(owner_authenticated=True,now=NOW),[])


if __name__ == "__main__":
    unittest.main()
