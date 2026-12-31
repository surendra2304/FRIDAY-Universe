"""UTP-219: scoped vector recall.

Pass: exact IDs authorized hidden never backend outage not green.
"""

from core.memory.scoped_vector_recall import scoped_vector_recall


def _backend(hits):
    return lambda: hits


def test_only_exact_authorized_ids_returned_in_backend_order():
    result = scoped_vector_recall(
        _backend(
            [
                {"id": "mem-2", "score": 0.9},
                {"id": "mem-9", "score": 0.8},
                {"id": "mem-1", "score": 0.7},
                {"id": "mem-2", "score": 0.6},
                {"id": "mem-10", "score": 0.5},
            ]
        ),
        authorized_ids={"mem-1", "mem-2"},
    )
    assert result.ok is True
    assert result.ids == ("mem-2", "mem-1")
    assert result.error is None


def test_hidden_ids_never_returned_even_when_authorized_and_top():
    result = scoped_vector_recall(
        _backend(
            [
                {"id": "hidden-1", "score": 0.99},
                {"id": "mem-1", "score": 0.5},
            ]
        ),
        authorized_ids={"hidden-1", "mem-1"},
        hidden_ids={"hidden-1"},
    )
    assert result.ok is True
    assert result.ids == ("mem-1",)


def test_backend_outage_is_not_green():
    def outage():
        raise ConnectionError("vector backend down")

    result = scoped_vector_recall(outage, authorized_ids={"mem-1"})
    assert result.ok is False
    assert result.ids == ()
    assert result.error == "backend_outage: ConnectionError"

    malformed = scoped_vector_recall(
        _backend([{"score": 0.9}]), authorized_ids={"mem-1"}
    )
    assert malformed.ok is False
    assert malformed.error == "backend_malformed_hit"

    # A genuinely empty authorized recall is green and distinct.
    empty = scoped_vector_recall(_backend([]), authorized_ids={"mem-1"})
    assert empty.ok is True
    assert empty.ids == ()


def test_whitespace_and_string_ids_rejected():
    backend = lambda: [{"id": "   "}, {"id": " a "}]
    result = scoped_vector_recall(
        backend, authorized_ids=["   ", " a "], hidden_ids=["a"])
    assert result.ok is False
    assert result.error == "invalid_id_collection"
    result = scoped_vector_recall(
        lambda: [{"id": "a"}], authorized_ids="a")
    assert result.ok is False
    assert result.error == "invalid_id_collection"


def test_padded_hit_never_matches_exact_authorized_id():
    result = scoped_vector_recall(
        _backend([{"id": " mem-1 "}]),
        authorized_ids={"mem-1"},
    )
    assert result.ok is False
    assert result.ids == ()
    assert result.error == "backend_malformed_hit"


def test_surrogate_and_unbounded_ids_rejected_never_echoed():
    surrogate = "mem-\ud800"
    huge = "m" * 1_000_000
    for bad in (surrogate, huge):
        for kwargs in (
            {"authorized_ids": {bad}},
            {"authorized_ids": {"mem-1"}, "hidden_ids": {bad}},
        ):
            result = scoped_vector_recall(
                _backend([{"id": "mem-1"}]), **kwargs)
            assert result.ok is False
            assert result.error == "invalid_id_collection"
            assert bad not in repr(result)
        result = scoped_vector_recall(
            _backend([{"id": bad}]), authorized_ids={bad})
        assert result.ok is False
        assert result.ids == ()
        assert bad not in repr(result)


def test_dict_id_collections_not_accepted_by_keys():
    for kwargs in (
        {"authorized_ids": {"mem-1": True}},
        {"authorized_ids": {"mem-1"}, "hidden_ids": {"mem-1": True}},
    ):
        result = scoped_vector_recall(
            _backend([{"id": "mem-1"}]), **kwargs)
        assert result.ok is False
        assert result.error == "invalid_id_collection"


def test_hostile_str_subclass_rejected_without_invoking_strip():
    class HostileStr(str):
        def strip(self, *args, **kwargs):
            raise RuntimeError("caller text must not leak")

    hostile = HostileStr("mem-1")
    result = scoped_vector_recall(
        _backend([{"id": "mem-1"}]), authorized_ids=[hostile])
    assert result.ok is False
    assert result.error == "invalid_id_collection"
    assert "caller text" not in repr(result)

    result = scoped_vector_recall(
        _backend([{"id": hostile}]), authorized_ids={"mem-1"})
    assert result.ok is False
    assert result.error == "backend_malformed_hit"
    assert "caller text" not in repr(result)


def test_hostile_iterable_and_mapping_are_typed_failures():
    def hostile_ids():
        yield "mem-1"
        raise RuntimeError("caller text must not leak")

    result = scoped_vector_recall(
        _backend([{"id": "mem-1"}]), authorized_ids=hostile_ids())
    assert result.ok is False
    assert result.error == "invalid_id_collection"
    assert "caller text" not in repr(result)

    class HostileHit(dict):
        def get(self, *args, **kwargs):
            raise RuntimeError("caller text must not leak")

    result = scoped_vector_recall(
        _backend([HostileHit(id="mem-1")]),
        authorized_ids={"mem-1"},
    )
    assert result.ok is False
    assert result.error == "backend_malformed_hit"
    assert "caller text" not in repr(result)


def test_credential_shaped_id_never_returned_or_echoed():
    credential = "sk-" + "a" * 24
    result = scoped_vector_recall(
        _backend([{"id": credential}]),
        authorized_ids={credential},
    )
    assert result.ok is False
    assert result.ids == ()
    assert credential not in repr(result)



def test_m16_credential_separator_variants_never_returned_or_echoed():
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "ghp.12345678",
                "pass word=12345678", "api+key=12345678",
                "bearer.12345678", "github-pat-12345678",
                "api key:12345678", "xoxb-12345678",
                "eyJ12345678", "\u0301\u0300"):
        result = scoped_vector_recall(
            _backend([{"id": bad}]), authorized_ids={bad})
        assert result.ok is False
        assert bad not in repr(result)


def test_muse3_residual_variants_hostile_shadow():
    for bad in ("s k_live_12345678","secret-1","token-1","auth-1","key-1","s.e.c.r.e.t-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","api key abc123","password hunter2","s\u0435cret-1","\uff53ecret-1"):
        r=scoped_vector_recall(_backend([{"id":bad}]),authorized_ids={bad})
        assert r.ok is False,bad
        assert bad not in repr(r),bad
    for good in ("secretary-1","task-1","risk-1","monkey-1","keyboard-1","author-1"):
        r=scoped_vector_recall(_backend([{"id":good}]),authorized_ids={good})
        assert r.ok is True and r.ids==(good,),good
    def boom(): raise KeyboardInterrupt("caller-text")
    r=scoped_vector_recall(boom,authorized_ids={"mem-1"})
    assert r.ok is False and "caller-text" not in repr(r)
    r=scoped_vector_recall(_backend([{"id":"A_B"},{"id":"a.b"}]),authorized_ids={"a-b"})
    assert r.ok is True and r.ids==("a-b",)
