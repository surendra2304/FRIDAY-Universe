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


def _valid(reg, target_id="t1", **over):
    kw = dict(source="fixture-feed", cadence="daily", units="count/day",
              coverage="2026-12-01..2026-12-07", observations=[3, 4, 5])
    kw.update(over)
    return reg.register(target_id=target_id, **kw)


def test_x3_hostile_observations_subclass_refused_not_iterated():
    class Hostile(list):
        def __iter__(self):
            raise RuntimeError("caller-text-marker")
    reg = MeasuredTargetRegistry()
    result = _valid(reg, observations=Hostile([1, 2]))
    assert result["measured"] is False
    assert "caller-text-marker" not in repr(result)
    assert reg.request("t1")["status"] == "unavailable"


def test_x3_observations_bounded():
    reg = MeasuredTargetRegistry()
    assert _valid(reg, observations=[1] * 10001)["measured"] is False
    assert _valid(reg, observations=[1] * 10000)["status"] == "registered"


def test_x3_case_variant_is_duplicate_and_resolves():
    reg = MeasuredTargetRegistry()
    assert _valid(reg, target_id="TargetA")["status"] == "registered"
    assert _valid(reg, target_id="targeta")["status"] == "rejected_duplicate"
    assert reg.request("TARGETA")["status"] == "ok"


def test_x3_credential_shaped_values_refused_never_echoed():
    reg = MeasuredTargetRegistry()
    for over in ({"units": "api-key-value-123"}, {"coverage": "secret-window"},
                 {"source": "token-feed"}):
        result = _valid(reg, **over)
        assert result["measured"] is False
        assert "api-key-value-123" not in repr(result)
        assert "secret-window" not in repr(result)
    result = _valid(reg, target_id="auth-token-123")
    assert result["measured"] is False and result["target_id"] is None
    assert "auth-token-123" not in repr(result)
    assert reg.request("auth-token-123")["target_id"] is None


def test_x3_traversal_source_refused():
    reg = MeasuredTargetRegistry()
    for src in ("feed/../etc", "feed/./x", "feed//x"):
        assert _valid(reg, source=src)["measured"] is False
    assert _valid(reg, source="feed/daily")["status"] == "registered"


def test_m16_separator_percent_credential_refused_benign_labels():
    for bad in ("s.e.c.r.e.t-1", "s/e/c/r/e/t-1", "s:e:c:r:e:t-1", "%73ecret-1"):
        reg = MeasuredTargetRegistry()
        result = _valid(reg, target_id=bad)
        assert result["measured"] is False and bad not in repr(result)
    reg = MeasuredTargetRegistry()
    assert _valid(reg, units="s.e.c.r.e.t-value")["measured"] is False
    assert _valid(reg, coverage="%73ecret-window")["measured"] is False
    assert _valid(reg, source="s.e.c.r.e.t-feed")["measured"] is False
    for good in ("secretary-1", "token-1", "password-1", "auth-1"):
        reg = MeasuredTargetRegistry()
        assert _valid(reg, target_id=good)["status"] == "registered"
    reg = MeasuredTargetRegistry()
    assert _valid(reg, units="secretary-count")["status"] == "registered"


def test_muse11_residual_variants_shadow():
    def reg(r, tid):
        return r.register(target_id=tid, source="src-1", cadence="daily", units="count", coverage="global", observations=[1])
    for bad in ("akia123", "aiza123", "sk-ab1", "xoxb.123"):
        out = reg(MeasuredTargetRegistry(), bad)
        assert out["status"] != "registered" and bad not in str(out)
    assert reg(MeasuredTargetRegistry(), "secretary-1")["status"] == "registered"
    r = MeasuredTargetRegistry()
    assert reg(r, "target-1")["status"] == "registered"
    assert reg(r, "target_1")["status"] == "rejected_duplicate"
