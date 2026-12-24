"""UTP-212: conflicting latest-timestamp values defer measured outcome."""

import os
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

os.environ.setdefault(
    "DATABASE_URL", "oracle+oracledb://dummy:dummy@localhost:1521/dummy"
)

import pandas as pd
import pytest

from futuris.core.resolution import OutcomeResolver, ResolutionNotReadyError

AS_OF = datetime(2026, 12, 20, tzinfo=UTC)
EXPIRES = AS_OF + timedelta(hours=24)
TARGET = "fixture:utp212:measured_24h"


def _forecast(target=TARGET):
    return SimpleNamespace(forecast_id=uuid4(), target=target, as_of=AS_OF, expires_at=EXPIRES,
                           evidence=[])


def _frame(rows):
    return pd.DataFrame(rows, columns=["timestamp", "series_id", "value"])


def _resolver():
    r = OutcomeResolver()
    r.register_target_value_resolution(TARGET)
    return r


LATEST = AS_OF + timedelta(hours=20)
OLDER = AS_OF + timedelta(hours=10)


@pytest.mark.parametrize("values", [(2.0, 8.0), (8.0, 2.0)])
def test_conflicting_latest_defers_either_order(values):
    rows = [(OLDER, TARGET, 5.0)] + [(LATEST, TARGET, v) for v in values]
    with pytest.raises(ResolutionNotReadyError):
        _resolver().resolve_forecast(_forecast(), _frame(rows))


def test_agreeing_duplicates_resolve_deterministically():
    rows = [(OLDER, TARGET, 5.0), (LATEST, TARGET, 7.0), (LATEST, TARGET, 7.0)]
    out = _resolver().resolve_forecast(_forecast(), _frame(rows))
    assert out.observed_value == 7.0


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), None, "junk"])
def test_invalid_latest_defers_older_valid_not_promoted(bad):
    rows = [(OLDER, TARGET, 5.0), (LATEST, TARGET, bad)]
    with pytest.raises(ResolutionNotReadyError):
        _resolver().resolve_forecast(_forecast(), _frame(rows))


def test_unregistered_target_never_enabled_by_values():
    rows = [(LATEST, "fixture:unknown", 7.0)]
    with pytest.raises(ValueError):
        _resolver().resolve_forecast(
            _forecast("fixture:unknown"), _frame(rows))


@pytest.mark.parametrize("bad", [True, "7.0"])
def test_bool_or_string_latest_defers_not_coerced(bad):
    rows = [(OLDER, TARGET, 5.0), (LATEST, TARGET, bad)]
    with pytest.raises(ResolutionNotReadyError):
        _resolver().resolve_forecast(_forecast(), _frame(rows))
