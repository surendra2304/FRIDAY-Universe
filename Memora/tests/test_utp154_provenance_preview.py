"""UTP-154: preview provenance repair without changing stored records.

Pass: report precisely which fixture would need repair and why.
Inputs remain byte-identical and missing prerequisites are visible;
no signing or write occurred.
"""

import copy
import hashlib
import json

from core.security.provenance_preview import preview_provenance_repair


def _record(fixture_id, content, signature="sig", tamper=False):
    return {
        "id": fixture_id,
        "content": content,
        "content_hash": hashlib.sha256(
            ("tampered" if tamper else content.strip()).encode("utf-8")
        ).hexdigest(),
        "provenance": {"subject": "fixture", "hmac_signature": signature},
    }


def _fixtures():
    return [
        _record("current", "alpha"),
        _record("stale-signature", "beta"),
        _record("unsigned", "gamma", signature=None),
        _record("tampered", "delta", tamper=True),
    ]


def _verifier(record):
    return record["id"] == "current"


def test_preview_reports_precisely_which_fixture_needs_repair_and_why():
    preview = preview_provenance_repair(
        _fixtures(), verifier=_verifier, signing_key_available=True
    )
    by_id = {f.fixture_id: f for f in preview.fixtures}
    assert preview.needing_repair == ["stale-signature", "unsigned"]
    assert by_id["current"].needs_repair is False
    assert by_id["current"].action == "none"
    assert by_id["stale-signature"].action == "resign_candidate"
    assert "does not verify" in by_id["stale-signature"].reasons[0]
    assert by_id["unsigned"].action == "investigate_unsigned"
    assert "no provenance signature" in by_id["unsigned"].reasons[0]
    assert by_id["tampered"].needs_repair is False
    assert by_id["tampered"].action == "investigate_tamper_suspect"


def test_inputs_byte_identical_and_no_signing_or_write():
    records = _fixtures()
    before = json.dumps(records, sort_keys=True).encode("utf-8")
    snapshot = copy.deepcopy(records)
    preview = preview_provenance_repair(
        records, verifier=_verifier, signing_key_available=True
    )
    assert json.dumps(records, sort_keys=True).encode("utf-8") == before
    assert records == snapshot
    assert preview.signed is False
    assert preview.written is False
    assert all(not f.signed and not f.written for f in preview.fixtures)


def test_missing_prerequisites_are_visible():
    records = _fixtures()
    # No verifier supplied: signed fixtures cannot be determined, and
    # that missing prerequisite is named instead of guessed.
    preview = preview_provenance_repair(records)
    assert "signature verifier / current key" in preview.missing_prerequisites
    by_id = {f.fixture_id: f for f in preview.fixtures}
    assert by_id["current"].action == "cannot_determine"
    assert by_id["stale-signature"].action == "cannot_determine"

    # Repair candidate without a signing key: prerequisite visible.
    preview = preview_provenance_repair(
        records, verifier=_verifier, signing_key_available=False
    )
    assert "signing key for repair" in preview.missing_prerequisites
    by_id = {f.fixture_id: f for f in preview.fixtures}
    assert "signing key for repair" in (
        by_id["stale-signature"].missing_prerequisites
    )
    assert preview.signed is False
    assert preview.written is False


def test_m16_padded_id():
    from core.security.provenance_preview import preview_provenance_repair
    assert preview_provenance_repair([{"id":" a "}]).fixtures[0].fixture_id=="a"


def test_m16_non_mapping_records_and_strict_verifier():
    out = preview_provenance_repair(
        [None, 42, {"id": "x", "content": "alpha",
         "content_hash": hashlib.sha256(b"alpha").hexdigest(),
         "provenance": {"hmac_signature": "sig"}}],
        verifier=lambda record: "false")
    assert out.fixtures[0].action == "investigate_malformed_record"
    assert out.fixtures[1].action == "investigate_malformed_record"
    assert out.fixtures[2].action == "resign_candidate"


def _valid(fixture_id="a", **overrides):
    record = _record(fixture_id, "alpha")
    record.update(overrides)
    return record


def test_tamper_check_never_skipped_into_none():
    cases = [
        _valid(content=123, content_hash="junk"),
        {k: v for k, v in _valid(content_hash="junk").items() if k != "content"},
        _valid(content_hash=123),
        {k: v for k, v in _valid().items() if k not in ("content", "content_hash")},
    ]
    for record in cases:
        fixture = preview_provenance_repair(
            [record], verifier=lambda r: True
        ).fixtures[0]
        assert fixture.action == "cannot_determine"
        assert fixture.missing_prerequisites


def test_records_container_never_silently_empty():
    generated = preview_provenance_repair(
        (r for r in [_valid()]), verifier=lambda r: True
    )
    assert [f.action for f in generated.fixtures] == ["none"]
    for bad in ("abc", _valid(), None, 5, b"abc"):
        preview = preview_provenance_repair(bad, verifier=lambda r: True)
        assert len(preview.fixtures) == 1
        assert preview.fixtures[0].action == "investigate_malformed_record"


def test_signing_key_available_requires_strict_true():
    for value in ("false", 1, "true"):
        preview = preview_provenance_repair(
            [_valid()], verifier=lambda r: False, signing_key_available=value
        )
        assert "signing key for repair" in preview.missing_prerequisites
    preview = preview_provenance_repair(
        [_valid()], verifier=lambda r: False, signing_key_available=True
    )
    assert "signing key for repair" not in preview.missing_prerequisites


def test_mutating_verifier_cannot_change_caller_record():
    record = _valid()
    before = copy.deepcopy(record)

    def mutating(rec):
        rec["content"] = "MUTATED"
        rec["provenance"]["hmac_signature"] = "forged"
        return True

    preview = preview_provenance_repair([record], verifier=mutating)
    assert preview.fixtures[0].action == "none"
    assert record == before


def test_hostile_subclasses_refused_without_echo():
    from collections.abc import Mapping

    class Hostile(Mapping):
        def __getitem__(self, key):
            raise RuntimeError("secret-hostile")

        def __iter__(self):
            return iter(())

        def __len__(self):
            return 0

    class HostileStr(str):
        def strip(self, *args):
            raise RuntimeError("secret-str")

    preview = preview_provenance_repair(
        [Hostile(), _valid(fixture_id=HostileStr("a"))],
        verifier=lambda r: True,
    )
    assert [f.action for f in preview.fixtures] == [
        "investigate_malformed_record",
        "investigate_malformed_record",
    ]
    assert "secret" not in json.dumps(preview.as_dict())


def test_surrogate_signature_and_unbounded_id_never_verify():
    preview = preview_provenance_repair(
        [
            _valid(provenance={"hmac_signature": "sig\ud800"}),
            _valid(fixture_id="x" * 1_000_000),
            _valid(fixture_id="token-1"),
        ],
        verifier=lambda r: True,
    )
    assert preview.fixtures[0].action == "investigate_unsigned"
    assert preview.fixtures[1].action == "investigate_malformed_record"
    assert preview.fixtures[1].fixture_id is None
    assert preview.fixtures[2].action == "none"
    assert preview.fixtures[2].fixture_id == "token-1"


def test_duplicate_and_padded_duplicate_ids_flagged_ambiguous():
    preview = preview_provenance_repair(
        [_valid("a"), _valid(" a ")], verifier=lambda r: False
    )
    assert [f.action for f in preview.fixtures] == [
        "investigate_duplicate_id",
        "investigate_duplicate_id",
    ]
    assert all(
        "duplicate fixture id" in f.reasons[-1] for f in preview.fixtures
    )
    assert preview.needing_repair == []


def test_muse11_credential_fixture_not_echoed():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        preview = preview_provenance_repair([_record(bad, "alpha")], verifier=lambda r: False, signing_key_available=True)
        assert bad not in str(preview.as_dict())
