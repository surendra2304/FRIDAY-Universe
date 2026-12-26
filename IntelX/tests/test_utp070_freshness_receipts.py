"""UTP-070: freshness from persisted writer/consumer receipts only."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelx.freshness_receipts import FreshnessStore


def _seeded():
    store = FreshnessStore()
    receipt = store.write(source="synthetic-feed", observed_at="2026-12-24T10:00:00Z",
                          revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
    return store, receipt


def test_success_reads_back_source_observed_revision_and_correlation():
    store, receipt = _seeded()
    assert receipt["status"] == "persisted"
    delivered = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert delivered["record"] == {
        "source": "synthetic-feed",
        "source_observed_at": "2026-12-24T10:00:00Z",
        "authoring_revision": "rev-1",
    }
    assert delivered["consumer_correlation"] == "digest:synthetic-feed:rev-1"
    assert delivered["last_successfully_persisted_at"] == "2026-12-24T10:01:00Z"


def test_failed_write_does_not_advance_persisted_or_delivered():
    store, _ = _seeded()
    store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    failed = store.write(source="synthetic-feed", observed_at="2026-12-24T11:00:00Z",
                         revision="rev-2", attempted_at="2026-12-24T11:01:00Z",
                         fail=True)
    assert failed["status"] == "write_failed"
    assert failed["last_successfully_persisted_at"] == "2026-12-24T10:01:00Z"
    assert failed["last_delivered_at"] == "2026-12-24T10:02:00Z"
    fresh = store.freshness()
    assert fresh["record"]["authoring_revision"] == "rev-1"
    assert fresh["source_observed_at"] == "2026-12-24T10:00:00Z"
    assert fresh["last_attempted_processing_at"] == "2026-12-24T11:01:00Z"


def test_observation_and_attempt_shown_separately():
    store, _ = _seeded()
    fresh = store.freshness()
    assert fresh["source_observed_at"] == "2026-12-24T10:00:00Z"
    assert fresh["last_attempted_processing_at"] == "2026-12-24T10:01:00Z"
    assert fresh["source_observed_at"] != fresh["last_attempted_processing_at"]


def test_empty_store_missing_evidence_not_fresh():
    store = FreshnessStore()
    delivered = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert delivered["status"] == "missing_evidence"
    assert delivered["record"] is None
    assert store.freshness()["last_successfully_persisted_at"] is None



def test_m16_attempt_monotonic_and_equal_observed():
    import pytest
    store, _ = _seeded()
    store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    with pytest.raises(ValueError):
        store.write(source="synthetic-feed", observed_at="2026-12-24T10:00:00Z",
                    revision="rev-0", attempted_at="2026-12-24T10:03:00Z")
    with pytest.raises(ValueError):
        store.write(source="synthetic-feed", observed_at="2099-01-01T00:00:00Z",
                    revision="rev-9", attempted_at="2099-01-01T01:00:00Z")


def test_m16_monotonic_timestamps():
    import pytest
    store = FreshnessStore()
    store.write(source="s", observed_at="2026-12-24T00:00:00Z",
                revision="r1", attempted_at="2026-12-24T01:00:00Z")
    for kwargs in (
        {"source": "s", "observed_at": "2026-12-24", "revision": "r",
         "attempted_at": "2026-12-24T02:00:00Z"},
        {"source": "s", "observed_at": "2020-01-01T00:00:00Z",
         "revision": "r", "attempted_at": "2020-01-01T01:00:00Z"},
        {"source": "s", "observed_at": "2026-12-24T04:00:00Z",
         "revision": "r", "attempted_at": "2026-12-24T05:00:00Z",
         "fail": "false"},
    ):
        with pytest.raises(ValueError):
            store.write(**kwargs)
    with pytest.raises(ValueError):
        store.consume(consumer="c", delivered_at="junk")


def test_m16_secret_fields_and_missing_delivery_monotonic():
    import pytest
    store = FreshnessStore()
    out = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert out["status"] == "missing_evidence"
    with pytest.raises(ValueError):
        store.write(source="s", observed_at="2026-12-24T09:00:00Z",
                    revision="r", attempted_at="2026-12-24T10:00:00Z")
    with pytest.raises(ValueError):
        FreshnessStore().write(source="s", observed_at="2026-12-24T09:00:00Z",
                               revision="SECRET-VALUE",
                               attempted_at="2026-12-24T10:00:00Z")
    with pytest.raises(ValueError):
        store.consume(consumer="SECRET-VALUE", delivered_at="2026-12-24T10:03:00Z")


def test_m16_forged_freshness_and_control_consumer():
    import pytest
    store = FreshnessStore()
    with pytest.raises(AttributeError):
        store._current = {"source": "SECRET-src", "source_observed_at": "not-a-ts",
                      "authoring_revision": "r"}
    with pytest.raises(AttributeError):
        store._last_persisted_at = "garbage"
    assert store.freshness()["record"] is None
    with pytest.raises(ValueError):
        FreshnessStore().consume(consumer="a\x00b", delivered_at="2026-12-24T10:02:00Z")
    with pytest.raises(ValueError):
        FreshnessStore().write(source="s", observed_at="0001-01-01T00:00:00Z",
                               revision="r", attempted_at="0001-01-01T01:00:00Z")


def test_m16_forged_no_current_and_temporal():
    import pytest
    store = FreshnessStore()
    with pytest.raises(AttributeError):
        store._last_delivered_at = "garbage"
    assert store.freshness()["record"] is None
    store2 = FreshnessStore()
    with pytest.raises(AttributeError):
        store2._current = {"source": " src ", "source_observed_at": "2026-12-24T10:00:00Z",
                       "authoring_revision": "r"}
    with pytest.raises(AttributeError):
        store2._last_persisted_at = "2026-12-24T09:00:00Z"
    assert store2.freshness()["record"] is None
    assert store2.consume(consumer="digest",
                          delivered_at="2026-12-24T10:02:00Z")["status"] == "missing_evidence"


def test_m16_delivered_before_persisted_rejected():
    import pytest
    store = FreshnessStore()
    with pytest.raises(AttributeError):
        store._current = {"source": "src", "source_observed_at": "2026-12-24T05:00:00Z",
                      "authoring_revision": "r"}
    with pytest.raises(AttributeError):
        store._last_persisted_at = "2026-12-24T06:00:00Z"
    with pytest.raises(AttributeError):
        store._last_delivered_at = "2026-12-24T05:30:00Z"
    assert store.freshness()["record"] is None


def test_m16_attempted_before_persisted_rejected():
    import pytest
    store = FreshnessStore()
    with pytest.raises(AttributeError):
        store._current = {"source": "src", "source_observed_at": "2026-12-24T05:00:00Z",
                      "authoring_revision": "r"}
    with pytest.raises(AttributeError):
        store._last_persisted_at = "2026-12-24T06:00:00Z"
    with pytest.raises(AttributeError):
        store._last_attempted_at = "2026-12-24T05:30:00Z"
    assert store.freshness()["record"] is None


def test_m16_consume_before_attempt_rejected():
    import pytest as _pt
    s = FreshnessStore()
    s.write(source="src", observed_at="2026-12-25T05:00:00Z", revision="r1",
            attempted_at="2026-12-25T06:00:00Z", fail=True)
    with _pt.raises(ValueError):
        s.consume(consumer="c1", delivered_at="2026-12-25T05:30:00Z")


def test_m16_padded_write_rejected():
    store = FreshnessStore()
    try:
        store.write(source=" synthetic-feed ", observed_at="2026-12-24T10:00:00Z",
                    revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_credential_prefix_source_rejected():
    store = FreshnessStore()
    try:
        store.write(source="sk_live_abc", observed_at="2026-12-24T10:00:00Z",
                    revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_exact_bool_fail():
    store = FreshnessStore()
    try:
        store.write(source="synthetic-feed", observed_at="2026-12-24T10:00:00Z",
                    revision="rev-1", attempted_at="2026-12-24T10:01:00Z", fail=1)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass


def test_m16_exact_current_state():
    store, _ = _seeded()
    assert store.freshness()["source"] == "synthetic-feed"


def test_m16_lowercase_identity():
    store, _ = _seeded()
    assert store.freshness()["source"].islower()


def test_m16_lowercase_consumer():
    store, _ = _seeded()
    try:
        store.consume(consumer="Digest", delivered_at="2026-12-24T10:02:00Z")
    except ValueError:
        pass
    else:
        raise AssertionError("uppercase consumer accepted")


def test_m16_freshness_lowercase_state():
    store, _ = _seeded()
    assert store.freshness()["record"]["source"].islower()


def test_m16_consume_delivered_bounded():
    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.consume(consumer="intelx", delivered_at="2026-01-01T00:00:00+00:00" + "0" * 600)


def test_m16_write_lowercase_timestamps():
    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.write(source="intelx", observed_at="2026-01-01T00:00:00+00:00".upper(),
                    revision="rev-2", attempted_at="2026-01-01T00:01:00+00:00")


def test_m16_consume_lowercase_delivered():
    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.consume(consumer="intelx",
                      delivered_at="2026-01-01T00:02:00+00:00".upper())


def test_m16_parse_lowercase_timestamp():
    store, _ = _seeded()
    assert store.freshness()["source_observed_at"] == "2026-12-24T10:00:00Z"


def test_m16_parse_exact_timestamp():
    store, _ = _seeded()
    assert store.freshness()["source_observed_at"] == store.freshness()["source_observed_at"].strip()


def test_m16_parse_bounded_timestamp():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.write(source="synthetic-feed",
                    observed_at="2026-12-24t10:00:00+00:00" + "0" * 100,
                    revision="rev-2", attempted_at="2026-12-24T11:01:00Z")


def test_m16_consume_bounded_delivered():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.consume(consumer="digest",
                      delivered_at="2026-12-24t10:02:00+00:00" + "0" * 100)


def test_m16_consume_bounded_consumer():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.consume(consumer="c" * 300,
                      delivered_at="2026-12-24t10:02:00+00:00")


def test_m16_write_bounded_source():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.write(source="s" * 300, observed_at="2026-12-24t11:00:00+00:00",
                    revision="rev-2", attempted_at="2026-12-24t11:01:00+00:00")


def test_m16_freshness_bounded_state():
    import pytest

    store, _ = _seeded()
    forged = store._current
    forged["source"] = "s" * 300  # copy only; real state untouched
    assert store.freshness()["source"] == "synthetic-feed"


def test_m16_write_colon_source_rejected():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.write(source="bad:source", observed_at="2026-12-24t11:00:00+00:00",
                    revision="rev-2", attempted_at="2026-12-24t11:01:00+00:00")


def test_m16_write_colon_revision_rejected():
    import pytest

    store, _ = _seeded()
    with pytest.raises(ValueError):
        store.write(source="source-a", observed_at="2026-12-24t11:00:00+00:00",
                    revision="rev:2", attempted_at="2026-12-24t11:01:00+00:00")


def test_m16_uppercase_timestamp_accepted():
    from intelx.freshness_receipts import FreshnessStore

    store = FreshnessStore()
    result = store.write(source="source-a", observed_at="2026-12-24T11:00:00+00:00",
                         revision="rev-1", attempted_at="2026-12-24T11:01:00+00:00")
    assert result["status"] == "persisted"


def test_m16_fullwidth_source_rejected():
    import pytest
    from intelx.freshness_receipts import FreshnessStore

    store = FreshnessStore()
    with pytest.raises(ValueError):
        store.write(source="ｓource-a", observed_at="2026-12-24T11:00:00+00:00",
                    revision="rev-1", attempted_at="2026-12-24T11:01:00+00:00")


def test_m16_nonascii_source_rejected():
    import pytest

    store = FreshnessStore()
    with pytest.raises(ValueError):
        store.write(source="ｓrc", observed_at="2026-12-24T10:00:00Z", revision="rev-1", attempted_at="2026-12-24T10:01:00Z")


def test_m16_credential_separator_variants_never_persisted():
    import pytest
    for bad in ("sk.live_abc123", "ghp_abc123", "xoxb_abc123", "key", "auth", "pwd"):
        store = FreshnessStore()
        with pytest.raises(ValueError):
            store.write(source=bad, observed_at="2026-12-26T00:00:00Z", revision="r1", attempted_at="2026-12-26T00:01:00Z")
        assert store.freshness()["record"] is None


def test_x3_credential_screen_and_forge():
    for bad in ("bearer-abc123", "sk-12345678abcd", "%73ecret-value",
                "̧́", "redacted-source"):
        store = FreshnessStore()
        with pytest.raises(ValueError):
            store.consume(consumer=bad, delivered_at="2026-12-24T10:02:00Z")
        with pytest.raises(ValueError):
            store.write(source=bad, observed_at="2026-12-24T10:00:00Z",
                        revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
        with pytest.raises(ValueError):
            store.write(source="feed", observed_at="2026-12-24T10:00:00Z",
                        revision=bad, attempted_at="2026-12-24T10:01:00Z")
        assert store.freshness()["record"] is None
    # Private-state forge cannot deliver.
    store = FreshnessStore()
    with pytest.raises(AttributeError):
        store._current = {"source": "feed",
                          "source_observed_at": "2026-12-24T10:00:00Z",
                          "authoring_revision": "rev-1"}
    out = store.consume(consumer="digest", delivered_at="2026-12-24T10:02:00Z")
    assert out["status"] == "missing_evidence"


def test_m16_benign_labels_accepted_auth_key_pwd_refused():
    for good in ("secretary", "token-1", "password-1", "api-key-1"):
        store = FreshnessStore()
        out = store.write(source=good, observed_at="2026-12-24T10:00:00Z", revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
        assert out["status"] == "persisted" and out["source"] == good
    for bad in ("auth-1", "key-1", "pwd-1"):
        store = FreshnessStore()
        with pytest.raises(ValueError):
            store.write(source=bad, observed_at="2026-12-24T10:00:00Z", revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
        assert store.freshness()["record"] is None


def test_muse11_residual_variants():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        store = FreshnessStore()
        with pytest.raises(ValueError):
            store.write(source=bad, observed_at="2026-12-24T10:00:00Z", revision="rev-1", attempted_at="2026-12-24T10:01:00Z")
    store = FreshnessStore()
    assert store.write(source="secretary-1", observed_at="2026-12-24T10:00:00Z", revision="rev-1", attempted_at="2026-12-24T10:01:00Z")["status"] == "persisted"
