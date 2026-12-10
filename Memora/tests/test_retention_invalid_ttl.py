"""Policy-only retention fixtures; do not construct a store or run a sweep."""
import os
from datetime import timedelta
import unittest
from unittest.mock import patch

from core.memory.retention import retention_ttl
from storage.relational.models import MemoryType


class RetentionInvalidTTLTests(unittest.TestCase):
    def test_nonfinite_hint_cannot_expire_a_record_with_no_default_ttl(self):
        with patch.dict(os.environ, {}, clear=True):
            for invalid in (float("nan"), float("inf"), -float("inf")):
                with self.subTest(invalid=invalid):
                    self.assertIsNone(retention_ttl(
                        MemoryType.PREFERENCE, {"retention_ttl_hours": invalid},
                    ))

    def test_invalid_environment_override_preserves_normal_working_ttl(self):
        for invalid in ("nan", "inf", "-inf"):
            with self.subTest(invalid=invalid):
                with patch.dict(os.environ, {"MEMORA_RETENTION_TTL_HOURS_WORKING": invalid}, clear=True):
                    self.assertEqual(retention_ttl(MemoryType.WORKING), timedelta(days=30))

    def test_invalid_hint_still_allows_an_operator_supplied_finite_ttl(self):
        with patch.dict(os.environ, {"MEMORA_RETENTION_TTL_HOURS_WORKING": "48"}, clear=True):
            self.assertEqual(retention_ttl(MemoryType.WORKING, {"retention_ttl_hours": float("nan")}),
                             timedelta(hours=48))

    def test_finite_hint_and_existing_bounds_preserved(self):
        with patch.dict(os.environ, {"MEMORA_RETENTION_TTL_HOURS_WORKING": "48"}, clear=True):
            self.assertEqual(retention_ttl(MemoryType.WORKING, {"retention_ttl_hours": 6.5}),
                             timedelta(hours=6.5))
            self.assertEqual(retention_ttl(MemoryType.WORKING, {"retention_ttl_hours": 0}),
                             timedelta(hours=1))
