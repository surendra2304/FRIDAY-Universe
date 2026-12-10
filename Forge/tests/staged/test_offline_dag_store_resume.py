"""Use Forge's real state store and planner with a disposable database file."""

import json
from pathlib import Path
import tempfile
import unittest

from app.memory.models import TaskGraph, TaskNode
from app.memory.sqlite_test_backend import SQLiteTestDatabase
from app.memory.state_store import StateStore
from app.planning.graph import ExecutableTaskDAG


class OfflineDagStoreResume(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.db_path = Path(scratch.name) / "graph-fixture.sqlite"
        self.store = StateStore(SQLiteTestDatabase(self.db_path))

    def reopened(self):
        return StateStore(SQLiteTestDatabase(self.db_path))

    def graph(self):
        graph = TaskGraph(id="owned-graph", project_id="owned-task", goal="fixture report")
        for node_id in ("plan", "build", "verify"):
            graph.add_node(TaskNode(id=node_id, title=node_id))
        graph.add_edge("plan", "build")
        graph.add_edge("build", "verify")
        return graph

    async def test_large_graph_reopens_and_drains_in_order_without_replaying_done_node(self):
        graph = self.graph()
        dag = ExecutableTaskDAG(graph)
        self.assertEqual([n.id for n in dag.get_ready_nodes()], ["plan"])
        dag.mark_running("plan")
        dag.mark_completed("plan", {"owned_payload": "a" * 45_000})
        await self.store.save_task_graph(graph)
        ran = []
        for expected in ("build", "verify"):
            fresh_store = self.reopened()
            restored = await fresh_store.get_latest_task_graph_for_project("owned-task")
            self.assertEqual(list(restored.nodes), ["plan", "build", "verify"])
            self.assertEqual([(e.source, e.target) for e in restored.edges],
                             [("plan", "build"), ("build", "verify")])
            self.assertEqual(len(restored.nodes["plan"].result["owned_payload"]), 45_000)
            dag = ExecutableTaskDAG(restored)
            self.assertFalse(dag.is_completed())
            ready = [node.id for node in dag.get_ready_nodes()]
            self.assertEqual(ready, [expected])
            dag.mark_running(expected)
            dag.mark_completed(expected)
            ran.extend(ready)
            await fresh_store.save_task_graph(dag.graph)
        final = await self.reopened().get_task_graph(graph.id)
        self.assertEqual(ran, ["build", "verify"])
        self.assertTrue(ExecutableTaskDAG(final).is_completed())
        self.assertEqual(ExecutableTaskDAG(final).get_ready_nodes(), [])

    async def test_reopen_rejects_partially_persisted_graph_before_ready_selection(self):
        for case, reason in (
            ("missing prerequisite", "missing prerequisite"),
            ("missing leaf", "edge refers to a missing node"),
            ("mismatched node identity", "node key does not match"),
            ("lost active node", "current node is missing"),
        ):
            with self.subTest(case=case):
                graph = self.graph()
                await self.store.save_task_graph(graph)
                nodes = {k: v.model_dump(mode="json") for k, v in graph.nodes.items()}
                current = None
                if case == "missing prerequisite":
                    del nodes["plan"]
                elif case == "missing leaf":
                    del nodes["verify"]
                elif case == "mismatched node identity":
                    nodes["plan"]["id"] = "wrong-fixture-id"
                elif case == "lost active node":
                    current = "absent-fixture-node"
                async with self.store.db.connection() as conn:
                    await conn.execute(
                        "UPDATE task_graphs SET nodes = :nodes, current_node_id = :current WHERE id = :id",
                        {"nodes": json.dumps(nodes), "current": current, "id": graph.id},
                    )
                    await conn.commit()
                with self.assertRaisesRegex(ValueError, reason):
                    await self.reopened().get_latest_task_graph_for_project(graph.project_id)

    async def test_store_distinguishes_missing_and_malformed_rows(self):
        self.assertIsNone(await self.reopened().get_latest_task_graph_for_project("missing-fixture"))
        graph = self.graph()
        await self.store.save_task_graph(graph)
        async with self.store.db.connection() as conn:
            await conn.execute(
                "UPDATE task_graphs SET nodes = :nodes WHERE id = :id",
                {"nodes": '{"incomplete"', "id": graph.id},
            )
            await conn.commit()
        with self.assertRaisesRegex(ValueError, "corrupt nodes payload"):
            await self.reopened().get_latest_task_graph_for_project(graph.project_id)
