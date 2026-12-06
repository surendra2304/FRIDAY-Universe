"""
Unit tests for the task-level Memora lesson in AutonomousDAGOrchestrator
(TASK-P11-20: Forge first self-upgrade slice with live proof).

Per-node learn_from_outcome records already exist; the slice adds exactly one
task-level record per execute_dag run, summarising the whole task.
"""

from unittest.mock import patch

import pytest

from app.agents.orchestrator import AutonomousDAGOrchestrator
from app.dag.models import DAGGraph, DAGNode, DAGPhase


def _graph() -> DAGGraph:
    graph = DAGGraph(graph_id="g1", title="lesson test")
    graph.add_node(DAGNode(node_id="n1", title="one", phase=DAGPhase.CONTRACTS))
    graph.add_node(
        DAGNode(
            node_id="n2",
            title="two",
            phase=DAGPhase.IMPLEMENTATION,
            dependencies=("n1",),
        )
    )
    return graph


def _task_calls(mock_memora, task_id: str):
    return [
        call
        for call in mock_memora.learn_from_outcome.call_args_list
        if call.kwargs.get("task_name") == task_id
    ]


@pytest.mark.asyncio
async def test_task_level_lesson_written_once_on_success():
    # execute_dag uses no instance state, so build without __init__ to keep
    # this test free of the full OrchestratorCore construction.
    orch = object.__new__(AutonomousDAGOrchestrator)
    with patch("app.agents.orchestrator.memora_client") as mock_memora:
        result = await orch.execute_dag(task_id="task-abc", graph=_graph())

    assert result.success is True
    assert result.nodes_executed == 2
    task_calls = _task_calls(mock_memora, "task-abc")
    assert len(task_calls) == 1
    assert task_calls[0].kwargs["status"] == "success"
    node_calls = [
        call
        for call in mock_memora.learn_from_outcome.call_args_list
        if call.kwargs.get("task_name", "").startswith("task-abc:")
    ]
    assert len(node_calls) == 2


@pytest.mark.asyncio
async def test_task_level_lesson_failure_status():
    orch = object.__new__(AutonomousDAGOrchestrator)
    with (
        patch("app.agents.orchestrator.memora_client") as mock_memora,
        patch(
            "app.agents.orchestrator.DagScheduler.mark_passed",
            side_effect=RuntimeError("boom"),
        ),
    ):
        result = await orch.execute_dag(task_id="task-fail", graph=_graph())

    assert result.success is False
    task_calls = _task_calls(mock_memora, "task-fail")
    assert len(task_calls) == 1
    assert task_calls[0].kwargs["status"] == "failure"
