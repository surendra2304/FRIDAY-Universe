"""UTP-158 probe: malformed durations never set memory expiry.

Run from Memora/. Pure policy resolver, synthetic types, temporary
env overrides; no store, no sweep, no deletion.
"""
import math
import os
import sys
from datetime import timedelta

sys.path.insert(0, ".")

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


from core.memory.retention import retention_expires_at, retention_ttl
from storage.relational.models import MemoryType

for key in list(os.environ):
    if key.startswith("MEMORA_RETENTION_TTL_HOURS_"):
        del os.environ[key]

for hint in (math.nan, math.inf, -math.inf):
    try:
        durable = retention_ttl(MemoryType.SEMANTIC, {"retention_ttl_hours": hint})
        working = retention_ttl(MemoryType.WORKING, {"retention_ttl_hours": hint})
        check(f"nonfinite hint {hint} ignored",
              durable is None and working == timedelta(days=30),
              f"durable={durable} working={working}")
    except Exception as exc:  # resolver must not crash
        check(f"nonfinite hint {hint} ignored", False, repr(exc))

for raw in ("nan", "inf", "-inf", "1e999"):
    os.environ["MEMORA_RETENTION_TTL_HOURS_WORKING"] = raw
    os.environ["MEMORA_RETENTION_TTL_HOURS_SEMANTIC"] = raw
    check(f"nonfinite env {raw!r} leaves normal TTL",
          retention_ttl(MemoryType.WORKING) == timedelta(days=30)
          and retention_ttl(MemoryType.SEMANTIC) is None
          and retention_expires_at(MemoryType.SEMANTIC) is None)
os.environ.pop("MEMORA_RETENTION_TTL_HOURS_SEMANTIC", None)

os.environ["MEMORA_RETENTION_TTL_HOURS_WORKING"] = "48"
check("finite operator override usable",
      retention_ttl(MemoryType.WORKING) == timedelta(hours=48)
      and retention_ttl(MemoryType.WORKING, {"retention_ttl_hours": math.nan})
      == timedelta(hours=48))
os.environ.pop("MEMORA_RETENTION_TTL_HOURS_WORKING", None)

check("explicit finite metadata unchanged",
      retention_ttl(MemoryType.PREFERENCE, {"retention_ttl_hours": 2})
      == timedelta(hours=2))
check("existing clamps unchanged",
      retention_ttl(MemoryType.EPISODIC, {"retention_ttl_hours": 0})
      == timedelta(hours=1)
      and retention_ttl(MemoryType.EPISODIC, {"retention_ttl_hours": 10 ** 9})
      == timedelta(hours=24 * 365))

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
