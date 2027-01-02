"""UTP-167: revocation keeps independent evidence owner-scoped."""
import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.experiment_evidence import EvidenceStore, MAX_RECEIPTS


def _store():
    store = EvidenceStore()
    store.record(run_id="r1", owner="alice", revision="rev1",
                 outcome="pass", artifact="artifact-one")
    store.record(run_id="r2", owner="bob", revision="rev2",
                 outcome="fail", artifact="artifact-two")
    store.record(run_id="r3", owner="carol", revision="rev3",
                 outcome="pass", artifact="uncoupled")
    store.share_lesson(owner="alice", recipient="dave",
                       summary="allowed summary")
    return store


def test_receipts_owner_only_exact_fields_no_artifact():
    store = _store()
    one = store.read_receipt("r1", requester="alice")
    assert one["revision"] == "rev1" and one["outcome"] == "pass"
    assert one["digest"] == hashlib.sha256(b"artifact-one").hexdigest()
    assert "artifact" not in one
    assert store.read_receipt("r1", requester="bob") == {
        "status": "not_available"}
    two = store.read_receipt("r2", requester="bob")
    assert two["revision"] == "rev2" and two["outcome"] == "fail"
    assert "artifact" not in two


def test_revocation_hides_summary_and_artifact():
    store = _store()
    assert store.read_lesson(requester="dave")["summary"] \
        == "allowed summary"
    assert store.revoke_lesson(requester="alice") == {"status": "ok"}
    assert store.read_lesson(requester="dave") == {
        "status": "not_available"}
    assert store.read_receipt("r1", requester="dave")["status"] \
        == "not_available"
    owner_view = store.read_receipt("r1", requester="alice")
    assert owner_view["status"] == "ok" and "artifact" not in owner_view


def test_uncoupled_unchanged_after_revocation():
    store = _store()
    before = store.read_receipt("r3", requester="carol")
    store.revoke_lesson(requester="alice")
    assert store.read_receipt("r3", requester="carol") == before
    assert store.read_receipt("r1", requester="alice")["status"] == "ok"


def test_duplicate_run_id_conflict_rejected_exact_replay_only():
    store = EvidenceStore()
    first = store.record(run_id="r1", owner="a", revision="rev1",
                         outcome="pass", artifact="one")
    assert "artifact" not in first
    conflict = store.record(run_id="r1", owner="b", revision="rev9",
                            outcome="fail", artifact="two")
    assert conflict == {"status": "conflict"}
    assert store.read_receipt("r1", requester="a")["revision"] == "rev1"
    assert store.read_receipt("r1", requester="b")["status"] \
        == "not_available"
    replay = store.record(run_id=" r1 ", owner=" a ", revision="rev1",
                          outcome="pass", artifact="one")
    assert replay["revision"] == "rev1"
    # Exact-artifact semantics: padding is significant.
    padded = store.record(run_id="r1", owner="a", revision="rev1",
                          outcome="pass", artifact=" one ")
    assert padded == {"status": "conflict"}
    bad = store.record(run_id="  ", owner="a", revision="r",
                       outcome="p", artifact="x")
    assert bad == {"status": "invalid"}


def test_lesson_bound_to_owner_no_overwrite_no_resurrection():
    store = _store()
    # Non-owner / unknown owner cannot share.
    assert store.share_lesson(owner="mallory", recipient="eve",
                              summary="hijacked")["status"] \
        in ("conflict", "not_available")
    # Owner cannot silently overwrite the active lesson.
    assert store.share_lesson(owner="alice", recipient="mallory",
                              summary="hijacked") == {"status": "conflict"}
    assert store.read_lesson(requester="dave")["summary"] \
        == "allowed summary"
    assert store.read_lesson(requester="mallory")["status"] \
        == "not_available"
    # Identical replay is idempotent.
    assert store.share_lesson(owner="alice", recipient="dave",
                              summary="allowed summary") == {"status": "ok"}
    # Only the owner may revoke; others change nothing.
    assert store.revoke_lesson(requester="dave") == {
        "status": "not_available"}
    assert store.revoke_lesson(requester="mallory") == {
        "status": "not_available"}
    assert store.read_lesson(requester="dave")["status"] == "ok"
    assert store.revoke_lesson(requester="alice") == {"status": "ok"}
    assert store.revoke_lesson(requester="alice") == {"status": "ok"}
    # Share after revoke does not resurrect.
    assert store.share_lesson(owner="alice", recipient="dave",
                              summary="back") == {"status": "conflict"}
    assert store.read_lesson(requester="dave") == {
        "status": "not_available"}


def test_share_requires_receipt_owner():
    store = EvidenceStore()
    assert store.share_lesson(owner="alice", recipient="dave",
                              summary="s") == {"status": "not_available"}
    assert store.read_lesson(requester="dave")["status"] \
        == "not_available"


def test_whitespace_recipient_and_summary_refused():
    store = EvidenceStore()
    store.record(run_id="r", owner="a", revision="v", outcome="p",
                 artifact="x")
    assert store.share_lesson(owner="a", recipient="   ",
                              summary="sum")["status"] == "invalid"
    assert store.read_lesson(requester="   ")["status"] == "not_available"
    assert store.share_lesson(owner="a", recipient="r",
                              summary="  ")["status"] == "invalid"


def test_surrogate_every_field_refused_never_echoed():
    base = dict(run_id="r", owner="a", revision="v", outcome="pass",
                artifact="x")
    for field in base:
        kw = dict(base)
        kw[field] = "bad\ud800x"
        out = EvidenceStore().record(**kw)
        assert out == {"status": "invalid"}, field
    store = EvidenceStore()
    store.record(**base)
    assert store.share_lesson(owner="a", recipient="d\ud800",
                              summary="s") == {"status": "invalid"}
    assert store.share_lesson(owner="a", recipient="d",
                              summary="s\ud800") == {"status": "invalid"}
    assert store.read_receipt("r\ud800", requester="a") == {
        "status": "not_available"}
    assert store.read_receipt("r", requester="a\ud800") == {
        "status": "not_available"}
    # Invalid record never echoes unvalidated identity, incl. unhashable.
    assert store.record(run_id=["r"], owner="a", revision="v",
                        outcome="p", artifact="x") == {"status": "invalid"}
    assert store.read_receipt(["r"], requester="a") == {
        "status": "not_available"}


def test_unbounded_fields_refused():
    store = EvidenceStore()
    assert store.record(run_id="x" * 1000000, owner="a", revision="v",
                        outcome="p", artifact="x") == {"status": "invalid"}
    assert store.record(run_id="r", owner="a", revision="v", outcome="p",
                        artifact="x" * 1000000) == {"status": "invalid"}
    store.record(run_id="r", owner="a", revision="v", outcome="p",
                 artifact="x")
    assert store.share_lesson(owner="a", recipient="d",
                              summary="s" * 100000) == {"status": "invalid"}


def test_identity_canonicalisation_and_credential_refusal():
    store = EvidenceStore()
    ok = store.record(run_id="token-1", owner=" ann ", revision="v1",
                      outcome="pass", artifact="x")
    assert ok["status"] == "ok" and ok["owner"] == "ann"
    assert store.read_receipt(" token-1 ", requester="ann")["status"] \
        == "ok"
    for bad_id in ("password=hunter2", "sk-abcdefgh1234", "a\u200bb",
                   "\u0301", "x" * 129):
        out = store.record(run_id=bad_id, owner="a", revision="v",
                           outcome="p", artifact="x")
        assert out == {"status": "invalid"}, bad_id
        assert bad_id not in str(out)


def test_hostile_subclass_refused_without_caller_code():
    class Evil(str):
        def strip(self, *args):
            raise RuntimeError("evil-text")

    store = EvidenceStore()
    out = store.record(run_id=Evil("r"), owner="a", revision="v",
                       outcome="p", artifact="x")
    assert out == {"status": "invalid"}
    assert "evil-text" not in str(out)
    store.record(run_id="r", owner="a", revision="v", outcome="p",
                 artifact="x")
    assert store.read_receipt("r", requester=Evil("a")) == {
        "status": "not_available"}


def test_receipt_capacity_bounded():
    store = EvidenceStore()
    for i in range(MAX_RECEIPTS):
        assert store.record(run_id=f"r{i}", owner="a", revision="v",
                            outcome="p", artifact="x")["status"] == "ok"
    assert store.record(run_id="overflow", owner="a", revision="v",
                        outcome="p", artifact="x") == {"status": "invalid"}
    # Replay still works at capacity.
    assert store.record(run_id="r0", owner="a", revision="v",
                        outcome="p", artifact="x")["status"] == "ok"


def test_muse11_credential_run_refused():
    for bad in ("akia123", "aiza123", "sk-ab1"):
        store = EvidenceStore()
        out = store.record(run_id=bad, owner="alice", revision="rev1", outcome="pass", artifact="a")
        assert out["status"] != "ok" and bad not in str(out)
