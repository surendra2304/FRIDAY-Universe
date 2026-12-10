"""Run UTP-159 against a local checkout or a single pinned calendar module.

No credentials, network, exchange adapter, or orders. The two entry points
under test are the repo's actual classifier and parsed-row ingestion path.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import socket
import sys
from pathlib import Path
from unittest.mock import patch

CASES = (
    ("Gross Domestic Product", "United States", "high"),
    ("GDP Annualized", "Canada", "low"),
    ("Debt-to-GDP", "US", "low"),
    ("Current Account % of GDP", "United States", "low"),
    ("Consumer Price Index", "US", "high"),
    ("Atlanta Fed GDPNow", "United States", "high"),
)
DAY = "2026-12-01"


def network_disabled(*args, **kwargs):
    raise AssertionError("UTP-159 must remain offline")


def run(module_path: Path) -> dict:
    spec = importlib.util.spec_from_file_location("utp159_calendar_under_test", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("calendar module is not loadable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        with patch.object(socket, "socket", network_disabled), patch.object(
            socket, "create_connection", network_disabled
        ):
            spec.loader.exec_module(module)
            payload = {"data": {"rows": [
                {"eventName": name, "country": country, "time": "8:30 AM"}
                for name, country, _ in CASES
            ]}}
            parsed = module.parse_economic_events(payload, DAY)
            if len(parsed) != len(CASES):
                raise AssertionError("calendar parser dropped or added rows")
            results = []
            for item, (name, country, expected) in zip(parsed, CASES, strict=True):
                direct = module.classify_macro_impact(name, country)
                assert (item.name, item.country, item.date, item.kind) == (name, country, DAY, "macro")
                assert (direct, item.impact) == (expected, expected), (
                    name, country, direct, item.impact, expected
                )
                results.append({"name": name, "country": country, "expected": expected,
                                "classifier": direct, "parsed_row": item.impact})
    finally:
        sys.modules.pop(spec.name, None)
    raw = module_path.read_bytes()
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    return {"task": "UTP-159", "module_blob": sha, "results": results,
            "high": sum(r["classifier"] == "high" for r in results)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calendar_module", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.calendar_module), indent=2))
