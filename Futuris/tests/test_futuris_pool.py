import os

from futuris.storage.db import _bounded_env_int, engine_kwargs, is_transient_connect_error


def test_default_pool_is_bounded():
    assert engine_kwargs["pool_size"] == 5
    assert engine_kwargs["max_overflow"] == 5
    assert engine_kwargs["pool_recycle"] == 300
    assert engine_kwargs["pool_pre_ping"] is True


def test_dpy_4011_is_transient():
    assert is_transient_connect_error(Exception("DPY-4011: database closed the connection"))


def test_env_validation_bounded(monkeypatch):
    for raw, expected in [("abc", 5), ("", 5), ("0", 1), ("-1", 1),
                          ("100000", 20), ("7", 7)]:
        monkeypatch.setenv("X_POOL", raw)
        assert _bounded_env_int("X_POOL", 5, 1, 20) == expected
    monkeypatch.setenv("X_OVER", "-1")
    assert _bounded_env_int("X_OVER", 5, 0, 20) == 0
    monkeypatch.setenv("X_REC", "0")
    assert _bounded_env_int("X_REC", 300, 30, 3600) == 30
