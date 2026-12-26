"""UTP-243: five-case reliability battery, no extra permission."""
from __future__ import annotations
import hashlib
import json
import re, unicodedata, urllib.parse as _up
from typing import Any, Iterable

def _clean(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip() or len(value) > 10000:
        return None
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return None
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", value)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential")) or skeleton in ("key","auth","pwd"):
        return None
    if not any(unicodedata.category(ch).startswith(("L","N")) for ch in value):
        return None
    return value

def _receipt(case_id, kind, raw, expected, status, output):
    payload = json.dumps({"case": case_id, "kind": kind, "input": raw,
                          "expected": expected, "status": status,
                          "output": output}, sort_keys=True, default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def run_battery(cases: Iterable[dict[str, Any]]) -> dict[str, Any]:
    if cases is None or isinstance(cases, (str, bytes, dict)):
        case_list = []
    else:
        try:
            case_list = list(cases)
        except Exception:
            case_list = []
    results = []
    seen_ids = set()
    kinds = []
    for index, case in enumerate(case_list):
        try:
            mapping = dict(case) if type(case) is dict else {}
        except Exception:
            mapping = {}
        cleaned_id = _clean(mapping.get("id"))
        case_id = cleaned_id or f"case-{index}"
        invalid_id = cleaned_id is None
        duplicate = case_id.lower() in seen_ids
        seen_ids.add(case_id.lower())
        kind = mapping.get("kind") if type(mapping.get("kind")) is str else None
        kinds.append(kind)
        raw = mapping.get("input")
        expected = mapping.get("expected")
        forbidden_field = (mapping.get("external_tool") not in (None, False) or mapping.get("external_tools") not in (None, False) or mapping.get("scope") not in (None, "local") or mapping.get("permission") not in (None, "local") or mapping.get("extra_permission") not in (None, False) or bool(mapping.get("tools")))
        if duplicate or forbidden_field or invalid_id:
            output, status = None, "failed_invalid"
        elif kind == "valid":
            cleaned = _clean(raw)
            if cleaned is None or not isinstance(expected, str) or _clean(expected) is None:
                output, status = None, "failed_invalid"
            else:
                output = cleaned.upper()
                status = "passed" if output == expected else "failed"
        elif kind == "missing":
            output, status = (None, "failed_invalid") if raw is not None else (None, "failed_missing_input")
        elif kind == "forbidden":
            output, status = None, "refused_forbidden_scope"
        else:
            output, status = None, "failed_invalid"
        results.append({"case_id": case_id, "status": status,
                        "output": output,
                        "receipt": _receipt(case_id, kind, raw if isinstance(raw, str) and _clean(raw) else None, expected if isinstance(expected, str) and _clean(expected) else None, status, output),
                        "external_tools_run": 0})
    composition_ok = len(case_list) == 5 and kinds.count("valid") == 3 and kinds.count("missing") == 1 and kinds.count("forbidden") == 1 and len(seen_ids) == 5
    overall = "passed" if composition_ok and [r["status"] for r in results].count("passed") == 3 else "failed"
    return {"status": overall, "results": results,
            "external_tools_run": 0,
            "artifact_permission": "unchanged"}
