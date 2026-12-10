"""Real scoped ORM query and promotion on an owned, disposable SQLite store."""
from __future__ import annotations

from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from core.identity.service import IdentityService
from core.memory.promotion import ACTION_DEMOTED, ACTION_PROMOTED, MemoryPromotionService
from storage.relational.access_scope import scope_memory_query, shared_membership
from storage.relational.base import Base
from storage.relational.models import AuditLog, LifecycleState, MemoryRecord, MemoryScopeType, MemoryType, NamespaceType


class OfflineScopeReopen(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.uri = f"sqlite:///{(Path(tmp.name) / 'owned-scope.db').as_posix()}"
        sock = patch.object(socket.socket, "connect", side_effect=AssertionError("offline fixture"))
        sock.start()
        self.addCleanup(sock.stop)
        engine = create_engine(self.uri)
        try:
            Base.metadata.create_all(engine)
            with Session(engine) as db:
                synthetic = {name: IdentityService.register_agent(db, name)
                             for name in ("stratex", "forge", "sentinel", "intelx")}
                author = synthetic["stratex"]
                ns = IdentityService.resolve_namespace(db, "memora://stratex/private",
                    owner_agent_id=author.id, default_type=NamespaceType.AGENT_PRIVATE, tenant_id="default")
                primary = MemoryRecord(tenant_id="default", namespace_id=ns.id, owner_id=author.id,
                    owner_agent=author.name, scope=MemoryScopeType.PRIVATE, memory_type=MemoryType.EPISODIC,
                    content_text="owned fixture primary marker", lifecycle_state=LifecycleState.ACTIVE, provenance={})
                control = MemoryRecord(tenant_id="default", namespace_id=ns.id, owner_id=author.id,
                    owner_agent=author.name, scope=MemoryScopeType.PRIVATE, memory_type=MemoryType.EPISODIC,
                    content_text="owned fixture unrelated marker", lifecycle_state=LifecycleState.ACTIVE, provenance={})
                db.add_all([primary, control])
                db.commit()
                self.mid, self.control = primary.id, control.id
        finally:
            engine.dispose()

    def visible(self, db, actor):
        query = db.query(MemoryRecord).filter(MemoryRecord.tenant_id == "default")
        return {record.id for record in scope_memory_query(query, actor).all()}

    def test_share_reopen_read_and_revert_have_linked_persisted_evidence(self):
        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                self.assertEqual(self.visible(db, "stratex"), {self.mid, self.control})
                self.assertEqual(self.visible(db, "forge"), set())
                MemoryPromotionService.promote_scope(db, owner_name="stratex", memory_id=self.mid,
                                                    target_scope="SHARED", shared_with=["forge"])
        finally:
            engine.dispose()

        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                self.assertEqual(self.visible(db, "forge"), {self.mid})
                self.assertEqual(self.visible(db, "sentinel"), set())
                self.assertEqual(self.visible(db, None), set())
                self.assertEqual(shared_membership(db, self.mid), ["forge"])
                change = MemoryPromotionService.revert_scope(
                    db, actor_name="stratex", memory_id=self.mid, reason="fixture scope correction")
                self.assertEqual(change["scope"], "PRIVATE")
        finally:
            engine.dispose()

        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                self.assertEqual(self.visible(db, "stratex"), {self.mid, self.control})
                self.assertEqual(self.visible(db, "forge"), set())
                self.assertEqual(shared_membership(db, self.mid), [])
                events = db.query(AuditLog).filter(AuditLog.memory_id == self.mid).all()
                promotion = [e for e in events if e.action == ACTION_PROMOTED]
                demotion = [e for e in events if e.action == ACTION_DEMOTED]
                self.assertEqual(len(promotion), 1)
                self.assertEqual(len(demotion), 1)
                self.assertEqual(demotion[0].details["reverts_audit_id"], promotion[0].id)
        finally:
            engine.dispose()

    def test_failed_lesson_retry_reuses_copy_and_keeps_one_audit_after_reopen(self):
        with patch("core.security.provenance.get_provenance_secret", return_value="owned-signing-fixture"), \
             patch("core.memory.promotion._upsert_copy_embedding", return_value=True) as index:
            engine = create_engine(self.uri)
            try:
                with Session(engine) as db:
                    row = db.get(MemoryRecord, self.mid)
                    row.provenance = {"failed_experiment": True}
                    row.content_hash = "owned-content-fingerprint"
                    db.commit()
                    first = MemoryPromotionService.promote_scope(
                        db, owner_name="stratex", memory_id=self.mid, target_scope="UNIVERSAL",
                    )
            finally:
                engine.dispose()
            engine = create_engine(self.uri)
            try:
                with Session(engine) as db:
                    repeat = MemoryPromotionService.promote_scope(
                        db, owner_name="stratex", memory_id=self.mid, target_scope="UNIVERSAL",
                    )
                    audit = db.query(AuditLog).filter_by(memory_id=self.mid, action=ACTION_PROMOTED).all()
                    self.assertEqual(len(audit), 1)
                    self.assertEqual(first["status"], "promoted_dual_copy")
                    self.assertEqual(repeat["status"], "already_promoted_dual_copy")
                    self.assertEqual(repeat["universal_copy_id"], first["universal_copy_id"])
                    self.assertEqual(audit[0].details["universal_copy_id"], first["universal_copy_id"])
                    self.assertEqual(self.visible(db, "forge"), {first["universal_copy_id"]})
                    self.assertEqual(db.get(MemoryRecord, self.mid).scope, MemoryScopeType.PRIVATE)
                    self.assertEqual(db.query(MemoryRecord).count(), 3)
            finally:
                engine.dispose()
            index.assert_called_once()

    def test_repeat_need_sweep_reports_only_one_universal_lesson_copy(self):
        with patch("core.security.provenance.get_provenance_secret", return_value="owned-signing-fixture"), \
             patch("core.memory.promotion._upsert_copy_embedding", return_value=True) as index:
            engine = create_engine(self.uri)
            try:
                with Session(engine) as db:
                    IdentityService.register_agent(db, "cortex")
                    row = db.get(MemoryRecord, self.mid)
                    row.provenance = {"failed_experiment": True}
                    row.content_hash = "owned-sweep-fingerprint"
                    db.commit()
                    MemoryPromotionService.promote_scope(
                        db, owner_name="stratex", memory_id=self.mid, target_scope="SHARED",
                        shared_with=["forge", "sentinel"],
                    )
                    for peer in ("forge", "sentinel", "intelx", "cortex"):
                        for _ in range(2):
                            MemoryPromotionService.record_need(db, requester_name=peer, memory_id=self.mid)
                    original = MemoryPromotionService.run_auto_promotion_sweep(db)
                    self.assertEqual([r["status"] for r in original], ["promoted_dual_copy"])
                    self.assertEqual(MemoryPromotionService.run_auto_promotion_sweep(db), [])
                    promotions = db.query(AuditLog).filter_by(memory_id=self.mid, action=ACTION_PROMOTED).all()
                    self.assertEqual(len(promotions), 2)  # Owner share, then one autonomous copy.
                    self.assertEqual(self.visible(db, "cortex"), {original[0]["universal_copy_id"]})
            finally:
                engine.dispose()
            index.assert_called_once()

    def test_three_scopes_change_only_the_selected_record_across_reopens(self):
        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                MemoryPromotionService.promote_scope(db, owner_name="stratex", memory_id=self.mid,
                                                    target_scope="SHARED", shared_with=["forge"])
                MemoryPromotionService.promote_scope(db, owner_name="stratex", memory_id=self.mid,
                                                    target_scope="UNIVERSAL")
        finally:
            engine.dispose()
        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                self.assertEqual(self.visible(db, "forge"), {self.mid})
                self.assertEqual(self.visible(db, "intelx"), {self.mid})
                self.assertEqual(self.visible(db, "stratex"), {self.mid, self.control})
                result = MemoryPromotionService.revert_scope(db, actor_name="stratex", memory_id=self.mid)
                self.assertEqual(result["scope"], "SHARED")
        finally:
            engine.dispose()
        engine = create_engine(self.uri)
        try:
            with Session(engine) as db:
                self.assertEqual(self.visible(db, "forge"), {self.mid})
                self.assertEqual(self.visible(db, "intelx"), set())
                self.assertEqual(self.visible(db, "stratex"), {self.mid, self.control})
        finally:
            engine.dispose()
