from intelx.db.engine import intelx_pool_kwargs


def test_default_pool_is_bounded():
    assert intelx_pool_kwargs() == {
        "pool_pre_ping": True,
        "pool_size": 5,
        "max_overflow": 5,
        "pool_recycle": 300,
    }
