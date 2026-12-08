"""FRIDAY sends forecast work through Futuris' real, authenticated API."""
from __future__ import annotations

import sys
from pathlib import Path

CORE_SRC = Path(__file__).resolve().parents[1] / "apps" / "core" / "src"
if str(CORE_SRC) not in sys.path:
    sys.path.insert(0, str(CORE_SRC))

from friday_core.universe_dispatch_bus import (  # noqa: E402
    AgentDispatchConfig,
    TaskEnvelope,
    UniverseDispatchBus,
)


def test_futuris_forecast_uses_authenticated_persisting_forecast_api():
    config = AgentDispatchConfig(
        agent_name="Futuris",
        base_url="https://futuris.example",
        api_key="configured-test-key",
        action_path="/v1/task/execute",
    )
    envelope = TaskEnvelope(
        task_id="task_forecast_123",
        agent="Futuris",
        action="forecast",
        payload={"target": "friday:fleet:forecast_demand_24h", "horizon": "24h"},
    )

    bus = UniverseDispatchBus()
    assert bus._build_action_url(config, envelope.action) == (
        "https://futuris.example/v1/forecasts"
    )
    assert bus._request_payload(envelope, config) == envelope.payload
    assert bus._headers(config) == {"x-api-key": "configured-test-key"}


def test_futuris_status_keeps_generic_task_endpoint():
    config = AgentDispatchConfig(
        agent_name="Futuris",
        base_url="https://futuris.example",
        action_path="/v1/task/execute",
    )
    bus = UniverseDispatchBus()
    assert bus._build_action_url(config, "status") == (
        "https://futuris.example/v1/task/execute"
    )


def test_custom_futuris_action_path_is_respected():
    config = AgentDispatchConfig(
        agent_name="Futuris",
        base_url="https://futuris.example",
        action_path="/custom/task/route",
    )
    bus = UniverseDispatchBus()
    assert bus._build_action_url(config, "forecast") == (
        "https://futuris.example/custom/task/route"
    )
