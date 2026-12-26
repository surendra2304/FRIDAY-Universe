"""UTP-172: controlled mixed-load routing rehearsal (offline, synthetic).

A frozen profile of 12 requests in three capability classes is issued
through the real :class:`HardenedGateway` with concurrency capped at
three, local fake endpoints, deterministic service delays and a
1-second fixture deadline. One route is delayed past the deadline and
one response is a schema mismatch. Every request ID must end with
exactly one terminal outcome; per-class totals reconcile against the
known expected counts from the profile.

This is a bounded local rehearsal only. It makes no Wave 5 or
production capacity claim, contacts no provider, and spends nothing.
"""
from __future__ import annotations

import asyncio
import math
import time
import unicodedata
from dataclasses import dataclass

from .config import RuntimeConfig
from .contracts import Capability, CompletionRequest, CompletionResult, Message, ProviderEndpoint
from .errors import SchemaViolation
from .gateway import HardenedGateway

DEADLINE_SECONDS = 1.0
CONCURRENCY_CAP = 3
CLASSES = ("chat", "json", "tools")
EXPECTED_PER_CLASS = 4


@dataclass(frozen=True)
class ProfileEntry:
    request_id: str
    capability_class: str
    delay_seconds: float
    fault: str | None = None  # None | "deadline" | "schema_mismatch"


# Frozen profile: four requests per class. tools-4 is delayed past the
# 1-second fixture deadline; json-4 returns a schema mismatch.
PROFILE: tuple[ProfileEntry, ...] = tuple(
    ProfileEntry(
        request_id=f"utp172-{cls}-{i}",
        capability_class=cls,
        delay_seconds=1.2 if (cls, i) == ("tools", 4) else 0.01 * i,
        fault=(
            "deadline" if (cls, i) == ("tools", 4)
            else "schema_mismatch" if (cls, i) == ("json", 4)
            else None
        ),
    )
    for cls in CLASSES
    for i in range(1, EXPECTED_PER_CLASS + 1)
)

_CAPABILITY = {
    "chat": Capability.CHAT,
    "json": Capability.JSON,
    "tools": Capability.TOOLS,
}


MAX_DELAY_SECONDS = 10.0
MAX_REQUEST_ID_LENGTH = 128
_ALLOWED_FAULTS = (None, "deadline", "schema_mismatch")
_EXPECTED_FAILURES = {"chat": {}, "json": {"schema_mismatch": 1},
                      "tools": {"deadline_exceeded": 1}}


class _ProfileTooLarge(Exception):
    """Internal sentinel: profile exceeded the bounded entry count."""


def _materialize(profile) -> tuple[ProfileEntry, ...]:
    if isinstance(profile, (str, bytes, set, frozenset, dict)) \
            or profile is None:
        raise ValueError("profile must be an ordered iterable of ProfileEntry")
    try:
        items_list = []
        for item in profile:
            items_list.append(item)
            if len(items_list) > EXPECTED_PER_CLASS * len(CLASSES):
                raise _ProfileTooLarge
        items = tuple(items_list)
    except _ProfileTooLarge:
        raise ValueError("profile must contain exactly 12 requests") from None
    except (KeyboardInterrupt, SystemExit, GeneratorExit):
        raise
    except BaseException:
        # Caller-raised errors (including ValueError with secret text)
        # become a typed error without echoing the original message.
        raise ValueError("profile must be an iterable of ProfileEntry") from None
    if not all(type(e) is ProfileEntry for e in items):
        raise ValueError("profile entries must be ProfileEntry")
    return items


def validate_profile(profile=PROFILE) -> tuple[ProfileEntry, ...]:
    items = _materialize(profile)
    ids = []
    for e in items:
        rid = e.request_id
        if (type(rid) is not str or not rid.strip() or rid != rid.strip()
                or len(rid) > MAX_REQUEST_ID_LENGTH
                or unicodedata.normalize("NFKC", rid) != rid
                or rid.casefold() != rid
                or any(unicodedata.category(c).startswith("C") or c.isspace() for c in rid)):
            raise ValueError("request id must be a bounded normalized string")
        try:
            rid.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("request id must be encodable") from None
        ids.append(rid)
        if type(e.capability_class) is not str or e.capability_class not in CLASSES:
            raise ValueError("unknown capability class")
        if not (e.fault is None or type(e.fault) is str) or e.fault not in _ALLOWED_FAULTS:
            raise ValueError("unknown fault")
        delay = e.delay_seconds
        if type(delay) not in (int, float):
            raise ValueError("delay_seconds must be finite within [0, 10]")
        if type(delay) is int:
            if not 0 <= delay <= int(MAX_DELAY_SECONDS):
                raise ValueError("delay_seconds must be finite within [0, 10]")
        elif not math.isfinite(delay) or not 0 <= delay <= MAX_DELAY_SECONDS:
            raise ValueError("delay_seconds must be finite within [0, 10]")
    for e in items:
        if e.fault == "deadline" and not (e.capability_class == "tools" and e.delay_seconds >= DEADLINE_SECONDS + 0.1):
            raise ValueError("deadline fault must bind to a tools entry past deadline")
        if e.fault == "schema_mismatch" and not (
                e.capability_class == "json" and e.delay_seconds <= DEADLINE_SECONDS - 0.1):
            raise ValueError("schema fault must bind to a json entry within deadline")
        if e.fault is None and e.delay_seconds > DEADLINE_SECONDS - 0.1:
            raise ValueError("delay past deadline requires deadline fault")
    if sum(1 for e in items if e.fault == "deadline") != 1:
        raise ValueError("exactly one deadline fault required")
    if sum(1 for e in items if e.fault == "schema_mismatch") != 1:
        raise ValueError("exactly one schema fault required")
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate request id in rehearsal profile")
    for cls in CLASSES:
        count = sum(1 for e in items if e.capability_class == cls)
        if count != EXPECTED_PER_CLASS:
            raise ValueError("class request count mismatch")
    if len(items) != EXPECTED_PER_CLASS * len(CLASSES):
        raise ValueError("profile must contain exactly 12 requests")
    return items


class _FakeTransport:
    """Local fake endpoint transport; records attempts and in-flight peak."""

    def __init__(self, entries: dict[str, ProfileEntry]) -> None:
        self.entries = entries
        self.attempts: dict[str, dict] = {}
        self.in_flight = 0
        self.max_in_flight = 0

    async def complete(self, request, endpoint, api_key):
        entry = self.entries[request.request_id]
        self.attempts.setdefault(
            request.request_id,
            {"provider": endpoint.provider, "model": endpoint.model, "calls": 0},
        )["calls"] += 1
        self.in_flight += 1
        self.max_in_flight = max(self.max_in_flight, self.in_flight)
        try:
            await asyncio.sleep(entry.delay_seconds if isinstance(entry.delay_seconds,(int,float)) and not isinstance(entry.delay_seconds,bool) and math.isfinite(float(entry.delay_seconds)) and entry.delay_seconds>=0 else 0)
        finally:
            self.in_flight -= 1
        if entry.fault == "schema_mismatch":
            text = "not-json"
        elif entry.capability_class == "json":
            text = '{"ok": true}'
        else:
            text = f"synthetic {entry.capability_class} answer"
        return CompletionResult(
            text=text,
            provider=endpoint.provider,
            model=endpoint.model,
            latency_seconds=entry.delay_seconds,
            total_tokens=2,
            cost_usd=0.0,
        )

    async def health(self) -> bool:
        return True


def build_gateway(profile=PROFILE):
    profile = validate_profile(profile)
    gateway = HardenedGateway(
        RuntimeConfig(max_retries=0, request_timeout_seconds=DEADLINE_SECONDS, default_budget_usd=10.0)
    )
    transport = _FakeTransport({e.request_id: e for e in profile})
    for cls in CLASSES:
        gateway.register(
            ProviderEndpoint(
                provider=f"fake-{cls}",
                model=f"fake-{cls}-model",
                capabilities=frozenset({_CAPABILITY[cls]}),
            ),
            transport,
        )
    return gateway, transport


def _request(entry: ProfileEntry) -> CompletionRequest:
    return CompletionRequest(
        model="auto",
        messages=(Message(role="user", content=f"synthetic {entry.request_id}"),),
        timeout_seconds=DEADLINE_SECONDS,
        capabilities=frozenset({_CAPABILITY[entry.capability_class]}),
        response_schema=(
            {"type": "object", "required": ["ok"]}
            if entry.capability_class == "json"
            else None
        ),
        tenant_id="utp172-fixture",
        request_id=entry.request_id,
        cacheable=False,
    )


async def run_rehearsal(profile=PROFILE) -> dict:
    profile = validate_profile(profile)
    gateway, transport = build_gateway(profile)
    semaphore = asyncio.Semaphore(CONCURRENCY_CAP)
    outcomes: dict[str, dict] = {}

    def record(entry: ProfileEntry, outcome: dict) -> None:
        if entry.request_id in outcomes:
            raise RuntimeError(f"duplicate terminal outcome for {entry.request_id}")
        outcomes[entry.request_id] = outcome

    async def run_one(entry: ProfileEntry) -> None:
        async with semaphore:
            started = time.perf_counter()
            try:
                result = await gateway.complete(_request(entry))
            except SchemaViolation:
                status, failure = "failure", "schema_mismatch"
                provider = model = None
            except (asyncio.TimeoutError, TimeoutError):
                status, failure = "failure", "deadline_exceeded"
                provider = model = None
            except Exception as exc:  # typed, never silently complete
                status, failure = "failure", f"gateway_error:{type(exc).__name__}"
                provider = model = None
            else:
                status, failure = "success", None
                provider, model = result.provider, result.model
            attempt = transport.attempts.get(entry.request_id, {})
            record(entry, {
                "request_id": entry.request_id,
                "capability_class": entry.capability_class,
                "status": status,
                "failure": failure,
                "provider": provider or attempt.get("provider"),
                "model": model or attempt.get("model"),
                "attempts": attempt.get("calls", 0),
                "latency_seconds": round(time.perf_counter() - started, 4),
            })

    await asyncio.gather(*(run_one(e) for e in profile))

    ordered = [outcomes[e.request_id] for e in profile if e.request_id in outcomes]
    per_class = {}
    for cls in CLASSES:
        rows = [o for o in ordered if o["capability_class"] == cls]
        per_class[cls] = {
            "expected": EXPECTED_PER_CLASS,
            "accounted": len(rows),
            "success": sum(1 for o in rows if o["status"] == "success"),
            "failure": sum(1 for o in rows if o["status"] == "failure"),
        }
    totals = {
        "expected": len(profile),
        "accounted": len(ordered),
        "success": sum(1 for o in ordered if o["status"] == "success"),
        "failure": sum(1 for o in ordered if o["status"] == "failure"),
    }
    reconciled = (
        totals["accounted"] == totals["expected"]
        and totals["success"] + totals["failure"] == totals["expected"]
        and all(
            c["accounted"] == c["expected"] and c["success"] + c["failure"] == c["expected"]
            for c in per_class.values()
        )
        and all(o["attempts"] == 1 for o in ordered)
        and transport.max_in_flight <= CONCURRENCY_CAP
        and all(
            o["failure"] == {"deadline": "deadline_exceeded",
                              "schema_mismatch": "schema_mismatch"}.get(
                                  next(e.fault for e in profile
                                       if e.request_id == o["request_id"]))
            for o in ordered
        )
        and all(
            {kind: sum(1 for o in ordered
                       if o["capability_class"] == cls and o["failure"] == kind)
             for kind in _EXPECTED_FAILURES[cls]} == _EXPECTED_FAILURES[cls]
            and all(o["failure"] in _EXPECTED_FAILURES[cls]
                    for o in ordered
                    if o["capability_class"] == cls and o["status"] == "failure")
            for cls in CLASSES
        )
    )
    return {
        "fixture": True,
        "production_capacity_claim": False,
        "wave5_claim": False,
        "deadline_seconds": DEADLINE_SECONDS,
        "concurrency_cap": CONCURRENCY_CAP,
        "max_in_flight": transport.max_in_flight,
        "outcomes": ordered,
        "per_class": per_class,
        "totals": totals,
        "reconciled": reconciled,
    }
