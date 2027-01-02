"""UTP-167: revocation keeps independent evidence owner-scoped."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.experiment_evidence import EvidenceStore


def _store():
    store = EvidenceStore()
    store.record(run_id="r1", owner="alice", revision="rev1",
                 outcome="pass", artifact="artifact-one")
    store.record(run_id="r2", owner="bob", revision="rev2",
                 outcome="fail", artifact="artifact-two")
    store.record(run_id="r3", owner="carol", revision="rev3",
                 outcome="pass", artifact="uncoupled")
    store.share_lesson(recipient="dave", summary="allowed summary")
    return store


def test_receipts_owner_only_exact_fields():
    store = _store()
    one = store.read_receipt("r1", requester="alice")
    assert one["revision"] == "rev1" and one["outcome"] == "pass"
    assert one["digest"] == hashlib.sha256(b"artifact-one").hexdigest()
    assert store.read_receipt("r1", requester="bob")["status"] \
        == "not_available"
    two = store.read_receipt("r2", requester="bob")
    assert two["revision"] == "rev2" and two["outcome"] == "fail"


def test_revocation_hides_summary_and_artifact():
    store = _store()
    assert store.read_lesson(requester="dave")["summary"] \
        == "allowed summary"
    store.revoke_lesson()
    after = store.read_lesson(requester="dave")
    assert after == {"status": "not_available"}
    assert store.read_receipt("r1", requester="dave")["status"] \
        == "not_available"


def test_uncoupled_unchanged_after_revocation():
    store = _store()
    before = store.read_receipt("r3", requester="carol")
    store.revoke_lesson()
    assert store.read_receipt("r3", requester="carol") == before
    assert store.read_receipt("r1", requester="alice")["status"] == "ok"


def test_duplicate_run_id_conflict_rejected_exact_replay_only():
    store = EvidenceStore()
    store.record(run_id="r1", owner="a", revision="rev1",
                 outcome="pass", artifact="one")
    conflict = store.record(run_id="r1", owner="b", revision="rev9",
                            outcome="fail", artifact="two")
    assert conflict["status"] == "conflict"
    assert store.read_receipt("r1", requester="a")["revision"] == "rev1"
    assert store.read_receipt("r1", requester="b")["status"] \
        == "not_available"
    replay = store.record(run_id="r1", owner="a", revision="rev1",
                          outcome="pass", artifact="one")
    assert replay["revision"] == "rev1"
    bad = store.record(run_id="  ", owner="a", revision="r",
                       outcome="p", artifact="x")
    assert bad["status"] == "invalid"


def test_whitespace_recipient_and_summary_refused():
    store = EvidenceStore()
    assert store.share_lesson(recipient="   ", summary="sum")["status"] == "invalid"
    assert store.read_lesson(requester="   ")["status"] == "not_available"
    assert store.share_lesson(recipient="r", summary="  ")["status"] == "invalid"


def test_surrogate_and_unhashable_typed():
    store = EvidenceStore()
    out = store.record(run_id="r", owner="a", revision="v",
                       outcome="pass", artifact="bad\ud800x")
    assert out["status"] == "invalid"
    assert store.read_receipt(["r"], requester="a")["status"] == "not_available"


def test_m16_padded_owner():
    from forge.experiment_evidence import EvidenceStore
    s=EvidenceStore(); s.record(run_id="r",owner="ann",revision="1",outcome="ok",artifact="x")
    assert s.read_receipt("r",requester=" ann ")["status"]=="ok"


def test_m16_ci_trigger():
    from forge.experiment_evidence import EvidenceStore
    assert EvidenceStore().read_lesson(requester="x")["status"]=="not_available"


def test_m16_revoked_never_visible():
    store = _store()
    store.revoke_lesson()
    assert store.read_lesson(requester="dave") == {"status": "not_available"}
