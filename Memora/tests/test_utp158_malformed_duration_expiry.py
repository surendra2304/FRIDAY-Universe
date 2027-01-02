"""UTP-158: malformed duration inputs never set memory expiry.

Pure policy-resolver checks with synthetic types and temporary env
overrides; no store, no sweep, no deletion. Pass condition: nonfinite
hints never schedule expiry for a durable record or crash the
resolver; a malformed setting leaves the normal TTL intact; a finite
operator override remains usable; explicit finite metadata and the
existing [1h, 1y] clamps behave unchanged.
"""
import math
import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.memory.retention import retention_expires_at, retention_ttl
from storage.relational.models import MemoryType

NOW = datetime(2026, 12, 24, 12, 0, 0, tzinfo=timezone.utc)
NONFINITE = [math.nan, math.inf, -math.inf]
NONFINITE_ENV = ["nan", "NaN", "inf", "-inf", "Infinity", "1e999", "-1e999"]


@pytest.fixture(autouse=True)
def _clean_retention_env(monkeypatch):
    for memory_type in MemoryType:
        monkeypatch.delenv(
            f"MEMORA_RETENTION_TTL_HOURS_{memory_type.value.upper()}",
            raising=False,
        )


@pytest.mark.parametrize("hint", NONFINITE)
def test_nonfinite_hint_never_expires_durable_or_crashes(hint):
    # SEMANTIC is durable (no default TTL): a malformed hint must not
    # clamp into a 1h/1y expiry, and NaN must not crash timedelta.
    assert retention_ttl(MemoryType.SEMANTIC, {"retention_ttl_hours": hint}) is None
    assert retention_expires_at(
        MemoryType.SEMANTIC, {"retention_ttl_hours": hint}, now=NOW
    ) is None


@pytest.mark.parametrize("hint", NONFINITE)
def test_nonfinite_hint_leaves_normal_ttl_intact(hint):
    # WORKING has a normal 30d TTL: malformed hint is ignored, not
    # clamped to the floor/cap.
    assert retention_ttl(
        MemoryType.WORKING, {"retention_ttl_hours": hint}
    ) == timedelta(days=30)
    assert retention_expires_at(
        MemoryType.WORKING, {"retention_ttl_hours": hint}, now=NOW
    ) == NOW + timedelta(days=30)


@pytest.mark.parametrize("raw", NONFINITE_ENV)
def test_nonfinite_env_setting_leaves_normal_ttl_intact(monkeypatch, raw):
    monkeypatch.setenv("MEMORA_RETENTION_TTL_HOURS_WORKING", raw)
    assert retention_ttl(MemoryType.WORKING) == timedelta(days=30)
    monkeypatch.setenv("MEMORA_RETENTION_TTL_HOURS_SEMANTIC", raw)
    assert retention_ttl(MemoryType.SEMANTIC) is None
    assert retention_expires_at(MemoryType.SEMANTIC, now=NOW) is None


def test_finite_operator_override_remains_usable(monkeypatch):
    monkeypatch.setenv("MEMORA_RETENTION_TTL_HOURS_WORKING", "48")
    assert retention_ttl(MemoryType.WORKING) == timedelta(hours=48)
    # A malformed metadata hint does not block the finite override.
    assert retention_ttl(
        MemoryType.WORKING, {"retention_ttl_hours": math.nan}
    ) == timedelta(hours=48)
    # Finite override on a durable type is still honoured.
    monkeypatch.setenv("MEMORA_RETENTION_TTL_HOURS_SEMANTIC", "12")
    assert retention_ttl(MemoryType.SEMANTIC) == timedelta(hours=12)


def test_explicit_finite_metadata_and_clamps_unchanged():
    # Explicit finite hint makes even a durable record expire.
    assert retention_ttl(
        MemoryType.PREFERENCE, {"retention_ttl_hours": 2}
    ) == timedelta(hours=2)
    assert retention_expires_at(
        MemoryType.PREFERENCE, {"retention_ttl_hours": 2}, now=NOW
    ) == NOW + timedelta(hours=2)
    # Existing clamps: floor 1h, cap 1y.
    assert retention_ttl(
        MemoryType.EPISODIC, {"retention_ttl_hours": 0}
    ) == timedelta(hours=1)
    assert retention_ttl(
        MemoryType.EPISODIC, {"retention_ttl_hours": -5}
    ) == timedelta(hours=1)
    assert retention_ttl(
        MemoryType.EPISODIC, {"retention_ttl_hours": 10 ** 9}
    ) == timedelta(hours=24 * 365)
    # Huge finite int clamps instead of overflowing float conversion.
    assert retention_ttl(
        MemoryType.EPISODIC, {"retention_ttl_hours": 10 ** 400}
    ) == timedelta(hours=24 * 365)
    # Bool / non-numeric hints stay ignored as before.
    assert retention_ttl(
        MemoryType.WORKING, {"retention_ttl_hours": True}
    ) == timedelta(days=30)
    assert retention_ttl(
        MemoryType.WORKING, {"retention_ttl_hours": "48"}
    ) == timedelta(days=30)


def test_m16_bool_ttl():
    from core.memory.retention import _finite_ttl_hours
    assert _finite_ttl_hours(True) is None


def test_m16_nonfinite_hint_durable_no_expiry():
    assert retention_ttl(MemoryType.SEMANTIC, {"retention_ttl_hours": math.inf}) is None


def test_m16_malformed_never_sets_expiry():
    assert retention_expires_at(MemoryType.SEMANTIC, {"retention_ttl_hours": math.nan}, now=NOW) is None
