import json, sys, time
from pathlib import Path
out = {"probe": "SEN-014-R1 discovery round 2 (read-only)"}
from friday.core.config import Settings
from friday.memory.factory import create_memory
from friday.memory.embeddings.factory import create_embedding_provider
settings = Settings()
try:
    ep = create_embedding_provider(settings)
    out["embedding_provider"] = type(ep).__name__ if ep is not None else None
except Exception as e:
    out["embedding_provider_error"] = f"{type(e).__name__}: {str(e)[:200]}"
mem = create_memory(settings)
out["backend_class"] = type(mem).__name__
for label, fn in [("search_hybrid", lambda: mem.search_hybrid(query="FRIDAY", limit=5)),
                  ("search_semantic_memory", lambda: mem.search_semantic(query="memory", limit=5)),
                  ("search_hello", lambda: mem.search(query="hello", limit=5))]:
    t0 = time.time()
    try:
        res = fn()
        out[label] = {"n": len(res or []), "ms": round((time.time()-t0)*1000,1),
                      "top_ts": [str(getattr(r,"timestamp","") or "")[:19] for r in (res or [])[:3]]}
    except Exception as e:
        out[label] = {"error": f"{type(e).__name__}: {str(e)[:200]}"}
out["chroma_modules_loaded"] = sorted(m for m in sys.modules if "chroma" in m.lower())
out["mem0_modules_loaded"] = sorted(m for m in sys.modules if "mem0" in m.lower())
text = json.dumps(out, indent=2, default=str)
Path("/tmp/sen014_probe2.json").write_text(text)
print(text)
