"""UTP-007: ship a small tool through an actual consumer path.

Offline fixture only; no deploy, no credentials. The formatter turns
a permitted source receipt into the consumer contract
``{source_url, timestamp, artifact_revision}`` and the consumer
harness invokes it exactly as a downstream consumer would. A
malformed or missing receipt fails clearly with a typed error and
never invents a source. Whitespace-only identifiers and non-finite
or huge-integer timestamps are rejected from the start.
"""

from __future__ import annotations

import math
import re, unicodedata, urllib.parse as _up
from datetime import datetime
from typing import Any
from urllib.parse import urlparse, urlunparse

ARTIFACT_REVISION = "utp007-source-receipt-formatter/1"


def _credential_shaped(v):
    if type(v) is not str: return False
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", _up.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj","token","secret","credential","akia")): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _clean(value: Any) -> str:
    return value.strip() if type(value) is str else ""


def _valid_timestamp(value: Any) -> bool:
    if type(value) not in (int, float, str):
        return False
    if type(value) in (int, float):
        try:
            return math.isfinite(float(value)) and 0 <= value <= 4102444800
        except OverflowError:
            return False
    text = value if type(value) is str else ""
    if not text:
        return False
    if "T" not in text:
        return False
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and 1970 <= parsed.year <= 2100


def format_source_receipt(receipt: Any) -> dict:
    """Format one receipt for the consumer, or fail typed."""
    if receipt is None:
        return {"status": "missing_input", "complete": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "missing_input"}
    if type(receipt) is not dict:
        return {"status": "malformed_receipt", "complete": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    raw_url = receipt.get("source_url") or receipt.get("url")
    url = raw_url if type(raw_url) is str else ""
    try:
        url.encode("utf-8")
    except UnicodeEncodeError:
        url = ""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        return {"status": "malformed_receipt", "complete": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    timestamp = receipt.get("timestamp", receipt.get("observed_at"))
    if parsed.scheme not in ("http", "https") or url != url.strip() or not hostname \
            or any(ord(ch) < 32 or ord(ch) == 127 for ch in url) \
            or any(ch.isspace() for ch in url) or len(url) > 2048 \
            or "@" in parsed.netloc \
            or parsed.query or parsed.fragment or parsed.params \
            or _credential_shaped(parsed.hostname or "") or _credential_shaped(parsed.path) \
            or len(parsed.path) > 512 \
            or not _valid_timestamp(timestamp):
        return {"status": "malformed_receipt", "complete": False,
                "source_url": None, "timestamp": None,
                "artifact_revision": ARTIFACT_REVISION,
                "error_code": "malformed_receipt"}
    if parsed.username or parsed.password:
        host = f"[{hostname}]" if ":" in hostname else hostname
        if port:
            host = f"{host}:{port}"
        url = urlunparse((parsed.scheme, host, parsed.path,
                          parsed.params, parsed.query, parsed.fragment))
    stamp = _clean(timestamp) if type(timestamp) is str else timestamp
    return {"status": "formatted", "complete": True,
            "source_url": url, "timestamp": stamp,
            "artifact_revision": ARTIFACT_REVISION,
            "error_code": None}


def consume(receipt: Any) -> dict:
    """Consumer harness: invoke the tool, return its receipt view."""
    result = format_source_receipt(receipt)
    return {"consumer_status": result["status"],
            "source_url": result["source_url"],
            "timestamp": result["timestamp"],
            "artifact_revision": result["artifact_revision"],
            "error_code": result["error_code"]}
