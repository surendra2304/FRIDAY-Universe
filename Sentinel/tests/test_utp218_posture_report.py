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
