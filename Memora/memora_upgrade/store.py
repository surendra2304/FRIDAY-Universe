from __future__ import annotations
from dataclasses import dataclass
import contextlib
import copy
import fcntl
import math
import os
import re
import threading
import unicodedata

from datetime import datetime
from urllib.parse import unquote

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

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,}|github_pat_[A-Za-z0-9_]{8,}"
    r"|AKIA[A-Z0-9]{12,}|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\."
    r"|-----BEGIN")
_MAX_TEXT = 65536
_MAX_TAGS = 64
_MAX_TAG = 128
_MAX_ID = 256
_MAX_METADATA_BYTES = 65536
_HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u03b1": "a",
    "\u03b5": "e", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
    "\u03ba": "k", "\u03bd": "v", "\u03c7": "x",
})

def _fold(value):
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(3):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = unicodedata.normalize("NFKC", decoded)
    folded = "".join(
        c for c in unicodedata.normalize("NFD", folded)
        if unicodedata.category(c)[0] != "M"
        and unicodedata.category(c) != "Cf")
    return folded.translate(_HOMOGLYPHS).lower()

def _credential_shaped(value):
    """Token-boundary credential screen. Benign label+number ids
    (token-1, password-1, api-key-1) and substring look-alikes
    (secretary-1, tokenizer-1, task-1) pass; marker tokens, bare
    key/auth/pwd, assignments, known key prefixes (incl. xoxb-),
    split-letter shadows (s_e_c_r_e_t), homoglyph/combining/
    percent-encoded variants, and long token-like opaque ids refuse."""
    if not any(c.isalnum() for c in value):
        return True
    folded = _fold(value)
    if re.fullmatch(r"(token|password|api[-_ ]?key)[-_]\d+", folded):
        return False
    if re.fullmatch(
            r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
            folded):
        return False  # Memora memory/event ids are UUIDs by design
    squashed = re.sub(r"[^a-z0-9]", "", folded)
    if len(folded) >= 36 and len(squashed) >= 32 \
            and re.fullmatch(r"[a-z0-9._-]+", folded) \
            and any(c.isdigit() for c in squashed) \
            and any(c.isalpha() for c in squashed):
        return True
    if re.search(
            r"(api[_\- ]?key|access[_\- ]?token|auth[_\- ]?token|"
            r"client[_\- ]?secret|private[_\- ]?key|signing[_\- ]?key|"
            r"secret|password|passwd|credential|credentials|token|auth)"
            r"\s*[:=]", folded):
        return True
    if re.search(
            r"(?<![a-z0-9])(sk[-_][a-z0-9_-]{4,}|ghp_[a-z0-9]{8,}|"
            r"gho_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}|"
            r"xox[baprs]-[a-z0-9-]{8,}|akia[0-9a-z]{16}|"
            r"aiza[a-z0-9_-]{10,}|ya29\.[a-z0-9_-]{8,}|"
            r"glpat-[a-z0-9_-]{8,}|hf_[a-z0-9]{16,}|"
            r"-----begin|eyj[a-z0-9_-]{8,}\.[a-z0-9_-]{8,}\.)",
            folded):
        return True
    if re.search(r"(?<![a-z0-9])(bearer|basic)\s+\S+", folded):
        return True
    tokens = [t for t in re.split(r"[^a-z0-9]+", folded) if t]
    markers = {"secret", "secrets", "password", "passwd", "credential",
               "credentials", "apikey", "token", "bearer",
               "key", "auth", "pwd",
               # Compact compounds are single tokens: privateKey folds
               # to privatekey and must refuse like "private key".
               "privatekey", "accesstoken", "authtoken", "clientsecret",
               "signingkey", "sessiontoken", "refreshtoken", "secretkey",
               # Plural spellings refuse like the singular (TP13 #5032).
               "passwords", "apikeys", "tokens",
               "privatekeys", "accesstokens", "authtokens",
               "clientsecrets", "signingkeys", "sessiontokens",
               "refreshtokens", "secretkeys"}
    if any(t in markers for t in tokens):
        return True
    if any(re.fullmatch(
            r"(secret|secrets|password|passwords|passwd|credential|credentials|apikey|apikeys|token|tokens|key|auth|pwd|privatekey|privatekeys|accesstoken|accesstokens|authtoken|authtokens|clientsecret|clientsecrets|signingkey|signingkeys|sessiontoken|sessiontokens|refreshtoken|refreshtokens|secretkey|secretkeys)"
            r"[0-9]+", t) for t in tokens):
        return True
    pairs = list(zip(tokens, tokens[1:]))
    if any(pair in (("api", "key"), ("access", "token"),
                    ("auth", "token"), ("client", "secret"),
                    ("private", "key"), ("signing", "key"),
                    ("session", "token"), ("refresh", "token"),
                    ("api", "keys"), ("access", "tokens"),
                    ("auth", "tokens"), ("client", "secrets"),
                    ("private", "keys"), ("signing", "keys"),
                    ("session", "tokens"), ("refresh", "tokens"))
           for pair in pairs):
        return True
    singles = "".join(t for t in tokens if len(t) == 1)
    if len(singles) >= 5 and len(singles) * 2 >= len("".join(tokens)) \
            and any(m in singles for m in
                    ("secret", "secrets", "password", "passwords",
                     "credential", "credentials", "apikey", "apikeys",
                     "token", "tokens", "privatekey", "privatekeys",
                     "accesstoken", "accesstokens", "authtoken",
                     "clientsecret", "signingkey", "signingkeys",
                     "sessiontoken", "refreshtoken", "secretkey")):
        return True
    return False

def _clean_id(value):
    return (type(value) is str and 0 < len(value) <= _MAX_ID
            and value.strip() == value
            and any(unicodedata.category(ch)[0] in "LN" for ch in value)
            and not any(unicodedata.category(ch).startswith("C") for ch in value)
            and not _credential_shaped(value))

def _secret_free(value, depth=0):
    """Recursive metadata/payload screen: credential-named keys and
    secret-shaped string values never persist verbatim."""
    if depth > 8:
        return False
    if type(value) is str:
        return not _credential_shaped(value) if value.strip() else True
    if type(value) is list:
        return all(_secret_free(v, depth + 1) for v in value)
    if type(value) is dict:
        for k, v in value.items():
            # Keys get the same folded/credential screen as values:
            # auth, "api key", api.key, s.e.c.r.e.t and secret1 keys
            # refuse, while benign secretary/tokenizer-style keys and
            # label+number keys (token-1) keep working.
            if type(k) is not str or _credential_shaped(k):
                return False
            if not _secret_free(v, depth + 1):
                return False
        return True
    return True

def _num01(value):
    if type(value) is int:
        return 0 <= value <= 1
    return type(value) is float and math.isfinite(value) and 0.0 <= value <= 1.0

def _json_safe(value, depth=0):
    if depth > 8:
        return False
    if value is None or type(value) in (bool, str):
        return type(value) is not str or len(value) <= _MAX_TEXT
    if type(value) is int:
        return abs(value) <= 10**18
    if type(value) is float:
        return math.isfinite(value)
    if type(value) is tuple:
        return False  # JSON reload would silently turn it into a list
    if type(value) is list:
        return len(value) <= 1000 and all(_json_safe(v, depth + 1) for v in value)
    if type(value) is dict:
        return (len(value) <= 256 and all(type(k) is str and len(k) <= 256
                and _json_safe(v, depth + 1) for k, v in value.items()))
    return False

def _validate_item(memory):
    if not isinstance(memory, MemoryItem):
        raise StorageUnavailableError("memory item invalid")
    if not all(_clean_id(v) for v in (memory.id, memory.tenant_id, memory.owner_agent_id)):
        raise StorageUnavailableError("memory identity invalid")
    if type(memory.kind) is not MemoryKind or type(memory.lifecycle) is not Lifecycle:
        raise StorageUnavailableError("memory kind/lifecycle invalid")
    if type(memory.text) is not str or not memory.text.strip() or len(memory.text) > _MAX_TEXT:
        raise StorageUnavailableError("memory text invalid")
    try:
        memory.text.encode("utf-8")
    except Exception:
        raise StorageUnavailableError("memory text invalid") from None
    if not all(_num01(v) for v in (memory.confidence, memory.importance,
                                   memory.provenance.authority)):
        raise StorageUnavailableError("memory numeric field invalid")
    if type(memory.version) is not int or not 1 <= memory.version <= 10**9:
        raise StorageUnavailableError("memory version invalid")
    for field in (memory.tags, memory.entities):
        if type(field) not in (tuple, list) or len(field) > _MAX_TAGS or any(
                type(x) is not str or not x.strip() or len(x) > _MAX_TAG
                or _credential_shaped(x) for x in field):
            raise StorageUnavailableError("memory tags/entities invalid")
    scope = memory.scope
    if not isinstance(scope, MemoryScope) or scope.tenant_id != memory.tenant_id \
            or not _clean_id(scope.tenant_id) \
            or type(scope.visibility) is not ScopeKind or any(
                v is not None and not _clean_id(v) for v in
                (scope.agent_id, scope.session_id, scope.project_id, scope.team_id)):
        raise StorageUnavailableError("memory scope invalid")
    if type(memory.metadata) is not dict or not _json_safe(memory.metadata) \
            or not _secret_free(memory.metadata):
        raise StorageUnavailableError("memory metadata invalid")
    try:
        import json as _json
        if len(_json.dumps(memory.metadata).encode("utf-8")) > _MAX_METADATA_BYTES:
            raise StorageUnavailableError("memory metadata invalid")
    except StorageUnavailableError:
        raise
    except Exception:
        raise StorageUnavailableError("memory metadata invalid") from None
    # Datetime fields must be datetimes (a string used to reach _dt and
    # raise a raw AttributeError instead of the typed failure).
    if not isinstance(memory.temporal, TemporalBounds):
        raise StorageUnavailableError("memory temporal invalid")
    for v in (memory.created_at, memory.temporal.observed_at):
        if type(v) is not datetime:
            raise StorageUnavailableError("memory datetime invalid")
    for v in (memory.last_accessed_at, memory.last_verified_at,
              memory.expires_at, memory.temporal.valid_from,
              memory.temporal.valid_until):
        if v is not None and type(v) is not datetime:
            raise StorageUnavailableError("memory datetime invalid")
    prov = memory.provenance
    if not isinstance(prov, Provenance) or type(prov.source) is not str \
            or not prov.source.strip() or len(prov.source) > _MAX_ID \
            or _credential_shaped(prov.source):
        raise StorageUnavailableError("memory provenance invalid")
    if prov.observed_at is not None and type(prov.observed_at) is not datetime:
        raise StorageUnavailableError("memory provenance invalid")
    for v in (prov.source_id, prov.author, prov.evidence_uri):
        if v is not None and not _clean_id(v):
            raise StorageUnavailableError("memory provenance invalid")
    for v in (memory.source_event_id, memory.parent_memory_id):
        if v is not None and not _clean_id(v):
            raise StorageUnavailableError("memory link id invalid")

def _validate_event(event):
    if not isinstance(event, MemoryEvent):
        raise StorageUnavailableError("memory event invalid")
    if not all(_clean_id(v) for v in (event.event_id, event.event_type,
                                      event.tenant_id, event.actor_agent_id)):
        raise StorageUnavailableError("memory event identity invalid")
    if event.memory_id is not None and not _clean_id(event.memory_id):
        raise StorageUnavailableError("memory event identity invalid")
    if type(event.timestamp_ns) is not int or not 0 <= event.timestamp_ns <= 10**19:
        raise StorageUnavailableError("memory event timestamp invalid")
    if type(event.schema_version) is not int or not 1 <= event.schema_version <= 10**6:
        raise StorageUnavailableError("memory event schema invalid")
    if type(event.payload) is not dict or not _json_safe(event.payload) \
            or not _secret_free(event.payload):
        raise StorageUnavailableError("memory event payload invalid")
    try:
        import json as _json
        if len(_json.dumps(event.payload).encode("utf-8")) > _MAX_METADATA_BYTES:
            raise StorageUnavailableError("memory event payload invalid")
    except StorageUnavailableError:
        raise
    except Exception:
        raise StorageUnavailableError("memory event payload invalid") from None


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
        "metadata": copy.deepcopy(dict(item.metadata)),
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
        metadata=copy.deepcopy(dict(data.get("metadata", {}))),
    )


def _event_to_dict(event: MemoryEvent) -> dict:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type,
        "tenant_id": event.tenant_id,
        "actor_agent_id": event.actor_agent_id,
        "memory_id": event.memory_id,
        "timestamp_ns": event.timestamp_ns,
        "payload": copy.deepcopy(dict(event.payload)),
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
        payload=copy.deepcopy(dict(data.get("payload", {}))),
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
            self._load()

    def _load(self) -> None:
        try:
            state = self._file.read(default={"memories": [], "events": []})
            if type(state) is not dict or type(state.get("memories")) is not list or type(state.get("events")) is not list:
                raise ValueError("shape")
            if len(state["memories"]) > 100000 or len(state["events"]) > 100000:
                raise ValueError("bounds")
            memories = {}; dedup = {}
            for raw in state["memories"]:
                if type(raw) is not dict:
                    raise ValueError("row")
                for field in ("tags", "entities"):
                    value = raw.get(field, [])
                    if type(value) is not list or any(type(x) is not str for x in value):
                        raise ValueError("list field")
                if type(raw.get("metadata", {})) is not dict or any(
                        type(raw.get(f)) is not dict
                        for f in ("scope", "provenance", "temporal")):
                    raise ValueError("nested field")
                item = _item_from_dict(raw)
                _validate_item(item)
                if item.id in memories or item.dedup_key() in dedup:
                    raise ValueError("duplicate")
                memories[item.id] = item
                dedup[item.dedup_key()] = item.id
            for item in memories.values():
                ghost = item.metadata.get("superseded_by_id")
                if ghost is not None and ghost not in memories:
                    raise ValueError("ghost superseded_by")
            events = []
            seen_events = set()
            for raw in state["events"]:
                if type(raw) is not dict or type(raw.get("payload", {})) is not dict:
                    raise ValueError("event row")
                event = _event_from_dict(raw)
                _validate_event(event)
                if event.event_id in seen_events:
                    raise ValueError("duplicate event")
                seen_events.add(event.event_id)
                events.append(event)
        except StorageUnavailableError:
            raise
        except Exception:
            raise StorageUnavailableError("memory store reload failed") from None
        # Commit only after the whole state validated: a failed reload
        # never partially replaces in-memory state.
        self._memories = memories
        self._dedup = dedup
        self._events = events

    def _reload_from_disk(self) -> None:
        if self._file is not None:
            self._load()

    @contextlib.contextmanager
    def _file_lock(self):
        """Inter-process lock so concurrent instances cannot lose acked writes."""
        if self._file is None:
            yield
            return
        lock_path = self._file.path + ".lock"
        directory = os.path.dirname(os.path.abspath(lock_path))
        try:
            os.makedirs(directory, exist_ok=True)
            fh = open(lock_path, "a+")
        except Exception:
            raise StorageUnavailableError("memory store unavailable") from None
        with fh:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(fh.fileno(), fcntl.LOCK_UN)

    def _persist(self, memories, events) -> None:
        if self._file is None:
            return
        state = {
            "memories": [_item_to_dict(item) for item in memories.values()],
            "events": [_event_to_dict(event) for event in events],
        }
        try:
            self._file.write(state)
        except Exception:
            raise StorageUnavailableError("memory store persist failed") from None

    def get(self, memory_id: str) -> MemoryItem | None:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            item = self._memories.get(memory_id) if type(memory_id) is str else None
            return copy.deepcopy(item) if item else None

    def put(self, memory: MemoryItem, *, allow_replace: bool = False) -> MemoryItem:
        _validate_item(memory)
        with self._lock, self._file_lock():
            self._reload_from_disk()
            ghost = memory.metadata.get("superseded_by_id")
            if ghost is not None and ghost != memory.id \
                    and ghost not in self._memories:
                raise StorageUnavailableError(
                    "superseded_by memory not found")
            existing_id = self._dedup.get(memory.dedup_key())
            if existing_id and existing_id != memory.id and not allow_replace:
                raise ValueError("duplicate memory content")
            current = self._memories.get(memory.id)
            if current and not allow_replace:
                raise ValueError("memory already exists")
            new_memories = dict(self._memories)
            if existing_id and existing_id != memory.id:
                # allow_replace dedup collision: the replaced entry is
                # removed, so acked state never holds two memories with
                # one dedup key (which bricked fresh reload).
                del new_memories[existing_id]
            new_memories[memory.id] = copy.deepcopy(memory)
            # An allow_replace dedup removal must not orphan another
            # memory's superseded_by_id: persisting that state would
            # brick every later reload at the ghost check. Refuse
            # before persist, state unchanged, nothing echoed.
            for item in new_memories.values():
                ref = item.metadata.get("superseded_by_id")
                if ref is not None and ref != item.id \
                        and ref not in new_memories:
                    raise ValueError(
                        "replacement would orphan superseded_by reference")
            self._persist(new_memories, self._events)
            self._memories = new_memories
            self._dedup = {m.dedup_key(): m.id
                           for m in new_memories.values()}
            return copy.deepcopy(memory)

    def transition(self, memory_id: str, lifecycle: Lifecycle, superseded_by_id: str | None = None) -> MemoryItem:
        if type(lifecycle) is not Lifecycle or not _clean_id(memory_id) or (superseded_by_id is not None and not _clean_id(superseded_by_id)):
            raise StorageUnavailableError("memory transition invalid")
        with self._lock, self._file_lock():
            self._reload_from_disk()
            current = self._memories.get(memory_id)
            if current is None:
                raise ValueError("memory not found")
            if superseded_by_id is not None and (
                    superseded_by_id == memory_id
                    or superseded_by_id not in self._memories):
                raise ValueError("superseded_by memory not found")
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
            self._dedup = {m.dedup_key(): m.id
                           for m in new_memories.values()}
            return copy.deepcopy(updated)

    def list_tenant(self, tenant_id: str) -> list[MemoryItem]:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            return [copy.deepcopy(x) for x in self._memories.values() if x.tenant_id == tenant_id]

    def append_event(self, event: MemoryEvent) -> None:
        _validate_event(event)
        with self._lock, self._file_lock():
            self._reload_from_disk()
            for existing in self._events:
                if existing.event_id == event.event_id:
                    if _event_to_dict(existing) == _event_to_dict(event):
                        return  # exact replay is idempotent
                    raise ValueError("duplicate event id with different content")
            new_events = [*self._events, copy.deepcopy(event)]
            self._persist(self._memories, new_events)
            self._events = new_events

    def events(self) -> list[MemoryEvent]:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            return copy.deepcopy(self._events)

    def stats(self) -> StoreStats:
        with self._lock, self._file_lock():
            self._reload_from_disk()
            return StoreStats(
                memories=len(self._memories),
                events=len(self._events),
                tenants=len({m.tenant_id for m in self._memories.values()}),
            )


