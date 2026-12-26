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
                {"id": "secret-1", "score": 0.99},
                {"id": "mem-1", "score": 0.5},
            ]
        ),
        authorized_ids={"secret-1", "mem-1"},
        hidden_ids={"secret-1"},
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
    assert result.ok is False or result.ids == ()
    result = scoped_vector_recall(
        lambda: [{"id": "a"}], authorized_ids="a")
    assert result.ok is False


def test_m16_case_shadow_and_padded_ids_not_authorized():
    result = scoped_vector_recall(
        _backend([{"id": "MEM-1"}, {"id": " mem-1 "}, {"id": "mem-1"}]),
        authorized_ids={"mem-1"},
    )
    # Exact authorized id only; padded backend hit is stripped by current
    # contract, case-shadow is not authorized.
    assert result.ok is True and result.ids == ("mem-1",)
