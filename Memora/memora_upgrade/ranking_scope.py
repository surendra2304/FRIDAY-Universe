"""Measure ranking quality without admitting out-of-scope records (UTP-128)."""
from __future__ import annotations
import copy, math, unicodedata
from typing import Mapping

MAX_K = 10000
_CONFIG_KEYS = {"signal", "order", "k"}


def _clean(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > 512:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


def rank_scoped(records: list, *, allowed_scope: str, config: dict | None = None) -> dict:
    allowed_scope = _clean(allowed_scope)
    if allowed_scope is None:
        raise ValueError("allowed_scope must be non-empty")
    if config is not None and not isinstance(config, Mapping):
        raise ValueError("config must be mapping")
    try:
        raw_config = dict(config) if config is not None else {}
    except Exception:
        raise ValueError("config must be mapping") from None
    if set(raw_config) - _CONFIG_KEYS:
        raise ValueError("unsupported config")
    config = copy.deepcopy(raw_config or {"signal": "relevance", "order": "desc"})
    if config.get("signal", "relevance") != "relevance" or config.get("order", "desc") not in ("desc", "asc"):
        raise ValueError("unsupported config")
    k = config.get("k")
    if k is not None and (isinstance(k, bool) or not isinstance(k, int) or not 0 <= k <= MAX_K):
        raise ValueError("k invalid")
    if not isinstance(records, (list, tuple)):
        raise ValueError("records must be list")
    candidates = {}
    duplicates = set()
    for r in records:
        if not isinstance(r, Mapping):
            continue
        try:
            record = dict(r.items())
        except (KeyboardInterrupt, SystemExit, GeneratorExit):
            raise
        except BaseException:
            continue
        scope = _clean(record.get("scope"))
        if scope != allowed_scope:
            continue
        hidden = record.get("hidden", False)
        if not isinstance(hidden, bool) or hidden:
            continue
        rid = _clean(record.get("id"))
        if rid is None:
            continue
        if "relevance" not in record:
            continue
        rel = record["relevance"]
        if isinstance(rel, bool) or not isinstance(rel, (int, float)):
            continue
        try:
            rel = float(rel)
        except OverflowError:
            continue
        if not math.isfinite(rel):
            continue
        if rid in candidates or rid in duplicates:
            duplicates.add(rid)
            candidates.pop(rid, None)
            continue
        candidates[rid] = {"id": rid, "relevance": rel, "scope": allowed_scope}
    in_scope = list(candidates.values())
    reverse = config.get("order", "desc") == "desc"
    ordered = sorted(in_scope, key=lambda r: r["id"])
    ordered = sorted(ordered, key=lambda r: r["relevance"], reverse=reverse)
    if k is not None:
        ordered = ordered[:k]
    return {"status": "ranked", "scope": allowed_scope, "config": config,
            "provenance": "scope_filtered_before_ranking",
            "considered": len(in_scope),
            "excluded": len(records) - len(in_scope),
            "ordering": ordered}
