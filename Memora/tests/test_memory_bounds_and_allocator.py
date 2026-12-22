"""Byte containers and the glibc arena cap must stay bounded."""
import sys

from apps.api import main as api_main
from core.cache.memory_cache import TenantScopedCache
from core.memory import real_viking_context as vk


def test_allocator_hooks_are_safe_to_call():
    if not sys.platform.startswith("linux"):
        return
    assert api_main._limit_glibc_arenas(2) in (True, False)
    assert api_main._trim_glibc_heap() in (True, False)


def test_context_database_commit_and_session_history_are_bounded():
    db = vk.ContextDatabase(user="memora")
    db.MAX_COMMITS = 3
    for index in range(10):
        db._record_commit(vk.CommitResult(session_id=f"s-{index}", archive_uri=f"viking://s-{index}"))
    assert [c.session_id for c in db.commits] == ["s-7", "s-8", "s-9"]

    db.MAX_SESSIONS = 3
    opened = [db.open_session() for _ in range(6)]
    assert len(db.sessions) <= 3
    assert opened[-1].session_id in db.sessions


def test_tenant_scoped_cache_bounds_tenant_partitions():
    cache = TenantScopedCache(max_capacity_per_tenant=2, max_tenants=2)
    cache.set("tenant-a", "k", 1)
    cache.set("tenant-b", "k", 2)
    cache.set("tenant-c", "k", 3)
    assert list(cache._stores) == ["tenant-b", "tenant-c"]
    assert cache.get("tenant-a", "k") is None
    assert cache.get("tenant-c", "k") == 3
