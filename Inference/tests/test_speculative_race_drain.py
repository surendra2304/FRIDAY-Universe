"""Offline regression of the actual speculative-race method (no providers or credentials)."""
import ast
import asyncio
import logging
import gc
import math
from copy import deepcopy
import time
import unittest
from pathlib import Path
from types import SimpleNamespace


class GatewayError(Exception):
    def __init__(self, message, **kwargs):
        super().__init__(message)


class TemporaryUnavailableError(GatewayError):
    pass


def _method(source):
    tree = ast.parse(source)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "ModelGateway")
    method = next(n for n in cls.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "execute_speculative")
    ns = {
        "asyncio": asyncio, "time": time, "math": math, "deepcopy": deepcopy,
        "logger": logging.getLogger(__name__),
        "_request_timeout_budget": lambda request: float(request.extra_params.get("timeout", 60)),
        "ProviderTimeoutError": TimeoutError,
        "ProviderRequest": object, "ProviderResponse": object,
        "GatewayError": GatewayError, "TemporaryUnavailableError": TemporaryUnavailableError,
        "_is_empty_completion": lambda resp: not resp.content,
    }
    exec(compile(ast.Module(body=[method], type_ignores=[]), "<gateway>", "exec"), ns)
    return ns["execute_speculative"]


SOURCE = (Path(__file__).resolve().parents[1] / "app/providers/gateway.py").read_text()
race = _method(SOURCE)


def response(text="answer", provider="local"):
    return SimpleNamespace(content=text, provider=provider, raw_response=None)


class SpeculativeDrainTests(unittest.IsolatedAsyncioTestCase):
    def setup_gateway(self, handler):
        return SimpleNamespace(execute=handler), SimpleNamespace(extra_params={}, model="local")

    async def test_winner_waits_for_loser_cleanup_and_preserves_actual_provider(self):
        active = set()
        drained = asyncio.Event()

        async def execute(provider, request, **kwargs):
            active.add(provider)
            try:
                if provider == "fast":
                    await asyncio.sleep(0)
                    return response(provider="local")
                await asyncio.Future()
            finally:
                if provider == "slow":
                    await asyncio.sleep(0.01)
                    drained.set()
                active.discard(provider)

        gateway, req = self.setup_gateway(execute)
        result = await race(gateway, ["fast", "slow"], req)
        self.assertTrue(drained.is_set())
        self.assertEqual(active, set())
        self.assertEqual(result.raw_response["speculative_race"]["winner"], "fast")
        self.assertEqual(result.raw_response["speculative_race"]["served_by"], "local")
        self.assertTrue(result.raw_response["speculative_race"]["fell_back"])

    async def test_caller_cancellation_drains_all_attempts(self):
        started = asyncio.Event()
        active = set()
        cleaned = set()

        async def execute(provider, request, **kwargs):
            active.add(provider)
            if len(active) == 2:
                started.set()
            try:
                await asyncio.Future()
            finally:
                await asyncio.sleep(0.01)
                cleaned.add(provider)

        gateway, req = self.setup_gateway(execute)
        task = asyncio.create_task(race(gateway, ["a", "b"], req))
        await asyncio.wait_for(started.wait(), 1)
        task.cancel()
        try:
            with self.assertRaises(asyncio.CancelledError):
                await task
            self.assertEqual(cleaned, {"a", "b"})
        finally:
            # Reclaim leaked baseline workers so the test itself leaves no tasks.
            leftovers = asyncio.all_tasks() - {asyncio.current_task()}
            for leftover in leftovers:
                leftover.cancel()
            await asyncio.gather(*leftovers, return_exceptions=True)

    async def test_cancelled_child_and_empty_child_do_not_hide_valid_answer(self):
        async def execute(provider, request, **kwargs):
            if provider == "cancelled":
                raise asyncio.CancelledError()
            if provider == "empty":
                return response("")
            await asyncio.sleep(0.01)
            return response("truthful answer")

        gateway, req = self.setup_gateway(execute)
        result = await race(gateway, ["cancelled", "empty", "valid"], req)
        self.assertEqual(result.content, "truthful answer")
        self.assertEqual(result.raw_response["speculative_race"]["winner"], "valid")

    async def test_same_batch_failed_sibling_is_observed(self):
        original_wait = asyncio.wait
        seen = []
        winner = None
        original_handler = asyncio.get_running_loop().get_exception_handler()

        async def execute(provider, request, **kwargs):
            nonlocal winner
            if provider == "failure":
                raise RuntimeError("synthetic provider failure")
            winner = asyncio.current_task()
            return response(provider="winner")

        async def ordered_wait(tasks, **kwargs):
            done, pending = await original_wait(tasks, return_when=asyncio.ALL_COMPLETED)
            return [winner, *[t for t in done if t is not winner]], pending

        gateway, req = self.setup_gateway(execute)
        loop = asyncio.get_running_loop()
        loop.set_exception_handler(lambda _, context: seen.append(context))
        asyncio.wait = ordered_wait
        try:
            result = await race(gateway, ["winner", "failure"], req)
            self.assertEqual(result.content, "answer")
            gc.collect()
            await asyncio.sleep(0)
            self.assertFalse(seen, "A failed sibling was never observed")
        finally:
            asyncio.wait = original_wait
            loop.set_exception_handler(original_handler)

    async def test_all_fail_or_empty_is_not_success(self):
        async def execute(provider, request, **kwargs):
            if provider == "broken":
                raise RuntimeError("provider unavailable")
            return response("")

        gateway, req = self.setup_gateway(execute)
        with self.assertRaises((RuntimeError, GatewayError)):
            await race(gateway, ["empty", "broken"], req)

    async def test_single_provider_passthrough(self):
        async def execute(provider, request, **kwargs):
            self.assertEqual(provider, "only")
            self.assertGreater(request.extra_params["timeout"], 0)
            self.assertLessEqual(request.extra_params["timeout"], 3)
            return response("single")

        gateway, req = self.setup_gateway(execute)
        result = await race(gateway, ["only"], req, timeout=3)
        self.assertEqual(result.content, "single")
        self.assertIsNone(result.raw_response)
        self.assertEqual(req.extra_params, {})
