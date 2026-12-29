"""UTP-071 probe: shadow variants, retry, flush max_age."""
import sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "IntelX")
from intelx.upgrade.alert_digest import AlertDigestRouter

NOW = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)
checks = []
r = AlertDigestRouter()
out = r.process({"event_id": "s_e_c_r_e_t-1", "title": "T",
                 "link": "https://example.test/a", "observed_at": NOW}, now=NOW)
checks.append(("separator shadow refused, not echoed",
               out["action"] == "skipped" and out["event_id"] is None))
out = r.process({"event_id": "token-1", "title": "Routine",
                 "link": "https://example.test/a", "observed_at": NOW}, now=NOW)
checks.append(("benign token-1 queued", out["action"] == "queued_for_digest"))
bad = {"event_id": "r9", "title": "T", "link": "javascript:alert(1)",
       "observed_at": NOW}
r.process(bad, now=NOW)
out = r.process(dict(bad, link="https://example.test/r9"), now=NOW)
checks.append(("corrected retry delivered", out["action"] == "queued_for_digest"))
checks.append(("flush at T+30d sends nothing stale",
               r.flush_digest(now=NOW + timedelta(days=30)) is None
               and r.digests == []))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
