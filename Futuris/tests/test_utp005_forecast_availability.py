"""UTP-005: measured forecast vs explicit abstention."""

from futuris.upgrade.forecast_availability import (
    api_view, dashboard_view, forecast, risk_signal)

MEASURED = {"values": [10.0, 12.0, 14.0], "source": "fixture-feed",
            "observed_at": "2026-12-24T10:00:00Z"}
SYNTHETIC = {"values": [999.0], "source": "synthetic",
             "observed_at": "2026-12-24T10:00:00Z"}


def _fc(**over):
    kw = dict(target="demo-index", horizon="1d", units="points",
              measured_series=MEASURED, synthetic_series=SYNTHETIC)
    kw.update(over)
    return forecast(**kw)


def test_measured_forecast_api_dashboard_agree():
    record = _fc()
    assert record["status"] == "measured"
    assert record["value"] == 12.0
    api, dash = api_view(record), dashboard_view(record)
    for field in ("target", "horizon", "units", "provenance"):
        assert api[field] == dash[field]
    assert dash["provenance"]["source"] == "fixture-feed"


def test_missing_measured_data_abstains_never_synthetic_number():
    for missing in (None, {}, {"values": [], "source": "s",
                               "observed_at": "t"},
                    {"values": [1.0], "source": "", "observed_at": "t"},
                    {"values": [float("nan")], "source": "s",
                     "observed_at": "t"},
                    {"values": ["12"], "source": "s", "observed_at": "t"}):
        record = _fc(measured_series=missing)
        assert record["status"] == "abstained_missing_measured_data"
        assert record["value"] is None
        assert "999" not in str(record)


def test_abstention_is_not_a_numerical_risk_signal():
    record = _fc(measured_series=None)
    signal = risk_signal(record)
    assert signal == {"kind": "abstain", "value": None}
    assert risk_signal(_fc()) == {"kind": "numeric", "value": 12.0}
    assert risk_signal(None)["kind"] == "abstain"
    assert risk_signal({"status": "measured", "value": "12"})["kind"] \
        == "abstain"


def test_blank_identity_fields_invalid():
    for over in ({"target": " "}, {"horizon": ""}, {"units": None}):
        record = _fc(**over)
        assert record["status"] == "invalid_request"
        assert record["value"] is None


def test_huge_int_measured_value_abstains_not_overflow():
    record = _fc(measured_series={"values": [10**400],
                                  "source": "fixture-feed",
                                  "observed_at": "2026-12-24T10:00:00Z"})
    assert record["status"] == "abstained_missing_measured_data"
    assert record["value"] is None
    assert risk_signal({"status": "measured",
                        "value": 10**400})["kind"] == "abstain"
