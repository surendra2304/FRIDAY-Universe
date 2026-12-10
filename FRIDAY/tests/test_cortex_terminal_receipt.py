"""Real FRIDAY dispatch and Cortex recommendation ASGI route, all in process."""
from __future__ import annotations
import asyncio
import socket
import unittest
from unittest.mock import patch

import httpx
from fastapi import FastAPI
from cortex_api import decision_recommendation_system as decision
from friday_core import universe_dispatch_bus as core
from friday_core.task_records import TaskRecordStore
from friday_core.universe_task_router import UniverseTaskRouter


def denied(*args, **kwargs):
    raise AssertionError("no sockets may connect in this fixture")


class LocalCortexTerminalReceipt(unittest.IsolatedAsyncioTestCase):
    async def test_real_rejection_is_terminal_once_and_the_record_is_correlated(self):
        app = FastAPI()
        app.include_router(decision.router)
        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("fixture quality")
        alpha = state.add_alternative("alpha")
        beta = state.add_alternative("beta")
        state.score_alternative(alpha.alternative_id, criterion.criterion_id, 0.8)

        store = TaskRecordStore()
        router = UniverseTaskRouter(task_records=store)
        router.register_agent("Cortex", ["owned-demo-choice"])
        bus = core.UniverseDispatchBus(task_records=store)
        bus.register_agent("Cortex", "http://fixture.invalid", max_retries=2,
                           action_path="/api/v1/cortex/decision/{action}")

        def assign():
            task = router.submit_task("Compare two abstract local fixture labels", ["owned-demo-choice"])
            dispatch = router.route_task(task.task_id)
            self.assertEqual(dispatch.assigned_agent, "Cortex")
            return task.task_id

        calls = []
        client_class = httpx.AsyncClient

        with patch.object(socket, "create_connection", denied), patch.object(socket.socket, "connect", denied), patch.object(decision, "decision_system", state):
            async with client_class(transport=httpx.ASGITransport(app=app), base_url="http://fixture.invalid",
                                    trust_env=False) as admitted:
                async def local(request):
                    self.assertEqual(request.url.host, "fixture.invalid")
                    response = await admitted.post(str(request.url.path), content=request.content,
                                                   headers={"content-type": "application/json"})
                    calls.append((response.status_code, response.headers.get("x-cortex-decision-id")))
                    return response

                def local_bus_client(**kwargs):
                    return client_class(transport=httpx.MockTransport(local), trust_env=False)

                with patch.object(core.httpx, "AsyncClient", side_effect=local_bus_client):
                    rejected_id = assign()
                    rejected = await asyncio.wait_for(bus.dispatch_async(
                        "Cortex", "recommend", {"problem_statement": "incomplete fixture"}, task_id=rejected_id), 5)
                    self.assertEqual(rejected.status, "failed")
                    self.assertEqual(len(calls), 1)
                    self.assertEqual(calls[0][0], 422)
                    peer_id = calls[0][1]
                    self.assertTrue(peer_id)
                    self.assertIn(peer_id, rejected.error)
                    self.assertEqual(len(state._recommendations), 1)
                    self.assertEqual(state._recommendations[0].recommendation_id, peer_id)
                    self.assertEqual(bus._configs["Cortex"].consecutive_failures, 0)
                    restored = core.UniverseDispatchBus(task_records=store).get_receipt(rejected_id)
                    self.assertEqual(restored["status"], "failed")
                    self.assertIn(peer_id, restored["error"])

                    state.score_alternative(beta.alternative_id, criterion.criterion_id, 0.4)
                    completed_id = assign()
                    complete = await bus.dispatch_async("Cortex", "recommend",
                                                        {"problem_statement": "complete fixture"}, task_id=completed_id)
                    self.assertEqual(complete.status, "completed")
                    self.assertIn("alpha", complete.result)
                    self.assertEqual(len(calls), 2)
                    self.assertEqual([item[0] for item in calls], [422, 200])
                    self.assertEqual(len(state._recommendations), 2)

    def test_only_the_typed_recommendation_refusal_is_a_correlated_decision(self):
        frame = core.TaskEnvelope("fixture-task", "Cortex", "recommend")
        untyped = httpx.Response(422, json={"detail":"fixture request not accepted"})
        self.assertIsNone(core.UniverseDispatchBus._receipt_for_response(frame, untyped))
        typed = httpx.Response(422, headers={"x-cortex-decision-id": "1234abcdef78"})
        other_action = core.TaskEnvelope("fixture-task", "Cortex", "read")
        self.assertIsNone(core.UniverseDispatchBus._receipt_for_response(other_action, typed))
        receipt = core.UniverseDispatchBus._receipt_for_response(frame, typed)
        self.assertEqual(receipt.status, "failed")
        self.assertIn("1234abcdef78", receipt.error)

    async def test_real_loopback_handoff_records_refusal_then_success_without_reassigning(self):
        import uvicorn

        app = FastAPI()
        app.include_router(decision.router)
        calls = []

        @app.middleware("http")
        async def observe(request, call_next):
            response = await call_next(request)
            calls.append((response.status_code, response.headers.get("x-cortex-decision-id")))
            return response

        state = decision.DecisionRecommendationSystem()
        criterion = state.add_criterion("fixture quality")
        alpha = state.add_alternative("alpha")
        beta = state.add_alternative("beta")
        state.score_alternative(alpha.alternative_id, criterion.criterion_id, 0.8)
        store = TaskRecordStore()
        bus = core.UniverseDispatchBus(task_records=store)
        router = UniverseTaskRouter(task_records=store)
        router.register_agent("Cortex", ["owned-demo-choice"])

        def assign():
            task = router.submit_task("Compare owned fixtures", ["owned-demo-choice"])
            self.assertEqual(router.route_task(task.task_id).assigned_agent, "Cortex")
            return task.task_id

        with socket.socket() as listener, patch.object(decision, "decision_system", state):
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            address = f"http://127.0.0.1:{listener.getsockname()[1]}"
            server = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False,
                                                    lifespan="off", ws="none"))
            server_task = asyncio.create_task(server.serve(sockets=[listener]))
            try:
                async with asyncio.timeout(5):
                    while not server.started:
                        await asyncio.sleep(0.01)
                bus.register_agent("Cortex", address, max_retries=2,
                                   action_path="/api/v1/cortex/decision/{action}")

                rejected_id = assign()
                failed = await asyncio.wait_for(bus.dispatch_async(
                    "Cortex", "recommend", {"problem_statement": "incomplete owned fixture"},
                    task_id=rejected_id), timeout=5)
                self.assertEqual(failed.status, "failed")
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0][0], 422)
                self.assertIn(calls[0][1], failed.error)

                state.score_alternative(beta.alternative_id, criterion.criterion_id, 0.4)
                complete_id = assign()
                complete = await asyncio.wait_for(bus.dispatch_async(
                    "Cortex", "recommend", {"problem_statement": "complete owned fixture"},
                    task_id=complete_id), timeout=5)
                self.assertEqual(complete.status, "completed")
                self.assertIn("alpha", complete.result)
                self.assertEqual([code for code, _ in calls], [422, 200])
                self.assertEqual(len(state._recommendations), 2)

                reopened_bus = core.UniverseDispatchBus(task_records=store)
                restored = reopened_bus.get_receipt(rejected_id)
                self.assertEqual(restored["status"], "failed")
                self.assertIn(calls[0][1], restored["error"])
                self.assertEqual(reopened_bus.get_receipt(complete_id)["status"], "completed")
            finally:
                server.should_exit = True
                await asyncio.wait_for(server_task, timeout=5)
