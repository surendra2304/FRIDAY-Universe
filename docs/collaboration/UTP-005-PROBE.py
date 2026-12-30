"""UTP-005 probe: measured vs abstained forecast."""
import sys
sys.path.insert(0, "Futuris")
from futuris.upgrade.forecast_availability import (
    api_view, dashboard_view, forecast, risk_signal)

measured = {"values": [10.0, 12.0, 14.0], "source": "fixture-feed",
            "observed_at": "2026-12-24T10:00:00Z"}
synthetic = {"values": [999.0], "source": "synthetic",
             "observed_at": "2026-12-24T10:00:00Z"}
checks = []
r = forecast(target="demo-index", horizon="1d", units="points",
             measured_series=measured, synthetic_series=synthetic)
checks.append(("measured value + provenance",
               r["status"] == "measured" and r["value"] == 12.0))
checks.append(("api/dashboard agree",
               all(api_view(r)[f] == dashboard_view(r)[f]
                   for f in ("target", "horizon", "units", "provenance"))))
r2 = forecast(target="demo-index", horizon="1d", units="points",
              measured_series=None, synthetic_series=synthetic)
checks.append(("missing measured -> abstention, no synthetic number",
               r2["status"] == "abstained_missing_measured_data"
               and r2["value"] is None and "999" not in str(r2)))
checks.append(("abstention not numeric risk signal",
               risk_signal(r2) == {"kind": "abstain", "value": None}))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
