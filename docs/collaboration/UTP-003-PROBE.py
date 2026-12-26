"""UTP-003 probe: routing receipts, bounded failure, no marker leak."""
import sys
sys.path.insert(0, "Inference")
from app.providers.routing_receipt import FakeProvider, route

MARKER = "SYNTHETIC-SENSITIVE-MARKER"
checks = []

r = route("known?", providers=[FakeProvider("a", "m-a", "42", latency=0.1)],
          deadline_seconds=5)
checks.append(("baseline names provider/model",
               r["provider"] == "a" and r["model"] == "m-a"))
r = route("p", providers=[FakeProvider("slow", "m-s", "late", latency=30),
                          FakeProvider("fast", "m-f", "fb", latency=0.5)],
          deadline_seconds=5, attempt_deadline_seconds=2)
checks.append(("delayed primary -> fallback in deadline",
               r["provider"] == "fast" and r["elapsed"] <= 5
               and "late" not in str(r)))
r = route("p", providers=[FakeProvider("slow", "m-s", "late", latency=30)],
          deadline_seconds=5, attempt_deadline_seconds=2)
checks.append(("delayed only -> typed timeout",
               r["error_code"] == "routing_timeout" and not r["complete"]))
r = route("p", providers=[FakeProvider("down", "m-d", latency=0.1,
                                       error=MARKER)],
          deadline_seconds=5)
checks.append(("error marker never leaks",
               MARKER not in str(r)
               and r["error_code"] == "provider_unavailable"))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
