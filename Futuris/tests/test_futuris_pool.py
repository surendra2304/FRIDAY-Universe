from futuris.storage.db import engine_kwargs, is_transient_connect_error


def test_default_pool_is_bounded():
    assert engine_kwargs["pool_size"] == 5
    assert engine_kwargs["max_overflow"] == 5
    assert engine_kwargs["pool_recycle"] == 300
    assert engine_kwargs["pool_pre_ping"] is True


def test_dpy_4011_is_transient():
    assert is_transient_connect_error(Exception("DPY-4011: database closed the connection"))
