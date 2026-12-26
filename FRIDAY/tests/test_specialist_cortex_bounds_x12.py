"""Regression (PR #4910 NEEDS): Cortex properties rows and
name/target strings bounded before first-five display."""
from __future__ import annotations

import pytest

from friday.agent import specialist_result_reads as readers


def _payload(rows):
    return {"evidence_scope": "registry_only",
            "registry_storage": "process_local",
            "owner_identity_verified": False,
            "website_ownership_verified": False,
            "live_health_verified": False,
            "total_properties": len(rows), "properties": rows}


def _row(i, **overrides):
    row = {"property_id": f"fixture-{i}", "name": f"Fixture {i}",
           "target_environment": "production",
           "registry_source": "registered"}
    row.update(overrides)
    return row


@pytest.mark.asyncio
@pytest.mark.parametrize("rows", [
    [_row(i) for i in range(501)],
    [_row(0, name="x" * 501)],
    [_row(0, target_environment="x" * 501)],
    [_row(i) for i in range(6)] + [_row(6, name="x" * 501)],
])
async def test_cortex_rows_and_strings_bounded(monkeypatch, rows):
    async def fake_get_json(client, base, path, headers):
        assert path == "/v1/friday/properties"
        return _payload(rows)

    monkeypatch.setattr(readers, "_get_json", fake_get_json)
    with pytest.raises(readers.ReadError):
        await readers._cortex(None, "https://cortex.test", {})


@pytest.mark.asyncio
async def test_cortex_bounded_payload_still_displays_first_five(monkeypatch):
    rows = [_row(i) for i in range(6)]

    async def fake_get_json(client, base, path, headers):
        return _payload(rows)

    monkeypatch.setattr(readers, "_get_json", fake_get_json)
    answer = await readers._cortex(None, "https://cortex.test", {})
    assert "returned 6 governed properties" in answer
    assert "fixture-4" in answer and "fixture-5" not in answer
