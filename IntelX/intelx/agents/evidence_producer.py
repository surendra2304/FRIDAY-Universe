"""UTP-200: attribute stored evidence to its declared producer.

Attribution is verified only when the record carries an evidence ID,
one declared producer, and an event writer permitted for that
producer. Missing or conflicting producer/writer/ID information is
``unknown`` and cannot be verified. The payload is never copied into
the attribution result.
"""

from __future__ import annotations

from typing import Any, Collection, Iterable, Mapping


def _unknown(evidence_id, reason):
    return {"evidence_id": evidence_id, "producer": "unknown",
            "status": "unknown", "verified": False, "reason": reason,
            "payload_included": False}


def attribute_evidence(record: Mapping[str, Any],
                       permitted_writers: Mapping[str, Collection[str]]):
    if not isinstance(record, Mapping):
        return _unknown(None, "invalid_record")
    evidence_id = record.get("evidence_id")
    if evidence_id is None:
        evidence_id = record.get("id")
    if isinstance(evidence_id, bool) or (isinstance(evidence_id, float) and evidence_id != evidence_id):
        return _unknown(None, "invalid_evidence_id")
    if isinstance(evidence_id, str):
        evidence_id = evidence_id.strip()
        if len(evidence_id) > 512:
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
            if not isinstance(candidate, str):
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                if len(candidate) > 512:
                    return _unknown(evidence_id, "invalid_declared_producer")
                try:
                    candidate.encode()
                except UnicodeEncodeError:
                    return _unknown(evidence_id, "invalid_declared_producer")
                declared.add(candidate.strip())
    _decls = record.get("declarations")
    if not isinstance(_decls, (list, tuple)):
        _decls = ()
    for extra in _decls[:100]:
        candidate = extra.get("producer") if isinstance(extra, dict) else extra
        if candidate:
            if not isinstance(candidate, str):
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                if len(candidate) > 512:
                    return _unknown(evidence_id, "invalid_declared_producer")
                try:
                    candidate.encode()
                except UnicodeEncodeError:
                    return _unknown(evidence_id, "invalid_declared_producer")
                declared.add(candidate.strip())
    if not declared:
        return _unknown(evidence_id, "missing_declared_producer")
    if len(declared) > 1:
        return _unknown(evidence_id, "conflicting_declared_producer")
    producer = next(iter(declared))

    writer = record.get("event_writer") or record.get("writer")
    if isinstance(writer, str):
        writer = writer.strip()
        if len(writer) > 512:
            return _unknown(evidence_id, "invalid_event_writer")
        try:
            writer.encode()
        except UnicodeEncodeError:
            return _unknown(evidence_id, "invalid_event_writer")
    if writer and not isinstance(writer, str):
        return _unknown(evidence_id, "invalid_event_writer")
    if not writer:
        return _unknown(evidence_id, "missing_event_writer")
    permitted = permitted_writers.get(producer, ()) if isinstance(permitted_writers, Mapping) else ()
    if not isinstance(permitted, (list, tuple, set, frozenset)):
        permitted = ()
    if writer not in {x.strip() for x in permitted if isinstance(x, str) and x.strip()}:
        return _unknown(evidence_id, "event_writer_not_permitted")

    return {"evidence_id": evidence_id, "producer": producer,
            "status": "verified", "verified": True,
            "reason": "permitted_event_writer",
            "event_writer": writer, "payload_included": False}


def attribute_batch(records: Iterable[Mapping[str, Any]],
                    permitted_writers: Mapping[str, Collection[str]]):
    if isinstance(records, (str, bytes, Mapping)) or records is None:
        records = [records]
    try:
        records = list(records)
    except TypeError:
        records = [records]
    records = [r if isinstance(r, Mapping) else {} for r in records]
    producers_by_id: dict[Any, set] = {}
    for record in records:
        eid = record.get("evidence_id")
        if eid is None:
            eid = record.get("id")
        candidates = [record.get("declared_producer"), record.get("producer")]
        for extra in record.get("declarations") or ():
            candidates.append(
                extra.get("producer") if isinstance(extra, Mapping) else extra)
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
