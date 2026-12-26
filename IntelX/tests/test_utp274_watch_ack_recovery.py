"""UTP-274: lost watch ack recovery without duplicate note."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from intelx.watch.ack_recovery import LocalWatchOutbox


def test_lost_ack_reopen_retry_no_duplicate():
    outbox = LocalWatchOutbox()
    first = outbox.append(evidence_id="fixture-story-1",
                          content="fixture content",
                          acknowledge=False)
    assert first["status"] == "appended_ack_lost"
    reopened = outbox.reopen()
    retry = reopened.append(evidence_id="fixture-story-1",
                            content="fixture content")
    assert retry["status"] == "acknowledged_existing"
    assert retry["envelope"]["content"] == "fixture content"
    assert reopened.effects == 1
    assert reopened.audit(["fixture-story-1"])["missing_ids"] == []


def test_conflicting_id_rejected_bytes_unchanged():
    outbox = LocalWatchOutbox()
    outbox.append(evidence_id="fixture-story-1", content="original")
    result = outbox.append(evidence_id="fixture-story-1",
                           content="changed")
    assert result["status"] == "rejected_conflicting_id"
    assert outbox.envelopes["fixture-story-1"]["content"] == "original"
    assert outbox.effects == 1


def test_incomplete_tail_rejected_no_append():
    outbox = LocalWatchOutbox(tail_complete=False)
    result = outbox.append(evidence_id="fixture-story-1",
                           content="fixture content")
    assert result["status"] == "rejected_incomplete_tail"
    assert outbox.envelopes == {}
    assert outbox.effects == 0


def test_acknowledged_record_matches_source():
    outbox = LocalWatchOutbox()
    result = outbox.append(evidence_id="fixture-story-1",
                           content="fixture content")
    assert result["status"] == "acknowledged"
    assert result["envelope"]["evidence_id"] == "fixture-story-1"
    assert result["envelope"]["content"] == "fixture content"


def test_blank_identity_or_content_rejected():
    outbox = LocalWatchOutbox()
    for eid, content in (("", ""), ("  ", "x"), ("e1", "  ")):
        out = outbox.append(evidence_id=eid, content=content)
        assert out["status"] == "rejected_invalid_identity"
        assert out["envelope"] is None
    assert outbox.audit(["", "e1"])["envelope_count"] == 0


def test_m16_flag_and_surrogate_guards():
    box = LocalWatchOutbox(tail_complete="false")
    assert box.append(evidence_id="e1", content="note")["status"] == "rejected_incomplete_tail"
    box2 = LocalWatchOutbox()
    assert box2.append(evidence_id="e\ud800", content="note")["status"] == "rejected_invalid_identity"
    assert box2.append(evidence_id="e1", content="note", acknowledge="false")["status"] == "rejected_invalid_identity"
    assert box2.audit("e1")["missing_ids"] == []


def test_m16_credential_evidence_never_acknowledged():
    import json as _json
    for bad in ("sk.live_abc123", "sk%2Dlive_abc123", "ghp.abc123", "eyJabc.def.ghi"):
        box = LocalWatchOutbox()
        result = box.append(evidence_id=bad, content="note")
        assert result["status"] == "rejected_invalid_identity", bad
        assert bad not in _json.dumps(result), bad
        assert box.effects == 0, bad
