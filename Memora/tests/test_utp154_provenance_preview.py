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
        [None, 42, {"id": "x", "provenance": {"hmac_signature": "sig"}}],
        verifier=lambda record: "false")
    assert out.fixtures[0].action == "investigate_malformed_record"
    assert out.fixtures[1].action == "investigate_malformed_record"
    assert out.fixtures[2].action == "resign_candidate"


def test_m16_preview_never_writes():
    preview = preview_provenance_repair(_fixtures(), verifier=_verifier, signing_key_available=True)
    assert preview.signed is False and preview.written is False
