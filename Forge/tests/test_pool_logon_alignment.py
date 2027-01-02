"""Pool demand must never exceed Oracle logon-gate capacity."""

from app.memory.db import forge_pool_kwargs
from app.memory.oracle_logon_gate import aligned_pool_kwargs


def test_default_gate_clamps_forge_pool(monkeypatch):
    monkeypatch.delenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", raising=False)
    monkeypatch.delenv("FORGE_DB_POOL_SIZE", raising=False)
    monkeypatch.delenv("FORGE_DB_MAX_OVERFLOW", raising=False)
    kwargs = forge_pool_kwargs()
    assert kwargs["pool_size"] == 2
    assert kwargs["max_overflow"] == 0
    assert aligned_pool_kwargs(1, 5) == {"pool_size": 1, "max_overflow": 1}


def test_invalid_and_nonpositive_inputs(monkeypatch):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", "abc")
    monkeypatch.setenv("FORGE_DB_POOL_SIZE", "abc")
    monkeypatch.setenv("FORGE_DB_MAX_OVERFLOW", "inf")
    kwargs = forge_pool_kwargs()
    assert kwargs["pool_size"] == 2
    assert kwargs["max_overflow"] == 0
    assert aligned_pool_kwargs(0, -3) == {"pool_size": 1, "max_overflow": 0}


def test_larger_gate_allows_larger_pool(monkeypatch):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", "12")
    assert aligned_pool_kwargs(5, 5) == {"pool_size": 5, "max_overflow": 5}
