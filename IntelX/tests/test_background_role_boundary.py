import httpx
import pytest
from fastapi import FastAPI
from pydantic import ValidationError
from intelx.app.background_role import PassiveRoleBoundary
from intelx.core.settings import Settings


@pytest.mark.asyncio
@pytest.mark.parametrize("role,expected", [("legacy", 200), ("passive", 503)])
async def test_boundary_blocks_every_business_route_in_passive_mode(role, expected):
    application = FastAPI()
    effects = []
    @application.get("/provider")
    @application.post("/task")
    async def work():
        effects.append("unexpected")
        return {"ok": True}
    application.add_middleware(PassiveRoleBoundary, role=role)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=application),
                                base_url="http://test") as client:
        assert (await client.get("/provider")).status_code == expected
        assert (await client.post("/task")).status_code == expected
        if role == "passive":
            assert not effects
            receipt = await client.get("/_background-role")
            assert receipt.json() == {"role": "passive", "authority": False,
                                      "storage_read_only": False}
        else:
            assert len(effects) == 2


def test_unknown_role_cannot_promote():
    with pytest.raises(ValidationError):
        Settings(BACKGROUND_ROLE="active")


@pytest.mark.asyncio
async def test_passive_standalone_commands_never_construct_worker_or_watch(monkeypatch):
    import argparse
    from unittest.mock import Mock
    from intelx.orchestration import worker
    from intelx.watches import run_once
    from intelx.core import settings
    monkeypatch.setattr(settings, "get_settings", lambda: Settings(BACKGROUND_ROLE="passive"))
    worker_factory, watch_factory = Mock(), Mock()
    monkeypatch.setattr(worker, "OrchestrationWorker", worker_factory)
    monkeypatch.setattr(run_once, "WatchService", watch_factory)
    await worker.main()
    assert await run_once._main(argparse.Namespace()) == 2
    worker_factory.assert_not_called()
    watch_factory.assert_not_called()


@pytest.mark.asyncio
async def test_legacy_watch_cli_still_runs_and_returns_result(monkeypatch):
    import argparse
    from unittest.mock import AsyncMock, Mock
    from intelx.watches import run_once
    from intelx.core import settings
    monkeypatch.setattr(settings, "get_settings", lambda: Settings(BACKGROUND_ROLE="legacy"))
    service = Mock()
    result = Mock()
    result.to_dict.return_value = {"fetched": 1}
    service.poll_once = AsyncMock(return_value=result)
    monkeypatch.setattr(run_once, "WatchService", lambda **_: service)
    args = argparse.Namespace(max_alerts_per_poll=None, baseline_max_age_hours=None,
                              state=None, outbox=None, domain=None, watch="ai_model_releases")
    assert await run_once._main(args) == 0
    service.poll_once.assert_awaited_once()


@pytest.mark.asyncio
async def test_legacy_worker_cli_still_starts(monkeypatch):
    from unittest.mock import AsyncMock, Mock
    from intelx.orchestration import worker
    from intelx.core import settings
    monkeypatch.setattr(settings, "get_settings", lambda: Settings(BACKGROUND_ROLE="legacy"))
    instance = Mock()
    instance.start = AsyncMock()
    monkeypatch.setattr(worker, "OrchestrationWorker", lambda: instance)
    monkeypatch.setattr(worker.signal, "signal", lambda *_: None)
    monkeypatch.setattr(worker, "setup_logging", lambda: None)
    await worker.main()
    instance.start.assert_awaited_once()
