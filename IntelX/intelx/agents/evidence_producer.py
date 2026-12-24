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
    evidence_id = record.get("evidence_id") or record.get("id")
    if not evidence_id:
        return _unknown(None, "missing_evidence_id")

    declared = {p for p in (record.get("declared_producer"),
                            record.get("producer")) if p}
    for extra in record.get("declarations") or ():
        if isinstance(extra, Mapping):
            if extra.get("producer"):
                declared.add(extra["producer"])
        elif extra:
            declared.add(extra)
    if not declared:
        return _unknown(evidence_id, "missing_declared_producer")
    if len(declared) > 1:
        return _unknown(evidence_id, "conflicting_declared_producer")
    producer = next(iter(declared))

    writer = record.get("event_writer") or record.get("writer")
    if not writer:
        return _unknown(evidence_id, "missing_event_writer")
    if writer not in set(permitted_writers.get(producer, ())):
        return _unknown(evidence_id, "event_writer_not_permitted")

    return {"evidence_id": evidence_id, "producer": producer,
            "status": "verified", "verified": True,
            "reason": "permitted_event_writer",
            "event_writer": writer, "payload_included": False}


def attribute_batch(records: Iterable[Mapping[str, Any]],
                    permitted_writers: Mapping[str, Collection[str]]):
    records = list(records)
    producers_by_id: dict[Any, set] = {}
    for record in records:
        eid = record.get("evidence_id") or record.get("id")
        producer = record.get("declared_producer") or record.get("producer")
        if eid and producer:
            producers_by_id.setdefault(eid, set()).add(producer)
    results = []
    for record in records:
        eid = record.get("evidence_id") or record.get("id")
        if eid and len(producers_by_id.get(eid, ())) > 1:
            results.append(_unknown(eid, "conflicting_declared_producer"))
        else:
            results.append(attribute_evidence(record, permitted_writers))
    return results
