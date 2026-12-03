import json, sys, time
from pathlib import Path
out = {"probe": "SEN-014-R1 discovery round 3 (read-only): embeddings disposition"}
from friday.core.config import Settings
from friday.memory.factory import create_memory
from friday.memory.embeddings.factory import create_embedding_provider
from friday.core import oracle as oracle_mod
settings = Settings()
ep = create_embedding_provider(settings)
out["embedding_provider"] = type(ep).__name__ if ep is not None else None
t0=time.time()
try:
    v = ep.embed_text("FRIDAY")
    out["embed_text"] = {"ok": True, "dim": len(v), "ms": round((time.time()-t0)*1000,1)}
except Exception as e:
    out["embed_text"] = {"ok": False, "error": f"{type(e).__name__}: {str(e)[:200]}"}
mem = create_memory(settings)
try:
    rows = oracle_mod.query_all("SELECT dimension, COUNT(*) AS n FROM embeddings GROUP BY dimension", {}, engine=mem.engine)
    out["embeddings_by_dimension"] = {str(r["dimension"]): int(r["n"]) for r in rows}
    rows2 = oracle_mod.query_all("SELECT COUNT(*) AS n FROM embeddings", {}, engine=mem.engine)
    out["embeddings_total"] = int(rows2[0]["n"])
    rows3 = oracle_mod.query_all("SELECT COUNT(*) AS n FROM messages", {}, engine=mem.engine)
    out["messages_total"] = int(rows3[0]["n"])
except Exception as e:
    out["count_error"] = f"{type(e).__name__}: {str(e)[:300]}"
out["chroma_modules_loaded"] = sorted(m for m in sys.modules if "chroma" in m.lower())
text = json.dumps(out, indent=2, default=str)
Path("/tmp/sen014_probe3.json").write_text(text)
print(text)
