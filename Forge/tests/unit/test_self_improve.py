"""
Unit and API integration tests for Self-Improvement Engine.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.improvement.models import ProposalStatus
from app.improvement.self_improve import SelfImprovementEngine
from app.main import app
from app.memory.db import DatabaseManager
from app.memory.models import TaskEntity, TaskState
from app.memory.state_store import StateStore


@pytest.mark.asyncio
async def test_self_improvement_engine_clustering(test_db_manager: DatabaseManager):
    # TASK-P22-210 (FOR-003): Oracle Autonomous Database is Forge's only
    # backend and DatabaseManager takes no db_path argument. The
    # test_db_manager fixture (Forge/tests/conftest.py) constructs it the
    # Oracle-only way and skips when no live Oracle DSN is configured, so
    # the suite stays green in hermetic environments (the contracts job
    # has no DSN). Same fixture pattern as test_tasks_enhanced_api.py.
    db_mgr = test_db_manager
    store = StateStore(db_mgr)

    # Insert failures
    t1 = TaskEntity(
        id="task_fail_dep",
        goal="FastAPI app",
        workspace_path="w1",
        state=TaskState.FAILED,
        error_message="ModuleNotFoundError: No module named 'jwt'",
    )
    t2 = TaskEntity(
        id="task_fail_syntax",
        goal="CLI tool",
        workspace_path="w2",
        state=TaskState.FAILED,
        error_message="SyntaxError: invalid syntax in main.py line 4",
    )
    await store.save_task(t1)
    await store.save_task(t2)

    engine = SelfImprovementEngine(db=db_mgr)
    report = await engine.generate_weekly_report(days=7)

    assert report.total_tasks_analyzed >= 2
    assert report.total_failures_identified >= 2
    assert "missing_dependencies" in report.failure_clusters
    assert "syntax_errors" in report.failure_clusters
    assert len(report.proposals) >= 2

    # Verify safety: proposal is PROPOSED, not yet APPLIED
    first_prop = report.proposals[0]
    assert first_prop.status == ProposalStatus.PROPOSED

    # Apply proposal with explicit approval
    applied = engine.apply_proposal(first_prop.id)
    assert applied is not None
    assert applied.status == ProposalStatus.APPLIED
    assert applied.applied_at is not None


@pytest.mark.asyncio
async def test_improvement_api_endpoints(test_db_manager: DatabaseManager):
    # The app lifespan runs db_manager.init_db() and
    # /api/improvement/report reads through the module-level engine, so
    # this test needs a live Oracle DSN. The test_db_manager fixture
    # skips when none is configured (TASK-P22-210); it is taken here for
    # that skip, the test itself still drives the real app.
    _ = test_db_manager
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        res = await client.get("/api/improvement/report")
        assert res.status_code == 200
        data = res.json()
        assert "failure_clusters" in data
        assert "proposals" in data


@pytest.mark.asyncio
async def test_generate_weekly_report_is_idempotent(test_db_manager: DatabaseManager):
    """Regenerating the report reproduces the same ids, with no duplicates."""
    db_mgr = test_db_manager
    store = StateStore(db_mgr)

    t1 = TaskEntity(
        id="task_fail_dep_idem",
        goal="FastAPI app",
        workspace_path="w1",
        state=TaskState.FAILED,
        error_message="ModuleNotFoundError: No module named 'jwt'",
    )
    t2 = TaskEntity(
        id="task_fail_syntax_idem",
        goal="CLI tool",
        workspace_path="w2",
        state=TaskState.FAILED,
        error_message="SyntaxError: invalid syntax in main.py line 4",
    )
    await store.save_task(t1)
    await store.save_task(t2)

    engine = SelfImprovementEngine(db=db_mgr)
    first = await engine.generate_weekly_report(days=7)
    second = await engine.generate_weekly_report(days=7)

    assert len(second.proposals) == len(first.proposals) >= 2
    assert [p.id for p in second.proposals] == [p.id for p in first.proposals]
    assert len({p.id for p in second.proposals}) == len(second.proposals)


@pytest.mark.asyncio
async def test_applied_cluster_is_not_reproposed(test_db_manager: DatabaseManager):
    """An APPLIED proposal keeps its status and evidence on regeneration."""
    db_mgr = test_db_manager
    store = StateStore(db_mgr)

    t1 = TaskEntity(
        id="task_fail_dep_applied",
        goal="FastAPI app",
        workspace_path="w1",
        state=TaskState.FAILED,
        error_message="ModuleNotFoundError: No module named 'jwt'",
    )
    await store.save_task(t1)

    engine = SelfImprovementEngine(db=db_mgr)
    report = await engine.generate_weekly_report(days=7)
    dep = next(
        p for p in report.proposals if p.root_cause_cluster == "missing_dependencies"
    )
    original_evidence = list(dep.evidence_task_ids)

    applied = engine.apply_proposal(dep.id)
    assert applied is not None
    assert applied.status == ProposalStatus.APPLIED

    # A new failure lands in the same cluster.
    t2 = TaskEntity(
        id="task_fail_dep_applied2",
        goal="FastAPI app",
        workspace_path="w1",
        state=TaskState.FAILED,
        error_message="ModuleNotFoundError: No module named 'yaml'",
    )
    await store.save_task(t2)

    regenerated = await engine.generate_weekly_report(days=7)
    dep_again = next(
        p
        for p in regenerated.proposals
        if p.root_cause_cluster == "missing_dependencies"
    )
    assert dep_again.id == dep.id
    assert dep_again.status == ProposalStatus.APPLIED
    assert dep_again.evidence_task_ids == original_evidence
    assert len(regenerated.proposals) == len(report.proposals)


@pytest.mark.asyncio
async def test_proposal_ids_survive_engine_restart(test_db_manager: DatabaseManager):
    """A fresh engine regenerating the same cluster reproduces the same ids,
    so an approval recorded against a prop id stays applyable."""
    db_mgr = test_db_manager
    store = StateStore(db_mgr)

    t1 = TaskEntity(
        id="task_fail_dep_restart",
        goal="FastAPI app",
        workspace_path="w1",
        state=TaskState.FAILED,
        error_message="ModuleNotFoundError: No module named 'jwt'",
    )
    t2 = TaskEntity(
        id="task_fail_syntax_restart",
        goal="CLI tool",
        workspace_path="w2",
        state=TaskState.FAILED,
        error_message="SyntaxError: invalid syntax in main.py line 4",
    )
    await store.save_task(t1)
    await store.save_task(t2)

    first_engine = SelfImprovementEngine(db=db_mgr)
    first = await first_engine.generate_weekly_report(days=7)
    first_ids = {p.id for p in first.proposals}
    assert len(first_ids) >= 2

    # Fresh engine, same store: the restart case.
    second_engine = SelfImprovementEngine(db=db_mgr)
    second = await second_engine.generate_weekly_report(days=7)
    assert {p.id for p in second.proposals} == first_ids

    # An approval recorded against a regenerated id applies.
    applied = second_engine.apply_proposal(next(iter(first_ids)))
    assert applied is not None
    assert applied.status == ProposalStatus.APPLIED
