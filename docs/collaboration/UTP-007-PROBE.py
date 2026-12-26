"""UTP-007 probe: consumer path, missing and malformed input."""
import sys
sys.path.insert(0, "Forge")
from app.tools.source_receipt_formatter import consume

fixture = {"source_url": "https://example.invalid/source/1",
           "timestamp": "2026-12-24T10:00:00Z"}
checks = []
view = consume(fixture)
checks.append(("consumer returns expected url/timestamp",
               view["source_url"] == fixture["source_url"]
               and view["timestamp"] == fixture["timestamp"]))
checks.append(("artifact revision captured",
               bool(view["artifact_revision"])))
checks.append(("missing input typed",
               consume(None)["error_code"] == "missing_input"))
checks.append(("malformed never invents source",
               consume({"source_url": " ", "timestamp": 10**400})
               ["source_url"] is None))
checks.append(("userinfo rejected, credential never in output",
               consume({"source_url": "https://user:s3cret@example.invalid/x",
                        "timestamp": "2026-12-24T10:00:00Z"})["source_url"] is None))
checks.append(("credential host rejected",
               consume({"source_url": "https://token.example.com/a",
                        "timestamp": 1})["source_url"] is None))
checks.append(("padded url rejected whole",
               consume({"source_url": " https://example.invalid/a ",
                        "timestamp": 1})["source_url"] is None))
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{sum(ok for _, ok in checks)}/{len(checks)}")
sys.exit(0 if all(ok for _, ok in checks) else 1)
