import httpx
import pytest
from fastapi import FastAPI
from pydantic import ValidationError
from futuris.infra.background_role import PassiveRoleBoundary
from futuris.infra.config import Settings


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
