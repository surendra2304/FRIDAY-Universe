"""Test isolation for the cached dependency probe.

/health and /ready serve a TTL-cached dependency verdict; tests that
monkeypatch the database/media checks must not inherit a verdict cached
by an earlier test.
"""
import pytest


@pytest.fixture(autouse=True)
def _reset_dependency_probe():
    try:
        from app import main

        main._DEPENDENCY_PROBE.reset()
    except Exception:
        pass
    yield
    try:
        from app import main

        main._DEPENDENCY_PROBE.reset()
    except Exception:
        pass
