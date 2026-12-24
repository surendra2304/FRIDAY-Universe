"""Template responses must obey their context-class freshness limits."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.inference_runtime import response_cache
from app.inference_runtime.response_cache import (
    CachePolicy, ContextClass, SafeResponseCache, TemplateSpec,
)


@pytest.mark.parametrize(
    "context_class,class_ttl,template_ttl,elapsed,expected_exact,expected_template",
    [
        (ContextClass.CONTEXTUAL, 5.0, 30.0, 6.0, False, False),
        (ContextClass.CONTEXTUAL, 0.0, 30.0, 0.0, False, False),
        (ContextClass.PUBLIC, 5.0, 30.0, 6.0, False, False),
        (ContextClass.PUBLIC, 0.0, 30.0, 0.0, False, False),
        (ContextClass.CONTEXTUAL, 30.0, 5.0, 6.0, True, False),
        (ContextClass.CONTEXTUAL, 30.0, 0.0, 0.0, True, False),
        (ContextClass.CONTEXTUAL, 5.0, 30.0, 4.0, True, True),
    ],
)
def test_template_hit_never_outlives_context_class(
    monkeypatch, context_class, class_ttl, template_ttl, elapsed, expected_exact, expected_template,
):
    now = [100.0]
    monkeypatch.setattr(response_cache, "time", SimpleNamespace(monotonic=lambda: now[0]))
    cache = SafeResponseCache(CachePolicy(
        public_ttl_seconds=class_ttl,
        contextual_ttl_seconds=class_ttl,
        template_ttl_seconds=template_ttl,
    ))
    cache.register_template(TemplateSpec(
        template_id="fixture", invariant_slots=frozenset({"request_id"}),
    ))
    common = {
        "namespace": "synthetic",
        "context_class": context_class,
        "context_fingerprint": cache.context_fingerprint({"fixture": True}),
    }
    cache.store(
        **common, payload={"request_id": "r1"}, value={"text": "synthetic"},
        template_id="fixture", template_slots={"request_id": "r1", "scope": "x"},
    )

    now[0] += elapsed
    exact = cache.lookup(**common, payload={"request_id": "r1"})
    template = cache.lookup(
        **common, payload={"request_id": "r2"},
        template_id="fixture", template_slots={"request_id": "r2", "scope": "x"},
    )
    assert exact.hit is expected_exact
    assert template.hit is expected_template
    if template.hit:
        assert template.match_kind == "template"
        assert template.value == {"text": "synthetic"}
