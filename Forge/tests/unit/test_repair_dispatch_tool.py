"""TASK-P16-07: source-backed repair dispatch tool (WF-009 slice).

Provider fixtures + real sandbox execution; no cloud/build acceptance
claims. The live-gateway proof for this dispatch lives in
docs/collaboration/TASK-P16-07-EVIDENCE.md.
"""
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.core.config import Settings
from app.core.workspace import WorkspaceManager
from app.agents.repair import validate_replacement
from app.delivery.repair_tool import (
    dispatch_source_backed_repair,
    render_repair_report,
)
from app.execution.engine import ExecutionEngine
from app.verification.checkers import TestChecker

SOURCE = '''import unittest

def add(a, b):
    return a - b

class AdditionTests(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(add(2, 3), 5)
    def test_zero(self):
        self.assertEqual(add(0, 0), 0)
'''
FIXED = SOURCE.replace('return a - b', 'return a + b')


def make_engine(tmp_path, source=SOURCE):
    wm = WorkspaceManager(settings=Settings(workspaces_dir=tmp_path / 'workspaces'))
    wm.write_project_file('fixture', 'main.py', source)
    return ExecutionEngine(wm=wm)


def fake_client(monkeypatch, answer=FIXED, confidence=0.92):
    from app.integrations import ai_universe_client
    generate = AsyncMock(return_value=SimpleNamespace(answer=answer, confidence=confidence))
    monkeypatch.setattr(ai_universe_client, 'get_ai_universe_client', lambda: SimpleNamespace(generate_code=generate))
    return generate


@pytest.mark.asyncio
async def test_dispatch_repairs_and_verifies_with_real_suite(tmp_path, monkeypatch):
    engine = make_engine(tmp_path)
    before = await TestChecker().run_check('fixture', engine)
    assert not before.passed and before.exit_code == 1
    fake_client(monkeypatch)
    result = await dispatch_source_backed_repair(
        task_id='fixture',
        goal='Addition utility',
        requirements=['preserve API'],
        project_files=['main.py'],
        error=before.stderr or '',
        engine=engine,
    )
    assert result['fixed_files'] == ['main.py']
    assert result['verified'] is True
    assert result['verification']['passed'] is True
    assert result['verification']['exit_code'] == 0
    assert engine.fs.read_file('fixture', 'main.py') == FIXED.strip()
    report = render_repair_report(result)
    assert 'main.py' in report and 'VERIFIED' in report


@pytest.mark.asyncio
async def test_dispatch_rejected_proposal_never_claims_verified(tmp_path, monkeypatch):
    engine = make_engine(tmp_path)
    fake_client(monkeypatch, answer=FIXED.replace(
        'self.assertEqual(add(2, 3), 5)', 'self.assertTrue(True)'))
    result = await dispatch_source_backed_repair(
        task_id='fixture',
        goal='Addition utility',
        project_files=['main.py'],
        error='failing assertion',
        engine=engine,
    )
    assert result['fixed_files'] == []
    assert result['verified'] is False
    assert result['verification'] is None
    assert engine.fs.read_file('fixture', 'main.py') == SOURCE
    assert 'NOT VERIFIED' in render_repair_report(result)


def test_validate_accepts_annotation_only_signature_drift():
    # Live gateway repairs add annotations to an API-identical signature;
    # the gate must not reject the fix for that alone (TASK-P16-07).
    annotated = FIXED.replace(
        'def add(a, b):', 'def add(a: int, b: int) -> int:')
    assert validate_replacement(SOURCE, annotated) is None


@pytest.mark.parametrize('candidate', [
    FIXED.replace('def add(a, b):', 'def add(x, b):'),
    FIXED.replace('def add(a, b):', 'def add(b, a):'),
    FIXED.replace('def add(a, b):', 'def add(a, b, c):'),
    FIXED.replace('def add(a, b):', 'def add(a, b=0):'),
])
def test_validate_still_rejects_real_signature_changes(candidate):
    assert validate_replacement(SOURCE, candidate).startswith('signature_changed')


@pytest.mark.asyncio
async def test_dispatch_accepts_annotated_live_style_fix(tmp_path, monkeypatch):
    engine = make_engine(tmp_path)
    annotated = FIXED.replace(
        'def add(a, b):', 'def add(a: int, b: int) -> int:')
    fake_client(monkeypatch, answer=annotated)
    result = await dispatch_source_backed_repair(
        task_id='fixture',
        goal='Addition utility',
        project_files=['main.py'],
        error='failing assertion',
        engine=engine,
    )
    assert result['fixed_files'] == ['main.py']
    assert result['verified'] is True


@pytest.mark.asyncio
async def test_dispatch_missing_goal_fails_closed(tmp_path, monkeypatch):
    engine = make_engine(tmp_path)
    generate = fake_client(monkeypatch)
    result = await dispatch_source_backed_repair(
        task_id='fixture',
        goal='',
        project_files=['main.py'],
        error='failing assertion',
        engine=engine,
    )
    assert result['status'] == 'failed'
    assert result['fixed_files'] == []
    assert 'missing_objective' in result['rejections']
    assert result['verified'] is False
    generate.assert_not_awaited()
    assert engine.fs.read_file('fixture', 'main.py') == SOURCE
