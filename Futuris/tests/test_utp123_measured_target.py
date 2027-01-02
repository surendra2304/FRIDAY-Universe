"""UTP-123: measured target provenance, no invented metadata."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from futuris.services.measured_target import MeasuredTargetRegistry


def test_valid_preserves_source_cadence_units_coverage():
    reg = MeasuredTargetRegistry()
    result = reg.register(target_id="t1", source="fixture-feed",
                          cadence="daily", units="count/day",
                          coverage="2026-12-01..2026-12-07",
                          observations=[3, 4, 5])
    assert result["status"] == "registered" and result["measured"] is True
    fetched = reg.request("t1")
    assert fetched["source"] == "fixture-feed"
    assert fetched["cadence"] == "daily"
    assert fetched["units"] == "count/day"
    assert fetched["coverage"] == "2026-12-01..2026-12-07"
    assert fetched["observations"] == [3, 4, 5]


def test_incomplete_metadata_rejected_not_measured():
    reg = MeasuredTargetRegistry()
    for kwargs in ({"cadence": "daily", "units": "x", "coverage": "y"},
                   {"source": "s", "cadence": "daily", "coverage": "y"},
                   {"source": "s", "units": "x", "coverage": "y"},
                   {"source": "s", "cadence": "daily", "units": "x"}):
        result = reg.register(target_id="bad", observations=[1], **kwargs)
        assert result["status"] == "rejected_incomplete_metadata"
        assert result["measured"] is False and result["abstained"] is True
        assert result["missing"]
    assert reg.request("bad")["status"] == "unavailable"


def test_unavailable_not_generated_as_real():
    reg = MeasuredTargetRegistry()
    result = reg.request("missing")
    assert result["status"] == "unavailable"
    assert result["measured"] is False
    assert result["observations"] == []


def test_m16_zero_observations_not_measured():
    reg = MeasuredTargetRegistry()
    for obs in ([], None):
        result = reg.register(target_id="t0", source="fixture-feed",
                              cadence="daily", units="count",
                              coverage="2026-12", observations=obs)
        assert result["measured"] is False
        assert result["status"] != "registered"


def test_m16_provenance_validated_and_target_bounded():
    reg = MeasuredTargetRegistry()
    result = reg.register(target_id="t1", source="SECRET-TOKEN-VALUE-123456",
                          cadence="daily", units="count",
                          coverage="2026-12", observations=[1])
    assert result["measured"] is False
    result = reg.register(target_id="x" * 1000000, source="fixture-feed",
                          cadence="daily", units="count",
                          coverage="2026-12", observations=[1])
    assert result["measured"] is False
    assert result["target_id"] is None


def test_m16_negative_observation_rejected():
    reg = MeasuredTargetRegistry()
    result = reg.register(target_id="t2", source="fixture-feed",
                          cadence="daily", units="count",
                          coverage="2026-12", observations=[-1])
    assert result["measured"] is False


def test_m16_padded_target_rejected():
    reg = MeasuredTargetRegistry()
    result = reg.register(target_id=" t1 ", source="fixture-feed",
                          cadence="daily", units="count",
                          coverage="global", observations=[1.0])
    assert result["status"] == "rejected_incomplete_metadata"
    assert result["measured"] is False


def test_m16_missing_source_never_measured():
    reg = MeasuredTargetRegistry()
    result = reg.register(target_id="t9", cadence="daily", units="count",
                          coverage="2026-12", observations=[1])
    assert result["measured"] is False
