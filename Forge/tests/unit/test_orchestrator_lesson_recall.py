"""
Unit tests for the lesson-recall loop in AutonomousDAGOrchestrator
(TASK-P13-10: Forge self-upgrade slice 2 with live proof).

Slice 1 (TASK-P11-20) writes one task-level Memora lesson per execute_dag
run, but two gaps left the loop open:

  1. execute_dag never recalled anything — the only recall site was
     BaseAgent.prompt_model, and the DAG loop prompts no model.
  2. The slice-1 lesson was unrecallable anyway: its content held only the
     task id plus nodes_executed/progress, and recall_memories scores by
     token overlap with the query, so no real prompt ever matched it.

Slice 2 recalls before the wave loop (from the graph title + node titles +
target files), carries the block on DAGExecutionResult.lessons_applied, and
writes the descriptive words into the task-level lesson so a future similar
task recalls it.
"""

from pathlib import Path
from unittest.mock import patch

import pytest

from app.agents.orchestrator import AutonomousDAGOrchestrator
from app.dag.models import DAGGraph, DAGNode, DAGPhase
from forge_upgrade.memora_client import MemoraClient


def _graph() -> DAGGraph:
    graph = DAGGraph(graph_id="g2", title="Synthesis DAG: contract models")
    graph.add_node(
        DAGNode(
            node_id="phase_contracts",
            title="Synthesize Types and Contract Interfaces",
            phase=DAGPhase.CONTRACTS,
            target_files=("models.py",),
        )
    )
    graph.add_node(
        DAGNode(
            node_id="phase_tests",
            title="Synthesize Unit Tests",
            phase=DAGPhase.TESTS,
            dependencies=("phase_contracts",),
            target_files=("test_models.py",),
        )
    )
    return graph


@pytest.mark.asyncio
async def test_lessons_recalled_before_dag_run_and_carried_on_result():
    orch = object.__new__(AutonomousDAGOrchestrator)
    block = "[MEMORA SELF-UPGRADE CONTEXT]\n- prior failure to avoid"
    with patch("app.agents.orchestrator.memora_client") as mock_memora:
        mock_memora.build_self_upgrade_context.return_value = block
        result = await orch.execute_dag(task_id="task-recall", graph=_graph())

    assert result.success is True
    assert result.lessons_applied == block
    # Recalled exactly once, before the run, from the task's own words.
    assert mock_memora.build_self_upgrade_context.call_count == 1
    query = mock_memora.build_self_upgrade_context.call_args.args[1]
    assert "Synthesize Types and Contract Interfaces" in query
    assert "models.py" in query


@pytest.mark.asyncio
async def test_recall_failure_never_fails_task():
    orch = object.__new__(AutonomousDAGOrchestrator)
    with patch("app.agents.orchestrator.memora_client") as mock_memora:
        mock_memora.build_self_upgrade_context.side_effect = RuntimeError("memora down")
        result = await orch.execute_dag(task_id="task-norecall", graph=_graph())

    assert result.success is True
    assert result.nodes_executed == 2
    assert result.lessons_applied == ""


@pytest.mark.asyncio
async def test_task_lesson_write_carries_descriptive_words():
    orch = object.__new__(AutonomousDAGOrchestrator)
    with patch("app.agents.orchestrator.memora_client") as mock_memora:
        mock_memora.build_self_upgrade_context.return_value = ""
        await orch.execute_dag(task_id="task-words", graph=_graph())

    task_calls = [
        call
        for call in mock_memora.learn_from_outcome.call_args_list
        if call.kwargs.get("task_name") == "task-words"
    ]
    assert len(task_calls) == 1
    actions = task_calls[0].kwargs["actions_taken"]
    assert "nodes_executed=2" in actions
    # Descriptive words from the work itself, so a future similar task
    # recalls this lesson by token overlap.
    assert "Synthesize Types and Contract Interfaces" in actions
    assert "models.py" in actions


def test_slice2_lesson_is_recallable_and_slice1_shape_is_not(tmp_path: Path):
    """Round-trip against the real client (temp SQLite, no Oracle spool).

    The slice-1-shaped lesson (task id + counts only) scores 0 against a
    realistic similar-work query and is never returned; the slice-2-shaped
    lesson (same counts + node titles + file names) surfaces first.
    """
    client = MemoraClient(db_path=tmp_path / "memora.db")
    client.learn_from_outcome(
        agent_name="forge",
        task_name="old-task",
        status="success",
        actions_taken="nodes_executed=2 progress=1.00",
        domain="code_synthesis",
    )
    client.learn_from_outcome(
        agent_name="forge",
        task_name="new-task",
        status="success",
        actions_taken=(
            "nodes_executed=2 progress=1.00 work=Synthesize Types and "
            "Contract Interfaces models.py"
        ),
        domain="code_synthesis",
    )

    recalled = client.recall_memories(
        agent_name="forge",
        query="Synthesize Types and Contract Interfaces for models.py",
        domain="code_synthesis",
    )
    texts = [r["content_text"] for r in recalled]
    assert any("task=new-task" in t for t in texts)
    assert not any("task=old-task" in t for t in texts)
