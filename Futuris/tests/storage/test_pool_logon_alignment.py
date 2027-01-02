"""Pool demand must never exceed Oracle logon-gate capacity."""

import os

from futuris.storage.oracle_logon_gate import aligned_pool_kwargs


def test_default_gate_clamps_pool_and_overflow(monkeypatch):
    monkeypatch.delenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", raising=False)
    assert aligned_pool_kwargs(5, 5) == {"pool_size": 2, "max_overflow": 0}
    assert aligned_pool_kwargs(1, 5) == {"pool_size": 1, "max_overflow": 1}
    assert aligned_pool_kwargs(10, 20) == {"pool_size": 2, "max_overflow": 0}


def test_invalid_and_nonpositive_inputs(monkeypatch):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", "abc")
    assert aligned_pool_kwargs(0, -3) == {"pool_size": 1, "max_overflow": 0}
    assert aligned_pool_kwargs("x", None) == {"pool_size": 1, "max_overflow": 0}


def test_larger_gate_allows_larger_pool(monkeypatch):
    monkeypatch.setenv("FRIDAY_ORACLE_LOGON_HOST_SLOTS", "6")
    assert aligned_pool_kwargs(5, 5) == {"pool_size": 5, "max_overflow": 1}
