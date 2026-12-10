"""Verify Memora's real promotion HTTP boundary against a disposable store."""

from contextlib import ExitStack
import os
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from apps.api.routers.v1_promotion import router
from core.identity.service import IdentityService
from core.memory.promotion import ACTION_DEMOTED, ACTION_PROMOTED
from storage.relational.access_scope import scope_memory_query
from storage.relational.base import Base
from storage.relational.models import (
    AuditLog, LifecycleState, MemoryRecord, MemoryScopeType, MemoryType, NamespaceType,
)
from storage.relational.session import get_db


class OfflinePromotionHTTP(unittest.TestCase):
    def test_authenticated_owner_promotes_only_one_record_and_peers_read_expected_scope(self):
        keys = {agent: f"owned-fixture-{agent}" for agent in ("stratex", "forge", "intelx")}
        credentials = {f"{agent.upper()}_API_KEY": key for agent, key in keys.items()}
        credentials.update(MEMORA_ALLOW_ANONYMOUS_DEV="0", MEMORA_MASTER_KEY="")
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, credentials), patch.object(
            socket.socket, "connect", side_effect=AssertionError("external network denied")
        ), ExitStack() as cleanup:
            uri = f"sqlite:///{Path(temp) / 'isolated-promotion.db'}"
            db_engine = create_engine(uri)
            cleanup.callback(db_engine.dispose)
            Base.metadata.create_all(db_engine)
            with Session(db_engine) as db:
                owner = IdentityService.register_agent(db, "stratex")
                IdentityService.register_agent(db, "forge")
                IdentityService.register_agent(db, "intelx")
                namespace = IdentityService.resolve_namespace(
                    db, "memora://stratex/private", owner_agent_id=owner.id,
                    default_type=NamespaceType.AGENT_PRIVATE, tenant_id="default",
                )

                def marker(text):
                    return MemoryRecord(
                        tenant_id="default", namespace_id=namespace.id, owner_id=owner.id,
                        owner_agent=owner.name, scope=MemoryScopeType.PRIVATE,
                        memory_type=MemoryType.EPISODIC, content_text=text,
                        lifecycle_state=LifecycleState.ACTIVE, provenance={},
                    )

                meaningful, control = marker("owned fixture result"), marker("untouched control")
                db.add_all([meaningful, control])
                db.commit()
                selected_id, control_id = meaningful.id, control.id

            app = FastAPI()
            app.include_router(router)

            def fixture_session():
                with Session(db_engine) as db:
                    yield db

            app.dependency_overrides[get_db] = fixture_session

            def headers(agent):
                return {"X-Agent-Name": agent, "X-API-Key": keys[agent]}

            def assert_state(scope, peers, actions):
                # A new ORM session observes only committed state.
                with Session(db_engine) as db:
                    for agent, expected in {
                        "stratex": {selected_id, control_id},
                        **{agent: ({selected_id} if agent in peers else set()) for agent in ("forge", "intelx")},
                    }.items():
                        query = db.query(MemoryRecord).filter_by(tenant_id="default")
                        rows = scope_memory_query(query, agent).all()
                        self.assertEqual({row.id for row in rows}, expected)
                        for row in rows:
                            if row.id == selected_id:
                                self.assertEqual(row.content_text, "owned fixture result")
                                self.assertEqual(row.scope, scope)
                    audit = db.query(AuditLog).filter_by(memory_id=selected_id).all()
                    self.assertCountEqual([e.action for e in audit], actions)
                    self.assertEqual(db.get(MemoryRecord, control_id).scope, MemoryScopeType.PRIVATE)

            promote, revert = "/v1/promotion/promote", "/v1/promotion/revert"
            shared = {"memory_id": selected_id, "target_scope": "SHARED", "shared_with": ["forge"]}
            universal = {"memory_id": selected_id, "target_scope": "UNIVERSAL"}
            assert_state(MemoryScopeType.PRIVATE, set(), [])
            with TestClient(app) as client:
                self.assertEqual(client.post(promote, json=shared).status_code, 401)
                self.assertEqual(client.post(promote, json=shared, headers=headers("forge")).status_code, 403)
                assert_state(MemoryScopeType.PRIVATE, set(), [])

                response = client.post(promote, json=shared, headers=headers("stratex"))
                self.assertEqual((response.status_code, response.json().get("memory_id")), (200, selected_id))
                assert_state(MemoryScopeType.SHARED, {"forge"}, [ACTION_PROMOTED])

                response = client.post(promote, json=universal, headers=headers("stratex"))
                self.assertEqual((response.status_code, response.json().get("memory_id")), (200, selected_id))
                assert_state(MemoryScopeType.UNIVERSAL, {"forge", "intelx"}, [ACTION_PROMOTED] * 2)

                payload = {"memory_id": selected_id, "reason": "fixture scope correction"}
                self.assertEqual(client.post(revert, json=payload, headers=headers("forge")).status_code, 403)
                assert_state(MemoryScopeType.UNIVERSAL, {"forge", "intelx"}, [ACTION_PROMOTED] * 2)
                response = client.post(revert, json=payload, headers=headers("stratex"))
                self.assertEqual((response.status_code, response.json().get("scope")), (200, "SHARED"))
                assert_state(MemoryScopeType.SHARED, {"forge"}, [ACTION_PROMOTED] * 2 + [ACTION_DEMOTED])
