"""Content-free acceptance evidence for a signed voice test.

Categories describe observed transcript characters and validated receipts only;
they do not establish spoken-language identity, audio quality, or that the
caller heard a response. Never return user text, identifiers, amounts, or URLs.
"""
from __future__ import annotations

import unicodedata


def transcript_script(value):
    if not isinstance(value, str) or not value or len(value) > 6000:
        return "unknown"
    latin = telugu = other = False
    for char in value:
        category = unicodedata.category(char)
        if not category.startswith(("L", "M")):
            continue
        cp = ord(char)
        if 0x0C00 <= cp <= 0x0C7F:
            telugu = True
        elif "LATIN" in unicodedata.name(char, ""):
            latin = True
        elif category.startswith("L"):
            other = True
    if other:
        return "other_or_mixed"
    if telugu and latin:
        return "telugu_and_latin"
    if telugu:
        return "telugu_script"
    if latin:
        return "latin_script"
    return "no_letters"


def signed_read_receipt_kind(metadata):
    """Only bounded typed receipt shapes are acceptance evidence.

    The actual typed reader already verifies peer provenance; recheck the exact
    final output envelope. Never derive a positive marker from prose/HTTP200
    alone or include any model-provided label in the returned enum.
    """
    if (type(metadata) is not dict or metadata.get("semantic_disposition") != "read"
            or metadata.get("read_only") is not True
            or metadata.get("action_authorized") is not False
            or metadata.get("plan_validated") is not True
            or metadata.get("success") is not True
            or type(metadata.get("confirmed_read_count")) is not int
            or metadata["confirmed_read_count"] != 1):
        return "read_not_confirmed"
    results = metadata.get("agent_results")
    if type(results) is not dict or len(results) != 1:
        return "read_not_confirmed"
    if set(results) == {"stratex.stored_aggregate"}:
        r = results["stratex.stored_aggregate"]
        if (type(r) is dict and r.get("confirmed") is True
                and r.get("partial_evidence") is False
                and r.get("method") == "LOCAL_READ"
                and r.get("source_receipt_verified") is True
                and r.get("request_attempted") is False
                and r.get("http_receipts") == []
                and r.get("read_endpoints") == ["stratex.sealed_receipt_slot"]
                and r.get("automatic_retry") is False):
            return "stratex_stored_aggregate_confirmed"
    if set(results) == {"memora.owner_search"}:
        r = results["memora.owner_search"]
        endpoint = "/v1/memories/owner-search"
        receipts = r.get("http_receipts") if type(r) is dict else None
        if (type(r) is dict and r.get("confirmed") is True
                and r.get("partial_evidence") is False
                and r.get("request_attempted") is True
                and r.get("read_endpoints") == [endpoint]
                and r.get("method", "GET") == "GET"
                and r.get("read_endpoint", endpoint) == endpoint
                and r.get("automatic_retry") is False
                and type(receipts) is list and len(receipts) == 1
                and type(receipts[0]) is dict
                and receipts[0].get("method") == "GET"
                and receipts[0].get("endpoint") == endpoint
                and type(receipts[0].get("http_status")) is int
                and receipts[0]["http_status"] == 200):
            return "memora_owner_search_confirmed"
    if set(results) == {"inference.catalogue"}:
        r = results["inference.catalogue"]
        receipts = r.get("http_receipts") if type(r) is dict else None
        if (type(r) is dict and r.get("confirmed") is True
                and r.get("partial_evidence") is False
                and r.get("request_attempted") is True
                and r.get("read_endpoints") == ["/v1/models"]
                and r.get("automatic_retry") is False
                and type(receipts) is list and len(receipts) == 1
                and type(receipts[0]) is dict
                and receipts[0].get("method") == "GET"
                and receipts[0].get("endpoint") == "/v1/models"
                and type(receipts[0].get("http_status")) is int
                and receipts[0]["http_status"] == 200):
            return "inference_catalogue_confirmed"
    return "read_not_confirmed"
