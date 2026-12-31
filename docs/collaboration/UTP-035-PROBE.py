"""UTP-035 probe: step_task graph-failure scenarios (mock store).

Run from repo root with Forge on sys.path:
  PYTHONPATH=Forge:. python docs/collaboration/UTP-035-PROBE.py
Expected: every scenario raises ValueError; exactly one FAILED
transition except replay/deleted (zero).
"""
import asyncio, sys
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
sys.path.insert(0,'Forge'); sys.path.insert(0,'.')
from app.core import orchestrator as orch_mod
from app.core.orchestrator import OrchestratorCore
from app.memory.models import TaskEntity, TaskState

def make(state=TaskState.RUNNING):
    o=OrchestratorCore.__new__(OrchestratorCore)
    task=TaskEntity(goal='g',workspace_path='/tmp'); task.state=state
    o.store=Mock(); o.store.get_task=AsyncMock(return_value=task)
    o.lifecycle=Mock(); o.lifecycle.transition=AsyncMock(return_value=task)
    return o,task

async def run_case(name, setup):
    o,task=setup()
    try:
        r=await o.step_task(task.id); out=f'returned {r[0].state}'
    except BaseException as e:
        out=f'raised {type(e).__name__}: {e}'
    print(name,'|',out,'| transitions',o.lifecycle.transition.await_count,
          [c.args[1].value if len(c.args)>1 else c.kwargs.get('to_state') for c in o.lifecycle.transition.await_args_list])

async def main():
    def c1():
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(side_effect=RuntimeError('store down')); return o,t
    def c2():
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(side_effect=KeyError('nodes')); return o,t
    def c3():
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(return_value=SimpleNamespace(id='g')); return o,t
    def c4(): # replay FAILED, missing graph
        o,t=make(TaskState.FAILED); o.store.get_latest_task_graph_for_project=AsyncMock(return_value=None); return o,t
    def c5(): # deleted during load
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(return_value=None)
        o.store.get_task=AsyncMock(side_effect=[t,None]); return o,t
    def c6(): # transition raises
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(return_value=None)
        o.lifecycle.transition=AsyncMock(side_effect=RuntimeError('db write failed')); return o,t
    def c7(): # finalize raises
        o,t=make(); o.store.get_latest_task_graph_for_project=AsyncMock(return_value=None)
        orch_mod._finalize_tracker=AsyncMock(side_effect=RuntimeError('tracker down')); return o,t
    for name,setup in [('runtime-load',c1),('keyerror-load',c2),('no-nodes-attr',c3),('replay-failed',c4),('deleted-during-load',c5),('transition-raises',c6),('finalize-raises',c7)]:
        await run_case(name,setup)
asyncio.run(main())
