"""Unbounded in-process caches must stay bounded under repeated traffic."""
from apps.api.routers import memory_retrieval_optimizer as opt


def test_retrieval_optimizer_cache_and_memory_are_bounded():
    engine = opt.MemoryRetrievalOptimizer()
    engine.MAX_CACHE_ENTRIES = 3
    for index in range(10):
        engine._memories[f"m{index}"] = opt.MemoryItem(
            memory_id=f"m{index}",
            content=f"memory body {index}",
            namespace="memora://user/memora",
        )
    engine._evict_oldest_memory()
    assert len(engine._memories) <= engine.MAX_MEMORIES

    for index in range(10):
        engine.semantic_search(f"query {index}", top_k=1)
    assert len(engine._cache) <= 3


def test_viking_directory_cache_is_bounded(monkeypatch):
    from core.memory import real_viking_context as vk

    monkeypatch.setattr(vk.VikingFS, "MAX_DIR_SUMMARIES", 4)
    fs = vk.VikingFS()
    for index in range(12):
        fs.write(f"viking://user/memora/memories/kind/item-{index}.md", f"body {index}")
        fs.dir_summary(f"viking://user/memora/memories/kind")
    assert len(fs._cache) <= 4
