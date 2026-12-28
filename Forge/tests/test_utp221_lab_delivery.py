"""UTP-221: lab completion vs scoped delivery."""

from app.verification.lab_delivery import LabDelivery


def test_failure_unverified_then_one_receipt_unpermitted_none():
    lab = LabDelivery("exp-1", allowed_scope="scope-a")
    failed = lab.deliver(scope="scope-a", consumer_ok=False)
    assert failed["experiment_status"] == "completed"
    assert failed["delivery_state"] == "unverified"
    assert failed["receipt"] is None
    ok = lab.deliver(scope="scope-a", consumer_ok=True)
    assert ok["delivered"] is True
    replay = lab.deliver(scope="scope-a", consumer_ok=True)
    assert replay["receipt"] == ok["receipt"]
    denied = lab.deliver(scope="scope-b", consumer_ok=True)
    assert denied["delivered"] is False
    assert denied["receipt"] is None


def test_m16_consumer_truthy():
    from app.verification.lab_delivery import LabDelivery
    assert LabDelivery("e",allowed_scope="s").deliver(scope="s",consumer_ok="false")["delivered"] is False


def test_m16_blank_scope_and_id_rejected():
    import pytest
    for kwargs in ({"experiment_id": " ", "allowed_scope": "s"},
                   {"experiment_id": "e", "allowed_scope": None},
                   {"experiment_id": "e", "allowed_scope": " "}):
        with pytest.raises(ValueError):
            LabDelivery(**kwargs)
    out = LabDelivery(" e ", allowed_scope=" s ").deliver(
        scope=" s ", consumer_ok=True)
    assert out["receipt"]["scope"] == "s"
    assert out["receipt"]["experiment_id"] == "e"


def test_m16_unpermitted_scope_no_receipt():
    lab = LabDelivery("exp-2", allowed_scope="scope-a")
    out = lab.deliver(scope="scope-b", consumer_ok=True)
    assert out["delivered"] is False and out["receipt"] is None
