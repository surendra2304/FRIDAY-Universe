"""TASK-P22-152 — /{agent}/health proxy routes on the :10000 gateway.

Pins the cp2 fix: /forge/health (and every other known agent) answers
through FRIDAY's own :10000 server instead of 404, by proxying the
agent's own /health with its status + body passed through verbatim.
Contract locked here:
- known agent, upstream 200 -> 200 with the upstream body verbatim;
- known agent, upstream 503 -> 503 with the upstream body verbatim;
- unknown agent -> 404 JSON naming the known agents;
- probe timeout -> 504; unreachable peer -> 502 (honest, never synthesized);
- HEAD mirrors GET without a body (same as /health + /api/health);
- /api/health still answers FRIDAY's own capability report (route order:
  the /{agent}/health route must not shadow it);
- agent names are case-insensitive.

NOTE (standing order 5): this file is new, so the work PR adds it to the
contracts workflow file list in the same PR — wiring is owed at work-PR
time, on top of the rebase.
"""
from __future__ import annotations

import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

pytestmark = [pytest.mark.unit]

REPO = Path(__file__).resolve().parent.parent.parent  # friday-universe root
_CORE_SRC = REPO / "FRIDAY" / "apps" / "core" / "src"
for _p in (str(_CORE_SRC), str(REPO), str(REPO / "FRIDAY" / "src")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from friday.api import server as server_module  # noqa: E402
from friday.api.server import CANONICAL_INTERNAL_MESH_URLS, app  # noqa: E402


class _FakeResponse:
    def __init__(
        self,
        status_code: int,
        content: bytes,
        content_type: str = "application/json",
    ) -> None:
        self.status_code = status_code
        self.content = content
        self.headers = {"content-type": content_type}


class _FakeClient:
    """Stands in for the fleet httpx client; records the proxied URL."""

    def __init__(self, response=None, error=None) -> None:
        self._response = response
        self._error = error
        self.calls: list[tuple[str, str, object]] = []

    async def get(self, url, timeout=None):
        self.calls.append(("GET", url, timeout))
        if self._error is not None:
            raise self._error
        return self._response

    async def head(self, url, timeout=None):
        self.calls.append(("HEAD", url, timeout))
        if self._error is not None:
            raise self._error
        return self._response


class _FakeFleetClient:
    def __init__(self, client: _FakeClient) -> None:
        self._client = client

    def get_shared_client(self):
        return self._client


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.delenv("FRIDAY_API_KEY", raising=False)
    monkeypatch.delenv("FRIDAY_UNIVERSE_API_KEY", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def _install_fake(monkeypatch: pytest.MonkeyPatch, fake: _FakeClient) -> _FakeClient:
    monkeypatch.setattr(server_module, "fleet_client", _FakeFleetClient(fake))
    return fake


class TestAgentHealthProxy:
    def test_forge_health_proxies_upstream_200_verbatim(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        body = b'{"status": "ok", "service": "forge", "version": "2.0.0"}'
        fake = _install_fake(
            monkeypatch, _FakeClient(_FakeResponse(200, body))
        )
        response = client.get("/forge/health")
        assert response.status_code == 200
        assert response.content == body
        assert response.json() == {
            "status": "ok",
            "service": "forge",
            "version": "2.0.0",
        }
        assert fake.calls == [
            ("GET", f"{CANONICAL_INTERNAL_MESH_URLS['forge']}/health", 10.0)
        ]

    def test_head_mirrors_get_without_body(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        fake = _install_fake(
            monkeypatch, _FakeClient(_FakeResponse(200, b'{"status": "ok"}'))
        )
        response = client.head("/forge/health")
        assert response.status_code == 200
        assert response.content == b""
        assert fake.calls == [
            ("HEAD", f"{CANONICAL_INTERNAL_MESH_URLS['forge']}/health", 10.0)
        ]

    def test_upstream_503_passes_through_verbatim(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        body = b'{"status": "degraded", "reason": "db down"}'
        _install_fake(monkeypatch, _FakeClient(_FakeResponse(503, body)))
        response = client.get("/memora/health")
        assert response.status_code == 503
        assert response.content == body
        assert response.json() == {"status": "degraded", "reason": "db down"}

    def test_unknown_agent_404_names_known_agents(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        fake = _install_fake(
            monkeypatch, _FakeClient(_FakeResponse(200, b"{}"))
        )
        response = client.get("/nope/health")
        assert response.status_code == 404
        assert "nope" in response.json()["detail"]
        assert "forge" in response.json()["detail"]
        assert fake.calls == []

    def test_probe_timeout_is_504(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_fake(
            monkeypatch,
            _FakeClient(error=httpx.TimeoutException("timed out")),
        )
        response = client.get("/forge/health")
        assert response.status_code == 504
        assert "timed out" in response.json()["detail"]

    def test_unreachable_peer_is_502(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _install_fake(
            monkeypatch,
            _FakeClient(error=httpx.ConnectError("connection refused")),
        )
        response = client.get("/forge/health")
        assert response.status_code == 502
        assert "unreachable" in response.json()["detail"]

    def test_agent_name_case_insensitive(
        self, client: TestClient, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        fake = _install_fake(
            monkeypatch, _FakeClient(_FakeResponse(200, b'{"status": "ok"}'))
        )
        response = client.get("/FORGE/health")
        assert response.status_code == 200
        assert fake.calls[0][1] == f"{CANONICAL_INTERNAL_MESH_URLS['forge']}/health"

    def test_api_health_still_fridays_own(self, client: TestClient) -> None:
        """Route-order guard: /{agent}/health must not shadow /api/health."""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "capabilities" in data
