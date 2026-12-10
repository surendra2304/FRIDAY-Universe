"""UTP-172: fixed mixed-capability load through the real local gateway."""
import asyncio
import json
import socket
from collections import Counter
from time import monotonic
from unittest.mock import patch

from app.inference_runtime.config import RuntimeConfig
from app.inference_runtime.contracts import Capability, CompletionRequest, CompletionResult, Message, ProviderEndpoint
from app.inference_runtime.errors import SchemaViolation
from app.inference_runtime.gateway import HardenedGateway


class MeasuredFakeProvider:
    def __init__(self):
        self.starts = {}
        self.active = 0
        self.peak = 0

    async def complete(self, req, ep, key):
        assert key is None and req.request_id not in self.starts
        self.starts[req.request_id] = (ep.provider, ep.model)
        self.active += 1
        self.peak = max(self.peak, self.active)
        try:
            await asyncio.sleep(1.3 if req.request_id == "vision-3" else 0.01)
            text = "{}" if req.request_id == "json-3" else '{"status":"known-fixture"}'
            return CompletionResult(text, ep.provider, ep.model, 0.01)
        finally:
            self.active -= 1


async def run():
    gateway = HardenedGateway(RuntimeConfig(max_retries=0))
    fake = MeasuredFakeProvider()
    classes = {"chat": Capability.CHAT, "json": Capability.JSON, "vision": Capability.VISION}
    for name, cap in classes.items():
        gateway.register(ProviderEndpoint(f"fixture-{name}", f"model-{name}", frozenset({cap})), fake)
    admission = asyncio.Semaphore(3)
    schema = {"type": "object", "required": ["status"], "properties": {"status": {"type": "string"}}}

    async def execute(name, n):
        uid = f"{name}-{n}"
        req = CompletionRequest("auto", (Message("user", "owned local fixture"),),
                                capabilities=frozenset({classes[name]}), request_id=uid,
                                response_schema=schema if name == "json" else None,
                                timeout_seconds=1.0)
        async with admission:
            start = monotonic()
            try:
                result = await gateway.complete(req)
                assert json.loads(result.text)["status"] == "known-fixture"
                assert result.provider == f"fixture-{name}" and result.model == f"model-{name}"
                status = "completed"
            except TimeoutError:
                status = "timeout"
            except SchemaViolation:
                status = "schema_error"
            return {"id": uid, "class": name, "status": status,
                    "model": fake.starts[uid][1], "elapsed_ms": round(1000 * (monotonic()-start), 2)}

    records = await asyncio.gather(*(execute(name,n) for n in range(4) for name in classes))
    counts = Counter(r["status"] for r in records)
    assert counts == {"completed": 10, "timeout": 1, "schema_error": 1}
    assert len({r["id"] for r in records}) == len(fake.starts) == 12
    assert set(fake.starts) == {r["id"] for r in records}
    assert fake.peak == 3 and fake.active == 0
    assert next(r for r in records if r["status"] == "timeout")["id"] == "vision-3"
    assert next(r for r in records if r["status"] == "schema_error")["id"] == "json-3"
    assert all(r["model"] == f'model-{r["class"]}' for r in records)
    return {"task": "UTP-172", "max_concurrent": fake.peak, "counts": counts, "cases": records}


def denied(*args, **kwargs):
    raise AssertionError("test network denied")


async def isolated():
    with patch.object(socket, "socket", denied), patch.object(socket, "create_connection", denied):
        return await asyncio.wait_for(run(), 5)


if __name__ == "__main__":
    print(json.dumps(asyncio.run(isolated())))
