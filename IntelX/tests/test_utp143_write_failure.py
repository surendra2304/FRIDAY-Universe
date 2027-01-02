"""UTP-143: local write failure without false freshness."""

from intelx.agents.local_write import LocalWriteStore, TransientWriteError


def test_retry_success_one_record_actual_timestamp():
    store = LocalWriteStore(max_retries=3)
    times = iter([200.0])
    calls = []

    def flaky(item_id, payload):
        calls.append(item_id)
        if len(calls) == 1:
            raise TransientWriteError("disk busy")

    result = store.write("item-1", {"v": 1}, writer=flaky,
                         clock=lambda: next(times))
    assert result["status"] == "written"
    assert result["attempts"] == 2
    assert result["timestamp"] == 200.0  # actual successful attempt
    assert result["current"] is True and result["delivered"] is True
    assert store.count() == 1
    assert store.get("item-1")["timestamp"] == 200.0


def test_persistent_failure_typed_bounded_not_current():
    store = LocalWriteStore(max_retries=2)
    calls = []

    def always_fail(item_id, payload):
        calls.append(item_id)
        raise TransientWriteError("disk busy")

    result = store.write("item-2", {"v": 2}, writer=always_fail,
                         clock=lambda: 300.0)
    assert result["status"] == "failed"
    assert result["error_type"] == "persistent_write_failure"
    assert result["attempts"] == 2 and len(calls) == 2  # bounded
    assert result["current"] is False and result["delivered"] is False
    assert store.get("item-2") is None and store.count() == 0


def test_m16_bool_retries():
    from intelx.agents.local_write import LocalWriteStore
    try:
        LocalWriteStore(max_retries=True); assert False
    except ValueError:
        pass


def test_m16_canonical_id_clock_and_mutation():
    store = LocalWriteStore()
    payload = {"x": [1]}
    out = store.write(" item ", payload, writer=lambda i, p: None, clock=lambda: 1.0)
    payload["x"].append(2)
    assert out["item_id"] == "item"
    assert store.get("item")["payload"] == {"x": [1]}
    assert store.write(" ", {}, writer=lambda i, p: None, clock=lambda: 1)["current"] is False
    assert store.write("a", {}, writer=lambda i, p: None, clock=lambda: float("nan"))["current"] is False


def test_m16_non_transient_failure_not_current():
    store = LocalWriteStore(max_retries=3)
    def boom(item_id, payload):
        raise RuntimeError("nope")
    result = store.write("item-3", {}, writer=boom, clock=lambda: 1.0)
    assert result["status"] == "failed" and result["current"] is False
    assert store.count() == 0


def test_m16_failed_never_fresh():
    store = LocalWriteStore(max_retries=1)
    def fail(item_id, payload):
        raise TransientWriteError("disk busy")
    result = store.write("item-9", {}, writer=fail, clock=lambda: 9.0)
    assert result["current"] is False and store.count() == 0
