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
    if not isinstance(permitted_writers, Mapping):
        return _unknown(None, "invalid_permitted_writers")
    evidence_id = record.get("evidence_id")
    if evidence_id is None:
        evidence_id = record.get("id")
    if isinstance(evidence_id, str):
        evidence_id = evidence_id.strip()
    if evidence_id is None or evidence_id == "" or isinstance(evidence_id,bool):
        return _unknown(None, "missing_evidence_id")
    try:
        hash(evidence_id)
    except TypeError:
        return _unknown(None, "invalid_evidence_id")
    if isinstance(evidence_id, str):
        try:
            evidence_id.encode()
        except UnicodeEncodeError:
            return _unknown(None, "invalid_evidence_id")

    declared = set()
    for candidate in (record.get("declared_producer"), record.get("producer")):
        if candidate:
            if not isinstance(candidate, str):
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                declared.add(candidate.strip())
    declarations = record.get("declarations")
    if declarations is not None and not isinstance(declarations, (list, tuple)):
        return _unknown(evidence_id, "invalid_declarations")
    for extra in declarations or ():
        candidate = extra.get("producer") if isinstance(extra, Mapping) else extra
        if candidate:
            if not isinstance(candidate, str):
                return _unknown(evidence_id, "invalid_declared_producer")
            if candidate.strip():
                declared.add(candidate.strip())
    if not declared:
        return _unknown(evidence_id, "missing_declared_producer")
    if len(declared) > 1:
        return _unknown(evidence_id, "conflicting_declared_producer")
    producer = next(iter(declared))

    writer = record.get("event_writer") or record.get("writer")
    if isinstance(writer, str):
        writer = writer.strip()
    if writer and not isinstance(writer, str):
        return _unknown(evidence_id, "invalid_event_writer")
    if not writer:
        return _unknown(evidence_id, "missing_event_writer")
    permitted = permitted_writers.get(producer, ())
    if isinstance(permitted, (str, bytes)) or not isinstance(permitted, Collection):
        return _unknown(evidence_id, "invalid_permitted_writers")
    permitted_set = {entry.strip() for entry in permitted
                     if isinstance(entry, str) and entry.strip()}
    if len(permitted_set) != len(list(permitted)):
        return _unknown(evidence_id, "invalid_permitted_writers")
    if writer not in permitted_set:
        return _unknown(evidence_id, "event_writer_not_permitted")

    return {"evidence_id": evidence_id, "producer": producer,
            "status": "verified", "verified": True,
            "reason": "permitted_event_writer",
            "event_writer": writer, "payload_included": False}


def attribute_batch(records: Iterable[Mapping[str, Any]],
                    permitted_writers: Mapping[str, Collection[str]]):
    if isinstance(records, (str, bytes)) or not isinstance(records, Iterable):
        return [_unknown(None, "invalid_records")]
    records = list(records)
    producers_by_id: dict[Any, set] = {}
    for record in records:
        if not isinstance(record, Mapping):
            continue
        eid = record.get("evidence_id")
        if eid is None:
            eid = record.get("id")
        candidates = [record.get("declared_producer"), record.get("producer")]
        declarations = record.get("declarations")
        for extra in declarations if isinstance(declarations, (list, tuple)) else ():
            candidates.append(
                extra.get("producer") if isinstance(extra, Mapping) else extra)
        try:
            hash(eid)
        except TypeError:
            continue
        if isinstance(eid, str):
            eid = eid.strip()
        if eid is not None and eid != "":
            for producer in candidates:
                if isinstance(producer, str) and producer.strip():
                    producers_by_id.setdefault(eid, set()).add(producer.strip())
    results = []
    for record in records:
        if not isinstance(record, Mapping):
            results.append(_unknown(None, "invalid_record"))
            continue
        eid = record.get("evidence_id")
        if eid is None:
            eid = record.get("id")
        try:
            hash(eid)
            hashable = True
        except TypeError:
            hashable = False
        if isinstance(eid, str):
            eid = eid.strip()
        if hashable and eid is not None and eid != "" and len(producers_by_id.get(eid, ())) > 1:
            results.append(_unknown(eid, "conflicting_declared_producer"))
        else:
            results.append(attribute_evidence(record, permitted_writers))
    return results
