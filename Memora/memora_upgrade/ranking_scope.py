"""Measure ranking quality without admitting out-of-scope records (UTP-128).

Gap this closes: ranking could run over all records and only filter
afterwards, letting a hidden high-relevance item into the ordering,
and orderings carried no configuration/provenance.

Here scope filtering happens before ranking; hidden/out-of-scope
records are never included however high their signal; each ordering
records actual configuration and provenance. Synthetic fixture only.
"""

from __future__ import annotations


def rank_scoped(records: list, *, allowed_scope: str,
                config: dict | None = None) -> dict:
    config = dict(config or {"signal": "relevance", "order": "desc"})
    in_scope = [r for r in records
                if r.get("scope") == allowed_scope
                and not r.get("hidden")]
    ordered = sorted(in_scope,
                     key=lambda r: (-float(r.get("relevance", 0)),
                                    str(r.get("id"))))
    return {
        "status": "ranked",
        "scope": allowed_scope,
        "config": config,
        "provenance": "scope_filtered_before_ranking",
        "considered": len(in_scope),
        "excluded": len(records) - len(in_scope),
        "ordering": [{"id": r["id"], "relevance": r.get("relevance"),
                      "scope": r["scope"]} for r in ordered],
    }
