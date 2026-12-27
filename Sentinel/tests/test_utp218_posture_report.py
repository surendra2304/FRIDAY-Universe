"""UTP-218: posture observations, zero setting writes."""
import json
import os
import sys

import pytest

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
    json.dumps(result, ensure_ascii=False).encode("utf-8")


def test_unknown_fixture_and_kind_rejected_echo_free():
    with pytest.raises(ValueError) as exc:
        posture_report([{"kind": "observed_concern",
                         "fixture_id": "sk-1234567890abcdef"}],
                       known_fixture_ids=KNOWN)
    assert "sk-" not in str(exc.value)
    with pytest.raises(ValueError):
        posture_report([{"kind": "auto_fix",
                         "fixture_id": "fixture-lock"}],
                       known_fixture_ids=KNOWN)


def test_padded_known_alias_collapses():
    result = posture_report([
        {"kind": "observed_concern", "fixture_id": "fixture-lock"},
        {"kind": "observed_concern", "fixture_id": " fixture-lock "},
    ], known_fixture_ids={"fixture-lock", " fixture-lock "})
    assert [i["fixture_id"] for i in result["items"]] == ["fixture-lock"]


def test_surrogate_and_oversized_identity_refused():
    for bad in ("\ud800", "x" * 129, "   ", "a\x00b", "\u0301", "token=abc12345"):
        with pytest.raises(ValueError):
            posture_report([{"kind": "observed_concern", "fixture_id": bad}],
                           known_fixture_ids={bad})
    # Benign token-like identity still works.
    ok = posture_report([{"kind": "not_checked", "fixture_id": "token-1"}],
                        known_fixture_ids={"token-1"})
    assert ok["items"][0]["fixture_id"] == "token-1"


def test_detail_bounded_and_surrogate_refused():
    with pytest.raises(ValueError):
        posture_report([{"kind": "observed_concern",
                         "fixture_id": "fixture-lock",
                         "detail": "x" * 2001}], known_fixture_ids=KNOWN)
    with pytest.raises(ValueError):
        posture_report([{"kind": "observed_concern",
                         "fixture_id": "fixture-lock",
                         "detail": "bad \ud800"}], known_fixture_ids=KNOWN)
    with pytest.raises(ValueError) as exc:
        posture_report([{"kind": "observed_concern",
                         "fixture_id": "fixture-lock",
                         "detail": "api_key=sk-1234567890abcdef"}],
                       known_fixture_ids=KNOWN)
    assert "sk-" not in str(exc.value)


def test_duplicates_collapse_and_items_bounded():
    item = {"kind": "observed_concern", "fixture_id": "fixture-lock"}
    assert len(posture_report([item, dict(item), dict(item)],
                              known_fixture_ids=KNOWN)["items"]) == 1
    with pytest.raises(ValueError):
        posture_report([dict(item, detail=str(i)) for i in range(257)],
                       known_fixture_ids=KNOWN)


def test_items_and_item_types_typed():
    for bad_items in (None, 3, "x", {"kind": "observed_concern"}):
        with pytest.raises(TypeError):
            posture_report(bad_items, known_fixture_ids=KNOWN)
    with pytest.raises(TypeError):
        posture_report(["x"], known_fixture_ids=KNOWN)
    with pytest.raises(TypeError):
        posture_report([], known_fixture_ids="fixture-lock")


def test_hostile_subclasses_refused_without_caller_code():
    calls = []

    class HostileStr(str):
        def strip(self, *a):
            calls.append("strip")
            raise RuntimeError("secret-text")

    class HostileDict(dict):
        def get(self, *a):
            calls.append("get")
            raise RuntimeError("secret-text")

    with pytest.raises(ValueError):
        posture_report([{"kind": "observed_concern",
                         "fixture_id": HostileStr("fixture-lock")}],
                       known_fixture_ids=KNOWN)
    with pytest.raises(TypeError):
        posture_report([HostileDict(kind="observed_concern")],
                       known_fixture_ids=KNOWN)
    assert calls == []


def test_empty_and_detail_type():
    assert posture_report([], known_fixture_ids=KNOWN)["settings_written"] == 0
    with pytest.raises(TypeError):
        posture_report([{"kind": "observed_concern", "fixture_id": "f1",
                         "detail": {"write": True}}], known_fixture_ids={"f1"})


def test_muse11_credential_fixture_and_cf_refused():
    for bad in ("akia123", "aiza123", "sk-ab1", "secrets-1"):
        with pytest.raises(ValueError):
            posture_report([{"kind": "observed_concern", "fixture_id": bad}], known_fixture_ids={bad})
    with pytest.raises(ValueError):
        posture_report([{"kind": "observed_concern", "fixture_id": "fixture-lock", "detail": "pass\u200bword=secret123"}], known_fixture_ids=KNOWN)


def test_muse11_upper_greek_and_deep_encode_refused():
    for bad in ("s\u0395cret-1", "\u0391uth-1"):
        with pytest.raises(ValueError):
            posture_report([{"kind": "observed_concern", "fixture_id": bad}], known_fixture_ids={bad})
