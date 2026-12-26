"""
Orchestrator Core for Project FORGE.
Owns the end-to-end task lifecycle, coordinating Task Analyzer, Planner, Agent Registry, and Execution Engine.
"""

import asyncio
import re
from pathlib import Path
from secrets import token_hex
from typing import Any

from app.agents.registry import AgentRegistry, agent_registry
from app.core.analyzer import TaskAnalyzer, task_analyzer
from app.core.context import ContextManager, context_manager
from app.core.logging import get_logger
from app.core.progress_tracker import ProgressTracker
from app.core.workspace import WorkspaceManager, workspace_manager
from app.execution.engine import ExecutionEngine, execution_engine
from app.memory.db import db_manager
from app.memory.models import (
    TaskEntity,
    TaskGraph,
    TaskMode,
    TaskState,
)
from app.memory.state_store import StateStore
from app.memory.task_lifecycle import TaskStateMachine
from app.monitoring.production_monitor import production_monitor
from app.planning.graph import ExecutableTaskDAG
from app.planning.planner import PlannerEngine, planner_engine
from app.planning.tree import PipelineStage

_STAGE_BY_NAME = {stage.value: stage for stage in PipelineStage}

logger = get_logger("core.orchestrator")

# Serializes task-id allocation across ALL OrchestratorCore instances in this
# process. OrchestratorCore is constructed fresh per HTTP request (see
# app.api.tasks.get_orchestrator), so an instance attribute would do nothing
# to stop concurrent requests from racing each other -- it has to be
# module-level to actually protect the critical section below.
#
# Without this lock, live load testing reproduced the following with 100%
# reliability: 20 concurrent POST /api/tasks all read the same count_tasks()
# total before any of them had inserted, so all 20 computed the identical
# task_id. Whichever one's INSERT won the DB race kept that id; the rest
# detected the UNIQUE collision and silently persisted under a *different*
# randomized id -- but every downstream step (record_event, planner.plan,
# lifecycle.transition) kept using the original, stale `task_id` local
# variable, not the corrected one. The net effect: all 20 HTTP responses
# reported the single winning task's id and goal back to the caller, 19 of
# the 20 real task rows were silently orphaned in PENDING forever (never
# planned, never transitioned to READY, never executed), and their
# workspaces were never cleanly separated either, since `create_workspace()`
# was also called with the pre-retry, possibly-shared id.
_TASK_ID_ALLOC_LOCK = asyncio.Lock()


async def _finalize_tracker(task_id: str, success: bool) -> None:
    """Close out the ProgressTracker for a finished task (best effort)."""
    tracker = ProgressTracker.get_tracker(task_id)
    if tracker is None:
        return
    try:
        await tracker.complete_task(success=success)
    except Exception:
        logger.debug(f"Progress tracker finalization failed for task {task_id}", exc_info=True)


_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _sanitize_text(value: str) -> str:
    """Remove characters that cannot survive a prompt, a filename or a subprocess.

    Newlines and tabs are legitimate in a goal and are kept; NUL and the other
    control characters are not, and they are what actually break the run.
    """
    if not isinstance(value, str):
        return ""
    cleaned = _CONTROL_CHARS.sub("", value)
    return cleaned.strip()


class OrchestratorCore:
    """
    Central conductor of FORGE.
    Orchestrates: Request Intake -> Task Analyzer -> Planner -> State Machine -> Agent Dispatch -> Verification.
    """

    def __init__(
        self,
        store: StateStore | None = None,
        wm: WorkspaceManager | None = None,
        analyzer: TaskAnalyzer | None = None,
        planner: PlannerEngine | None = None,
        registry: AgentRegistry | None = None,
        engine: ExecutionEngine | None = None,
        ctx_manager: ContextManager | None = None,
    ):
        self.store = store or StateStore(db_manager)
        self.wm = wm or workspace_manager
        self.analyzer = analyzer or task_analyzer
        self.planner = planner or planner_engine
        self.registry = registry or agent_registry
        self.engine = engine or execution_engine
        self.context_manager = ctx_manager or context_manager
        self.lifecycle = TaskStateMachine(self.store)

    async def intake_and_plan(
        self,
        goal: str,
        requirements: list[str] | None = None,
        mode: TaskMode = TaskMode.AUTONOMOUS,
        max_budget: float = 10.0,
        custom_workspace: str | None = None,
        repo_url: str | None = None,
        local_path: str | Path | None = None,
        context: dict[str, Any] | None = None,
    ) -> tuple[TaskEntity, TaskGraph]:
        """
        Intake a user request, create isolated workspace (with optional git clone or local copy),
        run Task Analyzer, synthesize TaskGraph DAG, and transition task to READY.
        """
        from app.memory.models import generate_task_id

        req_list = requirements or []
        # `context` (e.g. the CLI's {"memory_context": ...}) used to be accepted
        # and then dropped on the floor, so Memora recall never reached planning.
        intake_context = dict(context or {})

        # A goal is free text from a user. A NUL byte or other control character
        # survives every downstream prompt and eventually raises
        # ValueError: embedded null byte from an unrelated node -- verified live,
        # where a goal containing \x00 crashed the release_engineer node and
        # failed an otherwise successful build. Strip it once, here, so nothing
        # downstream has to defend against it.
        goal = _sanitize_text(goal)

        # Determine the id, workspace, and DB row for the new task as a single
        # atomic unit (see _TASK_ID_ALLOC_LOCK above for why this has to be
        # process-wide, not per-instance).
        #
        # The old sequence was derived from COUNT(*) and then "checked" with
        # get_task() in a loop -- a textbook check-then-act race: two
        # concurrent submissions both counted N tasks, both produced
        # task{N+1}<timestamp>, both saw get_task() return None, and the second
        # INSERT died with sqlite3.IntegrityError. A per-id retry-with-suffix
        # was added to stop that from surfacing as a 500, but it only fixed the
        # DB row: everything downstream of the insert (record_event,
        # planner.plan, lifecycle.transition, and the TaskResponse returned to
        # the caller) kept referring to the original `task_id` local variable,
        # not the corrected `task.id`. Live load testing showed the result:
        # all concurrent callers got back the one task that happened to win
        # the original id, while every other real submission was silently
        # orphaned in PENDING with a DAG and workspace that nothing ever
        # pointed back to. The lock below makes the collision essentially
        # impossible in the common single-process deployment; the retry path
        # is kept as defense-in-depth for multi-process deployments sharing
        # one SQLite file, and now correctly resyncs `task_id` and the
        # workspace to whatever id actually got persisted.
        async with _TASK_ID_ALLOC_LOCK:
            if hasattr(self.store, "count_tasks"):
                total_count = await self.store.count_tasks()
            else:
                tasks = await self.store.list_tasks(limit=1000)
                total_count = len(tasks)
            task_seq = total_count + 1
            task_id = generate_task_id(task_seq)
            attempts = 0
            while await self.store.get_task(task_id):
                task_seq += 1
                task_id = generate_task_id(task_seq)
                attempts += 1
                if attempts > 50:
                    # Fall back to a collision-proof id rather than looping forever.
                    task_id = generate_task_id(task_seq) + f"x{token_hex(3)}"
                    break
            logger.info(f"Orchestrator intaking task '{task_id}': {goal[:80]}...")

            # 1. Provision isolated workspace under workspaces/<task_id>/
            custom_base = Path(custom_workspace) if custom_workspace else None
            ws_paths = self.wm.create_workspace(
                task_id,
                custom_base=custom_base,
                repo_url=repo_url,
                local_path=local_path,
            )

            # 2. Persist initial task in PENDING state
            task = TaskEntity(
                id=task_id,
                goal=goal,
                requirements=req_list,
                mode=mode,
                workspace_path=str(ws_paths.root.resolve()),
                max_budget=max_budget,
                state=TaskState.PENDING,
                progress_percentage=0,
            )
            try:
                await self.store.create_task(task)
            except Exception as exc:
                # Last-resort guard against a lost race (e.g. another process
                # sharing this SQLite file): retry once with a guaranteed-unique
                # id before surfacing the error to the caller.
                if "UNIQUE" not in str(exc).upper():
                    raise
                logger.warning(f"Task id collision on '{task_id}'; retrying with a unique id")
                task.id = generate_task_id(task_seq) + f"x{token_hex(4)}"
                # The workspace already provisioned above was created under the
                # stale, collided id. Re-provision it under the real id so
                # `task.workspace_path` -- and everything that later writes
                # generated files there -- actually matches the persisted row,
                # instead of silently sharing a directory with whichever task
                # won the original id.
                ws_paths = self.wm.create_workspace(
                    task.id,
                    custom_base=custom_base,
                    repo_url=repo_url,
                    local_path=local_path,
                )
                task.workspace_path = str(ws_paths.root.resolve())
                await self.store.create_task(task)
            # Resync the local id used by every downstream step (events,
            # planning, lifecycle transition) to whatever id was *actually*
            # persisted. Without this line, a retry above silently detaches
            # the rest of this function from the task it just created.
            task_id = task.id
        # Feed the production monitor: record_task_event() had no callers, so the
        # task-failure-rate alert in check_alerts() could never fire.
        production_monitor.record_task_event("submitted")
        await self.store.record_event(
            task_id=task_id,
            event_type="task.created",
            payload={
                "goal": goal,
                "mode": mode.value,
                "max_budget": max_budget,
                "repo_url": repo_url,
                "local_path": str(local_path) if local_path else None,
            },
        )

        # 3. Call Task Analyzer
        analysis = await self.analyzer.analyze(goal, req_list)
        await self.store.record_event(
            task_id=task_id,
            event_type="task.analyzed",
            payload=analysis.model_dump(mode="json"),
        )

        # Check if project workspace already contains existing files
        has_existing_codebase = False
        try:
            has_existing_codebase = any(ws_paths.project.iterdir())
        except Exception:
            has_existing_codebase = False

        # 4. Route to Planner: Synthesize tree and executable DAG
        tree = await self.planner.plan(
            task_id=task_id,
            goal=goal,
            requirements=req_list,
            has_existing_codebase=has_existing_codebase,
            context=intake_context or None,
        )
        dag = ExecutableTaskDAG.from_tree(tree)
        dag_errors = dag.validate()
        if dag_errors:
            error_msg = f"Planning failed due to invalid DAG: {'; '.join(dag_errors)}"
            logger.error(error_msg)
            raise ValueError(error_msg)

        saved_graph = await self.store.save_task_graph(dag.graph)

        await self.store.record_event(
            task_id=task_id,
            event_type="plan.created",
            payload={
                "nodes_count": len(saved_graph.nodes),
                "edges_count": len(saved_graph.edges),
                "goal": goal,
            },
        )

        # 5. Transition task state from PENDING to READY
        ready_task = await self.lifecycle.transition(
            task_id=task_id,
            to_state=TaskState.READY,
            reason="Analysis and 8-stage DAG planning complete",
        )

        return ready_task, saved_graph

    async def _record_provider_degradation(self, task_id: str, dag) -> None:
        """Record a task-level event when any node ran on a mock/degraded
        provider (TASK-FRG-009), so a completed-but-degraded build is
        labelled in the task's audit trail and delegate output."""
        degraded_labels: list[str] = []
        for n in dag.graph.nodes.values():
            if (
                n.result
                and isinstance(n.result, dict)
                and n.result.get("generation_degraded")
            ):
                label = n.result.get("provider") or "mock/direct"
                if label not in degraded_labels:
                    degraded_labels.append(label)
        if degraded_labels:
            await self.store.record_event(
                task_id=task_id,
                event_type="task.provider_degraded",
                payload={
                    "provider": degraded_labels[0],
                    "providers": degraded_labels,
                    "generation_degraded": True,
                    "note": (
                        "One or more roles ran on the deterministic mock "
                        "provider (explicit test/dev mode or degraded "
                        "fallback); generated content is not model output."
                    ),
                },
            )

    async def _load_task_graph(
        self, task_id: str
    ) -> tuple[Any, tuple[str, str] | None]:
        """Load the stored graph, categorizing every load failure.

        Returns ``(graph, None)`` on success or ``(None, (code, reason))``
        where code is ``missing`` / ``empty`` / ``invalid`` for a stored
        graph that cannot be executed, or ``load_failed`` for an
        infrastructure error while loading (kept distinguishable in the
        receipt). Cancellation always propagates.
        """
        try:
            graph = await self.store.get_latest_task_graph_for_project(task_id)
        except asyncio.CancelledError:
            raise
        except (ValueError, TypeError, KeyError, AttributeError):
            return None, (
                "invalid",
                "Stored task graph is invalid; refusing execution.",
            )
        except Exception as exc:  # store/infra failure, not a bad graph
            logger.error(
                f"Task graph load failed for task {task_id}: "
                f"{type(exc).__name__}"
            )
            return None, (
                "load_failed",
                "Task graph could not be loaded; refusing execution.",
            )
        if graph is None:
            return None, ("missing", "Task graph not found; refusing execution.")
        try:
            nodes = graph.nodes
        except asyncio.CancelledError:
            raise
        except Exception:
            return None, (
                "invalid",
                "Stored task graph is invalid; refusing execution.",
            )
        if not isinstance(nodes, dict):
            return None, (
                "invalid",
                "Stored task graph is invalid; refusing execution.",
            )
        if not nodes:
            # TASK-FRG-012: an existing graph row with zero nodes is store
            # corruption, never a finished build — ExecutableTaskDAG
            # treats an empty node set as completed, which is how the
            # CLOB-corruption drain fake-completed production builds.
            return None, (
                "empty",
                "Task graph contains no nodes; refusing execution.",
            )
        return graph, None

    async def _fail_invalid_graph(
        self, task_id: str, code: str, reason: str
    ) -> tuple[TaskEntity, list[str]]:
        """Persist a FAILED receipt for an unusable graph, then raise.

        UTP-035: a raised error alone left direct callers' tasks in
        RUNNING after a restart, so the failure must be durable before
        aborting. A pause/cancellation/completion observed during loading
        (or racing the transition) is returned untouched; a task deleted
        during loading gets no transition. Monitor/tracker bookkeeping is
        best-effort and can never replace the ValueError contract.
        """
        try:
            current = await self.store.get_task(task_id)
        except asyncio.CancelledError:
            raise
        except Exception:
            current = None
        if current is not None and current.state in (
            TaskState.CANCELLED,
            TaskState.BLOCKED,
            TaskState.COMPLETED,
        ):
            return current, []
        if current is None:
            # Deleted during load: nothing durable to attach a receipt to.
            raise ValueError(reason)
        if current.state == TaskState.FAILED:
            # Already failed (replay/concurrent): no duplicate receipt,
            # monitor event or tracker finalization.
            raise ValueError(reason)
        try:
            await self.lifecycle.transition(
                task_id,
                TaskState.FAILED,
                reason=reason,
                event_payload={"graph_error": code},
            )
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            # The transition may have lost a race (cancelled between the
            # re-read and the transition, which re-reads and validates)
            # or partially persisted before raising. Re-read once and
            # settle from the durable state; never lose ValueError.
            try:
                settled = await self.store.get_task(task_id)
            except Exception:
                settled = None
            if settled is not None and settled.state in (
                TaskState.CANCELLED,
                TaskState.BLOCKED,
                TaskState.COMPLETED,
            ):
                return settled, []
            if settled is None or settled.state != TaskState.FAILED:
                logger.error(
                    f"Failed to persist graph failure receipt for task "
                    f"{task_id}: {type(exc).__name__}"
                )
                raise ValueError(reason) from exc
            # FAILED persisted before the raise: fall through to the
            # best-effort bookkeeping below.
        try:
            production_monitor.record_task_event("failed")
        except Exception:
            logger.debug(
                f"Production monitor record failed for task {task_id}",
                exc_info=True,
            )
        try:
            await _finalize_tracker(task_id, success=False)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.debug(
                f"Progress tracker finalization failed for task {task_id}",
                exc_info=True,
            )
        # Preserve the public ValueError contract and stop run_task before
        # its verification/repair path can act on an invalid graph.
        raise ValueError(reason)

    async def step_task(self, task_id: str) -> tuple[TaskEntity, list[str]]:
        """
        Execute the next available batch of ready nodes in the DAG.
        """
        task = await self.store.get_task(task_id)
        if not task:
            raise ValueError(f"Task '{task_id}' not found")

        if task.state in [TaskState.COMPLETED, TaskState.CANCELLED, TaskState.BLOCKED]:
            return task, []

        graph = None
        if task.state == TaskState.FAILED:
            # Replay of a failed task: probe the graph before re-entering
            # RUNNING. If it is still unusable, refuse idempotently — no
            # duplicate receipt/monitor/tracker per replay. A graph that
            # has been repaired falls through to the normal retry path.
            graph, graph_error = await self._load_task_graph(task_id)
            if graph_error is not None:
                raise ValueError(graph_error[1])

        # Ensure task is marked RUNNING
        if task.state != TaskState.RUNNING:
            task = await self.lifecycle.transition(
                task_id, TaskState.RUNNING, reason="Executing ready DAG wave"
            )

        if graph is None:
            graph, graph_error = await self._load_task_graph(task_id)
            if graph_error is not None:
                return await self._fail_invalid_graph(
                    task_id, graph_error[0], graph_error[1]
                )

        try:
            dag = ExecutableTaskDAG(graph)
            ready_nodes = dag.get_ready_nodes()
        except asyncio.CancelledError:
            raise
        except Exception:
            return await self._fail_invalid_graph(
                task_id,
                "invalid",
                "Stored task graph is invalid; refusing execution.",
            )
        executed_nodes: list[str] = []

        if not ready_nodes:
            if dag.is_completed():
                # Check if any file was generated using fallback_stub mode
                has_fallback_stub = False
                fallback_reason = "TASK FAILED: Fell back to stub generation. Please check API keys and try again."
                try:
                    paths = self.wm.get_workspace_paths(task_id)
                    if paths and (paths.state / "FALLBACK_STUB.json").exists():
                        has_fallback_stub = True
                except Exception:
                    pass

                if not has_fallback_stub:
                    for n in dag.graph.nodes.values():
                        if (
                            n.result
                            and isinstance(n.result, dict)
                            and n.result.get("fallback_stub")
                        ):
                            has_fallback_stub = True
                            break

                if has_fallback_stub:
                    task = await self.lifecycle.transition(
                        task_id,
                        TaskState.FAILED,
                        error_message=fallback_reason,
                        progress_percentage=100,
                    )
                    await self.store.record_event(
                        task_id=task_id,
                        event_type="task.failed",
                        payload={"reason": fallback_reason, "fallback_stub": True},
                    )
                    production_monitor.record_task_event("failed")
                    await _finalize_tracker(task_id, success=False)
                else:
                    await self._record_provider_degradation(task_id, dag)
                    task = await self.lifecycle.transition(
                        task_id, TaskState.COMPLETED, progress_percentage=100
                    )
                    await self.store.record_event(task_id=task_id, event_type="task.completed")
                    production_monitor.record_task_event("completed")
                    await _finalize_tracker(task_id, success=True)
            return task, []

        # Execute all ready nodes concurrently in parallel wave
        async def _execute_single_node(
            node,
        ) -> tuple[str, bool, dict[str, Any] | None, str | None, str]:
            role_name = node.assigned_agent or "developer"
            agent = self.registry.create_agent(role_name)
            # TASK-FRG-009: stamp the provider this node actually ran on
            # into its result, so task output can never present a
            # mock-generated build as a model-generated success.
            from app.agents.provider_wiring import (
                is_mock_provider,
                provider_kind,
                provider_label,
            )

            # Defensive: a registry double (or a future agent type) may not
            # carry a provider — stamping must never break node execution.
            _agent_provider = getattr(agent, "provider", None)
            if _agent_provider is not None:
                node_provider_label = provider_label(_agent_provider)
                node_provider_kind = provider_kind(_agent_provider)
                node_provider_mock = is_mock_provider(_agent_provider)
            else:
                node_provider_label = "unknown"
                node_provider_kind = "unknown"
                node_provider_mock = False
            dag.mark_running(node.id)

            # Drive the fine-grained progress tracker. ProgressTracker.start_stage
            # / complete_stage had no callers anywhere in the codebase, so every
            # snapshot froze at current_stage=Project, progress_percentage=0.
            tracker = ProgressTracker.get_or_create(task_id)
            stage_name = node.metadata.get("stage")
            stage = _STAGE_BY_NAME.get(stage_name)
            if stage is not None:
                try:
                    await tracker.start_stage(stage, details={"node": node.title})
                except Exception:
                    logger.debug("Progress tracker start_stage failed", exc_info=True)

            logger.info(
                f"[Parallel Wave] Dispatching node '{node.title}' to specialist agent '{role_name}' in task {task_id}"
            )

            context = self.context_manager.build_agent_context(
                task_id=task_id,
                role_name=role_name,
                node_title=node.title,
                base_context={"goal": task.goal if task else "",
                              "requirements": list(task.requirements) if task else [],
                              "metadata": node.metadata},
                engine=self.engine,
            )

            try:
                result = await agent.execute_step(
                    task_id=task_id,
                    node_title=node.title,
                    context=context,
                    engine=self.engine,
                )
                if isinstance(result, dict):
                    result.setdefault("provider", node_provider_label)
                    result.setdefault("provider_kind", node_provider_kind)
                    _scratchpad = (
                        getattr(getattr(agent, "state", None), "scratchpad", None)
                        or {}
                    )
                    if node_provider_mock or _scratchpad.get("provider_degraded"):
                        result["generation_degraded"] = True
                    served_model = _scratchpad.get("served_by_model")
                    if served_model:
                        result.setdefault("served_by_model", served_model)
                if stage is not None:
                    try:
                        await tracker.complete_stage(stage, details={"node": node.title})
                    except Exception:
                        logger.debug("Progress tracker complete_stage failed", exc_info=True)
                return node.id, True, result, None, role_name
            except Exception as e:
                logger.error(f"Execution error on node '{node.title}': {e}")
                return node.id, False, None, str(e), role_name

        # TASK-FRG-010: module completeness gate. When the tester gate
        # is about to run, every module the goal or the architect's
        # manifest names must exist as a real file; missing ones are
        # created through the recovery create route first. A module that
        # still cannot be produced fails the gate node here -- with the
        # missing names in the error -- instead of letting the tester
        # judge an incomplete file set (the collection errors of
        # TASK-FRG-003's R3, and the phantom stand-ins before it, are
        # what an ungated run produces).
        gate_results: list[tuple[str, bool, dict[str, Any] | None, str | None, str]] = []
        dispatch_nodes = ready_nodes
        tester_gate_ids = {
            n.id
            for n in ready_nodes
            if n.metadata.get("node_type") == "verification_gate"
            and n.assigned_agent == "tester"
        }
        if tester_gate_ids:
            completeness = await self._module_completeness(task_id, task)
            if completeness is not None and completeness.missing:
                dispatch_nodes = [
                    n for n in ready_nodes if n.id not in tester_gate_ids
                ]
                for n in ready_nodes:
                    if n.id in tester_gate_ids:
                        gate_results.append(
                            (
                                n.id,
                                False,
                                None,
                                completeness.failure_message(),
                                "tester",
                            )
                        )
        wave_tasks = [_execute_single_node(node) for node in dispatch_nodes]
        wave_results = await asyncio.gather(*wave_tasks) if wave_tasks else []
        wave_results = [*gate_results, *wave_results]

        has_failed = False
        first_error = ""
        has_blocked = False
        blocked_reason = ""

        for nid, success, res, err, role in wave_results:
            node = dag.graph.nodes[nid]
            # TASK-FORGE-002 (GAP 5): nodes only "failed" when execute_step
            # RAISED. A verification-gate node (tester / security_reviewer)
            # that returned normally with status="failed" -- tests exited
            # non-zero, security findings open -- was recorded as a completed
            # node and the run marched on to COMPLETED. A failed gate result is
            # a failure trigger: it takes the same retry/repair path a raised
            # exception does.
            gate_failed = (
                success
                and isinstance(res, dict)
                and res.get("status") == "failed"
                and node.metadata.get("node_type") == "verification_gate"
            )
            # TASK-REL-026: a gate that could not RUN at all (status
            # "blocked" — e.g. TesterRole could not obtain any tests
            # because Inference test generation was unavailable under
            # provider strain) is neither a pass nor a failure verdict on
            # the code. It is handled after the wave: the node is reset
            # to PENDING so a resume re-runs it, and the task parks in
            # BLOCKED instead of FAILED.
            gate_blocked = (
                success
                and isinstance(res, dict)
                and res.get("status") == "blocked"
                and node.metadata.get("node_type") == "verification_gate"
            )
            if success and not gate_failed and not gate_blocked:
                dag.mark_completed(nid, result=res)
                executed_nodes.append(nid)
                if res and isinstance(res, dict):
                    self.context_manager.record_step_result(task_id, nid, role, res)
                    if "stdout" in res or "exit_code" in res:
                        self.context_manager.record_terminal_output(
                            task_id=task_id,
                            command=res.get("command", f"{role} execution"),
                            exit_code=res.get("exit_code", 0),
                            stdout=res.get("stdout", ""),
                            stderr=res.get("stderr", ""),
                            role=role,
                        )
                await self.store.record_event(
                    task_id=task_id,
                    event_type="node.completed",
                    payload={"node_id": nid, "title": node.title, "agent": role},
                )
                # Checkpoint upon completing verification gate or milestone
                if node.metadata.get("node_type") in ["verification_gate", "milestone"]:
                    await self.lifecycle.checkpoint(
                        task_id=task_id,
                        state_data={"completed_node": nid, "stage": node.metadata.get("stage")},
                        description=f"Checkpoint at gate: {node.title}",
                    )
            elif gate_blocked:
                # Record the evidence exactly like a gate failure (the
                # Debugger / a human reviewer reads it from the context
                # manager), but mark the node NEITHER completed NOR failed:
                # it never ran its checks, so it has earned no verdict.
                # The executor already marked it RUNNING; reset it to
                # PENDING before the graph is saved, or a resumed run
                # would never schedule it again.
                dag.mark_pending(nid)
                self.context_manager.record_step_result(task_id, nid, role, res)
                if "stdout" in res or "exit_code" in res:
                    self.context_manager.record_terminal_output(
                        task_id=task_id,
                        command=res.get("command", f"{role} execution"),
                        exit_code=res.get("exit_code", 0),
                        stdout=res.get("stdout", ""),
                        stderr=res.get("stderr", ""),
                        role=role,
                    )
                has_blocked = True
                blocked_reason = blocked_reason or (
                    f"Verification gate '{node.title}' could not run "
                    f"({res.get('failure_kind') or 'blocked'}): "
                    f"{(res.get('stderr') or '').strip()[:500]}"
                )
                await self.store.record_event(
                    task_id=task_id,
                    event_type="node.blocked",
                    payload={
                        "node_id": nid,
                        "title": node.title,
                        "agent": role,
                        "failure_kind": res.get("failure_kind"),
                        "retryable": bool(res.get("retryable")),
                    },
                )
            else:
                if gate_failed:
                    err = (
                        f"Verification gate '{node.title}' returned status=failed "
                        f"(exit_code={res.get('exit_code')})"
                    )
                    # Keep the real failure evidence (stdout/stderr) recorded
                    # before the node is marked failed: the recovery engine and
                    # the Debugger read it from the context manager.
                    self.context_manager.record_step_result(task_id, nid, role, res)
                    if "stdout" in res or "exit_code" in res:
                        self.context_manager.record_terminal_output(
                            task_id=task_id,
                            command=res.get("command", f"{role} execution"),
                            exit_code=res.get("exit_code", 0),
                            stdout=res.get("stdout", ""),
                            stderr=res.get("stderr", ""),
                            role=role,
                        )
                has_failed = True
                first_error = first_error or err or "Unknown error"
                dag.mark_failed(nid, error=first_error)
                await self.store.record_event(
                    task_id=task_id,
                    event_type="node.failed",
                    payload={"node_id": nid, "error": first_error, "gate_failed": gate_failed},
                )

        # Update saved graph and task progress
        await self.store.save_task_graph(dag.graph)

        # Finding 27 (critical, live-reproduced): a concurrent pause() or
        # cancel() can land on this task while the wave above was still
        # executing (an agent's execute_step() can take a real LLM call, a
        # file write, or any other await -- plenty of time for a user to
        # hit pause/cancel from another request). Those calls persist
        # BLOCKED/CANCELLED immediately, but every write that follows here
        # used to stamp a *new* state derived from the stale, pre-wave
        # `task` object (or compute a fresh COMPLETED/FAILED of its own)
        # straight over whatever had since been persisted -- silently
        # undoing the user's pause or cancel the instant the in-flight wave
        # finished. Live repro: pausing (or cancelling) a task while its
        # single in-flight node was still executing left the task
        # persisted as BLOCKED/CANCELLED for the duration of that await,
        # but step_task()'s own return value -- and the row in the DB --
        # flipped straight back to RUNNING once the wave completed, and
        # run_task()'s loop (which only stops on a terminal/BLOCKED state)
        # happily kept executing a task the user believed they had
        # cancelled. Re-read the live state now and, if it has moved to
        # BLOCKED or CANCELLED behind our back, respect that and stop
        # here instead of resurrecting it.
        current = await self.store.get_task(task_id)
        if current and current.state in (TaskState.CANCELLED, TaskState.BLOCKED):
            logger.info(
                f"Task {task_id} was {current.state.value} by a concurrent request while its "
                "DAG wave was executing; not overwriting with a post-wave state."
            )
            return current, executed_nodes

        if has_failed:
            task = await self.lifecycle.transition(
                task_id=task_id,
                to_state=TaskState.FAILED,
                error_message=first_error,
            )
            production_monitor.record_task_event("failed")
            await _finalize_tracker(task_id, success=False)
            return task, executed_nodes

        if has_blocked:
            # TASK-REL-026: park, don't fail. BLOCKED is resumable
            # (BLOCKED -> READY/RUNNING in the lifecycle matrix), so when
            # the provider strain clears, a resume re-runs the gate node
            # and the build is judged by real tests. A real failure in
            # the same wave outranks this (handled above).
            task = await self.lifecycle.transition(
                task_id=task_id,
                to_state=TaskState.BLOCKED,
                error_message=blocked_reason,
            )
            await self.store.record_event(
                task_id=task_id,
                event_type="task.blocked",
                payload={
                    "reason": blocked_reason,
                    "verification_gate": True,
                    "retryable": True,
                },
            )
            production_monitor.record_task_event("blocked")
            await _finalize_tracker(task_id, success=False)
            return task, executed_nodes

        progress = dag.get_progress_percentage()

        if dag.is_completed():
            has_fallback_stub = False
            fallback_reason = (
                "TASK FAILED: Fell back to stub generation. Please check API keys and try again."
            )
            try:
                paths = self.wm.get_workspace_paths(task_id)
                if paths and (paths.state / "FALLBACK_STUB.json").exists():
                    has_fallback_stub = True
            except Exception:
                pass

            if not has_fallback_stub:
                for n in dag.graph.nodes.values():
                    if n.result and isinstance(n.result, dict) and n.result.get("fallback_stub"):
                        has_fallback_stub = True
                        break

            if has_fallback_stub:
                task = await self.lifecycle.transition(
                    task_id,
                    TaskState.FAILED,
                    error_message=fallback_reason,
                    progress_percentage=100,
                )
                await self.store.record_event(
                    task_id=task_id,
                    event_type="task.failed",
                    payload={"reason": fallback_reason, "fallback_stub": True},
                )
                production_monitor.record_task_event("failed")
            else:
                await self._record_provider_degradation(task_id, dag)
                task = await self.lifecycle.transition(
                    task_id, TaskState.COMPLETED, progress_percentage=100
                )
                await self.store.record_event(task_id=task_id, event_type="task.completed")
                production_monitor.record_task_event("completed")
        else:
            updated_task = await self.store.update_task_state(
                task_id, state=task.state, progress_percentage=progress
            )
            if updated_task:
                task = updated_task

        return task, executed_nodes

    async def _module_completeness(
        self, task_id: str, task: TaskEntity, include_test_files: bool = False
    ):
        """Run the TASK-FRG-010 module completeness gate for a task.

        Returns the gate's report, or None when the gate itself could not
        run (infrastructure error): a broken guard must not become a new
        way for builds to fail, so the caller proceeds ungated and the
        verification battery remains the judge, exactly as before.
        """
        try:
            from app.execution.completeness import ModuleCompletenessGate

            gate = ModuleCompletenessGate(engine=self.engine, store=self.store)
            return await gate.ensure_complete(
                task_id,
                goal=task.goal or "",
                requirements=list(task.requirements or []),
                include_test_files=include_test_files,
            )
        except Exception as exc:
            logger.error(
                f"Module completeness gate could not run for '{task_id}': {exc}",
                exc_info=True,
            )
            return None

    async def run_task(self, task_id: str, max_iterations: int = 20) -> TaskEntity:
        """
        Run the full autonomous task execution loop until completion or terminal state.

        This is the engine's own completion path, so it must also run the
        objective verification battery and the self-repair loop. Previously only
        the CLI called VerificationEngine, which meant any task driven through
        the API (or any other embedder) reached a terminal state without ever
        being verified: no verification_report.json, no record_verification()
        telemetry, and no recovery attempt.
        """
        task = await self.store.get_task(task_id)
        if task is not None:
            # TASK-REL-019: the execution modes were accepted at intake and
            # then never read anywhere — a plan_only task executed the full
            # autonomous pipeline (and could be reported SUCCESS with a
            # completion receipt), and a verify_only task built code it was
            # only asked to check. Honour the mode here, at the one choke
            # point every caller (API runner, delegate execute_now, CLI)
            # passes through.
            _mode = getattr(task, "mode", None)
            mode_value = str(getattr(_mode, "value", _mode) or "")
            if mode_value == TaskMode.PLAN_ONLY.value:
                if task.state in (
                    TaskState.COMPLETED,
                    TaskState.FAILED,
                    TaskState.CANCELLED,
                    TaskState.BLOCKED,
                ):
                    return task
                await self.store.record_event(
                    task_id=task_id,
                    event_type="task.plan_only",
                    payload={
                        "mode": mode_value,
                        "state": task.state.value,
                        "note": "plan_only: plan delivered at intake; execution intentionally not run",
                    },
                )
                logger.info(
                    f"Task {task_id} is plan_only; leaving it in {task.state.value} without executing"
                )
                return task
            if mode_value == TaskMode.VERIFY_ONLY.value:
                return await self._run_verify_only(task)

        iterations = 0
        while iterations < max_iterations:
            iterations += 1
            task, executed = await self.step_task(task_id)
            if task.state in [
                TaskState.COMPLETED,
                TaskState.FAILED,
                TaskState.CANCELLED,
                TaskState.BLOCKED,
            ]:
                break
            if not executed:
                break

        # UTP-041: leaving the execution loop is not a completion signal.
        # A paused/cancelled task or a stalled/iteration-limited DAG must
        # not enter verification and self-repair (which can modify files
        # and call providers). Re-read the persisted state at this
        # boundary and fail closed: a deleted task raises, and a
        # transient re-read error returns the last known state without
        # repair instead of acting on a stale settled snapshot.
        try:
            persisted = await self.store.get_task(task_id)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.warning(
                f"Post-loop state re-read failed for task {task_id}: "
                f"{type(exc).__name__}; skipping final repair"
            )
            if task is None:
                raise ValueError(f"Task '{task_id}' not found") from None
            return task
        if persisted is None:
            raise ValueError(f"Task '{task_id}' not found")
        task = persisted
        if task.state not in (TaskState.COMPLETED, TaskState.FAILED):
            return task

        # TASK-FRG-010 backstop: a plan whose DAG contained no tester
        # gate (or whose files changed after it ran) reaches verification
        # with the same hole the in-DAG gate guards. Run the completeness
        # gate once more before the battery; a build still missing
        # goal/manifest modules that the create route cannot produce
        # fails here, naming them, instead of being judged on an
        # incomplete file set.
        #
        # TASK-FRG-013: the backstop used to run only when the DAG ended
        # COMPLETED. The FRG-009 battery's G5 is the counterexample: its
        # DAG ended FAILED (its gates failed over the incomplete set --
        # taskboard/db.py, api.py and cli.py were never written), so the
        # backstop never ran, nothing healed or named the missing
        # modules, and the build settled as a battery PARTIAL_FAILURE
        # whose only sign of the real defect was a pytest collection
        # error. The backstop therefore also runs for FAILED tasks: the
        # gate still heals what it can, and whatever remains missing is
        # recorded under the completeness name -- without overwriting
        # the failed task's original error. The backstop also includes
        # goal/manifest-declared TEST files (include_test_files): the
        # Tester role has finished by now, so a declared test file that
        # still does not exist (G5's tests/test_api.py) is a layout
        # miss like any other.
        if task.state in (TaskState.COMPLETED, TaskState.FAILED):
            completeness = await self._module_completeness(
                task_id, task, include_test_files=True
            )
            if completeness is not None and completeness.missing:
                reason = completeness.failure_message()
                if task.state == TaskState.FAILED:
                    logger.error(
                        f"[Task {task_id}] Completeness backstop on an "
                        f"already-failed task: {reason}"
                    )
                    await self.store.record_event(
                        task_id=task_id,
                        event_type="module_completeness.backstop",
                        payload={
                            "reason": reason,
                            "module_completeness_gate": True,
                            "missing_modules": completeness.missing,
                            "task_state": task.state.value,
                        },
                    )
                else:
                    task = await self.lifecycle.transition(
                        task_id=task_id,
                        to_state=TaskState.FAILED,
                        reason=reason,
                        error_message=reason,
                        progress_percentage=100,
                    )
                    await self.store.record_event(
                        task_id=task_id,
                        event_type="task.failed",
                        payload={
                            "reason": reason,
                            "module_completeness_gate": True,
                            "missing_modules": completeness.missing,
                        },
                    )
                    production_monitor.record_task_event("failed")
                    await _finalize_tracker(task_id, success=False)
                    return task

        final_report = await self._verify_and_repair(task_id)
        task = await self.store.get_task(task_id) or task
        # TASK-FRG-011: settle the terminal state through the ONE
        # authoritative verdict derivation (app/verification/verdict.py),
        # implemented in apply_final_verdict below. It subsumes the
        # TASK-FORGE-002 (GAP 5) demotion -- a failing final battery still
        # demotes COMPLETED -> FAILED, so the owner never hears "completed"
        # about a build whose tests fail -- and adds the half that was
        # missing: a passing final battery reconciles a task the in-graph
        # gates failed mid-build (TASK-FRG-003's R5, where a tester-gate
        # exit_code=2 latched FAILED while the final battery passed 11/11
        # over the settled files and the deliverable reproduced green).
        settled = await self.apply_final_verdict(task_id, final_report)
        if settled is not None:
            task = settled
        return task

    async def _verdict_failure_inputs(
        self, task_id: str, graph: TaskGraph | None
    ) -> tuple[list[str], list[str]]:
        """Compute the (hard, gate) failure reasons for verdict settling.

        Hard reasons name failures the verification battery does not
        measure (a failed non-gate DAG node; the fallback-stub marker);
        gate reasons name in-graph verification-gate verdicts, which the
        final battery re-judges and may supersede. See
        app/verification/verdict.py for the precedence rules.
        """
        from app.verification.verdict import failure_reasons_from_graph

        hard: list[str] = []
        gate: list[str] = []
        if graph is not None:
            hard, gate = failure_reasons_from_graph(graph)
        # The fallback-stub marker is the one hard failure that can live
        # outside the graph: stub-generated code can pass shallow checks
        # while being no build at all. step_task already fails such tasks;
        # settling must never resurrect one on a green battery.
        has_fallback_stub = False
        try:
            paths = self.wm.get_workspace_paths(task_id)
            if paths and (paths.state / "FALLBACK_STUB.json").exists():
                has_fallback_stub = True
        except Exception:
            pass
        if not has_fallback_stub and graph is not None:
            for n in graph.nodes.values():
                if n.result and isinstance(n.result, dict) and n.result.get("fallback_stub"):
                    has_fallback_stub = True
                    break
        if has_fallback_stub:
            hard.append(
                "TASK FAILED: Fell back to stub generation. "
                "Please check API keys and try again."
            )
        return hard, gate

    async def apply_final_verdict(
        self,
        task_id: str,
        final_report: "Any | None",
        extra_hard_failure_reasons: list[str] | tuple[str, ...] = (),
    ) -> TaskEntity | None:
        """Settle a task's terminal state from the authoritative verdict.

        TASK-FRG-011: a build's verdict is derived ONCE, here, by
        app.verification.verdict.derive_build_verdict, from the final
        battery report plus the named failure inputs; the stored state is
        reconciled with the derivation (COMPLETED -> FAILED demotion on a
        failing battery, TASK-FORGE-002 GAP 5; FAILED -> COMPLETED
        reconciliation when the only failures were in-graph gate verdicts
        the final battery superseded, TASK-FRG-003 R5), and the decision
        is stamped onto the task record and the saved verification
        manifest so the delegate responses, the status endpoint and the
        tasks API all report the same verdict.

        ``final_report`` is the last VerificationReport the battery
        produced, or None when the battery could not run: a crashed
        battery settles nothing by itself (the state execution left is
        kept; read surfaces derive DEGRADED for an unevidenced
        COMPLETED). Callers that run their own battery after run_task
        (the supervised background finalization for execute_now submissions, TASK-FRG-038) call this again with their
        report, so state and manifest are re-settled from the freshest
        run instead of drifting apart.

        Returns the (possibly re-read) task, or None if it vanished.
        """
        from app.verification.verdict import derive_build_verdict

        task = await self.store.get_task(task_id)
        if task is None:
            return None
        if task.state not in (TaskState.COMPLETED, TaskState.FAILED):
            # Not in a final build state (RUNNING / BLOCKED / CANCELLED /
            # ...): nothing to settle -- the verdict surfaces report
            # those states directly.
            return task

        graph = None
        try:
            graph = await self.store.get_latest_task_graph_for_project(task_id)
        except Exception:
            graph = None
        hard, gate = await self._verdict_failure_inputs(task_id, graph)
        hard.extend(r for r in extra_hard_failure_reasons if r)

        battery_all_passed = None
        battery_partial = None
        battery_reasons: tuple[str, ...] = ()
        battery_passed_count = 0
        battery_total_count = 0
        if final_report is not None:
            # getattr throughout: a report-shaped stub (tests, embedders)
            # must not crash settling -- missing counts degrade the
            # PARTIAL distinction, never the pass/fail fact.
            battery_all_passed = bool(getattr(final_report, "all_passed", False))
            battery_reasons = tuple(
                (getattr(final_report, "failure_reasons", None) or [])[:10]
            )
            passed_checks = getattr(final_report, "passed_checks", None)
            failed_checks = getattr(final_report, "failed_checks", None)
            if passed_checks is not None and failed_checks is not None:
                battery_partial = bool(passed_checks and failed_checks)
                battery_passed_count = int(passed_checks)
                battery_total_count = int(passed_checks) + int(failed_checks)
            else:
                battery_partial = False if battery_all_passed else None

        decision = derive_build_verdict(
            task_state=task.state,
            battery_all_passed=battery_all_passed,
            battery_partial_failure=battery_partial,
            battery_failure_reasons=battery_reasons,
            hard_failure_reasons=hard,
            gate_failure_reasons=gate,
            recorded_error=getattr(task, "error_message", None),
        )
        if decision is None:
            return task
        verdict_value = decision.verdict.value

        if verdict_value == "SUCCESS" and task.state == TaskState.FAILED:
            # Reconciliation: the final battery -- the full checker suite
            # over the settled workspace, run after every repair route --
            # supersedes the in-graph gate verdict(s) that latched this
            # task FAILED mid-build. FAILED -> COMPLETED is not a legal
            # lifecycle edge, so pass through RUNNING; the transitions and
            # the superseded gate names are all in the audit trail.
            superseded = list(decision.superseded or gate)
            reason = (
                "Verdict reconciliation (TASK-FRG-011): final verification "
                f"battery passed ({battery_passed_count}/"
                f"{battery_total_count} checks); superseding "
                "in-graph gate verdict(s): " + "; ".join(superseded)
            )
            await self.lifecycle.transition(
                task_id=task_id,
                to_state=TaskState.RUNNING,
                reason="TASK-FRG-011 verdict reconciliation",
            )
            task = await self.lifecycle.transition(
                task_id=task_id,
                to_state=TaskState.COMPLETED,
                reason=reason,
                progress_percentage=100,
            )
            await self.store.record_event(
                task_id=task_id,
                event_type="task.verdict_reconciled",
                payload={
                    "from_state": TaskState.FAILED.value,
                    "to_state": TaskState.COMPLETED.value,
                    "superseded": superseded,
                    "battery": {
                        "passed_checks": battery_passed_count,
                        "total_checks": battery_total_count,
                    },
                },
            )
            await self.store.record_event(task_id=task_id, event_type="task.completed")
            production_monitor.record_task_event("completed")
            await _finalize_tracker(task_id, success=True)
        elif (
            verdict_value in ("FAILED", "PARTIAL_FAILURE")
            and task.state == TaskState.COMPLETED
        ):
            # TASK-FORGE-002 (GAP 5) demotion, preserved: a build whose
            # final battery still fails after every repair route must
            # never be reported completed. The lifecycle state is FAILED;
            # the stamp below keeps the PARTIAL/FAILED distinction for
            # the verdict surfaces.
            if final_report is not None:
                demote_reason = (
                    "Objective verification failed after repair attempts: "
                    f"{battery_passed_count}/{battery_total_count} checks passed"
                )
            else:
                demote_reason = (
                    "; ".join(decision.reasons) or "Objective verification failed"
                )
            task = await self.lifecycle.transition(
                task_id=task_id,
                to_state=TaskState.FAILED,
                reason=demote_reason,
                error_message=demote_reason,
                progress_percentage=100,
            )
            await self.store.record_event(
                task_id=task_id,
                event_type="task.failed",
                payload={
                    "reason": demote_reason,
                    "verification_gate": True,
                    "build_verdict": verdict_value,
                    "failed_checks": list(battery_reasons),
                },
            )
            production_monitor.record_task_event("failed")
            await _finalize_tracker(task_id, success=False)

        # Stamp the settled verdict on the task record and on the saved
        # verification manifest, so every read surface reports THIS
        # decision instead of deriving a competing one.
        task = await self.store.get_task(task_id) or task
        metadata = dict(getattr(task, "metadata", None) or {})
        metadata["build_verdict"] = verdict_value
        metadata["verdict_reasons"] = list(decision.reasons)
        if decision.superseded:
            metadata["verdict_superseded"] = list(decision.superseded)
        task.metadata = metadata
        try:
            await self.store.save_task(task)
        except Exception:
            logger.warning(f"Could not stamp verdict on task {task_id}", exc_info=True)
        self._stamp_manifest_verdict(task_id, decision)
        await self.store.record_event(
            task_id=task_id,
            event_type="task.verdict_settled",
            payload={
                "verdict": verdict_value,
                "reasons": list(decision.reasons),
                "superseded": list(decision.superseded),
            },
        )
        return await self.store.get_task(task_id) or task

    def _stamp_manifest_verdict(self, task_id: str, decision: Any) -> None:
        """Write the settled verdict into artifacts/verification_manifest.json.

        Best effort: a stamp failure must not fail the build. The task
        record carries a second copy of the stamp, and read surfaces
        trust the verdict only when both copies agree (a later battery
        re-run regenerates the manifest unstamped, superseding it).
        """
        try:
            paths = self.wm.get_workspace_paths(task_id)
            if not paths:
                return
            manifest_file = paths.artifacts / "verification_manifest.json"
            if not manifest_file.exists():
                return
            import json

            data = json.loads(manifest_file.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return
            data["build_verdict"] = decision.verdict.value
            data["verdict_reasons"] = list(decision.reasons)
            data["superseded_checks"] = list(decision.superseded)
            self.wm.save_artifact(
                task_id, "verification_manifest.json", json.dumps(data, indent=2)
            )
        except Exception:
            logger.debug(
                f"Could not stamp verdict into manifest for {task_id}", exc_info=True
            )

    async def _run_verify_only(self, task: TaskEntity) -> TaskEntity:
        """TASK-REL-019: verify_only execution — run ONLY the verification
        battery against the task's existing workspace (provisioned at intake,
        optionally from a repo or local path) and land in the terminal state
        the battery earns. No synthesis steps run and no self-repair is
        attempted: repairing would modify the very code the caller asked to
        have checked. The manifest is generated so the delegate status
        endpoint can certify (or refuse to certify) the outcome from saved
        evidence, exactly as it does for executed builds.
        """
        if task.state in (
            TaskState.COMPLETED,
            TaskState.FAILED,
            TaskState.CANCELLED,
            TaskState.BLOCKED,
        ):
            return task
        task_id = task.id
        if task.state != TaskState.RUNNING:
            task = await self.lifecycle.transition(
                task_id, TaskState.RUNNING, reason="verify_only: starting verification battery"
            )
        task = await self.lifecycle.transition(
            task_id, TaskState.VERIFYING, reason="verify_only: running verification battery"
        )
        from app.verification.engine import VerificationEngine

        engine = VerificationEngine(engine=self.engine, wm=self.wm)
        report = await engine.verify_task(task_id)
        manifest = engine.generate_manifest(task_id, report)
        if report.all_passed:
            task = await self.lifecycle.transition(
                task_id,
                TaskState.COMPLETED,
                reason="verify_only: verification battery passed",
                progress_percentage=100,
            )
            await self.store.record_event(
                task_id=task_id,
                event_type="task.completed",
                payload={"mode": "verify_only", "stages": manifest.total_stages},
            )
            production_monitor.record_task_event("completed")
            await _finalize_tracker(task_id, success=True)
        else:
            reason = manifest.failure_summary or "Verification battery failed"
            task = await self.lifecycle.transition(
                task_id,
                TaskState.FAILED,
                reason=reason,
                error_message=reason,
                progress_percentage=100,
            )
            await self.store.record_event(
                task_id=task_id,
                event_type="task.failed",
                payload={"mode": "verify_only", "reason": reason},
            )
            production_monitor.record_task_event("failed")
            await _finalize_tracker(task_id, success=False)
        # TASK-FRG-011: stamp the settled verdict like every other build,
        # so verify_only outcomes read identically on every surface. The
        # state already follows this battery, so settling only stamps.
        settled = await self.apply_final_verdict(task_id, report)
        if settled is not None:
            task = settled
        return task

    def _rescue_unparseable_files(self, task_id: str) -> list[str]:
        """Deterministically rescue workspace .py files that do not parse.

        TASK-REL-028: a generated program can materialize new files while it
        runs -- the palindrome build's main.py wrote its own string_utils.py
        at import time, in escape-corrupted form (literal "\\n" sequences
        instead of newlines). Those files bypass every write-time guard,
        and by the time the verification battery indicts them the recovery
        ladder has spent its attempts on other targets; worse, no repair
        route accepts an unparseable file at all (the deterministic route
        had no candidate for this shape and the agent route refuses
        unparseable sources). This sweep runs the deterministic,
        compile-gated repair over every project .py file; a file is only
        rewritten when the repaired candidate itself compiles.
        """
        rescued: list[str] = []
        try:
            from app.recovery.syntax_repair import _repair_python_source

            paths = self.engine.fs.search_files(task_id, pattern="*.py", role="debugger")
        except Exception:
            return rescued
        for rel_path in paths[:20]:
            try:
                original = self.engine.fs.read_file(task_id, rel_path, role="debugger")
            except Exception:
                continue
            if not isinstance(original, str) or not original.strip():
                continue
            try:
                compile(original, rel_path, "exec")
                continue
            except (SyntaxError, ValueError):
                pass
            candidate = _repair_python_source(original)
            if candidate is None or candidate == original:
                continue
            try:
                compile(candidate, rel_path, "exec")
            except (SyntaxError, ValueError):
                continue
            try:
                self.engine.fs.create_file(
                    task_id=task_id,
                    relative_path=rel_path,
                    content=candidate,
                    role="debugger",
                )
            except Exception as exc:
                logger.warning(
                    f"Syntax rescue could not rewrite '{rel_path}' for '{task_id}': {exc}"
                )
                continue
            rescued.append(rel_path)
            logger.warning(
                f"[Task {task_id}] Syntax rescue rewrote unparseable file "
                f"'{rel_path}' with a compile-validated deterministic repair "
                "(TASK-REL-028)"
            )
        return rescued

    async def _verify_and_repair(self, task_id: str) -> "Any | None":
        """Run the verification battery and attempt self-repair on failures.

        Returns the final verification report, or None when verification could
        not run at all. TASK-FORGE-002 (GAP 5): the caller demotes a COMPLETED
        task to FAILED when this report still fails -- a build whose tests fail
        must never be reported as completed.
        """
        final_report = None
        try:
            from app.verification.engine import VerificationEngine

            # The orchestrator's own execution engine and workspace manager are
            # passed explicitly. Constructing VerificationEngine() with no
            # arguments makes it fall back to the module-level singletons, which
            # belong to whatever workspace the process was configured with at
            # import time -- so any orchestrator built with an injected
            # WorkspaceManager (tests, embders, isolated runs) verified and
            # repaired the wrong directory. Proven live: an isolated run's task
            # reached FAILED with zero verification events recorded against it.
            engine = VerificationEngine(engine=self.engine, wm=self.wm)
            report = await engine.verify_task(task_id)
            final_report = report
            logger.info(
                f"Verification for '{task_id}': "
                f"{report.passed_checks}/{report.total_checks} passed"
            )
            if report.all_passed:
                return final_report

            from app.recovery.engine import RecoveryEngine

            recovery = RecoveryEngine(exec_engine=self.engine, verifier=engine, store=self.store)
            recovered_any = False
            # TASK-FRG-005: the evidence list used to be frozen at the first
            # battery. Two measured consequences: (1) when the first failed
            # check's repair turned the whole battery green, the loop kept
            # spending recovery attempts -- including Inference calls -- on
            # the remaining STALE evidence for checks that already passed;
            # (2) a defect only exposed BY an earlier fix (a logic bug masked
            # behind a syntax error: the tests could not even run) never
            # received a recovery attempt, because its evidence did not exist
            # in the frozen list, and the partial fix was recorded as no
            # recovery at all. Refresh the evidence after any attempt that
            # changed files: attempts are keyed by an evidence signature so
            # the same failure is never re-attempted, a changed failure (new
            # class, new target) is attempted fresh, and the loop stops as
            # soon as a fresh battery is green or a full pass makes no
            # progress. Passes are capped; the anti-loop guard remains the
            # hard budget inside every attempt.
            attempted_signatures: set[tuple[str, int, str, str]] = set()
            current_report = report
            for _pass in range(3):
                pending = [e for e in current_report.evidence if not e.passed]
                if not pending:
                    break
                progressed = False
                for evidence in pending:
                    signature = (
                        evidence.check_name,
                        evidence.exit_code,
                        (evidence.stderr or "")[:400],
                        (evidence.stdout or "")[:400],
                    )
                    if signature in attempted_signatures:
                        continue
                    attempted_signatures.add(signature)
                    recovered, message, _patch = await recovery.attempt_recovery(task_id, evidence)
                    if recovered:
                        recovered_any = True
                        progressed = True
                        logger.info(f"Self-repair succeeded for '{task_id}': {message}")
                        break  # the battery was green at that moment; refresh below
                    if _patch is not None:
                        # A patch was applied even though the battery is not
                        # green yet: partial progress. Refresh before
                        # spending more attempts on stale evidence.
                        progressed = True
                        logger.info(
                            f"Self-repair made progress for '{task_id}': {message}"
                        )
                        break
                    logger.warning(f"Self-repair did not fix '{task_id}': {message}")
                if not progressed:
                    break
                # The re-verification after repairs decides the task's fate:
                # capture it as the final report instead of discarding it.
                current_report = await engine.verify_task(task_id)
                final_report = current_report
                if current_report.all_passed:
                    recovered_any = True
                    break

            if final_report is not None and final_report.all_passed:
                # TASK-FRG-007 (early exit): the objective battery is green
                # after repair -- the same state the first-pass early return
                # above treats as "verification complete". Peer review is a
                # failure-path mechanism: it exists to fix what the battery
                # flags. Running its LLM rounds (plus a possible third
                # battery) on an already-green build is pure serial dead
                # time, so settle on the green report here.
                logger.info(
                    f"Verification for '{task_id}' green after repair "
                    f"({final_report.passed_checks}/{final_report.total_checks}); "
                    "skipping peer review (early exit)"
                )
                return final_report

            # Peer review: specialist agents inspect each other's output and the
            # fixers act on it. This is the collaboration loop that makes the
            # run a team rather than a queue of independent specialists.
            try:
                from app.agents.coordinator import AgentCoordinator

                original_task = await self.store.get_task(task_id)
                coordinator = AgentCoordinator(
                    engine=self.engine, max_rounds=2,
                    goal=original_task.goal if original_task else "",
                    requirements=list(original_task.requirements) if original_task else [],
                )
                review = await coordinator.review_and_repair(task_id)
                logger.info(
                    f"Peer review for '{task_id}': {review.summary} "
                    f"(repairs={review.repairs})"
                )
                if review.repairs:
                    # Saved evidence must describe the files after peer repair,
                    # even when it fixed only some findings.
                    final_report = await engine.verify_task(task_id)
                if review.clean:
                    logger.info(f"Peer review cleared all findings for '{task_id}'")
            except Exception as exc:
                logger.warning(f"Peer review failed for '{task_id}': {exc}")

            # TASK-REL-028: files a generated program materialized while it
            # ran can be syntactically invalid without any role ever writing
            # them, and no repair route accepts an unparseable target. Give
            # the deterministic, compile-gated syntax rescue a final pass
            # over the workspace before this report settles the task's fate;
            # if it rewrote anything, the re-verification decides.
            if final_report is not None and not final_report.all_passed:
                rescued = self._rescue_unparseable_files(task_id)
                if rescued:
                    final_report = await engine.verify_task(task_id)
        except Exception as exc:
            # Verification failing to *run* (infrastructure error) is still not
            # a reason to kill a finished task: log loudly and leave the task in
            # its terminal state. What changed under TASK-FORGE-002 (GAP 5) is
            # that a battery which RAN and reported failures is a truthfulness
            # gate -- run_task() demotes a COMPLETED task to FAILED on a failing
            # final report.
            logger.error(f"Verification/repair failed for '{task_id}': {exc}", exc_info=True)
        return final_report


orchestrator = OrchestratorCore()
