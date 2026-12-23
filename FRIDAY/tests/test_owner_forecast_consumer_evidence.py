"""Synthetic owner reader contracts; no live service or provider calls."""
import asyncio
from copy import deepcopy
from types import SimpleNamespace

import httpx
import pytest

from friday.agent import owner_research_read as reader


def _payload():
    return {
        "status": "found",
        "selection": "latest_resolved_by_as_of",
        "prediction_is_not_authorization": True,
        "executable_commands": [],
        "forecast": {
            "data_status": "recorded", "status": "resolved",
            "forecast_id": "f-1", "as_of": "2025-01-01T00:00:00Z",
            "expires_at": "2025-01-02T00:00:00Z",
            "prediction": 12, "range_lower": 10, "range_upper": 14,
            "probability": 0.5,
        },
        "resolution": {
            "status": "recorded", "forecast_id": "f-1",
            "resolved_at": "2025-01-02T00:00:00Z", "observed_value": 15,
        },
        "evaluation": {
            "status": "recorded", "forecast_id": "f-1",
            "scored_at": "2025-01-03T00:00:00Z",
            "abs_error": 3, "interval_hit": False,
        },
    }


@pytest.mark.parametrize("section,field,value", [
    ("forecast", "prediction", float("nan")),
    ("forecast", "prediction", True),
    ("forecast", "prediction", 30),
    ("forecast", "probability", 2),
    ("forecast", "as_of", "2099-01-01T00:00:00Z"),
    ("forecast", "expires_at", "2024-12-31T00:00:00Z"),
    ("resolution", "resolved_at", "2099-01-01T00:00:00Z"),
    ("evaluation", "scored_at", "2025-01-01T00:00:00Z"),
    ("evaluation", "abs_error", 0),
    ("evaluation", "interval_hit", True),
    ("resolution", "observed_value", None),
    ("resolution", "observed_value", float("nan")),
    ("evaluation", "interval_hit", 0),
])
def test_recorded_data_cannot_contradict_displayed_evidence(monkeypatch, section, field, value):
    payload = _payload()
    payload[section][field] = value

    async def get(*args):
        return deepcopy(payload)

    monkeypatch.setattr(reader, "_get_json", get)
    with pytest.raises(reader.ReadError):
        asyncio.run(reader._futuris(None, "", {}, resolved_only=True))


@pytest.mark.parametrize("case,confirmed", [
    ("valid", True),
    ("contradictory score", False),
    ("event-only", True),
    ("unevaluated numeric", True),
])
def test_multi_peer_owner_read_preserves_independent_confirmation(monkeypatch, case, confirmed):
    payload = _payload()
    if case == "contradictory score":
        payload["evaluation"]["abs_error"] = 0
    elif case == "event-only":
        payload["resolution"]["observed_value"] = None
        payload["resolution"]["event_occurred"] = True
        payload["evaluation"] = {"status": "not_applicable"}
    elif case == "unevaluated numeric":
        payload["evaluation"] = {"status": "not_evaluated"}
    calls = []

    def transport(request):
        calls.append((request.method, request.url.path, request.url.params.get("resolved_only")))
        if request.url.path == "/v1/models":
            return httpx.Response(200, json={"object": "list", "data": [
                {"object": "model", "id": "synthetic"},
            ]})
        assert request.url.path == "/v1/friday/forecasts/latest"
        return httpx.Response(200, json=payload)

    monkeypatch.setattr(reader, "httpx", SimpleNamespace(
        AsyncClient=lambda **kw: httpx.AsyncClient(transport=httpx.MockTransport(transport), **kw),
        Timeout=httpx.Timeout,
    ))
    fleet = SimpleNamespace(
        futuris_url="https://synthetic.example", futuris_key="synthetic",
        inference_url="https://synthetic.example", inference_key="synthetic",
    )
    plan = {"peers": ["inference", "futuris"], "allowed": True, "futuris_resolved_only": True}
    out = asyncio.run(reader.reply_owner_research_plan(fleet, plan))
    meta = out["metadata"]
    assert meta["agent_results"]["inference"]["confirmed"] is True
    assert meta["agent_results"]["futuris"]["confirmed"] is confirmed
    assert meta["success"] is confirmed
    assert meta["partial_success"] is (not confirmed)
    assert meta["confirmed_read_count"] == 1 + int(confirmed)
    assert meta["automatic_retry"] is False
    assert sorted(calls) == sorted([
        ("GET", "/v1/models", None),
        ("GET", "/v1/friday/forecasts/latest", "true"),
    ])
    assert "Stored result unavailable" in out["reply"] if not confirmed else "Stored prediction only" in out["reply"]
