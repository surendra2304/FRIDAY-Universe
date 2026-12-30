"""UTP-268: context fit before model choice."""

from app.providers.context_fit import select_model

SMALL = {"model_id": "fixture-small", "context_limit": 1000,
         "healthy": True}
LARGE = {"model_id": "fixture-large", "context_limit": 8000,
         "healthy": True}


def test_above_small_bound_selects_fitting_model():
    result = select_model([SMALL, LARGE], request_tokens=4000)
    assert result["status"] == "selected"
    assert result["model_id"] == "fixture-large"
    assert result["truncated"] is False


def test_fitting_unhealthy_capacity_unavailable_not_undersized():
    catalog = [SMALL, {**LARGE, "healthy": False}]
    result = select_model(catalog, request_tokens=4000)
    assert result["status"] == "capacity_unavailable"
    assert result["model_id"] is None
    assert result["fitting_unhealthy"] == ["fixture-large"]


def test_no_fitting_model_typed_no_fit_distinct():
    result = select_model([SMALL, LARGE], request_tokens=20000)
    assert result["status"] == "no_fit"
    assert result["model_id"] is None
    assert result["truncated"] is False


def test_recovery_selects_again():
    down = select_model([SMALL, {**LARGE, "healthy": False}],
                        request_tokens=4000)
    assert down["status"] == "capacity_unavailable"
    back = select_model([SMALL, LARGE], request_tokens=4000)
    assert back["status"] == "selected"
    assert back["model_id"] == "fixture-large"
