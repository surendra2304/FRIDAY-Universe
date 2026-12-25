"""Exact Inference response-cache fixture, no app, provider or database imports."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

# This production module has only standard-library dependencies. Import its
# exact source without booting the package gateway or app infrastructure.
SOURCE = Path(__file__).resolve().parents[1] / "app" / "inference_runtime" / "response_cache.py"
spec = importlib.util.spec_from_file_location("inference_live_response_cache_fixture", SOURCE)
assert spec is not None and spec.loader is not None
cache_module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = cache_module
spec.loader.exec_module(cache_module)
CachePolicy = cache_module.CachePolicy
ContextClass = cache_module.ContextClass
SafeResponseCache = cache_module.SafeResponseCache
TemplateSpec = cache_module.TemplateSpec


class LiveTemplateExpiryReview(unittest.TestCase):
    def setUp(self):
        self.now = [100.0]
        self.clock = patch.object(cache_module, "time", SimpleNamespace(monotonic=lambda: self.now[0]))
        self.clock.start()
        self.addCleanup(self.clock.stop)

    def _cache(self, policy=None):
        cache = SafeResponseCache(policy)
        cache.register_template(TemplateSpec("fixture", invariant_slots=frozenset({"request_id"})))
        return cache

    def _context(self, cache, label="scope-a", cls=ContextClass.CONTEXTUAL, ns="namespace-a", principal=None):
        return {
            "namespace": ns,
            "context_class": cls,
            "context_fingerprint": cache.context_fingerprint({"fixture_scope": label}, principal),
        }

    def _store(self, cache, common, *, principal=None, stochastic=False):
        return cache.store(
            **common, payload={"request_id":"r1"}, value={"text":"synthetic-response"},
            principal_id=principal, stochastic=stochastic,
            template_id="fixture", template_slots={"request_id":"r1","semantic_slot":"x"},
        )

    def _exact(self, cache, common):
        return cache.lookup(**common, payload={"request_id":"r1"})

    def _template(self, cache, common, *, slot="x", stochastic=False):
        return cache.lookup(
            **common, payload={"request_id":"r2"}, template_id="fixture",
            template_slots={"request_id":"r2","semantic_slot":slot}, stochastic=stochastic,
        )

    def test_live_default_contextual_expiry_boundary(self):
        cache = self._cache()
        common = self._context(cache)
        self._store(cache, common)
        self.now[0] += 299.0
        self.assertTrue(self._exact(cache, common).hit)
        self.assertTrue(self._template(cache, common).hit)
        self.now[0] += 1.0
        self.assertFalse(self._exact(cache, common).hit)
        # On the exact live preimage, a template match persists until 900s.
        self.assertFalse(self._template(cache, common).hit, "LIVE_CONTEXTUAL_TEMPLATE_OUTLIVES_CLASS")

    def test_template_never_extends_class_and_zero_ttl_disables_storage(self):
        cases = [
            (ContextClass.PUBLIC, 5.0, 30.0, 5.0, False, False),
            (ContextClass.CONTEXTUAL, 5.0, 30.0, 5.0, False, False),
            (ContextClass.PUBLIC, 0.0, 30.0, 0.0, False, False),
            (ContextClass.CONTEXTUAL, 0.0, 30.0, 0.0, False, False),
            (ContextClass.CONTEXTUAL, 30.0, 5.0, 5.0, True, False),
            (ContextClass.CONTEXTUAL, 30.0, 0.0, 0.0, True, False),
            (ContextClass.PUBLIC, 5.0, 30.0, 4.0, True, True),
            (ContextClass.CONTEXTUAL, 5.0, 30.0, 4.0, True, True),
        ]
        for cls, class_ttl, template_ttl, elapsed, exact, template in cases:
            with self.subTest(cls=cls.value, class_ttl=class_ttl, template_ttl=template_ttl, elapsed=elapsed):
                self.now[0] = 100.0
                cache = self._cache(CachePolicy(
                    public_ttl_seconds=class_ttl, contextual_ttl_seconds=class_ttl,
                    template_ttl_seconds=template_ttl,
                ))
                common = self._context(cache, cls=cls)
                self._store(cache, common)
                self.now[0] += elapsed
                self.assertIs(self._exact(cache, common).hit, exact)
                matched = self._template(cache, common)
                self.assertIs(matched.hit, template)
                if template:
                    self.assertEqual(matched.match_kind, "template")
                    self.assertEqual(matched.value, {"text":"synthetic-response"})

    def test_context_namespace_and_semantic_slot_never_cross(self):
        cache = self._cache()
        context = self._context(cache)
        self._store(cache, context)
        self.assertTrue(self._template(cache, context).hit)
        self.assertFalse(self._template(cache, self._context(cache,label="scope-b")).hit)
        self.assertFalse(self._exact(cache, self._context(cache,label="scope-b")).hit)
        self.assertFalse(self._template(cache, self._context(cache,ns="namespace-b")).hit)
        self.assertFalse(self._exact(cache, self._context(cache,ns="namespace-b")).hit)
        self.assertFalse(self._template(cache, context, slot="different").hit)
        cache.invalidate_namespace(context["namespace"])
        self.assertFalse(self._exact(cache, context).hit)
        self.assertFalse(self._template(cache, context).hit)

    def test_personalised_default_disabled_and_opt_in_still_exact_principal_only(self):
        default = self._cache()
        context = self._context(default, cls=ContextClass.PERSONALISED, principal="fixture-owner-a")
        self.assertFalse(default.policy.allow_personalised_storage)
        self.assertEqual(self._store(default, context, principal="fixture-owner-a"), "bypass:personalised_storage_disabled")
        self.assertEqual(self._exact(default, context).reason, "bypass:personalised_storage_disabled")
        self.assertFalse(self._template(default, context).hit)

        cache = self._cache(CachePolicy(allow_personalised_storage=True, personalised_ttl_seconds=60.0,
                                        template_ttl_seconds=900.0))
        own = self._context(cache,cls=ContextClass.PERSONALISED,principal="fixture-owner-a")
        other = self._context(cache,cls=ContextClass.PERSONALISED,principal="fixture-owner-b")
        self.assertEqual(self._store(cache, own), "bypass:personalised_without_principal")
        self._store(cache, own, principal="fixture-owner-a")
        self.assertTrue(self._exact(cache, own).hit)
        self.assertFalse(self._template(cache, own).hit)
        self.assertFalse(self._exact(cache, other).hit)
        self.assertFalse(self._template(cache, other).hit)
        self.now[0] += 59.0
        self.assertTrue(self._exact(cache, own).hit)
        self.now[0] += 1.0
        self.assertFalse(self._exact(cache, own).hit)
        self.assertFalse(self._template(cache, own).hit)

    def test_stochastic_cap_and_template_bypass_unchanged(self):
        cache = self._cache(CachePolicy(contextual_ttl_seconds=30.0,
                                        template_ttl_seconds=900.0,
                                        stochastic_ttl_cap_seconds=3.0))
        common = self._context(cache)
        self._store(cache, common, stochastic=True)
        self.assertTrue(self._exact(cache, common).hit)
        self.assertFalse(self._template(cache, common, stochastic=True).hit)
        self.assertFalse(self._template(cache, common).hit)
        self.now[0] += 3.0
        self.assertFalse(self._exact(cache, common).hit)


if __name__ == "__main__":
    unittest.main()
