"""UTP-155 probe: unsupported finding stays unverified. Run from Sentinel/."""
import json
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from app.finding_verification import assess_finding
except ImportError:
    assess_finding = None
check("finding API exists", assess_finding is not None)
if assess_finding:
    complete = {"id": "f1", "evidence": "mock-record", "source": "fixture",
                "observed_at": "2026-12-24T00:00:00Z", "eligible": True}
    check("complete verified",
          assess_finding(complete)["status"] == "fixture_verified")
    check("incomplete unverified",
          assess_finding({"id": "f2", "eligible": True})["verified"] is False)
    check("simulated stays simulated",
          assess_finding({**complete, "simulated": True})["status"] == "simulated")
    check("date-only observed_at unverified",
          assess_finding({**complete, "observed_at": "2026-12-24"})["verified"] is False)
    out = assess_finding({**complete, "id": "f\ud800"})
    check("surrogate id unverified, not echoed, utf8-safe",
          out["verified"] is False and out["id"] is None
          and bool(json.dumps(out, ensure_ascii=False).encode("utf-8")))
    check("1M-char id unverified",
          assess_finding({**complete, "id": "x" * 1_000_000})["verified"] is False)
    check("x/y presence alone unverified",
          assess_finding({**complete, "evidence": "x", "source": "y"})["verified"] is False)
    check("secret-shaped evidence unverified",
          assess_finding({**complete, "evidence": "sk-live-1234567890abcdef"})["verified"] is False)
          assess_finding({**complete, "evidence": "***REDACTED***"})["verified"] is False)
    class EvilDict(dict):
        def get(self, key, default=None):
            raise RuntimeError("boom-secret-text")
    out = assess_finding(EvilDict(complete))
    check("hostile dict typed unverified, no echo",
          out["verified"] is False and "boom" not in str(out))
    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("strip-secret")
    out = assess_finding({**complete, "id": EvilStr("f1")})
    check("hostile str typed unverified, no echo",
          out["verified"] is False and out["id"] is None)
    check("benign token-1 verifies",
          assess_finding({**complete, "id": "token-1"})["verified"] is True)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
