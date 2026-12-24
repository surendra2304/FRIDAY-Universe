"""UTP-113 probe: actual adapter timeout receipt. Run from IntelX/."""
import asyncio
import sys

sys.path.insert(0, ".")
from intelx.agents.research_engines import MultiEngineSearch
from intelx.connectors.search import SearchResult

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


async def main():
    async def fast(query, cap):
        return [SearchResult(url="https://example.test/a", title="A", snippet="s")]

    async def slow(query, cap):
        await asyncio.sleep(0.3)
        return [SearchResult(url="https://example.test/b", title="B", snippet="s")]

    fast.timeout_s = 0.05
    slow.timeout_s = 0.05
    router = MultiEngineSearch(engines={"fast": fast, "slow": slow}, timeout_s=0.05)
    result = await router.search_detailed("quantum")
    receipt = result.to_dict()
    print(receipt)
    check("receipt identifies configured threshold",
          receipt["timeout_s"] == 0.05
          and receipt["engine_timeouts"] == {"fast": 0.05, "slow": 0.05})
    check("below-threshold succeeds with matching data",
          [r.title for r in result.results] == ["A"])
    check("above-threshold yields typed timeout",
          result.errors.get("slow") == "typed_timeout:slow:0.05s")


asyncio.run(main())
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
