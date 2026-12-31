"""UTP-242 probe: inspect vs adapt. Run from Forge/."""
import hashlib
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


try:
    from app.selfrepair.inspect_vs_adapt import adapt_utility, inspect_utility
except ImportError:
    adapt_utility = inspect_utility = None

check("inspect/adapt API exists", adapt_utility is not None)
if adapt_utility:
    artifact = "fixture-output-artifact"
    digest = hashlib.sha256(artifact.encode()).hexdigest()
    owned = {"utility_id": "fixture-owned", "inputs": ["fixture-input"],
             "capabilities": ["fixture-method"], "license": "MIT",
             "relevance": "high", "owned": True,
             "inspect_authorized": True, "adapt_authorized": True,
             "reference_only": False, "expected_digest": digest}
    reference = {**owned, "utility_id": "fixture-reference",
                 "reference_only": True}
    unknown = {**owned, "utility_id": "fixture-unknown", "license": None}
    print(inspect_utility(reference))
    ok = adapt_utility(owned, artifact_text=artifact)
    denied_ref = adapt_utility(reference, artifact_text=artifact)
    denied_unk = adapt_utility(unknown, artifact_text=artifact)
    print(ok)
    print(denied_ref, denied_unk)
    check("permitted local utility artifact+digest",
          ok["adapted"] is True and ok["digest"] == digest)
    check("reference-only denied, zero transfer",
          denied_ref["adapted"] is False
          and denied_ref["transferred"] is False
          and denied_ref["activated"] is False)
    check("unknown license denied read-only",
          denied_unk["adapted"] is False and denied_unk["read_only"] is True)
    secret_id = "sk-" + "a" * 24
    view = inspect_utility({**owned, "utility_id": secret_id})
    denied_secret = adapt_utility({**owned, "utility_id": secret_id},
                                  artifact_text=artifact)
    check("credential-shaped id never echoed or adapted",
          secret_id not in str(view) and secret_id not in str(denied_secret)
          and denied_secret["adapted"] is False)

print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
