import json, sys, time
from pathlib import Path

out = {"probe": "SEN-014-R1 discovery retrieval probe (read-only)"}
out["python"] = sys.version.split()[0]
try:
    import chromadb  # noqa
    out["chromadb_import"] = "IMPORTED (unexpected)"
except ModuleNotFoundError:
    out["chromadb_import"] = "ModuleNotFoundError (expected)"

from friday.core.config import Settings
from friday.memory.factory import create_memory

settings = Settings()
out["memory_backend_kind"] = getattr(settings, "memory_backend_kind", None)
mem = create_memory(settings)
out["backend_class"] = type(mem).__name__

t0 = time.time()
convs = mem.list_conversations(limit=5)
out["list_conversations"] = {"n": len(convs), "ms": round((time.time() - t0) * 1000, 1),
                             "ids": [str(c.get("id") or c.get("conversation_id"))[:12] for c in convs]}

for label, fn in [("search", lambda: mem.search(query="FRIDAY", limit=5)),
                  ("search_semantic", lambda: mem.search_semantic(query="FRIDAY Universe project", limit=5))]:
    t0 = time.time()
    try:
        res = fn()
        hits = []
        for r in (res or [])[:5]:
            if isinstance(r, dict):
                hits.append({"keys": sorted(r.keys())[:8],
                             "ts": str(r.get("timestamp") or r.get("created_at") or "")[:25],
                             "role": str(r.get("role") or "")[:12],
                             "text_len": len(str(r.get("content") or r.get("text") or ""))})
            else:
                hits.append({"type": type(r).__name__,
                             "ts": str(getattr(r, "timestamp", "") or "")[:25],
                             "role": str(getattr(r, "role", "") or "")[:12],
                             "text_len": len(str(getattr(r, "content", "") or ""))})
        out[label] = {"n": len(res or []), "ms": round((time.time() - t0) * 1000, 1), "hits": hits}
    except Exception as e:
        out[label] = {"error": f"{type(e).__name__}: {str(e)[:200]}", "ms": round((time.time() - t0) * 1000, 1)}

out["chroma_modules_loaded"] = sorted(m for m in sys.modules if "chroma" in m.lower())
text = json.dumps(out, indent=2, default=str)
Path("/tmp/sen014_probe.json").write_text(text)
print(text)
