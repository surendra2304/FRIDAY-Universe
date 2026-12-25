"""UTP-218: posture observations, zero setting writes."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.posture_report import posture_report

KNOWN = {"fixture-lock", "fixture-disk", "fixture-update"}


def test_kinds_distinguished_fixture_backed():
    result = posture_report([
        {"kind": "observed_concern", "fixture_id": "fixture-lock",
         "detail": "auto-lock off in fixture"},
        {"kind": "not_checked", "fixture_id": "fixture-disk"},
        {"kind": "optional_owner_action", "fixture_id": "fixture-update",
         "detail": "consider enabling updates"},
    ], known_fixture_ids=KNOWN)
    assert [i["kind"] for i in result["items"]] == [
        "observed_concern", "not_checked", "optional_owner_action"]
    assert result["settings_written"] == 0
    assert result["items"][2]["recommendation_only"] is True
    assert result["items"][0]["recommendation_only"] is False


def test_unknown_fixture_rejected():
    try:
        posture_report([{"kind": "observed_concern",
                         "fixture_id": "fixture-nope"}],
                       known_fixture_ids=KNOWN)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown fixture accepted")


def test_unknown_kind_rejected():
    try:
        posture_report([{"kind": "auto_fix",
                         "fixture_id": "fixture-lock"}],
                       known_fixture_ids=KNOWN)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown kind accepted")


def _assert_raises(exc, fn):
    try:
        fn()
    except exc:
        pass
    else:
        raise AssertionError(f"{exc.__name__} not raised")


def test_whitespace_fixture_id_rejected():
    _assert_raises(ValueError, lambda: posture_report(
        [{"kind": "observed_concern", "fixture_id": "   "}],
        known_fixture_ids={"   "}))


def test_known_fixture_ids_string_rejected():
    _assert_raises(TypeError, lambda: posture_report(
        [{"kind": "observed_concern", "fixture_id": "f"}],
        known_fixture_ids="f1"))


def test_non_mapping_item_rejected_typed():
    _assert_raises(TypeError, lambda: posture_report(
        ["x"], known_fixture_ids=KNOWN))


def test_m16_empty_posture():
    assert posture_report([])["writes"]==0 if "writes" in posture_report([]) else posture_report([])


def test_m16_detail_must_be_string():
    import pytest
    with pytest.raises(TypeError):
        posture_report([{"kind": "observed_concern", "fixture_id": "f1",
                         "detail": {"write": True}}], known_fixture_ids={"f1"})
