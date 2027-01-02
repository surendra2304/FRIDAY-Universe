from __future__ import annotations
from dataclasses import dataclass
import copy
import math
import os
import threading
from contextlib import contextmanager

from datetime import datetime

from .models import (
    Lifecycle,
    MemoryEvent,
    MemoryItem,
    MemoryKind,
    MemoryScope,
    Provenance,
    ScopeKind,
    TemporalBounds,
)
from .persistence import AtomicJsonFile


class StorageUnavailableError(RuntimeError):
    """Typed failure: durable storage could not persist or reload state.

    Raised instead of acknowledging a write that was not persisted, so a
    caller can never mistake an unstored memory for a durable one.
    """


def _dt(value):
    return value.isoformat() if value is not None else None


def _parse_dt(value):
    return datetime.fromisoformat(value) if value else None


def _item_to_dict(item: MemoryItem) -> dict:
    return {
        "id": item.id,
        "tenant_id": item.tenant_id,
        "owner_agent_id": item.owner_agent_id,
        "kind": item.kind.value,
        "text": item.text,
        "scope": {
            "tenant_id": item.scope.tenant_id,
            "agent_id": item.scope.agent_id,
            "session_id": item.scope.session_id,
            "project_id": item.scope.project_id,
            "team_id": item.scope.team_id,
            "visibility": item.scope.visibility.value,
        },
        "confidence": item.confidence,
        "importance": item.importance,
        "lifecycle": item.lifecycle.value,
        "provenance": {
            "source": item.provenance.source,
            "source_id": item.provenance.source_id,
            "observed_at": _dt(item.provenance.observed_at),
            "author": item.provenance.author,
            "authority": item.provenance.authority,
            "evidence_uri": item.provenance.evidence_uri,
        },
        "temporal": {
            "valid_from": _dt(item.temporal.valid_from),
            "valid_until": _dt(item.temporal.valid_until),
            "observed_at": _dt(item.temporal.observed_at),
        },
        "tags": list(item.tags),
        "entities": list(item.entities),
        "source_event_id": item.source_event_id,
        "parent_memory_id": item.parent_memory_id,
        "version": item.version,
        "created_at": _dt(item.created_at),
        "last_accessed_at": _dt(item.last_accessed_at),
        "last_verified_at": _dt(item.last_verified_at),
        "expires_at": _dt(item.expires_at),
        "metadata": dict(item.metadata),
    }


def _item_from_dict(data: dict) -> MemoryItem:
    scope = data["scope"]
    prov = data["provenance"]
    temporal = data["temporal"]
    return MemoryItem(
        id=data["id"],
        tenant_id=data["tenant_id"],
        owner_agent_id=data["owner_agent_id"],
        kind=MemoryKind(data["kind"]),
        text=data["text"],
        scope=MemoryScope(
            tenant_id=scope["tenant_id"],
            agent_id=scope.get("agent_id"),
            session_id=scope.get("session_id"),
            project_id=scope.get("project_id"),
            team_id=scope.get("team_id"),
            visibility=ScopeKind(scope.get("visibility", "agent")),
        ),
        confidence=data["confidence"],
        importance=data["importance"],
        lifecycle=Lifecycle(data["lifecycle"]),
        provenance=Provenance(
            source=prov["source"],
            source_id=prov.get("source_id"),
            observed_at=_parse_dt(prov.get("observed_at")),
            author=prov.get("author"),
            authority=prov.get("authority", 0.5),
            evidence_uri=prov.get("evidence_uri"),
        ),
        temporal=TemporalBounds(
            valid_from=_parse_dt(temporal.get("valid_from")),
            valid_until=_parse_dt(temporal.get("valid_until")),
            observed_at=_parse_dt(temporal.get("observed_at")),
        ),
        tags=tuple(data.get("tags", ())),
        entities=tuple(data.get("entities", ())),
        source_event_id=data.get("source_event_id"),
        parent_memory_id=data.get("parent_memory_id"),
        version=data.get("version", 1),
        created_at=_parse_dt(data.get("created_at")),
        last_accessed_at=_parse_dt(data.get("last_accessed_at")),
        last_verified_at=_parse_dt(data.get("last_verified_at")),
        expires_at=_parse_dt(data.get("expires_at")),
        metadata=dict(data.get("metadata", {})),
    )


def _event_to_dict(event: MemoryEvent) -> dict:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type,
        "tenant_id": event.tenant_id,
        "actor_agent_id": event.actor_agent_id,
        "memory_id": event.memory_id,
        "timestamp_ns": event.timestamp_ns,
        "payload": dict(event.payload),
        "schema_version": event.schema_version,
    }


def _event_from_dict(data: dict) -> MemoryEvent:
    return MemoryEvent(
        event_id=data["event_id"],
        event_type=data["event_type"],
        tenant_id=data["tenant_id"],
        actor_agent_id=data["actor_agent_id"],
        memory_id=data.get("memory_id"),
        timestamp_ns=data["timestamp_ns"],
        payload=dict(data.get("payload", {})),
        schema_version=data.get("schema_version", 1),
    )


@dataclass(frozen=True, slots=True)
class StoreStats:
    memories: int
    events: int
    tenants: int


class MemoryStore:
    """Thread-safe reference store representing the source-of-truth contract.

    With ``path`` set the store is durable: existing state is reloaded on
    construction, and every acknowledged mutation is persisted (atomic
    JSON replace + fsync) before it is committed in memory. If storage
    is unavailable the mutation raises :class:`StorageUnavailableError`
    and nothing is acknowledged or retained. Without ``path`` the store
    is purely in-memory, as before.
    """

    def __init__(self, path: str | None = None):
        if path is not None and (type(path) is not str or not path.strip()):
            raise StorageUnavailableError("memory store path invalid")
        self._memories: dict[str, MemoryItem] = {}
        self._dedup: dict[str, str] = {}
        self._events: list[MemoryEvent] = []
        self._lock = threading.RLock()
        self._file = AtomicJsonFile(path) if path else None
        if self._file is not None:
            with self._file_lock():
                self._load()

    @contextmanager
    def _file_lock(self):
        # Cross-instance/process lock: reload+persist must be atomic, or two
        # instances can both reload then persist and the second overwrite
        # loses the first acknowledged write.
        if self._file is None:
            yield
            return
        try:
            import fcntl
        except ImportError:  # non-POSIX fallback: in-process lock only
            yield
            return
        lock_path = os.path.abspath(self._file.path) + ".lock"
        try:
            os.makedirs(os.path.dirname(lock_path), exist_ok=True)
            fh = open(lock_path, "a+")
        except OSError:
            # Directory unwritable (storage outage): let _load/_persist
            # surface the typed failure instead of masking it here.
            yield
            return
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            finally:
                fh.close()

    def _load(self) -> None:
        try:
            state = self._file.read(default={"memories": [], "events": []})
        except Exception as exc:
            raise StorageUnavailableError(
                f"memory store reload failed: {exc}"
            ) from exc
        try:
            if type(state) is not dict or type(state.get("memories")) is not list or type(state.get("events")) is not list:
                raise ValueError("store state shape invalid")
            memories = {}; dedup = {}
            for raw in state["memories"]:
                if type(raw) is not dict:
                    raise ValueError("memory row invalid")
                for field in ("tags", "entities"):
                    value = raw.get(field, ())
                    if type(value) is not list or any(type(x) is not str for x in value):
                        raise ValueError("memory list field invalid")
                if type(raw.get("kind")) is not str or type(raw.get("text")) is not str:
                    raise ValueError("memory kind/text invalid")
                raw["text"].encode("utf-8")
                for field in ("confidence", "importance"):
                    if type(raw.get(field)) not in (int, float) or not math.isfinite(raw[field]):
                        raise ValueError("memory numeric field invalid")
                item = _item_from_dict(raw)
                if item.id in memories:
                    raise ValueError("duplicate memory id in store")
                key = item.dedup_key()
                if key in dedup:
                    raise ValueError("duplicate dedup key in store")
                memories[item.id] = item
                dedup[key] = item.id
            events = []
            seen_event_ids = set()
            for raw in state["events"]:
                if type(raw) is not dict:
                    raise ValueError("event row invalid")
                event = _event_from_dict(raw)
                if event.event_id in seen_event_ids:
                    raise ValueError("duplicate event id in store")
                seen_event_ids.add(event.event_id)
                events.append(event)
            self._memories = memories
            self._dedup = dedup
            self._events = events
        except Exception as exc:
            raise StorageUnavailableError(
                f"memory store reload failed: {exc}"
            ) from exc

    def _reload_from_disk(self) -> None:
        if self._file is not None:
            self._load()

    def _persist(self, memories, events) -> None:
        if self._file is None:
            return
        state = {
            "memories": [_item_to_dict(item) for item in memories.values()],
            "events": [_event_to_dict(event) for event in events],
        }
        try:
            self._file.write(state)
        except Exception as exc:
            raise StorageUnavailableError(
                f"memory store persist failed: {exc}"
            ) from exc

    def get(self, memory_id: str) -> MemoryItem | None:
        with self._lock:
            item = self._memories.get(memory_id)
            return copy.deepcopy(item) if item else None

    def put(self, memory: MemoryItem, *, allow_replace: bool = False) -> MemoryItem:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            for value in (memory.confidence, memory.importance, memory.provenance.authority):
                if type(value) not in (int, float) or not math.isfinite(value):
                    raise StorageUnavailableError("memory numeric field invalid")
            try:
                memory.text.encode("utf-8")
            except Exception:
                raise StorageUnavailableError("memory text invalid") from None
            existing_id = self._dedup.get(memory.dedup_key())
            if existing_id and existing_id != memory.id and not allow_replace:
                raise ValueError(f"duplicate memory content: {existing_id}")
            current = self._memories.get(memory.id)
            if current and not allow_replace:
                raise ValueError("memory already exists")
            new_memories = dict(self._memories)
            if existing_id and existing_id != memory.id:
                # allow_replace replaces the dedup owner, not just the key,
                # so persisted state never holds duplicate dedup keys.
                new_memories.pop(existing_id, None)
            new_memories[memory.id] = copy.deepcopy(memory)
            # Rebuild dedup from the new state: replacing a memory under a
            # new dedup key must not leave the stale key pointing at it
            # (pre-reload semantics must match post-reload semantics).
            new_dedup = {item.dedup_key(): item.id for item in new_memories.values()}
            self._persist(new_memories, self._events)
            self._memories = new_memories
            self._dedup = new_dedup
            return copy.deepcopy(memory)

    def transition(self, memory_id: str, lifecycle: Lifecycle, superseded_by_id: str | None = None) -> MemoryItem:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            current = self._memories[memory_id]
            allowed = {
                Lifecycle.CANDIDATE: {Lifecycle.ACTIVE, Lifecycle.DELETED, Lifecycle.SUPERSEDED},
                Lifecycle.ACTIVE: {Lifecycle.VERIFIED, Lifecycle.SUPERSEDED, Lifecycle.ARCHIVED, Lifecycle.DELETED},
                Lifecycle.VERIFIED: {Lifecycle.SUPERSEDED, Lifecycle.ARCHIVED, Lifecycle.DELETED},
                Lifecycle.SUPERSEDED: {Lifecycle.ARCHIVED, Lifecycle.DELETED},
                Lifecycle.ARCHIVED: {Lifecycle.ACTIVE, Lifecycle.DELETED},
                Lifecycle.DELETED: set(),
            }
            if lifecycle not in allowed[current.lifecycle]:
                raise ValueError(f"invalid lifecycle transition {current.lifecycle.value}->{lifecycle.value}")
            from dataclasses import replace
            metadata = (
                dict(current.metadata, superseded_by_id=superseded_by_id)
                if superseded_by_id else dict(current.metadata)
            )
            updated = replace(
                current,
                lifecycle=lifecycle,
                metadata=metadata,
            )
            new_memories = dict(self._memories)
            new_memories[memory_id] = updated
            self._persist(new_memories, self._events)
            self._memories = new_memories
            return copy.deepcopy(updated)

    def list_tenant(self, tenant_id: str) -> list[MemoryItem]:
        with self._lock:
            return [copy.deepcopy(x) for x in self._memories.values() if x.tenant_id == tenant_id]

    def append_event(self, event: MemoryEvent) -> None:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            if any(x.event_id == event.event_id for x in self._events):
                return
            new_events = [*self._events, event]
            self._persist(self._memories, new_events)
            self._events = new_events

    def events(self) -> list[MemoryEvent]:
        with self._lock:
            return list(self._events)

    def stats(self) -> StoreStats:
        with self._lock:
            return StoreStats(
                memories=len(self._memories),
                events=len(self._events),
                tenants=len({m.tenant_id for m in self._memories.values()}),
            )


