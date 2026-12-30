"""UTP-110 probe. Run from IntelX/."""
import sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name)
from intelx.agents.prompt_budget import build_synthesis_prompt, synthesis_receipt
r = build_synthesis_prompt([{"text": "alpha", "source": "src-a"}],
                           configured_limit=100, required_citation="src-a")
check("short accepted provenance linked",
      r["status"] == "accepted" and r["supported_claims_linked"])
r = build_synthesis_prompt([{"text": "x" * 500, "source": "src-a"}],
                           configured_limit=100)
check("oversized typed limited", r["status"] == "limited" and r["prompt"] is None)
r = build_synthesis_prompt([{"text": "alpha", "source": "src-a"}],
                           configured_limit=None)
check("unknown limit typed limited", r["reason"] == "unknown_or_invalid_limit")
ok = build_synthesis_prompt([{"text": "alpha", "source": "src-a"}],
                            configured_limit=100)
check("failed synthesis typed",
      synthesis_receipt(ok, synthesis_ok=False)["status"] == "synthesis_failed")
check("surrogate refused",
      build_synthesis_prompt([{"text": "a\ud800", "source": "src-a"}],
                             configured_limit=100)["status"] == "limited")
check("url userinfo refused",
      build_synthesis_prompt(
          [{"text": "alpha", "source": "https://user:pass@example.com/x"}],
          configured_limit=200)["status"] == "limited")
check("huge limit refused",
      build_synthesis_prompt([{"text": "alpha", "source": "src-a"}],
                             configured_limit=10**400)["status"] == "limited")
check("forged receipt refused",
      synthesis_receipt({"status": "accepted", "provenance": ["fake"],
                         "supported_claims_linked": True},
                        synthesis_ok=True)["status"] == "limited")
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
