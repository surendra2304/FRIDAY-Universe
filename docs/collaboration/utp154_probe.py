"""UTP-154 probe: preview provenance repair without changing records.

Run from repo root: python3 docs/collaboration/utp154_probe.py
Exits non-zero if any check fails.
"""

import copy
import hashlib
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "provenance_preview", ROOT / "Memora/core/security/provenance_preview.py"
)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
preview = module.preview_provenance_repair


def record(fixture_id="a", **overrides):
    base = {
        "id": fixture_id,
        "content": "alpha",
        "content_hash": hashlib.sha256(b"alpha").hexdigest(),
        "provenance": {"hmac_signature": "sig"},
    }
    base.update(overrides)
    return base


checks = []


def check(name, condition):
    checks.append((name, bool(condition)))


check("verified is none", preview([record()], verifier=lambda r: True).fixtures[0].action == "none")
check("stale is resign_candidate", preview([record()], verifier=lambda r: False, signing_key_available=True).fixtures[0].action == "resign_candidate")
check("unsigned investigated", preview([record(provenance={"hmac_signature": None})], verifier=lambda r: True).fixtures[0].action == "investigate_unsigned")
check("tamper suspect", preview([record(content_hash="junk")], verifier=lambda r: True).fixtures[0].action == "investigate_tamper_suspect")
check("non-string content cannot_determine", preview([record(content=123, content_hash="junk")], verifier=lambda r: True).fixtures[0].action == "cannot_determine")
check("missing content+hash cannot_determine", preview([{k: v for k, v in record().items() if k not in ("content", "content_hash")}], verifier=lambda r: True).fixtures[0].action == "cannot_determine")
check("generator materialised", preview((r for r in [record()]), verifier=lambda r: True).fixtures[0].action == "none")
check("bare string container malformed", preview("abc", verifier=lambda r: True).fixtures[0].action == "investigate_malformed_record")
check("dict container malformed", preview(record(), verifier=lambda r: True).fixtures[0].action == "investigate_malformed_record")
check("signing key strict True", "signing key for repair" in preview([record()], verifier=lambda r: False, signing_key_available="false").missing_prerequisites)
rec = record()
snapshot = copy.deepcopy(rec)
preview([rec], verifier=lambda r: r.__setitem__("content", "MUT") or True)
check("mutating verifier cannot change caller", rec == snapshot)
check("surrogate signature unsigned", preview([record(provenance={"hmac_signature": "sig\ud800"})], verifier=lambda r: True).fixtures[0].action == "investigate_unsigned")
check("duplicate ids ambiguous", preview([record("a"), record(" a ")], verifier=lambda r: False).fixtures[0].action == "investigate_duplicate_id")

failed = [name for name, ok in checks if not ok]
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
print(f"{len(checks) - len(failed)}/{len(checks)}")
sys.exit(1 if failed else 0)
