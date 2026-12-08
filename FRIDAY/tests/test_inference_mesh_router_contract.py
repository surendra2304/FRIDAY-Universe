"""Wire contract for FRIDAY's internal Inference mesh client."""

import pytest

from friday.cognition.mesh import InferenceRouter


class _Response:
    def raise_for_status(self):
        pass

    def json(self):
        return {"ok": True}


class _AsyncClient:
    calls = []

    def __init__(self, *args, **kwargs):
        self.calls = []
        type(self).calls = self.calls

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    async def post(self, url, json=None, headers=None):
        self.calls.append({"url": url, "json": json, "headers": headers})
        return _Response()


@pytest.mark.asyncio
async def test_complete_uses_internal_openai_route(monkeypatch):
    import httpx

    monkeypatch.setattr(httpx, "AsyncClient", _AsyncClient)
    result = await InferenceRouter("http://10.0.0.121:8001", "key").complete(
        [{"role": "user", "content": "hello"}]
    )

    assert result == {"ok": True}
    call = _AsyncClient.calls[-1]
    assert call["url"] == "http://10.0.0.121:8001/v1/chat/completions"
    assert call["json"]["messages"] == [{"role": "user", "content": "hello"}]


@pytest.mark.asyncio
async def test_deliberate_uses_friday_ask_contract(monkeypatch):
    import httpx

    monkeypatch.setattr(httpx, "AsyncClient", _AsyncClient)
    result = await InferenceRouter("http://10.0.0.121:8001", "key").deliberate(
        "review this", mode="review", require_evidence=True, context={"task": "audit"}
    )

    assert result == {"ok": True}
    call = _AsyncClient.calls[-1]
    assert call["url"] == "http://10.0.0.121:8001/v1/friday/ask"
    assert call["json"] == {
        "question": "review this",
        "context_data": {"requested_mode": "review", "task": "audit"},
        "max_latency": 60.0,
        "require_evidence": True,
        "caller_id": "friday_mesh",
        "fast_lane": False,
    }
