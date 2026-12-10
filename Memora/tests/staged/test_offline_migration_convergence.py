"""Full actual Alembic head on discarded SQLite fixtures only."""
from __future__ import annotations

from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from scripts import run_migrations
from storage.relational.base import Base
from storage.relational.models import EventLog


class OfflineMigrationConvergence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        guard = patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden"))
        guard.start()
        self.addCleanup(guard.stop)

    def engine(self, name):
        engine = create_engine(f"sqlite:///{(self.root / name).as_posix()}")
        self.addCleanup(engine.dispose)
        return engine

    def full(self, engine, logs):
        with patch.dict("os.environ", {"MEMORA_MIGRATION_LOCK_FILE": str(self.root/"migration.lock")}):
            return run_migrations.run(engine=engine, log=logs.append)

    def add_fixture_events(self, engine):
        with Session(engine) as db:
            db.add_all([
                EventLog(event_id="owned-local-pending", event_type="owned.stage", tenant_id="default",
                         payload={"fixture": "pending"}, cloud_synced=False),
                EventLog(event_id="owned-local-confirmed", event_type="owned.stage", tenant_id="default",
                         payload={"fixture": "confirmed"}, cloud_synced=True),
            ])
            db.commit()

    def assert_fixture_events_preserved(self, engine):
        engine.dispose()
        with Session(engine) as db:
            actual = [(r.event_id, r.cloud_synced, r.payload.get("fixture"))
                      for r in db.query(EventLog).order_by(EventLog.id).all()]
        self.assertEqual(actual, [("owned-local-pending", False, "pending"),
                                  ("owned-local-confirmed", True, "confirmed")])

    def test_fresh_all_revisions_reach_head_and_repeat_is_idempotent(self):
        engine = self.engine("fresh.db")
        head = ScriptDirectory.from_config(Config(str(run_migrations.DEFAULT_CONFIG_PATH))).get_current_head()
        log = []
        self.assertEqual(self.full(engine, log), (None, head))
        self.add_fixture_events(engine)
        self.assertEqual(self.full(engine, log), (head, head))
        self.assert_fixture_events_preserved(engine)
        self.assertEqual(log, [f"MEMORA-MIGRATION before=none after={head} status=at-head",
                               f"MEMORA-MIGRATION before={head} after={head} status=at-head"])
        cols = {c["name"] for c in inspect(engine).get_columns("event_log")}
        self.assertTrue({"event_id", "target_agent", "cloud_synced"} <= cols)

    def test_drifted_fixture_keeps_event_ids_and_false_or_true_cloud_flags(self):
        engine = self.engine("drifted.db")
        Base.metadata.create_all(engine)
        self.add_fixture_events(engine)
        config = Config(str(run_migrations.DEFAULT_CONFIG_PATH))
        config.attributes["connection"] = engine
        old = "a1d4c7e9f2b3"
        command.stamp(config, old)
        head = ScriptDirectory.from_config(config).get_current_head()
        log = []
        self.assertEqual(self.full(engine, log), (old, head))
        self.assertEqual(self.full(engine, log), (head, head))
        self.assert_fixture_events_preserved(engine)
        indexes = {i["name"] for i in inspect(engine).get_indexes("memory_records")}
        self.assertIn("uq_memory_dedupe_key", indexes)

    def test_wrong_local_revision_tree_does_not_report_at_head(self):
        engine = self.engine("bad-local-fixture.db")
        branch = self.root / "intentionally-broken-fixture"
        (branch / "versions").mkdir(parents=True)
        (branch / "env.py").write_text(
            "from alembic import context\n"
            "engine = context.config.attributes['connection']\n"
            "with engine.connect() as conn:\n"
            "    context.configure(connection=conn)\n"
            "    with context.begin_transaction():\n"
            "        context.run_migrations()\n", encoding="utf-8")
        (branch / "versions" / "one.py").write_text(
            "revision = 'ownedbroken01'\ndown_revision = None\n"
            "def upgrade():\n"
            "    raise RuntimeError('fixture migration revision could not apply')\n"
            "def downgrade():\n    pass\n", encoding="utf-8")
        config = self.root / "fixture.ini"
        config.write_text(f"[alembic]\nscript_location = {branch}\n", encoding="utf-8")
        logs = []
        with patch.dict("os.environ", {"MEMORA_MIGRATION_LOCK_FILE": str(self.root/"migration.lock")}):
            with self.assertRaisesRegex(RuntimeError, "fixture migration revision"):
                run_migrations.run(engine=engine, config_path=config, log=logs.append)
        self.assertEqual(logs, [])
