"""Startup schema/prewarm must not burst logons or block health."""

from __future__ import annotations

import pathlib

APP = pathlib.Path(__file__).resolve().parents[2] / "futuris" / "api" / "app.py"


def test_schema_and_prewarm_serialized():
    source = APP.read_text()
    assert "startup_pool_prewarm_skipped_schema_not_ready" in source
    assert "schema_task = asyncio.create_task(_verify_schema_and_log())" not in source
    # Prewarm happens only after schema_ready check.
    assert source.index("if not schema_ready") < source.index("warm = await warm_pool()")
