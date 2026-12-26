"""UTP-200: attribute stored evidence to its declared producer.

Attribution is verified only when the record carries an evidence ID,
one declared producer, and an event writer permitted for that
producer. Missing or conflicting producer/writer/ID information is
``unknown`` and cannot be verified. The payload is never copied into
the attribution result.
"""

from __future__ import annotations

from typing import Any, Collection, Iterable, Mapping
import re, unicodedata


def _credential_shaped(v):
    if type(v) is not str: return False
    import urllib.parse
    try: v.encode("utf-8")
    except UnicodeEncodeError: return True
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","eyj")): return True
    if skeleton in ("token","secret","key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _unknown(evidence_id, reason):
    return {"evidence_id": evidence_id, "producer": "unknown",
            "status": "unknown", "verified": False, "reason": reason,
            "payload_included": False}


def attribute_evidence(record: Mapping[str, Any],
                       permitted_writers: Mapping[str, Collection[str]]):
    if type(record) is not dict:
        return _unknown(None, "invalid_record")
    evidence_id = record.get("evidence_id")
    if evidence_id is None:
        evidence_id = record.get("id")
    if type(evidence_id) not in (str, int) or isinstance(evidence_id, bool):
        return _unknown(None, "invalid_evidence_id")
    if type(evidence_id) is int and abs(evidence_id) > 10**18:
        return _unknown(None, "invalid_evidence_id")
    if type(evidence_id) is str:
        if evidence_id != evidence_id.strip():
            return _unknown(None, "invalid_evidence_id")
        if len(evidence_id) > 512 or _credential_shaped(evidence_id):
            return _unknown(None, "invalid_evidence_id")
        try:
            evidence_id.encode()
        except UnicodeEncodeError:
            return _unknown(None, "invalid_evidence_id")
    if evidence_id is None or evidence_id == "":
        return _unknown(None, "missing_evidence_id")
    try:
        hash(evidence_id)
    except TypeError:
        return _unknown(None, "invalid_evidence_id")

    declared = set()
    for candidate in (record.get("declared_producer"), record.get("producer")):
        if candidate:
            if type(candidate) is not str:
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                if candidate != candidate.strip() or len(candidate) > 512 or _credential_shaped(candidate):
                    return _unknown(evidence_id, "invalid_declared_producer")
                try:
                    candidate.encode()
                except UnicodeEncodeError:
                    return _unknown(evidence_id, "invalid_declared_producer")
                declared.add(candidate)
    _decls = record.get("declarations")
    if not isinstance(_decls, (list, tuple)):
        _decls = ()
    for extra in _decls[:100]:
        candidate = extra.get("producer") if type(extra) is dict else extra
        if candidate:
            if type(candidate) is not str:
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                if candidate != candidate.strip() or len(candidate) > 512 or _credential_shaped(candidate):
                    return _unknown(evidence_id, "invalid_declared_producer")
                try:
                    candidate.encode()
                except UnicodeEncodeError:
                    return _unknown(evidence_id, "invalid_declared_producer")
                declared.add(candidate)
    if not declared:
        return _unknown(evidence_id, "missing_declared_producer")
    if len(declared) > 1:
        return _unknown(evidence_id, "conflicting_declared_producer")
    producer = next(iter(declared))

    writer = record.get("event_writer") or record.get("writer")
    if type(writer) is str:
        if writer != writer.strip():
            return _unknown(evidence_id, "invalid_event_writer")
        if len(writer) > 512 or _credential_shaped(writer):
            return _unknown(evidence_id, "invalid_event_writer")
        try:
            writer.encode()
        except UnicodeEncodeError:
            return _unknown(evidence_id, "invalid_event_writer")
        if not writer.isascii():
            return _unknown(evidence_id, "invalid_event_writer")
    if writer and type(writer) is not str:
        return _unknown(evidence_id, "invalid_event_writer")
    if not writer:
        return _unknown(evidence_id, "missing_event_writer")
    permitted = permitted_writers.get(producer, ()) if type(permitted_writers) is dict else ()
    if not isinstance(permitted, (list, tuple, set, frozenset)):
        permitted = ()
    if writer not in {x for x in permitted if type(x) is str and x.strip() and x == x.strip() and len(x) <= 512}:
        return _unknown(evidence_id, "event_writer_not_permitted")

    return {"evidence_id": evidence_id, "producer": producer,
            "status": "verified", "verified": True,
            "reason": "permitted_event_writer",
            "event_writer": writer, "payload_included": False}


def attribute_batch(records: Iterable[Mapping[str, Any]],
                    permitted_writers: Mapping[str, Collection[str]]):
    if not isinstance(records, (list, tuple)):
        records = [records]
    records = list(records)[:1000]
    records = [r if type(r) is dict else {} for r in records]
    producers_by_id: dict[Any, set] = {}
    for record in records:
        eid = record.get("evidence_id")
        if eid is None:
            eid = record.get("id")
        candidates = [record.get("declared_producer"), record.get("producer")]
        _decls = record.get("declarations")
        if not isinstance(_decls, (list, tuple)):
            _decls = ()
        for extra in _decls[:100]:
            candidates.append(
                extra.get("producer") if type(extra) is dict else extra)
        if isinstance(eid, str):
            eid = eid.strip()
        try:
            hash(eid)
        except TypeError:
            eid = None
        if eid is not None and eid != "":
            for producer in candidates:
                if isinstance(producer, str) and producer.strip():
                    producers_by_id.setdefault(eid, set()).add(producer.strip())
    results = []
    for record in records:
        eid = record.get("evidence_id")
        if eid is None:
            eid = record.get("id")
        if isinstance(eid, str):
            eid = eid.strip()
        try:
            hash(eid)
        except TypeError:
            eid = None
        if eid is not None and eid != "" and len(producers_by_id.get(eid, ())) > 1:
            results.append(_unknown(eid, "conflicting_declared_producer"))
        else:
            results.append(attribute_evidence(record, permitted_writers))
    return results
