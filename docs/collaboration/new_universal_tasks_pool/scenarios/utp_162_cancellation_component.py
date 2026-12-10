"""Reproduce cancellation at the real deduper component, not the full gateway."""
import asyncio
import hashlib
import importlib.util
import json
import sys
from pathlib import Path


async def joined(deduper, name, expected):
    for _ in range(100):
        pending = deduper._tasks.get(name)
        if pending is not None and pending.waiters == expected:
            return
        await asyncio.sleep(0)
    raise AssertionError(f"{expected} callers did not enter {name}")


async def cancelled(callers):
    for c in callers:
        c.cancel()
    outcomes = await asyncio.gather(*callers, return_exceptions=True)
    assert all(isinstance(r, asyncio.CancelledError) for r in outcomes)


async def check(module):
    d = module.RequestDeduper()
    operations = []
    gate = asyncio.Event()

    async def provider():
        operations.append("start")
        try:
            await gate.wait()
        except asyncio.CancelledError:
            operations.append("cancel")
            raise
        operations.append("complete")
        return "owned fixture"

    a, b = (asyncio.create_task(d.run("same", provider)) for _ in range(2))
    await joined(d, "same", 2)
    await cancelled((a,))
    assert operations == ["start"]
    gate.set()
    assert await b == "owned fixture"
    assert operations == ["start", "complete"]

    gate.clear()
    c, e = (asyncio.create_task(d.run("same", provider)) for _ in range(2))
    await joined(d, "same", 2)
    await cancelled((c, e))
    assert operations == ["start", "complete", "start", "cancel"]
    assert "same" not in d._tasks

    gate.set()
    assert await d.run("same", provider) == "owned fixture"
    assert operations == ["start", "complete", "start", "cancel", "start", "complete"]
    return operations


if __name__ == "__main__":
    p = Path(sys.argv[1])
    s = importlib.util.spec_from_file_location("fixture_deduper", p)
    module = importlib.util.module_from_spec(s)
    sys.modules[s.name] = module
    s.loader.exec_module(module)
    raw = p.read_bytes()
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    print(json.dumps({"task": "UTP-162", "component_only": True, "module_blob": sha,
                      "operations": asyncio.run(asyncio.wait_for(check(module), timeout=5))}))
