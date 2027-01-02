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


def test_failed_rewrite_marks_prior_stale_and_clock_before_write():
    store = LocalWriteStore(max_retries=2)
    ok = store.write("item-1", {"v": 1}, writer=lambda i, p: None,
                     clock=lambda: 100.0)
    assert ok["current"] is True
    def fail(item_id, payload):
        raise TransientWriteError("secretvalue hunter2")
    bad = store.write("ITEM_1", {"v": 2}, writer=fail, clock=lambda: 200.0)
    assert bad["error_type"] == "persistent_write_failure"
    assert "hunter2" not in str(bad) and "secretvalue" not in str(bad)
    got = store.get("item.1")
    assert got["current"] is False and got["delivered"] is False
    assert store.count() == 1
    calls = []
    invalid = store.write("item-2", {}, writer=lambda i, p: calls.append(i),
                          clock=lambda: -5.0)
    assert invalid["error_type"] == "invalid_clock" and calls == []
    assert store.get("item-2") is None


def test_credential_cohort_shadow_bounds_hostile():
    store = LocalWriteStore()
    for bad_id in ("token-1", "mysession-1", "admin:hunter2",
                   "https://user:pass@example.com", "s3cr3t-1",
                   "secretvalue", "totp-1", "x" * 200, "́"):
        out = store.write(bad_id, {}, writer=lambda i, p: None,
                          clock=lambda: 1.0)
        assert out["status"] == "failed" and out["item_id"] is None, bad_id
    for bad_payload in ({"api_key": "x"}, {"v": "password123"},
                        {"v": "admin:hunter2"}, "x" * 5000):
        out = store.write("ok-1", bad_payload, writer=lambda i, p: None,
                          clock=lambda: 1.0)
        assert out["error_type"] == "invalid_payload", bad_payload
    assert store.count() == 0
    for benign in ("secretary-notes", "tokenizer", "monkey", "keyboard",
                   "author-1", "task-1"):
        out = store.write(benign, {"note": "secretary"}, 
                          writer=lambda i, p: None, clock=lambda: 1.0)
        assert out["status"] == "written", benign
    # shadows canonicalise to one record
    store.write("Café-1", {"v": 1}, writer=lambda i, p: None,
                clock=lambda: 2.0)
    before = store.count()
    store.write("cafe_1", {"v": 2}, writer=lambda i, p: None,
                clock=lambda: 3.0)
    assert store.count() == before
    assert store.get("CAFE.1")["payload"] == {"v": 2}
    try:
        LocalWriteStore(max_retries=10 ** 400); assert False
    except ValueError:
        pass
    class Hostile:
        def __deepcopy__(self, memo):
            raise RuntimeError("secretvalue")
    out = store.write("ok-2", Hostile(), writer=lambda i, p: None,
                      clock=lambda: 1.0)
    assert out["error_type"] == "invalid_payload"
    assert "secretvalue" not in str(out)


def test_joined_credential_forms_refused_benign_kept():
    store = LocalWriteStore()
    for bad in ("xotp", "otpabc", "xpin", "pinabc", "xseed",
                "seedabc", "xmfa", "certificate-1", "login-1",
                "xcertificate", "mylogin-1"):
        out = store.write(bad, {}, writer=lambda i, p: None,
                          clock=lambda: 1.0)
        assert out["status"] == "failed" and out["item_id"] is None, bad
        assert bad not in str(out), bad
        out = store.write("ok-joined", {"v": bad},
                          writer=lambda i, p: None, clock=lambda: 1.0)
        assert out["error_type"] == "invalid_payload", bad
    assert store.count() == 0
    for benign in ("shipping", "opinion", "pineapple", "seedling",
                   "mastermind", "passport", "risk-1"):
        out = store.write(benign, {"note": benign},
                          writer=lambda i, p: None, clock=lambda: 1.0)
        assert out["status"] == "written", benign
