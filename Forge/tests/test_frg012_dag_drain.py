"""TASK-FRG-012: the production DAG drain — regression tests.

Root cause (proven against production, 2026-11-16/17): Forge's Oracle
store bound ``task_graphs`` nodes/edges/goal JSON through SQLAlchemy's
``type_=CLOB`` bindparam path. Once a serialized graph passed the async
oracledb driver's direct-bind boundary (~32.7K chars — i.e. the first
post-wave save, once a node result is embedded), the value stored in
Oracle was binary garbage instead of the JSON text (Oracle-side proof:
``LENGTH`` <= 8,016 -> ``IS JSON`` = 1; >= 32,538 -> ``IS JSON`` = 0 for
every production row). The next step's load swallowed the parse failure
(``_loads`` -> ``{}``), producing a graph with zero nodes, and
``ExecutableTaskDAG.is_completed()`` is True for an empty node set — so
the task transitioned RUNNING -> COMPLETED after exactly one node, with
an empty provider summary. The SQLite test backend has no CLOB bind
path, which is why staging ran the same payloads to full DAGs.

These tests pin the three-part fix:

1. ``AsyncDbConnectionWrapper`` binds string CLOB values as chunked
   plain VARCHAR binds seeded with ``TO_CLOB`` — never via the
   corruption-prone typed temp-LOB path.
2. ``StateStore.get_task_graph`` parses nodes/edges strictly: a stored
   payload that is present but unparseable raises instead of silently
   becoming an empty graph.
3. ``OrchestratorCore.step_task`` refuses to run a graph with zero
   nodes, so no silent-empty load path can fake-complete a build again.
"""

from __future__ import annotations

import asyncio

import pytest

import pytest_asyncio

from app.core.config import Settings
from app.core.orchestrator import OrchestratorCore
from app.core.workspace import WorkspaceManager
from app.memory.db import AsyncDbConnectionWrapper
from app.memory.models import TaskEdge, TaskEntity, TaskGraph, TaskNode, TaskState
from app.memory.sqlite_test_backend import SQLiteTestDatabase
from app.memory.state_store import StateStore

GARBAGE = "\x01\x01\x01\x01\x00\x00\x00\x00binary-garbage-not-json"


@pytest_asyncio.fixture
async def state_store(temp_dir) -> StateStore:
    """StateStore over the test-only SQLite backend (the conftest
    ``state_store`` fixture predates the Oracle-only DatabaseManager)."""
    db = SQLiteTestDatabase(temp_dir / "frg012.db")
    await db.init_db()
    return StateStore(db)


# ---------------------------------------------------------------------------
# 1. Chunked CLOB binds (Oracle wrapper)
# ---------------------------------------------------------------------------


class _FakeResult:
    rowcount = 1


class _FakeConn:
    """Minimal stand-in for a SQLAlchemy AsyncConnection: records calls."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    async def execute(self, stmt, params):
        self.calls.append((str(stmt), dict(params)))
        return _FakeResult()


async def _run_wrapper(query: str, params: dict, clob_params: tuple[str, ...]):
    conn = _FakeConn()
    wrapper = AsyncDbConnectionWrapper(conn)  # type: ignore[arg-type]
    await wrapper.execute(query, params, clob_params=clob_params)
    assert len(conn.calls) == 1
    return conn.calls[0]


@pytest.mark.asyncio
async def test_clob_value_over_boundary_is_chunked():
    value = "x" * 45_000
    sql, params = await _run_wrapper(
        "INSERT INTO task_graphs (id, nodes) VALUES (:id, :nodes)",
        {"id": "g1", "nodes": value},
        clob_params=("nodes",),
    )
    assert "TO_CLOB(:nodes__c0)" in sql
    assert "||" in sql
    assert "nodes" not in params  # original key replaced by chunk binds
    chunk_keys = sorted(k for k in params if k.startswith("nodes__c"))
    assert len(chunk_keys) == 57  # ceil(45000 / 800)
    assert all(len(params[k]) <= 800 for k in chunk_keys)
    reassembled = "".join(params[k] for k in chunk_keys)
    assert reassembled == value
    assert params["id"] == "g1"  # non-CLOB params untouched


@pytest.mark.asyncio
async def test_clob_small_value_single_chunk():
    value = '{"a": 1}'
    sql, params = await _run_wrapper(
        "UPDATE task_graphs SET nodes = :nodes WHERE id = :id",
        {"id": "g1", "nodes": value},
        clob_params=("nodes",),
    )
    assert sql.count("TO_CLOB(:nodes__c0)") == 1
    assert "||" not in sql
    assert params == {"id": "g1", "nodes__c0": value}


@pytest.mark.asyncio
async def test_clob_non_string_keeps_typed_bind():
    sql, params = await _run_wrapper(
        "UPDATE task_graphs SET nodes = :nodes WHERE id = :id",
        {"id": "g1", "nodes": None},
        clob_params=("nodes",),
    )
    assert ":nodes" in sql and "nodes__c0" not in sql
    assert params == {"id": "g1", "nodes": None}


@pytest.mark.asyncio
async def test_clob_rewrite_does_not_touch_prefixed_params():
    sql, params = await _run_wrapper(
        "UPDATE t SET nodes = :nodes, nodes_count = :nodes_count WHERE id = :id",
        {"id": "g1", "nodes": "abc", "nodes_count": 3},
        clob_params=("nodes",),
    )
    assert ":nodes_count" in sql
    assert params["nodes_count"] == 3
    assert params["nodes__c0"] == "abc"


@pytest.mark.asyncio
async def test_clob_rewrite_applies_to_every_occurrence():
    # The task_graphs MERGE references each CLOB bind once in its USING
    # clause; other statements (e.g. a plain UPDATE ... SET + a RETURNING
    # or a repeated reference) must be rewritten at every occurrence.
    sql, params = await _run_wrapper(
        "UPDATE t SET a = :payload WHERE b = :payload",
        {"payload": "y" * 900},
        clob_params=("payload",),
    )
    assert sql.count("TO_CLOB(:payload__c0)") == 2
    assert params["payload__c0"] + params["payload__c1"] == "y" * 900


# ---------------------------------------------------------------------------
# 2 + 3. Strict graph load and the step_task drain reproduction
# ---------------------------------------------------------------------------


def _graph(task_id: str, *, nodes: int = 2, big_result: bool = False) -> TaskGraph:
    graph = TaskGraph(project_id=task_id, goal="build a thing")
    previous: TaskNode | None = None
    for index in range(nodes):
        node = TaskNode(title=f"stage-{index}", assigned_agent="planner")
        if big_result and index == 0:
            node.result = {"spec": "s" * 45_000}
        if previous is not None:
            node.dependencies.append(previous.id)
            graph.edges.append(TaskEdge(source=previous.id, target=node.id))
        graph.nodes[node.id] = node
        previous = node
    return graph


async def _persist_task_and_graph(store: StateStore, temp_dir, graph: TaskGraph):
    task = TaskEntity(goal="build a thing", workspace_path=str(temp_dir))
    await store.create_task(task)
    graph.project_id = task.id
    await store.save_task_graph(graph)
    return task


async def _corrupt_stored_nodes(store: StateStore, graph_id: str) -> None:
    """Simulate the production CLOB corruption directly in the store."""
    async with store.db.connection() as conn:
        await conn.execute(
            "UPDATE task_graphs SET nodes = :nodes WHERE id = :id",
            {"nodes": GARBAGE, "id": graph_id},
        )
        await conn.commit()


def _orchestrator(store: StateStore, temp_dir) -> OrchestratorCore:
    settings = Settings()
    settings.base_dir = temp_dir
    settings.ensure_directories()
    return OrchestratorCore(store=store, wm=WorkspaceManager(settings=settings))


@pytest.mark.asyncio
async def test_get_task_graph_raises_on_corrupt_nodes(state_store: StateStore, temp_dir):
    graph = _graph("placeholder")
    task = await _persist_task_and_graph(state_store, temp_dir, graph)
    await _corrupt_stored_nodes(state_store, graph.id)

    with pytest.raises(ValueError, match="corrupt nodes payload"):
        await state_store.get_task_graph(graph.id)
    # The exact path step_task uses must fail the same way.
    with pytest.raises(ValueError, match="corrupt nodes payload"):
        await state_store.get_latest_task_graph_for_project(task.id)


@pytest.mark.asyncio
async def test_step_task_never_completes_on_corrupt_graph(
    state_store: StateStore, temp_dir
):
    """The drain reproduction: pre-fix, this exact setup transitioned the
    task to COMPLETED with zero further nodes dispatched."""
    graph = _graph("placeholder")
    task = await _persist_task_and_graph(state_store, temp_dir, graph)
    await _corrupt_stored_nodes(state_store, graph.id)

    orchestrator = _orchestrator(state_store, temp_dir)
    with pytest.raises(ValueError):
        await orchestrator.step_task(task.id)

    reloaded = await state_store.get_task(task.id)
    assert reloaded is not None
    assert reloaded.state == TaskState.FAILED
    events = await state_store.get_audit_trail(task.id)
    invalid = [event for event in events if event.event_type == "task.graph_invalid"]
    assert len(invalid) == 1
    assert invalid[0].payload["executed_nodes"] == []


@pytest.mark.asyncio
async def test_step_task_refuses_empty_graph(state_store: StateStore, temp_dir):
    graph = _graph("placeholder", nodes=0)
    task = await _persist_task_and_graph(state_store, temp_dir, graph)

    orchestrator = _orchestrator(state_store, temp_dir)
    with pytest.raises(ValueError, match="contains no nodes"):
        await orchestrator.step_task(task.id)

    reloaded = await state_store.get_task(task.id)
    assert reloaded is not None
    assert reloaded.state == TaskState.FAILED
    events = await state_store.get_audit_trail(task.id)
    assert any(event.event_type == "task.graph_invalid" for event in events)


@pytest.mark.asyncio
async def test_missing_graph_fails_with_receipt_without_dispatch(
    state_store: StateStore, temp_dir
):
    task = TaskEntity(goal="build a thing", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    orchestrator = _orchestrator(state_store, temp_dir)

    with pytest.raises(ValueError, match="not found"):
        await orchestrator.step_task(task.id)

    reloaded = await state_store.get_task(task.id)
    assert reloaded is not None
    assert reloaded.state == TaskState.FAILED
    events = await state_store.get_audit_trail(task.id)
    invalid = [event for event in events if event.event_type == "task.graph_invalid"]
    assert len(invalid) == 1
    assert invalid[0].payload["executed_nodes"] == []


@pytest.mark.asyncio
async def test_large_graph_round_trips_through_store(
    state_store: StateStore, temp_dir
):
    """The store contract the Oracle chunked binds restore: a graph whose
    serialized nodes exceed the old ~32.7K corruption boundary must come
    back intact."""
    graph = _graph("placeholder", big_result=True)
    task = await _persist_task_and_graph(state_store, temp_dir, graph)

    loaded = await state_store.get_latest_task_graph_for_project(task.id)
    assert loaded is not None
    assert len(loaded.nodes) == 2
    first = next(iter(loaded.nodes.values()))
    assert first.result is not None
    assert len(first.result["spec"]) == 45_000


@pytest.mark.asyncio
async def test_large_graph_worker_reload_drains_remaining_nodes_once(
    temp_dir,
):
    """A worker restart after a >32 KB result must retain DAG identity and drain."""
    db_path = temp_dir / "frg012-reload.db"
    first_db = SQLiteTestDatabase(db_path)
    await first_db.init_db()
    first_store = StateStore(first_db)

    graph = _graph("placeholder", big_result=True)
    task = await _persist_task_and_graph(first_store, temp_dir, graph)
    first_node = next(iter(graph.nodes.values()))
    first_node.status = TaskState.COMPLETED
    await first_store.update_task_state(task.id, TaskState.RUNNING)
    await first_store.save_task_graph(graph)

    # Reconstruct both the store and orchestrator as a worker process would.
    reopened_store = StateStore(SQLiteTestDatabase(db_path))
    reopened_graph = await reopened_store.get_latest_task_graph_for_project(task.id)
    assert reopened_graph is not None
    assert list(reopened_graph.nodes) == list(graph.nodes)
    assert [(edge.source, edge.target) for edge in reopened_graph.edges] == [
        (edge.source, edge.target) for edge in graph.edges
    ]
    assert reopened_graph.nodes[first_node.id].status == TaskState.COMPLETED
    assert len(reopened_graph.nodes[first_node.id].result["spec"]) == 45_000

    calls: list[str] = []

    class _Agent:
        provider = None
        state = None

        async def execute_step(self, *, task_id, node_title, context, engine):
            calls.append(node_title)
            return {"status": "success"}

    class _Registry:
        def create_agent(self, role_name):
            return _Agent()

    class _Context:
        def build_agent_context(self, **kwargs):
            return {}

        def record_step_result(self, *args, **kwargs):
            return None

    orchestrator = _orchestrator(reopened_store, temp_dir)
    orchestrator.registry = _Registry()
    orchestrator.context_manager = _Context()

    completed_task, executed = await orchestrator.step_task(task.id)
    assert completed_task.state == TaskState.COMPLETED
    remaining_node = next(node for node in graph.nodes.values() if node.id != first_node.id)
    assert executed == [remaining_node.id]
    assert calls == ["stage-1"]

    # A post-drain retry after a worker reload is idempotent.
    completed_task, executed = await orchestrator.step_task(task.id)
    assert completed_task.state == TaskState.COMPLETED
    assert executed == []
    assert calls == ["stage-1"]

    drained = await reopened_store.get_latest_task_graph_for_project(task.id)
    assert drained is not None
    assert set(drained.nodes) == set(graph.nodes)
    assert all(node.status == TaskState.COMPLETED for node in drained.nodes.values())


@pytest.mark.asyncio
@pytest.mark.parametrize("intervening", [TaskState.CANCELLED, TaskState.BLOCKED, TaskState.COMPLETED])
async def test_invalid_graph_does_not_overwrite_a_newer_state(
    state_store: StateStore, temp_dir, monkeypatch, intervening
):
    task = TaskEntity(goal="fixture", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    await state_store.update_task_state(task.id, TaskState.RUNNING)
    orchestrator = _orchestrator(state_store, temp_dir)
    second_store = StateStore(SQLiteTestDatabase(temp_dir / "frg012.db"))

    async def interrupted_graph_load(task_id):
        await second_store.update_task_state(task_id, intervening)
        raise ValueError("fixture: unreadable graph")

    monkeypatch.setattr(state_store, "get_latest_task_graph_for_project", interrupted_graph_load)
    actual, ran = await orchestrator.step_task(task.id)
    assert actual.state == intervening
    assert ran == []
    assert (await state_store.get_task(task.id)).state == intervening
    assert not any(e.event_type == "task.graph_invalid" for e in await state_store.get_audit_trail(task.id))


@pytest.mark.asyncio
async def test_repeated_poll_keeps_failed_graph_terminal(state_store: StateStore, temp_dir):
    task = TaskEntity(goal="fixture", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    orchestrator = _orchestrator(state_store, temp_dir)
    with pytest.raises(ValueError, match="not found"):
        await orchestrator.step_task(task.id)

    for _ in range(2):
        actual, ran = await orchestrator.step_task(task.id)
        assert actual.state == TaskState.FAILED
        assert ran == []
    events = await state_store.get_audit_trail(task.id)
    assert sum(e.event_type == "task.graph_invalid" for e in events) == 1
    assert sum(e.event_type == "task.state_changed.failed" for e in events) == 1


@pytest.mark.asyncio
async def test_stale_read_does_not_fail_new_running_revision(
    state_store: StateStore, temp_dir, monkeypatch
):
    task = TaskEntity(goal="fixture", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    await state_store.update_task_state(task.id, TaskState.RUNNING)
    orchestrator = _orchestrator(state_store, temp_dir)
    second_store = StateStore(SQLiteTestDatabase(temp_dir / "frg012.db"))

    async def interrupted_graph_load(task_id):
        await second_store.update_task_state(task_id, TaskState.BLOCKED)
        await second_store.update_task_state(task_id, TaskState.RUNNING, progress_percentage=25)
        raise ValueError("fixture: stale graph result")

    monkeypatch.setattr(state_store, "get_latest_task_graph_for_project", interrupted_graph_load)
    current, ran = await orchestrator.step_task(task.id)
    assert current.state == TaskState.RUNNING
    assert current.progress_percentage == 25
    assert ran == []
    assert not any(e.event_type == "task.graph_invalid" for e in await state_store.get_audit_trail(task.id))


@pytest.mark.asyncio
async def test_graph_failure_receipt_and_state_rollback_together(
    state_store: StateStore, temp_dir, monkeypatch
):
    task = TaskEntity(goal="fixture", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    running = await state_store.update_task_state(task.id, TaskState.RUNNING)
    original_insert = state_store._insert_event

    async def fail_on_second_receipt(conn, event):
        if event.event_type == "task.graph_invalid":
            raise RuntimeError("fixture: audit insert was interrupted")
        await original_insert(conn, event)

    monkeypatch.setattr(state_store, "_insert_event", fail_on_second_receipt)
    with pytest.raises(RuntimeError, match="audit insert was interrupted"):
        await state_store.fail_invalid_running_graph(running, "fixture: corrupt")
    assert (await state_store.get_task(task.id)).state == TaskState.RUNNING
    assert await state_store.get_audit_trail(task.id) == []


@pytest.mark.asyncio
async def test_two_workers_cannot_both_commit_a_graph_failure(state_store: StateStore, temp_dir):
    task = TaskEntity(goal="fixture", workspace_path=str(temp_dir))
    await state_store.create_task(task)
    running = await state_store.update_task_state(task.id, TaskState.RUNNING)
    peer = StateStore(SQLiteTestDatabase(temp_dir / "frg012.db"))
    verdicts = await asyncio.gather(
        state_store.fail_invalid_running_graph(running, "fixture: corrupt"),
        peer.fail_invalid_running_graph(running, "fixture: corrupt"),
    )
    assert sorted(verdicts) == [False, True]
    assert (await peer.get_task(task.id)).state == TaskState.FAILED
    events = await peer.get_audit_trail(task.id)
    assert [e.event_type for e in events] == ["task.state_changed.failed", "task.graph_invalid"]
