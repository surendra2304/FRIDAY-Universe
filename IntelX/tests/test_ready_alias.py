from intelx.api.v1.health import router


def test_ready_alias_registered():
    paths = {getattr(r, "path", "") for r in router.routes}
    assert "/ready" in paths
    assert "/readyz" in paths
