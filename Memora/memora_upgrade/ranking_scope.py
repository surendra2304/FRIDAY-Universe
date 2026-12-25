"""Measure ranking quality without admitting out-of-scope records (UTP-128)."""
from __future__ import annotations
import copy, math
from typing import Mapping

def rank_scoped(records: list, *, allowed_scope: str, config: dict | None = None) -> dict:
    if not isinstance(allowed_scope, str) or not allowed_scope.strip():
        raise ValueError("allowed_scope must be non-empty")
    allowed_scope = allowed_scope.strip()
    if config is not None and not isinstance(config, Mapping):
        raise ValueError("config must be mapping")
    config = copy.deepcopy(dict(config or {"signal": "relevance", "order": "desc"}))
    if config.get("signal", "relevance") != "relevance" or config.get("order", "desc") not in ("desc", "asc"):
        raise ValueError("unsupported config")
    k = config.get("k")
    if k is not None and (isinstance(k, bool) or not isinstance(k, int) or k < 0):
        raise ValueError("k invalid")
    if not isinstance(records, (list, tuple)):
        raise ValueError("records must be list")
    in_scope=[]; seen=set()
    for r in records:
        if not isinstance(r, Mapping): continue
        scope=r.get("scope")
        if not isinstance(scope,str) or scope.strip()!=allowed_scope or r.get("hidden") is True: continue
        rid=r.get("id")
        if not isinstance(rid,str) or not rid.strip() or rid.strip() in seen: continue
        seen.add(rid.strip())
        rel=r.get("relevance",0)
        if isinstance(rel,bool) or not isinstance(rel,(int,float)):
            continue
        try: rel=float(rel)
        except OverflowError: continue
        if not math.isfinite(rel): continue
        in_scope.append({"id":rid.strip(),"relevance":rel,"scope":allowed_scope})
    reverse=config.get("order","desc")=="desc"
    ordered=sorted(in_scope, key=lambda r: r["id"])
    ordered=sorted(ordered, key=lambda r: r["relevance"], reverse=reverse)
    if k is not None: ordered=ordered[:k]
    return {"status":"ranked","scope":allowed_scope,"config":config,"provenance":"scope_filtered_before_ranking","considered":len(in_scope),"excluded":len(records)-len(in_scope),"ordering":ordered}
