"""FRIDAY Universe Live Fleet Client.

Provides resilient, low-latency asynchronous communication with all 9 specialist
microservices in the FRIDAY Universe:
1. Inference  (Multi-Model Consensus AI Gateway)
2. Memora     (Persistent Cloud Vector Memory Fabric)
3. Stratex    (24/7 Algorithmic Trading Platform)
4. IntelX     (Macro Intelligence & Evidence Research)
5. Futuris    (Calibrated Probabilistic Forecasting)
6. Cortex     (Autonomous Web Operations & Scraper)
7. Forge      (Autonomous Software Engineering Engine)
8. Sentinel   (Zero-Trust Cybersecurity & Threat Defense)
9. VyralX     (Video Production & Approval-Governed YouTube Distribution)

Live probes and task receipts are evidence-labelled; reachability is not treated as
agent health, and HTTP acceptance is not treated as task completion.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import httpx

from friday.core.task_envelope import ActionReceipt, TaskEnvelope, TaskResult, TaskStatus
from friday.core.resilience import AsyncCircuitBreaker, retry_with_backoff, safe_peer_call



# TASK-REL-067: REL-004 section 4 — the classifier reads the section 2.2
# contract fields first. A peer that sends a `capabilities` block is judged
# on its capability states, not on its top-level string alone; a peer with no
# capabilities block is reachability-only and is NEVER ONLINE (ONLINE is
# earned only by a contract body with all required capabilities ok).
_CONTRACT_CAPABILITY_STATES = {"ok", "degraded", "unavailable", "unknown"}


def _fmt_capability(cap: tuple[str, str, str]) -> str:
    name, state, detail = cap
    return f"{name} {state} ({detail})" if detail else f"{name} {state}"


def _contract_failings(body: dict) -> list[tuple[str, str, str]] | None:
    """Non-ok capabilities of a REL-004 section 2.2 body, or None.

    Returns None when the body carries no `capabilities` block (pre-contract
    peer). Otherwise one (name, state, detail) tuple per capability whose
    state is not "ok". A malformed capabilities block (not a dict of dicts,
    or a state outside the closed vocabulary) is treated as no contract body,
    never a crash.
    """
    capabilities = body.get("capabilities")
    if not isinstance(capabilities, dict):
        return None
    failings: list[tuple[str, str, str]] = []
    for name, cap in capabilities.items():
        if not isinstance(cap, dict):
            return None
        state = cap.get("state")
        if state not in _CONTRACT_CAPABILITY_STATES:
            return None
        if state == "ok":
            continue
        detail = cap.get("detail")
        failings.append(
            (name, state, detail if isinstance(detail, str) and detail.strip() else "")
        )
    return failings


def _classify_health_response(response: httpx.Response) -> tuple[str, str]:
    """Classify one /health response as (status, contract_note).

    status is ONLINE, REACHABLE or DEGRADED (UNREACHABLE is the caller's
    _probe_failure: no answer at all). contract_note is "" unless the answer
    must carry contract wording in AgentStatus.details:
    - contract body, all capabilities ok -> ("ONLINE", "capabilities ok");
    - contract body, a capability degraded/unavailable -> ("DEGRADED",
      "<cap> <state> (<REASON>)[; ...]");
    - contract body, a capability unknown and none worse -> ("REACHABLE",
      "capability unknown — <cap> unknown (<REASON>)"): an unknown required
      capability is never silently reported ok, and never called degraded
      either — the peer answered, its capability state is unknown;
    - no capabilities block -> ("REACHABLE", "capability unknown — pre-contract /health");
    - 401/403 -> ("REACHABLE", "capability unknown — auth required");
    - 204 -> ("REACHABLE", "capability unknown — empty health body").
    HTTP 503 with a contract body is DEGRADED, not UNREACHABLE: a 503 is an
    answer, and the body says why. The top-level `status` is trusted for
    required-ness (the agent derives it); capability states are trusted for
    naming failures — a degraded capability under an "ok" verdict is still
    DEGRADED, because the failure evidence is specific.
    """
    if response.status_code in (401, 403):
        return "REACHABLE", "capability unknown — auth required"
    if response.status_code == 204:
        return "REACHABLE", "capability unknown — empty health body"
    try:
        body = response.json()
    except (ValueError, json.JSONDecodeError):
        body = None
    if isinstance(body, dict):
        failings = _contract_failings(body)
        if failings is not None:
            top = body.get("status")
            top_str = top.strip().lower() if isinstance(top, str) else None
            hard = [c for c in failings if c[1] in {"degraded", "unavailable"}]
            unknown = [c for c in failings if c[1] == "unknown"]
            if hard:
                return "DEGRADED", "; ".join(_fmt_capability(c) for c in failings)
            if top_str is not None and top_str != "ok":
                if unknown:
                    return "DEGRADED", "; ".join(_fmt_capability(c) for c in unknown)
                return "DEGRADED", f"peer reports status={top_str} (no failing capability named)"
            if unknown:
                return (
                    "REACHABLE",
                    "capability unknown — " + "; ".join(_fmt_capability(c) for c in unknown),
                )
            if response.status_code not in (200, 201, 204):
                return "DEGRADED", f"HTTP {response.status_code} with ok capability report"
            return "ONLINE", "capabilities ok"
        for name in ("status", "health", "state"):
            value = body.get(name)
            if isinstance(value, str):
                normalized = value.strip().lower()
                if normalized in {"healthy", "ok", "online", "up", "ready"}:
                    if response.status_code not in (200, 201, 204):
                        return "DEGRADED", f"HTTP {response.status_code} with {name}={normalized}"
                    return "REACHABLE", "capability unknown — pre-contract /health"
                if normalized in {"unhealthy", "degraded", "down", "error", "unavailable", "critical"}:
                    return "DEGRADED", f"peer reports {name}={normalized}"
            elif value is True:
                if response.status_code not in (200, 201, 204):
                    return "DEGRADED", f"HTTP {response.status_code} with {name}=true"
                return "REACHABLE", "capability unknown — pre-contract /health"
            elif value is False:
                return "DEGRADED", f"peer reports {name}=false"
    if response.status_code not in (200, 201, 204):
        return "DEGRADED", ""
    return "REACHABLE", "capability unknown — pre-contract /health"


def _ok_details(status: str, contract_note: str, latency_ms: int, caveat: str) -> str:
    """Details for an ONLINE/REACHABLE probe answer.

    Contract peers say what was actually verified ("capabilities ok");
    pre-contract peers are labelled capability-unknown. The per-probe caveat
    (what was NOT checked) is kept — it is still true.
    """
    if contract_note:
        return f"{contract_note} ({latency_ms}ms). {caveat}"
    return f"{status}: HTTP health response received ({latency_ms}ms). {caveat}"


def _degraded_details(name: str, contract_note: str, fallback: str) -> str:
    """Details for a DEGRADED probe answer.

    A contract body names the failing capability and its reason code
    ("Stratex DEGRADED: trading_capable unavailable
    (STALE_STRATEGY_EVALUATION)"); anything else keeps the probe's own HTTP
    wording.
    """
    if contract_note:
        return f"{name} DEGRADED: {contract_note}"
    return fallback


@dataclass
class AgentStatus:
    id: str
    name: str
    role: str
    icon: str
    status: str  # ONLINE, REACHABLE, DEGRADED, UNREACHABLE, or OFFLINE
    latency_ms: int
    endpoint: str
    details: str
    last_checked: str


def _error_text(exc: BaseException) -> str:
    """Render an exception for an honest error reply.

    TASK-REL-007: httpx timeout exceptions (ReadTimeout / ConnectTimeout /
    PoolTimeout) have an EMPTY str(), so replies rendered as
    "Error connecting to Sentinel: " with no reason at all — observed live
    2026-11-14 for Sentinel and Futuris. An honest error must carry its
    reason: always include the exception type, plus its message when it
    has one.
    """
    text = str(exc).strip()
    return f"{type(exc).__name__}: {text}" if text else type(exc).__name__



# WEB FLEET-PANEL FIX: connect-level failures are the only probe failures
# that prove a peer UNREACHABLE. httpx raises ConnectError when nothing
# accepts the connection (refused / DNS) and ConnectTimeout when the
# connect itself times out; in httpx 0.28 ConnectTimeout subclasses
# TimeoutException, NOT ConnectError, so both must be named. Every other
# timeout (Read / Write / Pool) means the probe simply got no answer
# inside its budget — on the swap-loaded 956MB host that is usually
# FRIDAY's own event-loop stall (peers answer in <=0.25s when curled
# directly, TASK-REL-023), so it is DEGRADED, never proof of a dead peer.
_PROBE_CONNECT_FAILURES = (httpx.ConnectError, httpx.ConnectTimeout)


def _probe_failure(exc: BaseException) -> tuple[str, str]:
    """Classify a probe exception as (status, reason) for an honest panel.

    Timeout-class failures are DEGRADED with "probe timed out"; the reason
    always carries the exception type via _error_text() because httpx
    timeout exceptions have an empty str() (TASK-REL-007).
    """
    if isinstance(exc, _PROBE_CONNECT_FAILURES):
        return "UNREACHABLE", _error_text(exc)
    if isinstance(exc, httpx.TimeoutException):
        return "DEGRADED", f"probe timed out ({_error_text(exc)})"
    return "DEGRADED", f"probe failed ({_error_text(exc)})"


# Deployed layout (TASK-VAL-006, verified live 2026-11-22; TASK-P15-04 F1 fix,
# 2026-11-30): S1 = 10.0.0.121 (inference, memora, forge) + loopback Sentinel
# and Cortex (127.0.0.1:8009); server 6 = 32.236.185.237 (intelx :8005,
# futuris :8004) — IntelX/Futuris moved off S2 (10.0.0.120, nothing listens
# there); Stratex on AWS U1 via the S1 SSH tunnel on 127.0.0.1:18003 (its S1
# unit is masked by design); VyralX on AWS 16.176.9.247:8010. The pre-VAL-006
# map pointed Stratex at 10.0.0.121:8003 and VyralX at 10.0.0.120:8010 —
# nothing listens there, so /api/agents/status reported both UNREACHABLE
# while they were alive (VAL-005 finding F1).
# NOTE: the deployed FRIDAY .env overrides STRATEX_URL / SENTINEL_URL /
# VYRALX_URL — the .env values must match this map too (deploy step in
# TASK-VAL-006 doc), or env wins over the map and the false-down returns.
CANONICAL_INTERNAL_MESH_URLS: dict[str, str] = {
    "inference": "http://10.0.0.121:8001",
    "memora": "http://10.0.0.121:8002",
    "stratex": "http://127.0.0.1:18003",
    "futuris": "http://32.236.185.237:8004",
    "intelx": "http://32.236.185.237:8005",
    "forge": "http://10.0.0.121:8006",
    "sentinel": "http://127.0.0.1:8008",
    "cortex": "http://127.0.0.1:8009",
    "vyralx": "http://16.176.9.247:8010",
}

# TASK-REL-007D: overall deadline for one fleet probe sweep (seconds).
# TASK-REL-023: default 10 -> 20s. Round 3 (2026-11-14) flapping forensics:
# the peers' /health endpoints answer in <=0.25s when curled directly from
# Server 1 (15 samples each), but FRIDAY's in-process probes intermittently
# took 3.6s (Cortex) and 5.0s (Sentinel) — the delay is FRIDAY's own
# event-loop stalls on the 956MB swap-loaded host, not peer slowness.
# Budgets must distinguish "peer dead" from "FRIDAY was busy": per-probe
# budgets below rise to 8s (10s for the Server-2 pair Forge/Sentinel path
# lengths, 2.5s/5s for Futuris local/public), and the sweep deadline must
# exceed the largest per-probe budget.
try:
    FLEET_PROBE_DEADLINE_SECONDS = float(os.getenv("FRIDAY_FLEET_PROBE_DEADLINE_SECONDS", "20"))
except (TypeError, ValueError):
    FLEET_PROBE_DEADLINE_SECONDS = 20.0


# TASK-VYR-002: generic chat delegations to VyralX (FleetDispatchTool sends
# action="execute" / capability="vyralx.task" with the owner's words in the
# payload) used to be BLOCKED sight-unseen, because "execute" is not one of
# VyralX's allowlisted task types — no HTTP call was ever made, while the
# typed vyralx_* tools worked. The translation below maps the free-text task
# onto the capability it actually asks for. Capabilities whose inputs cannot
# be honestly inferred from free text (render/publish/project/voiceover need
# ids and rights confirmations) stay blocked — with the specific reason, not
# a blanket refusal.
# TASK-FRD-011: the Stratex task-dispatch budget. Measured on production
# (FRD-005 re-run 20261116-103839): a Stratex "status" execute normally
# completes in 0.01–2 s, but took ~14 s when two executes ran concurrently
# in Stratex's process alongside its own analysis cycle — while this
# dispatch allowed only 10 s, so the caller's stratex_portfolio tool
# (budget 45 s) and the voice brain bridge (60 s) never saw the answer
# and every loaded delegation returned the honest-timeout text instead.
# 30 s covers the measured worst case with >2x headroom while staying
# inside both budgets above it. Do not lower it back under the measured
# worst case without new measurements.
STRATEX_TASK_TIMEOUT_S = 30.0

_VYRALX_STRUCTURED_ONLY = (
    ("publish", "publish.request",
     "publishing needs a completed render, verified rights confirmations and your explicit approval inside VyralX"),
    ("upload", "publish.request",
     "uploading is a publish action: it needs a completed render, verified rights confirmations and your explicit approval inside VyralX"),
    ("render the video", "render.create",
     "rendering needs the numeric asset_id of a rights-verified asset, which free text cannot supply"),
    ("render my video", "render.create",
     "rendering needs the numeric asset_id of a rights-verified asset, which free text cannot supply"),
    ("render job", "render.create",
     "rendering needs the numeric asset_id of a rights-verified asset, which free text cannot supply"),
    ("add voiceover", "content.voiceover",
     "a voiceover needs the numeric content_pack_id of an existing content pack, which free text cannot supply"),
    ("voiceover for pack", "content.voiceover",
     "a voiceover needs the numeric content_pack_id of an existing content pack, which free text cannot supply"),
    ("voiceover for content", "content.voiceover",
     "a voiceover needs the numeric content_pack_id of an existing content pack, which free text cannot supply"),
    ("create a project", "project.create",
     "creating a video project needs the explicit Pexels license confirmation (confirm_pexels_license), which must not be inferred from chat wording"),
    ("new video project", "project.create",
     "creating a video project needs the explicit Pexels license confirmation (confirm_pexels_license), which must not be inferred from chat wording"),
    ("start a project", "project.create",
     "creating a video project needs the explicit Pexels license confirmation (confirm_pexels_license), which must not be inferred from chat wording"),
)


def _translate_vyralx_generic_task(task_text: str) -> tuple[str, dict[str, Any]] | tuple[None, str]:
    """Translate a free-text VyralX task into (task_type, input).

    Returns (None, reason) when the named capability cannot be honestly
    built from free text; the caller BLOCKs with that specific reason.
    """
    text = (task_text or "").strip()
    low = text.lower()
    for keyword, task_type, reason in _VYRALX_STRUCTURED_ONLY:
        if keyword in low:
            return None, (
                f"VyralX {task_type} cannot be assigned from a free-text chat task: {reason}. "
                "No task was submitted."
            )
    if len(text) < 3:
        return None, (
            "The task text is too short to brief VyralX with (its content brief needs at least 3 characters). "
            "No task was submitted."
        )
    discover_verbs = ("discover", "find", "search", "look for", "trending", "stock footage", "b-roll")
    if any(verb in low for verb in discover_verbs):
        if "pexels" in low or "stock" in low:
            return "discover.pexels", {"query": text[:200]}
        if "youtube" in low or "trending" in low or "viral" in low:
            return "discover.youtube", {"query": text[:200]}
    # The default generic VyralX assignment is a content brief: VyralX
    # generates a real content pack (hook, script, scene plan, titles) for
    # the topic via its content.generate capability.
    return "content.generate", {"topic": text[:500]}


class FleetClient:
    """Unified client for live communication with all FRIDAY Universe specialist agents."""

    def __init__(self, timeout_sec: float = 12.0, settings: Any | None = None) -> None:
        self.timeout = timeout_sec
        self._status_cache: dict[str, AgentStatus] = {}
        self._last_cache_time: float = 0.0
        self._cache_ttl: float = 4.0  # 4-second cache to prevent spamming cloud services

        # Resolve actual configured values. Never send example credentials to
        # cloud peers; an absent key stays absent and auth failures stay visible.
        if settings is None:
            from friday.core.config import get_settings
            settings = get_settings()

        def configured_url(setting_name: str, fallback: str) -> str:
            env_name = f"FRIDAY_{setting_name.upper()}"
            legacy_name = setting_name.upper()
            env_val = (os.getenv(env_name) or os.getenv(legacy_name) or "").strip()
            is_prod = (os.getenv("ENVIRONMENT") or os.getenv("FRIDAY_ENV") or "").lower() == "production"
            agent_key = setting_name.replace("_url", "").lower()

            if env_val:
                val = env_val
            elif is_prod and agent_key in CANONICAL_INTERNAL_MESH_URLS:
                val = CANONICAL_INTERNAL_MESH_URLS[agent_key]
            else:
                val = getattr(settings, setting_name, None) or fallback
            return (val or fallback).rstrip("/")

        def configured_key(setting_name: str) -> str:
            return getattr(settings, setting_name, None) or ""

        self.inference_url = configured_url("inference_url", "")
        self.inference_key = configured_key("inference_api_key")
        self.memora_url = configured_url("memora_url", "")
        self.memora_key = configured_key("memora_api_key")
        self.stratex_url = configured_url("stratex_url", "")
        self.stratex_key = configured_key("stratex_api_key")
        self.intelx_url = configured_url("intelx_url", "")
        self.intelx_key = configured_key("intelx_api_key")
        self.futuris_url = configured_url("futuris_url", "")
        self.futuris_local_url = os.getenv("FRIDAY_FUTURIS_LOCAL_URL", "").rstrip("/")
        self.futuris_key = configured_key("futuris_api_key")
        self.cortex_url = configured_url("cortex_url", "")
        self.cortex_key = configured_key("cortex_api_key")
        self.forge_url = configured_url("forge_url", "")
        self.forge_key = configured_key("forge_api_key")
        self.sentinel_url = configured_url("sentinel_url", "")
        self.sentinel_key = configured_key("sentinel_api_key")
        self.vyralx_url = configured_url("vyralx_url", "http://vyralx:8000")
        self.vyralx_key = configured_key("vyralx_api_key") or os.getenv("FRIDAY_VYRALX_API_KEY") or os.getenv("VYRALX_API_KEY") or ""
        self._shared_client: httpx.AsyncClient | None = None
        # TASK-REL-011: an httpx.AsyncClient binds its connection pool to the
        # event loop that first uses it. This singleton is used from the
        # server's main loop (endpoint probes) AND from per-call asyncio.run()

        # loops (sync tool wrappers), so one cached client guarantees
        # "bound to a different event loop" failures in whichever family runs
        # second. Cache one client per running loop instead; the key None is
        # the no-running-loop bucket (construction/inspection only).
        self._clients_by_loop: dict[asyncio.AbstractEventLoop | None, httpx.AsyncClient] = {}
        self._breakers: dict[str, AsyncCircuitBreaker] = {}

    def get_circuit_breaker(self, peer: str) -> AsyncCircuitBreaker:
        name = peer.lower().strip()
        if name not in self._breakers:
            self._breakers[name] = AsyncCircuitBreaker(
                service_name=name,
                failure_threshold=4,
                recovery_time_seconds=20.0,
            )
        return self._breakers[name]

    def get_shared_client(self) -> httpx.AsyncClient:
        """Return the shared HTTP client for the CALLER'S event loop.

        TASK-REL-011: the pool inside an httpx.AsyncClient belongs to the
        loop that first drives it (live round-2 evidence: the palindrome
        dispatch died with "RuntimeError: <asyncio.locks.Event ...> is bound
        to a different event loop" because endpoint polling had already bound
        the one shared pool to the main loop, while tools dispatch from a
        fresh asyncio.run() loop). Each loop therefore gets its own client;
        within one loop the client is still shared, preserving the warm
        pool/cache behaviour TASK-REL-007D introduced.
        """
        try:
            loop: asyncio.AbstractEventLoop | None = asyncio.get_running_loop()
        except RuntimeError:
            loop = None
        client = self._clients_by_loop.get(loop)
        if client is not None and not client.is_closed:
            self._shared_client = client
            return client
        # Prune pools owned by loops that have closed (ephemeral tool loops)
        # so they cannot accumulate on a memory-tight host. Their transports
        # died with the loop; dropping the reference is sufficient.
        for stale_loop, stale_client in list(self._clients_by_loop.items()):
            if stale_loop is not None and stale_loop.is_closed():
                self._clients_by_loop.pop(stale_loop, None)
                if self._shared_client is stale_client:
                    self._shared_client = None
        limits = httpx.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=30.0)
        timeout = httpx.Timeout(30.0, connect=5.0, read=30.0, write=10.0)
        # TASK-REL-067: trust_env=False — the fleet client talks to internal
        # peers only. It must never route through an egress proxy, and must
        # never crash parsing proxy env vars: httpx raises InvalidURL on
        # bracketed-IPv6 NO_PROXY entries (port ':1]'), which broke
        # TestRenderTool + the tier1 f1 tests the moment CI collected them.
        client = httpx.AsyncClient(
            limits=limits, timeout=timeout, follow_redirects=True, trust_env=False
        )
        self._clients_by_loop[loop] = client
        self._shared_client = client
        return client

    async def aclose(self) -> None:
        """Close and release the shared HTTP pools during owner shutdown.

        Callers must stop request/background tasks before shutdown so a late
        request cannot create a replacement pool while this one is closing.
        """
        clients = list(self._clients_by_loop.values())
        if self._shared_client is not None and self._shared_client not in clients:
            clients.append(self._shared_client)
        self._clients_by_loop.clear()
        self._shared_client = None
        for client in clients:
            if not client.is_closed:
                try:
                    await client.aclose()
                except Exception:
                    # A pool whose loop already closed cannot be drained;
                    # its transports are dead with the loop.
                    pass

    # =========================================================================
    # 1. LIVE HEALTH & TELEMETRY PROBES
    # =========================================================================

    async def probe_inference(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"Authorization": f"Bearer {self.inference_key}"} if self.inference_key else {}
            r = await client.get(f"{self.inference_url}/health", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="inference", name="Inference", role="Cloud AI Gateway", icon="⚡",
                    status=status, latency_ms=lat, endpoint=self.inference_url,
                    details=_ok_details(status, contract_note, lat, "Model completion was not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="inference", name="Inference", role="Cloud AI Gateway", icon="⚡",
                status=fail_status, latency_ms=lat, endpoint=self.inference_url,
                details=f"Inference gateway error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="inference", name="Inference", role="Cloud AI Gateway", icon="⚡",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.inference_url,
            details=_degraded_details("Inference", contract_note, f"Status HTTP {r.status_code}"), last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_memora(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"X-Agent-Name": "friday"}
            if self.memora_key:
                headers["Authorization"] = f"Bearer {self.memora_key}"
            r = await client.get(f"{self.memora_url}/health", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="memora", name="Memora", role="Persistent Memory", icon="🧠",
                    status=status, latency_ms=lat, endpoint=self.memora_url,
                    details=_ok_details(status, contract_note, lat, "Memory write/read was not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="memora", name="Memora", role="Persistent Memory", icon="🧠",
                status=fail_status, latency_ms=lat, endpoint=self.memora_url,
                details=f"Cloud memory probe error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="memora", name="Memora", role="Persistent Memory", icon="🧠",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.memora_url,
            details=_degraded_details("Memora", contract_note, f"Health endpoint returned HTTP {r.status_code}; memory access was not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_stratex(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {}
            if self.stratex_key:
                headers = {"X-API-Key": self.stratex_key, "Authorization": f"Bearer {self.stratex_key}"}
            health_path = os.getenv("FRIDAY_STRATEX_HEALTH_PATH", "/health")
            r = await client.get(f"{self.stratex_url}{health_path}", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="stratex", name="Stratex", role="Algorithmic Trading", icon="📈",
                    status=status, latency_ms=lat, endpoint=self.stratex_url,
                    details=_ok_details(status, contract_note, lat, "Trading mode and order execution were not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="stratex", name="Stratex", role="Algorithmic Trading", icon="📈",
                status=fail_status, latency_ms=lat, endpoint=self.stratex_url,
                details=f"Trading engine probe error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="stratex", name="Stratex", role="Algorithmic Trading", icon="📈",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.stratex_url,
            details=_degraded_details("Stratex", contract_note, f"Health endpoint returned HTTP {r.status_code}; trading functionality was not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_intelx(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"Authorization": f"Bearer {self.intelx_key}"} if self.intelx_key else {}
            # TASK-REL-067: the fleet reads IntelX's contract /health, not
            # the liveness-only /healthz (which stays 200/"ok" per INT-012).
            # Safe pre-deploy: the old /health alias returned the same
            # liveness body, which the classifier reads as pre-contract
            # REACHABLE — identical to probing /healthz.
            health_path = os.getenv("FRIDAY_INTELX_HEALTH_PATH", "/api/v1/health")
            r = await client.get(f"{self.intelx_url}{health_path}", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="intelx", name="IntelX", role="Macro Research", icon="🔍",
                    status=status, latency_ms=lat, endpoint=self.intelx_url,
                    details=_ok_details(status, contract_note, lat, "Source ingestion and research were not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)

            return AgentStatus(
                id="intelx", name="IntelX", role="Macro Research", icon="🔍",
                status=fail_status, latency_ms=lat, endpoint=self.intelx_url,
                details=f"Research engine error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="intelx", name="IntelX", role="Macro Research", icon="🔍",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.intelx_url,
            details=_degraded_details("IntelX", contract_note, f"Health endpoint returned HTTP {r.status_code}; research functionality was not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_futuris(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        # 1. Local daemon first (:8004)
        try:
            r_loc = await client.get(f"{self.futuris_local_url}/health", timeout=2.5) if self.futuris_local_url else None
            lat_loc = int((time.time() - t0) * 1000)
            local_status, local_note = (
                _classify_health_response(r_loc) if r_loc is not None else ("UNREACHABLE", "")
            )
            if local_status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="futuris", name="Futuris", role="Predictive Forecaster", icon="🔮",
                    status=local_status, latency_ms=lat_loc, endpoint=self.futuris_local_url,
                    details=_ok_details(local_status, local_note, lat_loc, "Forecasting was not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception:
            pass

        # 2. Cloud fallback
        try:
            headers = {"Authorization": f"Bearer {self.futuris_key}"} if self.futuris_key else {}
            health_path = os.getenv("FRIDAY_FUTURIS_HEALTH_PATH", "/health")
            # WEB FLEET-PANEL FIX: cloud budget 5s -> 8s to match peers
            # (5s was the tightest budget in the fleet and lost the probe
            # timeout lottery most often; the local attempt stays 2.5s).
            r = await client.get(f"{self.futuris_url}{health_path}", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="futuris", name="Futuris", role="Predictive Forecaster", icon="🔮",
                    status=status, latency_ms=lat, endpoint=self.futuris_url,
                    details=_ok_details(status, contract_note, lat, "Forecasting was not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
            return AgentStatus(
                id="futuris", name="Futuris", role="Predictive Forecaster", icon="🔮",
                status="DEGRADED", latency_ms=lat, endpoint=self.futuris_url,
                details=_degraded_details("Futuris", contract_note, f"Health endpoint returned HTTP {r.status_code}; forecasting functionality was not verified."),
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        except Exception as e:
            lat_err = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="futuris", name="Futuris", role="Predictive Forecaster", icon="🔮",
                status=fail_status, latency_ms=lat_err, endpoint=self.futuris_url,
                details=f"Forecasting engine probe error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )

    async def probe_cortex(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"X-Friday-Api-Key": self.cortex_key} if self.cortex_key else {}
            health_path = os.getenv("FRIDAY_CORTEX_HEALTH_PATH", "/health")
            r = await client.get(f"{self.cortex_url}{health_path}", headers=headers, timeout=8.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="cortex", name="Cortex", role="Web Operations", icon="🌐",
                    status=status, latency_ms=lat, endpoint=self.cortex_url,
                    details=_ok_details(status, contract_note, lat, "CRM, outreach, and worker activity were not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="cortex", name="Cortex", role="Web Operations", icon="🌐",
                status=fail_status, latency_ms=lat, endpoint=self.cortex_url,
                details=f"Web operations probe error: {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="cortex", name="Cortex", role="Web Operations", icon="🌐",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.cortex_url,
            details=_degraded_details("Cortex", contract_note, f"Health summary returned HTTP {r.status_code}; Cortex workflows were not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_forge(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"Authorization": f"Bearer {self.forge_key}"} if self.forge_key else {}
            health_path = os.getenv("FRIDAY_FORGE_HEALTH_PATH", "/health")
            r = await client.get(f"{self.forge_url}{health_path}", headers=headers, timeout=10.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="forge", name="Forge", role="Software Engineering", icon="🛠️",
                    status=status, latency_ms=lat, endpoint=self.forge_url,
                    details=_ok_details(status, contract_note, lat, "Build execution was not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="forge", name="Forge", role="Software Engineering", icon="🛠️",
                status=fail_status, latency_ms=lat, endpoint=self.forge_url,
                details=f"Forge local daemon probe error ({lat}ms): {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="forge", name="Forge", role="Software Engineering", icon="🛠️",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.forge_url,
            details=_degraded_details("Forge", contract_note, f"Health endpoint returned HTTP {r.status_code}; build functionality was not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_sentinel(self, client: httpx.AsyncClient) -> AgentStatus:
        t0 = time.time()
        try:
            headers = {"X-API-Key": self.sentinel_key} if self.sentinel_key else {}
            health_path = os.getenv("FRIDAY_SENTINEL_HEALTH_PATH", "/health")
            r = await client.get(f"{self.sentinel_url}{health_path}", headers=headers, timeout=10.0)
            lat = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(r)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="sentinel", name="Sentinel", role="Cybersecurity Shield", icon="🛡️",
                    status=status, latency_ms=lat, endpoint=self.sentinel_url,
                    details=_ok_details(status, contract_note, lat, "Audit integrity and scanning were not checked."),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
        except Exception as e:
            lat = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(e)
            return AgentStatus(
                id="sentinel", name="Sentinel", role="Cybersecurity Shield", icon="🛡️",
                status=fail_status, latency_ms=lat, endpoint=self.sentinel_url,
                details=f"Sentinel local daemon probe error ({lat}ms): {reason}",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        return AgentStatus(
            id="sentinel", name="Sentinel", role="Cybersecurity Shield", icon="🛡️",
            status="DEGRADED", latency_ms=int((time.time() - t0) * 1000), endpoint=self.sentinel_url,
            details=_degraded_details("Sentinel", contract_note, f"Health endpoint returned HTTP {r.status_code}; security functionality was not verified."),
            last_checked=datetime.now(timezone.utc).isoformat(),
        )

    async def probe_vyralx(self, client: httpx.AsyncClient) -> AgentStatus:
        """Checks VyralX process liveness without claiming worker or publishing readiness."""
        t0 = time.time()
        if not self.vyralx_url:
            return AgentStatus(
                id="vyralx", name="VyralX", role="Video Production", icon="🎬",
                status="UNREACHABLE", latency_ms=0, endpoint="",
                details="VyralX base URL is not configured; no network request was attempted.",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        try:
            headers = {}
            if self.vyralx_key:
                headers = {
                    "X-API-Key": self.vyralx_key,
                    "Authorization": f"Bearer {self.vyralx_key}",
                }
            response = await client.get(
                f"{self.vyralx_url}/health",
                headers=headers,
                timeout=8.0,
                follow_redirects=False,
            )
            latency = int((time.time() - t0) * 1000)
            status, contract_note = _classify_health_response(response)
            if status in {"ONLINE", "REACHABLE"}:
                return AgentStatus(
                    id="vyralx", name="VyralX", role="Video Production", icon="🎬",
                    status=status, latency_ms=latency, endpoint=self.vyralx_url,
                    details=_ok_details(
                        status, contract_note, latency,
                        "VyralX process health responded. Database readiness, worker heartbeat, rights checks, and publishing were not verified.",
                    ),
                    last_checked=datetime.now(timezone.utc).isoformat(),
                )
            return AgentStatus(
                id="vyralx", name="VyralX", role="Video Production", icon="🎬",
                status="DEGRADED", latency_ms=latency, endpoint=self.vyralx_url,
                details=_degraded_details("VyralX", contract_note, f"VyralX health endpoint returned HTTP {response.status_code}; task execution was not checked."),
                last_checked=datetime.now(timezone.utc).isoformat(),
            )
        except Exception as exc:

            latency = int((time.time() - t0) * 1000)
            fail_status, reason = _probe_failure(exc)
            return AgentStatus(
                id="vyralx", name="VyralX", role="Video Production", icon="🎬",
                status=fail_status, latency_ms=latency, endpoint=self.vyralx_url,
                details=f"VyralX health probe could not complete: {reason}.",
                last_checked=datetime.now(timezone.utc).isoformat(),
            )

    # TASK-REL-007D: static identity table for deadline-synthesized statuses.
    _PROBE_IDENTITIES: dict[str, tuple[str, str, str]] = {
        "inference": ("Inference", "Cloud AI Gateway", "⚡"),
        "memora": ("Memora", "Persistent Memory", "🧠"),
        "stratex": ("Stratex", "Algorithmic Trading", "📈"),
        "intelx": ("IntelX", "Macro Research", "🔍"),
        "futuris": ("Futuris", "Predictive Forecaster", "🔮"),
        "cortex": ("Cortex", "Web Operations", "🌐"),
        "forge": ("Forge", "Software Engineering", "🛠️"),
        "sentinel": ("Sentinel", "Cybersecurity Shield", "🛡️"),
        "vyralx": ("VyralX", "Video Production", "🎬"),
    }

    async def get_all_statuses(self, force_refresh: bool = False) -> list[AgentStatus]:
        """Probes all 9 specialist agents concurrently with caching.

        TASK-REL-007D: the gather has an OVERALL deadline
        (``FLEET_PROBE_DEADLINE_SECONDS``, default 20s since TASK-REL-023). Round 1's status
        asks took 30-35s because every caller force-refreshed and a slow
        probe could hold the whole matrix hostage; a probe that misses
        the deadline is now reported UNREACHABLE with the reason instead
        of stalling the reply.
        """
        now = time.time()
        if not force_refresh and self._status_cache and (now - self._last_cache_time < self._cache_ttl):
            return list(self._status_cache.values())

        client = self.get_shared_client()
        probes = {
            "inference": self.probe_inference,
            "memora": self.probe_memora,
            "stratex": self.probe_stratex,
            "intelx": self.probe_intelx,
            "futuris": self.probe_futuris,
            "cortex": self.probe_cortex,
            "forge": self.probe_forge,
            "sentinel": self.probe_sentinel,
            "vyralx": self.probe_vyralx,
        }
        deadline = FLEET_PROBE_DEADLINE_SECONDS
        tasks = {aid: asyncio.ensure_future(fn(client)) for aid, fn in probes.items()}
        done, pending = await asyncio.wait(tasks.values(), timeout=deadline)

        statuses: list[AgentStatus] = []
        for aid, task in tasks.items():
            if task in pending:
                task.cancel()
                name, role, icon = self._PROBE_IDENTITIES[aid]
                statuses.append(AgentStatus(
                    id=aid, name=name, role=role, icon=icon,
                    status="UNREACHABLE", latency_ms=int(deadline * 1000),
                    endpoint=getattr(self, f"{aid}_url", ""),
                    details=f"Health probe exceeded the {deadline:.0f}s fleet deadline.",
                    last_checked=datetime.now(timezone.utc).isoformat(),
                ))
                continue
            res = task.result() if not task.exception() else None
            if isinstance(res, AgentStatus):
                statuses.append(res)
                self._status_cache[res.id] = res

        self._last_cache_time = now
        return statuses

    # =========================================================================
    # 2. LIVE SPECIALIST AGENT EXECUTION (100% REAL DATA, ZERO MOCK)
    # =========================================================================

    async def ask_inference(self, question: str) -> dict[str, Any]:
        """Queries the live Inference AI Gateway."""
        breaker = self.get_circuit_breaker("inference")
        if not await breaker.can_execute():
            return {
                "reply": "⚡ [INFERENCE GATEWAY // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "inference", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        url = f"{self.inference_url}/v1/agent/assist"
        headers = {
            "X-FRIDAY-API-Key": self.inference_key,
            "Content-Type": "application/json",
        }
        payload = {
            "caller_agent": "friday",
            "task_type": "general",
            "prompt": question,
            "fast_lane": True,
            "no_cache": False,
            "max_tokens": 60,
        }
        try:
            client = self.get_shared_client()
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code == 200:
                await breaker.record_success()
                data = resp.json()
                answer = data.get("response", str(data))
                model_used = data.get("model_used", "auto")
                provider_used = data.get("provider_used", "inference")
                formatted_reply = (
                    f"⚡ [INFERENCE GATEWAY // FAST-LANE ACTIVE]\n"
                    f"Model: {model_used} | Provider: {provider_used}\n\n"
                    f"{answer}"
                )
                return {
                    "reply": formatted_reply,
                    "metadata": {
                        "agent_id": "inference", "agent_name": "Inference",
                        "model_used": model_used, "provider_used": provider_used,
                        # One model answered one request. Consensus is agreement
                        # between independent answers, and nothing here asked a
                        # second model, so claiming it was a fabricated result
                        # (BUG-014). The field is kept, and kept false, because
                        # callers key off it.
                        "consensus_reached": False,
                        "consensus_note": (
                            "single-model response; consensus is not measured on the fast lane"
                        ),
                    },
                }
            else:
                if resp.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": f"⚡ [INFERENCE GATEWAY] Error HTTP {resp.status_code}: {resp.text}",
                    "metadata": {"agent_id": "inference", "error": resp.text},
                }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"⚡ [INFERENCE GATEWAY] Direct connection error: {e}",
                "metadata": {"agent_id": "inference", "error": str(e)},
            }

    async def ask_memora(self, query: str) -> dict[str, Any]:
        """Queries the live Memora Cloud Persistent Memory Fabric (Sub-second SLA)."""
        breaker = self.get_circuit_breaker("memora")
        if not await breaker.can_execute():
            return {
                "reply": "🧠 [MEMORA // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "memora", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {
            "Authorization": f"Bearer {self.memora_key}",
            "X-Agent-Name": "friday",
        }
        try:
            client = self.get_shared_client()
            # Single optimized context retrieval: /v1/context bundles search, relevance ranking, and summary
            r_ctx = await client.post(
                f"{self.memora_url}/v1/context",
                json={"task_query": query, "token_budget": 1000},
                headers=headers,
                timeout=4.0,
            )

            if r_ctx.status_code != 200:
                if r_ctx.status_code >= 500:
                    await breaker.record_failure()
                return {"reply": f"Memora context request failed with HTTP {r_ctx.status_code}.", "metadata": {"agent_id": "memora", "error": f"HTTP {r_ctx.status_code}", "success": False}}
            await breaker.record_success()
            ctx_data = r_ctx.json()
            bundle_id = ctx_data.get("bundle_id")
            summary = ctx_data.get("summary") or "Memora did not include a summary in its response."
            search_data = ctx_data.get("memories", [])

            recalled_lines = []
            if isinstance(search_data, list) and search_data:
                for item in search_data[:4]:
                    txt = item.get("content_text", "")
                    mtype = item.get("memory_type", "memory").upper()
                    recalled_lines.append(f"  • [{mtype}] {txt}")

            recalled_text = "\n".join(recalled_lines) if recalled_lines else "  • No specific memory match found."

            formatted_reply = (
                f"🧠 [MEMORA RESPONSE // HTTP {r_ctx.status_code}]\n"
                f"Bundle ID: {bundle_id or 'not supplied'}\n"
                f"Recalled Knowledge & Preferences:\n{recalled_text}\n\n"
                f"Memora response:\n{summary}"
            )
            return {
                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "memora", "agent_name": "Memora",
                    "bundle_id": bundle_id, "recalled_memories": search_data,
                    "endpoint_response_received": True, "task_completion_verified": False,
                },
            }
        except Exception as e:

            await breaker.record_failure(e)
            return {
                "reply": f"🧠 [MEMORA PERSISTENT MEMORY] Error connecting to Turso Cloud: {_error_text(e)}",
                "metadata": {"agent_id": "memora", "error": str(e)},
            }

    async def ask_stratex(self, query: str) -> dict[str, Any]:
        """Queries the live Stratex Algorithmic Trading Platform (Sub-second SLA)."""
        breaker = self.get_circuit_breaker("stratex")
        if not await breaker.can_execute():
            return {
                "reply": "📈 [STRATEX // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "stratex", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-API-Key": self.stratex_key, "Authorization": f"Bearer {self.stratex_key}"}
        try:
            client = self.get_shared_client()
            r_health = await client.get(f"{self.stratex_url}/api/engine-health", headers=headers, timeout=3.0)
            if r_health.status_code != 200:
                if r_health.status_code >= 500:
                    await breaker.record_failure()
                return {"reply": f"Stratex engine health request failed with HTTP {r_health.status_code}.", "metadata": {"agent_id": "stratex", "error": f"HTTP {r_health.status_code}", "success": False}}
            await breaker.record_success()
            h_data = r_health.json()

            eng_status = h_data.get("engine_status", "not reported")
            strat = h_data.get("active_strategy", "not reported")
            binance_conn = h_data.get("binance_connected")
            heartbeat = h_data.get("heartbeat_age_seconds", "not reported")
            symbols = h_data.get("symbols", [])
            symbol_count = h_data.get("symbol_count", len(symbols) if "symbols" in h_data else "not reported")
            timeframes = ", ".join(h_data.get("timeframes", [])[:3]) or "not reported"

            formatted_reply = (
                f"📈 [STRATEX ENGINE HEALTH RESPONSE]\n"
                f"Engine Status: {eng_status} (Heartbeat: {heartbeat}s) | Active Strategy: {strat}\n"
                f"Binance Connected: {'YES' if binance_conn is True else ('NO' if binance_conn is False else 'not reported')}\n\n"
                f"Market Execution Telemetry:\n"
                f"• Active Trading Pairs: {symbol_count} symbols monitored ({timeframes})\n"
                # `{'HEALTHY' if h_data.get('healthy') else 'STANDBY'}` turned an
                # absent field into STANDBY (a claim about the worker) and
                # defaulted the supervisor to ONLINE. Both now say what was sent.
                f"• Engine Worker: "
                f"{'HEALTHY' if h_data.get('healthy') is True else ('STANDBY' if h_data.get('healthy') is False else 'not reported')}"
                f" | Supervisor: {h_data.get('paper_runner_status') or 'not reported'}\n"
                f"• Risk and strategy details are shown only when returned by the endpoint. No trade was requested or verified."
            )
            return {
                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "stratex", "agent_name": "Stratex",
                    "engine_status": eng_status, "strategy": strat, "symbol_count": symbol_count,
                    "endpoint_response_received": True, "task_completion_verified": False,
                },
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"📈 [STRATEX 24/7 TRADING] Error connecting to trading platform: {_error_text(e)}",
                "metadata": {"agent_id": "stratex", "error": str(e)},
            }

    async def ask_intelx(self, query: str) -> dict[str, Any]:
        """Queries the live IntelX Macro Research & Evidence Engine."""
        breaker = self.get_circuit_breaker("intelx")
        if not await breaker.can_execute():
            return {
                "reply": "🔍 [INTELX // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "intelx", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"Authorization": f"Bearer {self.intelx_key}"}
        try:
            client = self.get_shared_client()
            r_health = await client.get(f"{self.intelx_url}/api/v1/healthz", headers=headers, timeout=8.0)
            if r_health.status_code != 200:
                if r_health.status_code >= 500:
                    await breaker.record_failure()
                return {"reply": f"IntelX health request failed with HTTP {r_health.status_code}.", "metadata": {"agent_id": "intelx", "error": f"HTTP {r_health.status_code}", "success": False}}
            await breaker.record_success()
            h_data = r_health.json()
            ver = h_data.get("version", "not reported")
            db_st = h_data.get("database", "not reported")
            mock_mode = h_data.get("mock_mode")

            formatted_reply = (
                f"🔍 [INTELX HEALTH RESPONSE]\n"
                f"Version: {ver} | Database: {str(db_st).upper()} | Mock mode: {mock_mode if mock_mode is not None else 'not reported'}\n\n"
                "This call checked the health endpoint only. It did not submit a research query or verify news delivery."
            )
            return {
                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "intelx", "agent_name": "IntelX",
                    "version": ver, "database": db_st,
                    "endpoint_response_received": True, "research_completed": False,
                },
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🔍 [INTELX RESEARCH] Error connecting to IntelX engine: {_error_text(e)}",
                "metadata": {"agent_id": "intelx", "error": str(e)},
            }

    async def ask_futuris(self, query: str) -> dict[str, Any]:
        """Queries the live Futuris Probabilistic Forecasting Engine (Local port :8004 first, cloud fallback)."""
        breaker = self.get_circuit_breaker("futuris")
        if not await breaker.can_execute():
            return {
                "reply": "🔮 [FUTURIS // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "futuris", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-API-Key": self.futuris_key}
        targets = [
            ("LOCAL DAEMON", f"{self.futuris_local_url}/v1/friday/calibration", 1.5),
            ("CLOUD RENDER", f"{self.futuris_url}/v1/friday/calibration", 2.5),
        ]
        client = self.get_shared_client()
        last_error = "unreachable"

        for origin, target_url, timeout_val in targets:
            try:
                r_cal = await client.get(target_url, headers=headers, timeout=timeout_val)
                if r_cal.status_code == 200:
                    await breaker.record_success()
                    cal_data = r_cal.json()
                    ece = cal_data.get("overall_ece")
                    trend = cal_data.get("trend")
                    targets_dict = cal_data.get("per_target_type_calibration", {})
                    acc = cal_data.get("recent_accuracy_summary", {})
                    brier = acc.get("brier_score")
                    samples = acc.get("resolved_samples")

                    values = []
                    if ece is not None:
                        values.append(f"Overall ECE: {ece}")
                    if trend is not None:
                        values.append(f"Trend: {trend}")
                    if brier is not None:
                        values.append(f"Brier score: {brier}")
                    if samples is not None:
                        values.append(f"Resolved samples: {samples}")
                    values.extend(f"{k} calibration: {v}" for k, v in targets_dict.items())

                    formatted_reply = (
                        f"🔮 [FUTURIS CALIBRATION RESPONSE // {origin}]\n"
                        + ("\n".join(values) if values else "No calibration metrics were included in the response.")
                        + "\nThis was a calibration query, not a forecast for the requested topic."
                    )
                    return {
                        "reply": formatted_reply,
                        "metadata": {
                            "agent_id": "futuris", "agent_name": "Futuris",
                            "overall_ece": ece, "brier_score": brier, "trend": trend,
                            "endpoint_response_received": True, "forecast_completed": False,
                        },
                    }
                else:
                    last_error = f"HTTP {r_cal.status_code}: {r_cal.text[:100]}"
            except Exception as e:
                last_error = str(e)
                continue

        await breaker.record_failure(Exception(last_error))
        return {
            "reply": f"🔮 [FUTURIS FORECASTER] Error connecting to Futuris engine: {_error_text(last_error)}",
            "metadata": {"agent_id": "futuris", "error": last_error},
        }

    async def ask_cortex(self, query: str) -> dict[str, Any]:
        """Queries the live Cortex Web Operations & Growth Engine."""
        breaker = self.get_circuit_breaker("cortex")
        if not await breaker.can_execute():
            return {
                "reply": "🌐 [CORTEX // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "cortex", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-Friday-Api-Key": self.cortex_key}
        try:
            client = self.get_shared_client()
            r_summary = await client.get(f"{self.cortex_url}/v1/friday/health_summary", headers=headers, timeout=30.0)
            if r_summary.status_code != 200:
                if r_summary.status_code >= 500:
                    await breaker.record_failure()
                return {"reply": f"Cortex health summary request failed with HTTP {r_summary.status_code}.", "metadata": {"agent_id": "cortex", "error": f"HTTP {r_summary.status_code}", "success": False}}
            await breaker.record_success()
            data = r_summary.json()
            if not isinstance(data, dict):
                return {"reply": "Cortex returned an unexpected health-summary format.", "metadata": {"agent_id": "cortex", "error": "unexpected_response_format", "success": False}}

            formatted_reply = (
                "🌐 [CORTEX HEALTH SUMMARY RESPONSE]\n"
                + json.dumps(data, ensure_ascii=False, default=str)[:2000]
                + "\nThis was a status query; no lead, outreach, or SaaS task was performed."
            )
            return {

                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "cortex", "agent_name": "Cortex",
                    "endpoint_response_received": True, "task_completion_verified": False,
                },
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🌐 [CORTEX WEB OPS] Error connecting to Cortex engine: {_error_text(e)}",
                "metadata": {"agent_id": "cortex", "error": str(e)},
            }

    async def ask_forge(self, query: str) -> dict[str, Any]:
        """Queries the live Forge Autonomous Software Engineering Engine."""
        breaker = self.get_circuit_breaker("forge")
        if not await breaker.can_execute():
            return {
                "reply": "🛠️ [FORGE // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "forge", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"Authorization": f"Bearer {self.forge_key}"}
        try:
            client = self.get_shared_client()
            r_analytics, r_tasks = await asyncio.gather(
                client.get(f"{self.forge_url}/api/v1/analytics/summary", headers=headers, timeout=5.0),
                client.get(f"{self.forge_url}/api/v1/tasks", headers=headers, timeout=5.0),
                return_exceptions=True,
            )

            if not hasattr(r_analytics, "status_code") or not hasattr(r_tasks, "status_code") or r_analytics.status_code != 200 or r_tasks.status_code != 200:
                await breaker.record_failure()
                return {"reply": "Forge analytics/tasks query did not receive HTTP 200 from both endpoints.", "metadata": {"agent_id": "forge", "error": "one_or_more_status_endpoints_unavailable", "success": False}}
            await breaker.record_success()

            ana_data = r_analytics.json()
            tasks_data = r_tasks.json()
            if not isinstance(ana_data, dict) or not isinstance(tasks_data, list):
                return {"reply": "Forge returned an unexpected analytics/tasks format.", "metadata": {"agent_id": "forge", "error": "unexpected_response_format", "success": False}}

            total = ana_data.get("total_tasks", len(tasks_data) if isinstance(tasks_data, list) else "not reported")
            completed = ana_data.get("completed_tasks", "not reported")
            active = ana_data.get("active_tasks", "not reported")
            rate = ana_data.get("success_rate_percentage", "not reported")
            avg_dur = ana_data.get("average_duration_seconds", "not reported")

            top_tasks = tasks_data[:2] if isinstance(tasks_data, list) else []
            task_summaries = []
            for t in top_tasks:
                task_summaries.append(f"• [{t.get('state', 'READY')}] {t.get('goal', 'Unnamed task')}")
            task_text = "\n".join(task_summaries) if task_summaries else "• No active task queues"

            formatted_reply = (
                f"🛠️ [FORGE STATUS RESPONSE]\n"
                f"Pipeline Success Rate: {rate}\n"
                f"Tasks Overview: Total: {total} | Completed: {completed} | Active: {active}\n"
                f"Average Task Duration: {avg_dur}\n\n"
                f"Current Task Queue:\n{task_text}"
                "\nThis was an analytics/status query; no code task was executed or verified."
            )
            return {
                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "forge", "agent_name": "Forge",
                    "total_tasks": total, "completed": completed, "active": active,
                    "endpoint_response_received": True, "task_completion_verified": False,
                },
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🛠️ [FORGE SWE ENGINE] Error connecting to Forge local engine: {_error_text(e)}",
                "metadata": {"agent_id": "forge", "error": str(e)},
            }

    async def ask_sentinel(self, query: str) -> dict[str, Any]:
        """Queries the live Sentinel Zero-Trust Cybersecurity Shield."""
        breaker = self.get_circuit_breaker("sentinel")
        if not await breaker.can_execute():
            return {
                "reply": "🛡️ [SENTINEL // CIRCUIT OPEN] Peer circuit breaker is OPEN. Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "sentinel", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-API-Key": self.sentinel_key, "Authorization": f"Bearer {self.sentinel_key}"}
        try:
            client = self.get_shared_client()
            r_posture, r_health = await asyncio.gather(
                client.get(f"{self.sentinel_url}/api/v1/friday/posture", headers=headers, timeout=30.0),
                client.get(f"{self.sentinel_url}/health", timeout=30.0),
                return_exceptions=True,
            )

            p_data = r_posture.json() if hasattr(r_posture, "status_code") and r_posture.status_code == 200 else {}
            h_data = r_health.json() if hasattr(r_health, "status_code") and r_health.status_code == 200 else {}

            if hasattr(r_posture, "status_code") and r_posture.status_code == 200:
                await breaker.record_success()
            else:
                await breaker.record_failure()

            score = p_data.get("overall_posture_score", "not reported")
            findings = p_data.get("open_findings_by_severity", {})
            domains = p_data.get("per_domain_scores", {})
            trend = p_data.get("trend")
            audit_valid = h_data.get("audit_chain_valid")

            formatted_reply = (
                f"🛡️ [SENTINEL STATUS RESPONSE]\n"
                f"Overall Posture Score: {score} | Trend: {trend if trend is not None else 'not reported'}\n"
                f"Audit Chain: {'valid' if audit_valid is True else ('invalid' if audit_valid is False else 'not reported')}\n\n"
                f"Domain Security Breakdown:\n"
                f"• Web Defense: {domains.get('web', 'not reported')} | API Security: {domains.get('api', 'not reported')}\n"
                f"• Network Surface: {domains.get('network', 'not reported')} | Cloud Infrastructure: {domains.get('cloud', 'not reported')}\n"
                f"• Open Vulnerabilities: {json.dumps(findings, ensure_ascii=False, default=str)}\n"
                "This was a status query; no security assessment was performed."
            )
            return {
                "reply": formatted_reply,
                "metadata": {
                    "agent_id": "sentinel", "agent_name": "Sentinel",
                    "posture_score": score, "audit_chain_valid": audit_valid,
                    "endpoint_response_received": True, "assessment_completed": False,
                },
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🛡️ [SENTINEL SHIELD] Error connecting to Sentinel cybersecurity shield: {_error_text(e)}",
                "metadata": {"agent_id": "sentinel", "error": str(e)},
            }

    async def ask_sentinel_findings(self, severity: str = "", limit: int = 10) -> dict[str, Any]:
        """Checklist F19/C8: Sentinel's open security findings — read-only, honest.

        Lists the REAL findings from Sentinel's finding engine (the same data
        /api/v1/findings serves). An empty list is an honest empty list; a
        connection failure is an honest failure; an actual security ASSESSMENT
        is NOT performed — those stay behind Sentinel's owner-authorized scope
        gate by design.
        """
        breaker = self.get_circuit_breaker("sentinel")
        if not await breaker.can_execute():
            return {
                "reply": "🛡️ [SENTINEL FINDINGS // CIRCUIT OPEN] Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "sentinel", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-API-Key": self.sentinel_key, "Authorization": f"Bearer {self.sentinel_key}"}
        try:
            client = self.get_shared_client()
            params: dict[str, str] = {}
            if severity:
                params["severity"] = severity
            resp = await client.get(
                f"{self.sentinel_url}/api/v1/findings",
                headers=headers,
                params=params or None,
                # TASK-REL-007: 5s was below Sentinel's cold/loaded latency
                # on the 956MB Server 2 host — live timeouts rendered as
                # reasonless "Error connecting to Sentinel: " (2026-11-14).
                timeout=30.0,
            )
            if resp.status_code != 200:
                await breaker.record_failure()
                return {
                    "reply": (
                        f"🛡️ [SENTINEL FINDINGS] Sentinel answered HTTP {resp.status_code} — "
                        "the findings list could not be read. That is the real outcome."
                    ),
                    "metadata": {"agent_id": "sentinel", "error": f"http_{resp.status_code}"},
                    "success": False,
                }
            await breaker.record_success()
            findings = resp.json() if isinstance(resp.json(), list) else []
            capped = findings[: max(1, min(int(limit), 25))]
            if not capped:
                reply = (
                    "🛡️ [SENTINEL FINDINGS] No open security findings on record. "
                    "This is the live finding ledger, not a guess."
                )
            else:
                lines = []
                for f in capped:
                    lines.append(
                        f"• [{str(f.get('severity', '?')).upper()}] {f.get('title', 'untitled')} "
                        f"— {f.get('description', '')[:140]} (confidence {f.get('confidence', '?')})"
                    )
                more = f" (+{len(findings) - len(capped)} more)" if len(findings) > len(capped) else ""
                reply = (
                    f"🛡️ [SENTINEL FINDINGS] {len(findings)} open finding(s){more}:\n"
                    + "\n".join(lines)
                    + "\nThis was a read-only findings lookup; no security assessment was performed "
                    "(assessments require the owner-authorized scope by design)."
                )
            return {
                "reply": reply,
                "metadata": {
                    "agent_id": "sentinel",

                    "agent_name": "Sentinel",
                    "finding_count": len(findings),
                    "assessment_completed": False,
                },
                "success": True,
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🛡️ [SENTINEL FINDINGS] Error connecting to Sentinel: {_error_text(e)}",
                "metadata": {"agent_id": "sentinel", "error": str(e)},
                "success": False,
            }

    async def request_futuris_forecast(
        self, target: str, horizon: str = "24h", confidence_level: float = 0.90
    ) -> dict[str, Any]:
        """Checklist F10/C10: request a real forecast from Futuris.

        POSTs Futuris's FRIDAY delegation contract (/v1/friday/forecast) — the
        same evidence-backed pipeline Futuris serves its own API: research
        enrichment, forecasting pipeline (lookback 14d), honest calibration,
        and the invariant that a prediction is never an authorization. Every
        failure (auth, connection, non-201) is returned honestly.
        """
        breaker = self.get_circuit_breaker("futuris")
        if not await breaker.can_execute():
            return {
                "reply": "🔮 [FUTURIS // CIRCUIT OPEN] Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "futuris", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-API-Key": self.futuris_key, "Content-Type": "application/json"}
        try:
            client = self.get_shared_client()
            payload = {
                "target": target,
                "horizon": horizon if horizon in {"1h", "24h", "7d", "30d"} else "24h",
                "confidence_level": confidence_level if confidence_level in {0.80, 0.90, 0.95} else 0.90,
                "priority": "normal",
            }
            resp = await client.post(
                f"{self.futuris_url}/v1/friday/forecast",
                json=payload,
                headers=headers,
                # TASK-REL-007: 20s could never succeed — Futuris' measured
                # live latency for this endpoint is ~40s warm and ~114s cold
                # on the 956MB fleet host (full pipeline + evidence snapshot
                # per request), so every chat forecast timed out and surfaced
                # as "Error connecting to Futuris". Budget must cover the
                # real pipeline, not a health check.
                timeout=120.0,
            )
            if resp.status_code not in (200, 201):
                await breaker.record_failure()
                return {
                    "reply": (
                        f"🔮 [FUTURIS FORECAST] Futuris answered HTTP {resp.status_code} — "
                        "the forecast could not be produced. That is the real outcome."
                    ),
                    "metadata": {"agent_id": "futuris", "error": f"http_{resp.status_code}"},
                    "success": False,
                }
            await breaker.record_success()
            data = resp.json()
            prediction = data.get("prediction") or {}
            status_value = str(data.get("status", ""))
            confidence = str(data.get("confidence", "not reported"))
            point = prediction.get("point_estimate")
            lower = prediction.get("lower_bound")
            upper = prediction.get("upper_bound")
            cal = data.get("calibration_score")
            model_used = str((data.get("model_metadata") or {}).get("model", data.get("model_used", "not reported")))
            drivers = ", ".join(str(d.get("name")) for d in (data.get("drivers_identified") or [])[:4])
            lines = [
                f"🔮 [FUTURIS FORECAST] target '{target}' over {payload['horizon']}:",
                f"• Point estimate: {point} (80–90% band: {lower} – {upper})" if point is not None
                else f"• Prediction: {prediction or 'not reported'}",
                f"• Status: {status_value or 'not reported'} | Confidence: {confidence}"
                + (f" | Calibration: {cal}" if cal is not None else " | Calibration: unmeasured"),
                f"• Model: {model_used}" + (f" | Drivers: {drivers}" if drivers else ""),
            ]
            # TASK-REL-018: name the data the forecast was computed from --
            # synthetic data must read as synthetic in the chat reply, not
            # only in a JSON field nobody opens.
            ev_class = str(data.get("evidence_class") or "unlabelled")
            ev_source = str(data.get("evidence_source") or "")
            lines.append(
                f"• Data provenance: {ev_class.upper()}"
                + (f" — {ev_source}" if ev_source else " — source not labelled by Futuris")
            )
            if status_value.upper() in {"BLOCKED", "INSUFFICIENT_DATA"}:
                reason = ""
                cal_m = data.get("calibration_metrics") or {}
                meta = data.get("model_metadata") or {}
                if cal_m.get("error"):
                    reason = f" Reason: {cal_m['error']}"
                    if cal_m.get("detail"):
                        reason += f" — {str(cal_m['detail'])[:200]}"
                elif meta.get("blocked_reason"):
                    reason = f" Reason: {meta['blocked_reason']}"
                lines.append("Futuris refused to dress a weak data picture as a forecast — the honest status is above." + reason)
            # TASK-REL-018: no colon after "authorization" -- FRIDAY's secret
            # scrubber used to mistake this sentence for an Authorization
            # header and replace its tail with [REDACTED_SECRET] in the
            # user-visible reply. The scrubber is fixed too; this wording
            # keeps the invariant sentence safe under any scrubber copy.
            lines.append("A prediction is not an authorization — forecasts inform, they never execute anything.")
            return {
                "reply": "\n".join(lines),
                "metadata": {
                    "agent_id": "futuris",
                    "agent_name": "Futuris",
                    "forecast_id": str(data.get("futuris_forecast_id", "")),
                    "status": status_value,
                    "confidence": confidence,
                    "point_estimate": point,
                    "prediction_is_not_authorization": True,
                    "forecast_response": data,
                },
                "success": True,
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🔮 [FUTURIS FORECAST] Error connecting to Futuris: {_error_text(e)}",
                "metadata": {"agent_id": "futuris", "error": str(e)},
                "success": False,
            }

    async def get_futuris_calibration_report(self) -> dict[str, Any]:
        """Retrieve measured calibration values from Futuris."""
        breaker = self.get_circuit_breaker("futuris")
        if not await breaker.can_execute():
            return {"success": False, "metadata": {"error": "circuit_open"}}
        try:
            response = await self.get_shared_client().get(
                f"{self.futuris_url}/v1/friday/calibration",
                headers={"X-API-Key": self.futuris_key},
                timeout=8.0,
            )
            if response.status_code != 200:
                await breaker.record_failure()
                return {"success": False, "metadata": {"error": f"http_{response.status_code}"}}
            await breaker.record_success()
            data = response.json()
            return {"success": True, "metadata": {"calibration_response": data}}
        except Exception as exc:
            await breaker.record_failure(exc)
            return {"success": False, "metadata": {"error": _error_text(exc)}}

    async def list_futuris_forecasts(self, limit: int = 20) -> dict[str, Any]:
        """Read real, persisted forecasts from Futuris; never substitute local fixtures."""
        breaker = self.get_circuit_breaker("futuris")
        if not await breaker.can_execute():
            return {"success": False, "metadata": {"error": "circuit_open"}}
        try:
            response = await self.get_shared_client().get(
                f"{self.futuris_url}/v1/friday/forecasts",
                params={"limit": max(1, min(int(limit), 100))},
                headers={"X-API-Key": self.futuris_key},
                timeout=8.0,
            )
            if response.status_code != 200:
                await breaker.record_failure()
                return {"success": False, "metadata": {"error": f"http_{response.status_code}"}}
            await breaker.record_success()
            data = response.json()
            return {"success": True, "metadata": {"forecasts": data if isinstance(data, list) else []}}
        except Exception as exc:
            await breaker.record_failure(exc)
            return {"success": False, "metadata": {"error": _error_text(exc)}}

    async def request_futuris_scenario(
        self, question: str, base_forecast_id: str, variable_changes: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Submit a what-if scenario based on a persisted Futuris forecast."""
        breaker = self.get_circuit_breaker("futuris")
        if not await breaker.can_execute():
            return {"success": False, "metadata": {"error": "circuit_open"}}
        payload = {
            "question": question,
            "base_forecast_id": base_forecast_id,
            "scenario_spec": {
                "variable_changes": variable_changes,
                "assumptions": [],
                "scenario_type": "stress",
                "time_horizon": "24h",
                "confidence_level": 0.90,
            },
        }
        try:
            response = await self.get_shared_client().post(
                f"{self.futuris_url}/v1/friday/scenario",
                json=payload,
                headers={"X-API-Key": self.futuris_key, "Content-Type": "application/json"},
                timeout=30.0,
            )
            if response.status_code != 200:
                await breaker.record_failure()

                return {"success": False, "metadata": {"error": f"http_{response.status_code}"}}
            await breaker.record_success()
            data = response.json()
            return {"success": True, "metadata": {"scenario_response": data}}
        except Exception as exc:
            await breaker.record_failure(exc)
            return {"success": False, "metadata": {"error": _error_text(exc)}}

    async def ask_vyralx(self, query: str) -> dict[str, Any]:
        """Reports VyralX health and queue status; it never creates or publishes content."""
        breaker = self.get_circuit_breaker("vyralx")
        if not await breaker.can_execute():
            return {
                "reply": "🎬 [VYRALX // CIRCUIT OPEN] Requests blocked to protect fleet stability.",
                "metadata": {"agent_id": "vyralx", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        if not self.vyralx_url:
            return {
                "reply": "VyralX is not configured; no network request was attempted.",
                "metadata": {"agent_id": "vyralx", "error": "base_url_not_configured"},
                "success": False,
            }

        headers = {}
        if self.vyralx_key:
            headers = {
                "X-API-Key": self.vyralx_key,
                "Authorization": f"Bearer {self.vyralx_key}",
            }
        client = self.get_shared_client()
        try:
            health = await client.get(
                f"{self.vyralx_url}/health",
                headers=headers,
                timeout=8.0,
                follow_redirects=False,
            )
            if health.status_code != 200:
                if health.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": f"VyralX health check returned HTTP {health.status_code}.",
                    "metadata": {"agent_id": "vyralx", "error": f"HTTP {health.status_code}"},
                    "success": False,
                }

            queue_summary = "Task queue not checked because the VyralX API key is not configured."
            task_count = None
            statuses: list[str] = []
            if self.vyralx_key:
                tasks_response = await client.get(
                    f"{self.vyralx_url}/api/v1/tasks",
                    params={"limit": 5},
                    headers=headers,
                    timeout=5.0,
                    follow_redirects=False,
                )
                if tasks_response.status_code == 200:
                    data = tasks_response.json()
                    if isinstance(data, dict):
                        task_count = data.get("count")
                        items = data.get("items", [])
                        if isinstance(items, list):
                            statuses = [
                                str(item.get("status", "unknown"))
                                for item in items[:5]
                                if isinstance(item, dict)
                            ]
                        queue_summary = (
                            f"Recent task statuses: {', '.join(statuses) if statuses else 'no tasks returned'}; "
                            f"reported task count: {task_count if task_count is not None else 'not reported'}."
                        )
                else:
                    queue_summary = f"Health responded, but task queue inspection returned HTTP {tasks_response.status_code}."
            await breaker.record_success()
            health_data = health.json() if health.headers.get("content-type", "").startswith("application/json") else {}
            version = health_data.get("version", "not reported") if isinstance(health_data, dict) else "not reported"
            reply = (
                "🎬 [VYRALX STATUS RESPONSE]\n"
                f"Process status: {health_data.get('status', 'not reported') if isinstance(health_data, dict) else 'not reported'} | "
                f"Version: {version}\n{queue_summary}\n"
                "This was a status query only; no video task was submitted and no publishing action was taken."
            )
            return {
                "reply": reply,
                "metadata": {
                    "agent_id": "vyralx", "agent_name": "VyralX",
                    "version": version, "task_count": task_count, "recent_task_statuses": statuses,
                    "endpoint_response_received": True, "task_completion_verified": False,
                    "content_task_submitted": False, "publishing_performed": False,
                },
            }
        except Exception as exc:
            await breaker.record_failure(exc)
            return {
                "reply": f"VyralX status query failed ({type(exc).__name__}).",
                "metadata": {"agent_id": "vyralx", "error": type(exc).__name__},
                "success": False,
            }

    async def fetch_vyralx_task(self, task_id: str) -> dict[str, Any] | None:
        """Read one VyralX agent task (status + result) by id.

        TASK-VYR-002: VyralX tasks are asynchronous — POST /api/v1/tasks
        returns 202/queued and the worker completes the task later. The
        generic chat delegation path polls this endpoint so the owner gets
        VyralX's real finished output, not a bare "pending". Returns None
        when the task cannot be read (not configured, HTTP error, transport
        failure); callers must treat None as "unknown", never as success.
        """
        if not self.vyralx_url or not self.vyralx_key or not task_id:
            return None
        headers = {
            "X-API-Key": self.vyralx_key,
            "Authorization": f"Bearer {self.vyralx_key}",
        }
        try:
            resp = await self.get_shared_client().get(
                f"{self.vyralx_url}/api/v1/tasks/{task_id}",
                headers=headers,
                timeout=8.0,
                follow_redirects=False,
            )
        except Exception:
            return None
        if resp.status_code != 200:
            return None
        try:
            data = resp.json()
        except Exception:
            return None
        return data if isinstance(data, dict) else None

    async def get_fleet_summary(self) -> dict[str, Any]:
        """Generates a complete real-time status matrix across all 9 agents."""
        # TASK-REL-007D: respect the probe cache — a status question does
        # not need a 9-probe sweep when one ran seconds ago.
        statuses = await self.get_all_statuses()
        online_count = sum(1 for s in statuses if s.status == "ONLINE")
        total_count = len(statuses)

        lines = [
            "🌐 [FRIDAY UNIVERSE // FLEET STATUS MATRIX]",
            f"Master Fleet Status: {online_count}/{total_count} AGENTS ACTIVE // OPERATOR: SURENDRA\n",
            f"{'AGENT':<12} | {'STATUS':<8} | {'PING':<8} | {'ROLE':<24}",
            "-" * 60,
        ]
        for s in statuses:
            lines.append(f"{s.icon} {s.name:<9} | {s.status:<8} | {s.latency_ms}ms{'':<3} | {s.role:<24}")

        lines.append("-" * 60)
        # This line used to be unconditional. The matrix above it said
        # "0/8 AGENTS ACTIVE" and the sentence underneath still claimed
        # "All microservices connected and synchronized with FRIDAY Central
        # Core." A status report whose summary contradicts its own table is
        # worse than no summary: the reader trusts the sentence.
        # TASK-REL-067: ONLINE means "all required capabilities ok" now, so
        # the middle branches must not read it as "answered": a fleet of
        # pre-contract peers answers (REACHABLE) while online_count is 0.
        reachable_count = sum(1 for s in statuses if s.status == "REACHABLE")
        degraded_count = sum(1 for s in statuses if s.status == "DEGRADED")
        unreachable_count = sum(1 for s in statuses if s.status == "UNREACHABLE")
        answered_count = online_count + reachable_count + degraded_count
        if online_count == total_count and total_count:
            lines.append("All microservices connected and synchronized with FRIDAY Central Core.")
        elif answered_count == 0:
            lines.append(
                "No peer microservice answered from this machine. Nothing above was reached; the "
                "statuses are connection attempts, not confirmations."
            )
        else:
            lines.append(
                f"{online_count} of {total_count} microservices report all required capabilities ok "
                f"({reachable_count} reachable with capability unknown, {degraded_count} degraded, "
                f"{unreachable_count} unreachable). Treat the UNREACHABLE rows as unverified, not as healthy."
            )

        return {
            "reply": "\n".join(lines),
            "metadata": {
                "fleet_status": "ACTIVE",
                "online_count": online_count,
                "total_count": total_count,
                "agents": [s.__dict__ for s in statuses],
            },
        }

    async def dispatch_directive(self, directive: str) -> dict[str, Any]:
        """Intelligently routes a natural language directive to the target specialist agent."""
        d = directive.lower().strip()

        if any(k in d for k in ["fleet", "all agents", "status matrix", "check all agents", "universe status"]):
            return await self.get_fleet_summary()
        elif any(k in d for k in ["trading", "trade", "stratex", "binance", "portfolio", "pnl", "cash", "crypto"]):
            return await self.ask_stratex(directive)
        elif any(k in d for k in ["security", "sentinel", "posture", "vulnerability", "threat", "audit", "cyber"]):
            return await self.ask_sentinel(directive)
        elif any(k in d for k in ["code", "forge", "software", "swe", "engineering", "tasks", "synthesize", "compile"]):
            return await self.ask_forge(directive)

        elif any(k in d for k in ["web", "cortex", "traffic", "leads", "crawler", "scraper", "growth"]):
            return await self.ask_cortex(directive)
        elif any(k in d for k in ["forecast", "predict", "futuris", "calibration", "brier", "probabilities"]):
            return await self.ask_futuris(directive)
        elif any(k in d for k in ["research", "intelx", "evidence", "contradiction", "sources", "claims"]):
            return await self.ask_intelx(directive)
        elif any(k in d for k in ["memory", "memora", "recall", "remember", "context"]):
            return await self.ask_memora(directive)
        elif any(k in d for k in ["vyralx", "video agent status", "youtube production status"]):
            return await self.ask_vyralx(directive)
        else:
            return await self.ask_inference(directive)

    async def dispatch_task(self, envelope: TaskEnvelope) -> TaskResult:
        """Dispatches a structured TaskEnvelope to any peer agent in the FRIDAY Universe."""
        t0 = time.time()
        target = envelope.target_agent.lower().strip()
        breaker = self.get_circuit_breaker(target)
        if not await breaker.can_execute():
            return TaskResult(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status=TaskStatus.BLOCKED,
                error=f"Circuit breaker for peer '{target}' is OPEN. Requests blocked to protect mesh stability.",
                execution_time_ms=0,
            )

        client = self.get_shared_client()
        contract_endpoint_used = True

        try:
            if target == "inference":
                url = f"{self.inference_url}/v1/task/execute"
                headers = {"X-FRIDAY-API-Key": self.inference_key, "Content-Type": "application/json"}
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=20.0)
                if resp.status_code == 404:
                    alt_url = f"{self.inference_url}/v1/agent/assist"
                    valid_task_types = {"code", "architecture", "security", "market", "debugging", "review"}
                    ttype = envelope.action if envelope.action in valid_task_types else "general"
                    alt_payload = {
                        "caller_agent": envelope.source_agent,
                        "task_type": ttype,
                        "prompt": str(envelope.payload.get("prompt", envelope.payload.get("question", str(envelope.payload)))),
                        "fast_lane": True,
                        "max_tokens": 120,
                    }
                    resp = await client.post(alt_url, json=alt_payload, headers=headers, timeout=20.0)

            elif target == "memora":
                url = f"{self.memora_url}/v1/task/execute"
                headers = {"Authorization": f"Bearer {self.memora_key}", "X-Agent-Name": envelope.source_agent, "Content-Type": "application/json"}
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=10.0)
                if resp.status_code in (404, 405):
                    if envelope.action in ("store", "remember", "add"):
                        return TaskResult(
                            task_id=envelope.task_id,
                            target_agent=envelope.target_agent,
                            status=TaskStatus.BLOCKED,
                            error="Memora task endpoint is unavailable; refusing an unscoped legacy memory write.",
                            execution_time_ms=int((time.time() - t0) * 1000),
                        )
                    else:
                        contract_endpoint_used = False
                        alt_url = f"{self.memora_url}/v1/context"
                        alt_payload = {
                            "task_query": str(envelope.payload.get("query", envelope.payload.get("prompt", "context"))),
                            "token_budget": 1000,
                        }
                        resp = await client.post(alt_url, json=alt_payload, headers=headers, timeout=10.0)

            elif target == "stratex":
                url = f"{self.stratex_url}/v1/task/execute"
                headers = {"X-API-Key": self.stratex_key, "Authorization": f"Bearer {self.stratex_key}", "Content-Type": "application/json"}
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=STRATEX_TASK_TIMEOUT_S)
                if resp.status_code in (404, 405):
                    contract_endpoint_used = False
                    alt_url = f"{self.stratex_url}/api/engine-health"
                    resp = await client.get(alt_url, headers=headers, timeout=10.0)

            elif target == "intelx":
                url = f"{self.intelx_url}/v1/task/execute"
                headers = {"Authorization": f"Bearer {self.intelx_key}", "Content-Type": "application/json"}
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=115.0 if envelope.action == "research_live" else 15.0)
                if resp.status_code in (404, 405) and envelope.action != "research_live":
                    contract_endpoint_used = False
                    alt_url = f"{self.intelx_url}/api/v1/friday-universe/intelligence?agent={envelope.source_agent}&limit=5"
                    resp = await client.get(alt_url, headers=headers, timeout=15.0)

            elif target == "futuris":
                headers = {"X-API-Key": self.futuris_key, "Content-Type": "application/json"}
                try:
                    resp = await client.post(f"{self.futuris_local_url}/v1/task/execute", json=envelope.model_dump(), headers=headers, timeout=2.0)
                except Exception:
                    resp = await client.post(f"{self.futuris_url}/v1/task/execute", json=envelope.model_dump(), headers=headers, timeout=5.0)
                if resp.status_code in (404, 405):
                    contract_endpoint_used = False
                    try:
                        resp = await client.get(f"{self.futuris_local_url}/v1/friday/calibration", headers=headers, timeout=2.0)
                    except Exception:
                        resp = await client.get(f"{self.futuris_url}/v1/friday/calibration", headers=headers, timeout=5.0)

            elif target == "cortex":
                headers = {"X-Friday-Api-Key": self.cortex_key, "Content-Type": "application/json"}
                url = f"{self.cortex_url}/v1/task/execute"
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=10.0)

            elif target == "forge":
                url = f"{self.forge_url}/api/v1/forge/delegate"
                headers = {"Authorization": f"Bearer {self.forge_key}", "Content-Type": "application/json"}
                resp = await client.post(url, json=envelope.model_dump(), headers=headers, timeout=210.0 if envelope.payload.get("execute_now") else 15.0)

            elif target == "sentinel":
                url = f"{self.sentinel_url}/api/v1/friday/delegate"
                headers = {"X-API-Key": self.sentinel_key, "Authorization": f"Bearer {self.sentinel_key}", "Content-Type": "application/json"}
                sentinel_payload = envelope.model_dump()
                if sentinel_payload.get("capability") not in ("sentinel.security_assessment", "sentinel.reconnaissance", "sentinel.incident_investigation"):
                    sentinel_payload["capability"] = "sentinel.security_assessment"
                resp = await client.post(url, json=sentinel_payload, headers=headers, timeout=10.0)

            elif target == "vyralx":
                supported_types = {
                    "discover.youtube", "discover.pexels", "content.generate",
                    "content.voiceover", "project.create", "render.create", "publish.request",
                }
                requested_type = str(
                    envelope.payload.get("task_type") or envelope.action or envelope.capability
                ).strip().lower()
                # VyralX's manifest advertises vyralx-prefixed capability
                # names (vyralx.content.generate); its task API takes the
                # bare type. Normalize so both spellings hit one contract
                # ("vyralx.task" normalizes to the generic "task").
                if requested_type.startswith("vyralx."):
                    requested_type = requested_type.removeprefix("vyralx.")

                raw_input = envelope.payload.get("input")
                task_input: dict[str, Any] | None = None
                if requested_type in {"execute", "task", "generic", ""}:
                    # TASK-VYR-002: generic delegation (the chat tool's
                    # action="execute" / capability="vyralx.task") used to
                    # fall into the BLOCKED below without any HTTP call.
                    # Translate the free-text task into a real capability.
                    if isinstance(raw_input, dict) and raw_input.get("topic"):
                        requested_type = "content.generate"
                        task_input = raw_input
                    elif isinstance(raw_input, dict) and raw_input.get("query"):
                        requested_type = "discover.youtube"
                        task_input = raw_input
                    else:
                        task_text = str(
                            envelope.payload.get("task")
                            or envelope.payload.get("prompt")
                            or envelope.objective
                            or ""
                        ).strip()
                        translated_type, translated = _translate_vyralx_generic_task(task_text)
                        if translated_type is None:
                            return TaskResult(
                                task_id=envelope.task_id,
                                target_agent=envelope.target_agent,
                                status=TaskStatus.BLOCKED,
                                error=translated,
                                execution_time_ms=int((time.time() - t0) * 1000),
                            )
                        requested_type = translated_type
                        # Carry extra structured fields the caller supplied
                        # (e.g. video_format) alongside the translated brief.
                        task_input = {
                            key: value
                            for key, value in envelope.payload.items()
                            if key not in {"task_type", "correlation_id", "task", "prompt"}
                        }
                        task_input.update(translated)
                elif requested_type not in supported_types:
                    return TaskResult(
                        task_id=envelope.task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.BLOCKED,
                        error=(
                            "Unsupported VyralX task type. Use one of: "
                            + ", ".join(sorted(supported_types))
                            + ". No task was submitted."
                        ),
                        execution_time_ms=int((time.time() - t0) * 1000),
                    )
                if not self.vyralx_url or not self.vyralx_key:
                    return TaskResult(
                        task_id=envelope.task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.BLOCKED,
                        error="VyralX base URL/API key is not configured; no request was sent.",
                        execution_time_ms=int((time.time() - t0) * 1000),
                    )

                if task_input is None:
                    if raw_input is not None:
                        if not isinstance(raw_input, dict):
                            return TaskResult(
                                task_id=envelope.task_id,
                                target_agent=envelope.target_agent,
                                status=TaskStatus.BLOCKED,

                                error="VyralX input must be a JSON object; no task was submitted.",
                                execution_time_ms=int((time.time() - t0) * 1000),
                            )
                        task_input = raw_input
                    else:
                        task_input = {
                            key: value
                            for key, value in envelope.payload.items()
                            if key not in {"task_type", "correlation_id"}
                        }

                correlation_id = str(
                    envelope.payload.get("correlation_id")
                    or envelope.trace_id
                    or envelope.request_id
                    or envelope.task_id
                )[:120]
                vyralx_payload = {
                    "task_id": envelope.task_id,
                    "task_type": requested_type,
                    "correlation_id": correlation_id,
                    "input": task_input,
                }
                headers = {
                    "X-API-Key": self.vyralx_key,
                    "Authorization": f"Bearer {self.vyralx_key}",
                    "Content-Type": "application/json",
                }
                resp = await client.post(
                    f"{self.vyralx_url}/api/v1/tasks",
                    json=vyralx_payload,
                    headers=headers,
                    timeout=10.0,
                    follow_redirects=False,
                )

            else:
                lat = int((time.time() - t0) * 1000)
                return TaskResult(
                    task_id=envelope.task_id,
                    target_agent=envelope.target_agent,
                    status=TaskStatus.ERROR,
                    error=f"Unknown target agent '{target}'",
                    execution_time_ms=lat,
                )

            lat = int((time.time() - t0) * 1000)
            if resp.status_code in (200, 201, 202):
                await breaker.record_success()
                res_data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"text": resp.text}
                if resp.status_code == 202:
                    pending_task_id = (
                        str(res_data.get("task_id") or envelope.task_id)
                        if isinstance(res_data, dict)
                        else envelope.task_id
                    )
                    return TaskResult(
                        task_id=pending_task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.PENDING,
                        result=res_data if isinstance(res_data, dict) else {"data": res_data},
                        summary=f"{target} accepted the request; completion is pending verification.",
                        execution_time_ms=lat,
                    )
                if not contract_endpoint_used:
                    return TaskResult(
                        task_id=envelope.task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.DEGRADED,
                        result=res_data if isinstance(res_data, dict) else {"data": res_data},
                        summary=f"A legacy status/context endpoint responded for {target}; task execution was not confirmed.",
                        error="task_completion_unverified",
                        execution_time_ms=lat,
                    )
                state = str(res_data.get("state", res_data.get("status", ""))).strip().lower() if isinstance(res_data, dict) else ""
                result_data = res_data if isinstance(res_data, dict) else {"data": res_data}
                returned_task_id = str(result_data.get("task_id") or envelope.task_id)
                if state in {"pending", "queued", "running", "waiting_approval", "awaiting_approval", "accepted"}:
                    return TaskResult(
                        task_id=returned_task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.PENDING,
                        result=result_data,
                        summary=f"{target} accepted the request; completion is pending verification.",
                        execution_time_ms=lat,
                    )

                if state == "planned":
                    # TASK-REL-019: Forge plan_only mode delivers a plan and
                    # deliberately executes nothing. Surface exactly that —
                    # never as a completed build (no receipt exists, by
                    # design) and never as a mysterious unverified response.
                    return TaskResult(
                        task_id=returned_task_id,
                        target_agent=envelope.target_agent,
                        status=TaskStatus.DEGRADED,
                        result=result_data,
                        summary=(
                            f"{target} produced a plan only (plan_only mode); "
                            "nothing was executed or verified."
                        ),
                        error="plan_only_no_execution",
                        execution_time_ms=lat,
                    )

                raw_receipt = result_data.get("receipt")
                receipt: ActionReceipt | None = None
                if isinstance(raw_receipt, dict):
                    try:
                        receipt = ActionReceipt(**raw_receipt)
                    except Exception:
                        receipt = None

                # A status string or model answer is not a completion receipt.
                # Use the same strict verifier as the receipt-aware peer mesh.
                from friday.cognition.mesh import verify_receipt

                candidate_status = {
                    "error": TaskStatus.ERROR,
                    "failed": TaskStatus.ERROR,
                    "failure": TaskStatus.ERROR,
                    "partial_failure": TaskStatus.ERROR,
                    "blocked": TaskStatus.BLOCKED,
                    "cancelled": TaskStatus.CANCELLED,
                    "degraded": TaskStatus.DEGRADED,
                }.get(state, TaskStatus.SUCCESS)
                candidate = TaskResult(
                    task_id=returned_task_id,
                    target_agent=envelope.target_agent,
                    status=candidate_status,
                    result=result_data.get("result", {}) if isinstance(result_data.get("result"), dict) else {},
                    summary=str(result_data.get("summary") or result_data.get("message") or ""),
                    receipt=receipt,
                    execution_time_ms=lat,
                )
                verdict = verify_receipt(envelope, candidate)
                if candidate_status not in {TaskStatus.SUCCESS}:
                    # Explicit peer failure is evidence of failure, not missing
                    # success certification. Keep its cause and task reference.
                    result_status = candidate_status
                    summary = candidate.summary or f"{target} reported {state}."
                    error = str(result_data.get("error") or f"peer_{state}")
                elif verdict.ok:
                    result_status = TaskStatus.SUCCESS
                    summary = candidate.summary or f"Task '{envelope.action}' completed by {target} in {lat}ms."
                    error = None
                else:
                    result_status = TaskStatus.DEGRADED
                    summary = f"{target} responded, but task completion is unverified: {verdict.reason}."
                    error = "task_completion_unverified"

                return TaskResult(
                    task_id=returned_task_id,
                    target_agent=envelope.target_agent,
                    status=result_status,
                    result=result_data,
                    summary=summary,
                    error=error,
                    execution_time_ms=lat,
                    receipt=receipt,
                )
            else:
                if resp.status_code >= 500:
                    await breaker.record_failure()
                return TaskResult(
                    task_id=envelope.task_id,
                    target_agent=envelope.target_agent,
                    status=TaskStatus.ERROR,
                    error=f"HTTP {resp.status_code}: {resp.text[:200]}",
                    execution_time_ms=lat,
                )

        except Exception as e:
            await breaker.record_failure(e)
            lat = int((time.time() - t0) * 1000)
            return TaskResult(
                task_id=envelope.task_id,
                target_agent=envelope.target_agent,
                status=TaskStatus.ERROR,
                error=(f"{type(e).__name__}: outcome unconfirmed after dispatch; check peer task history before retrying."
                       if isinstance(e, httpx.TimeoutException) else f"{type(e).__name__}: {e}"),
                execution_time_ms=lat,
            )

    # ── Batch 3 (2026-11-11): C7 / C9 / C11 first-class chat delegations ──

    async def request_vyralx_script(self, title: str, text: str) -> dict[str, Any]:
        """C7: generate a real video script via VyralX's Hyperframes engine.

        POSTs VyralX's real script pipeline (/api/v1/vyralx/engines/hyperframes/
        create-script): scene composition, pacing optimization and the HTML
        scene manifest. Script DRAFTING only — nothing is rendered or
        published by this call, and the reply says so.
        """
        breaker = self.get_circuit_breaker("vyralx")
        if not await breaker.can_execute():
            return {
                "reply": "🎬 [VYRALX // CIRCUIT OPEN] Requests blocked to protect fleet stability.",
                "metadata": {"agent_id": "vyralx", "error": "circuit_open", "status": "degraded"},
                "success": False,

            }
        if not self.vyralx_url:
            return {
                "reply": "VyralX is not configured; no script request was attempted.",
                "metadata": {"agent_id": "vyralx", "error": "base_url_not_configured"},
                "success": False,
            }
        headers = {"Content-Type": "application/json"}
        if self.vyralx_key:
            headers["X-API-Key"] = self.vyralx_key
            headers["Authorization"] = f"Bearer {self.vyralx_key}"
        try:
            client = self.get_shared_client()
            resp = await client.post(
                f"{self.vyralx_url}/api/v1/vyralx/engines/hyperframes/create-script",
                json={"title": title, "text": text},
                headers=headers,
                # TASK-REL-007: script generation on the 956MB Server 2
                # host can exceed 20s cold; align with real latency like
                # the Futuris forecast budget.
                timeout=60.0,
            )
            if resp.status_code not in (200, 201):
                if resp.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": (
                        f"🎬 [VYRALX SCRIPT] VyralX answered HTTP {resp.status_code} — "
                        "the script could not be drafted. That is the real outcome."
                    ),
                    "metadata": {"agent_id": "vyralx", "error": f"http_{resp.status_code}"},
                    "success": False,
                }
            await breaker.record_success()
            data = resp.json()
            scene_count = data.get("scene_count")
            duration = data.get("total_duration")
            engine = str(data.get("engine", "Hyperframes"))
            manifest = data.get("manifest")
            scenes = manifest.get("scenes", []) if isinstance(manifest, dict) else []
            lines = [
                f"🎬 [VYRALX SCRIPT] '{data.get('title', title)}' drafted by {engine}:",
                f"• Scenes: {scene_count if scene_count is not None else 'not reported'}"
                + (f" | Total duration: {duration}s" if duration is not None else ""),
            ]
            for i, scene in enumerate(scenes[:5], 1):
                if isinstance(scene, dict):
                    lines.append(
                        f"  {i}. {scene.get('id', f'scene-{i}')} — "
                        f"{scene.get('duration', scene.get('duration_seconds', '?'))}s"
                    )
            lines.append(
                "This is a script DRAFT: nothing was rendered, uploaded or published. "
                "Publishing stays a separate, explicit owner action."
            )
            return {
                "reply": "\n".join(lines),
                "metadata": {
                    "agent_id": "vyralx",
                    "agent_name": "VyralX",
                    "scene_count": scene_count,
                    "total_duration": duration,
                    "draft_only": True,
                },
                "success": True,
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🎬 [VYRALX SCRIPT] Error connecting to VyralX: {_error_text(e)}",
                "metadata": {"agent_id": "vyralx", "error": str(e)},
                "success": False,
            }

    async def request_cortex_lead_follow_up(
        self, lead_name: str, note: str, request_id: str
    ) -> dict[str, Any]:
        """Record and read back one tenant-scoped Cortex CRM follow-up.

        This stores a CRM note only. Cortex marks it not_sent and this path
        has no email, SMS, phone, or other delivery transport.
        """
        breaker = self.get_circuit_breaker("cortex")
        if not await breaker.can_execute():
            return {
                "reply": "Cortex is unavailable; no follow-up was recorded.",
                "metadata": {"status": "degraded", "error": "circuit_open"},
                "success": False,
            }
        headers = {"X-Friday-Api-Key": self.cortex_key}
        try:
            client = self.get_shared_client()
            response = await client.post(
                f"{self.cortex_url}/v1/leads/follow-ups",
                json={
                    "lead_name": lead_name,
                    "note": note,
                    "request_id": request_id,
                },
                headers=headers,
                timeout=30.0,
            )
            if response.status_code == 409:
                detail = response.json().get("detail", {})
                if not isinstance(detail, dict) or detail.get("code") != "lead_name_ambiguous":
                    conflict = isinstance(detail, dict) and detail.get("code") == "follow_up_request_conflict"
                    return {
                        "reply": (
                            "That request ID already belongs to a different note; nothing was changed."
                            if conflict else "Cortex returned a conflict; the follow-up was not confirmed."
                        ),
                        "metadata": {
                            "status": "request_id_conflict" if conflict else "conflict",
                            "created": False,
                        },
                        "success": False,
                    }
                return {
                    "reply": (
                        f"More than one lead matches {lead_name!r}. "
                        "Please clarify which lead you mean; nothing was changed."
                    ),
                    "metadata": {
                        "status": "clarification_required",
                        "match_count": detail.get("match_count"),
                        "created": False,
                    },
                    "success": False,
                }
            if response.status_code not in (200, 201):
                if response.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": (
                        f"Cortex answered HTTP {response.status_code}; "
                        "the follow-up was not confirmed."
                    ),
                    "metadata": {
                        "status": "failed",
                        "error": f"http_{response.status_code}",
                        "created": False,
                    },
                    "success": False,
                }
            created = response.json()
            lead_id = str(created.get("lead_id") or "")
            follow_up = created.get("follow_up") or {}
            readback = await client.get(
                f"{self.cortex_url}/v1/leads/{lead_id}/follow-ups",
                headers=headers,
                timeout=30.0,
            )
            if readback.status_code != 200:
                return {
                    "reply": "Cortex recorded a result but read-back failed; outcome is unverified.",
                    "metadata": {
                        "status": "readback_failed",
                        "lead_id": lead_id,
                        "created": created.get("created"),
                    },
                    "success": False,
                }
            readback_data = readback.json()
            follow_ups = readback_data.get("follow_ups") or []
            matched = [
                item
                for item in follow_ups
                if isinstance(item, dict) and item.get("id") == follow_up.get("id")
            ]
            if (
                not lead_id
                or readback_data.get("lead_id") != lead_id
                or not follow_up.get("id")
                or len(matched) != 1
                or matched[0].get("request_id") != request_id
                or matched[0].get("note") != note
                or matched[0].get("delivery_status") != "not_sent"
            ):
                return {
                    "reply": "Cortex read-back did not confirm the requested follow-up.",
                    "metadata": {
                        "status": "readback_mismatch",
                        "lead_id": lead_id,
                        "created": created.get("created"),
                    },
                    "success": False,
                }
            await breaker.record_success()
            item = matched[0]
            return {
                "reply": (
                    f"Recorded one CRM follow-up for {lead_name} and read it back "
                    f"from Cortex (status: {item.get('delivery_status', 'unknown')})."
                ),
                "metadata": {
                    "status": "recorded",
                    "lead_id": lead_id,
                    "created": bool(created.get("created")),
                    "follow_up": item,
                    "readback_count": 1,
                },
                "success": True,
            }
        except Exception as exc:
            await breaker.record_failure(exc)
            return {
                "reply": f"Cortex follow-up failed ({_error_text(exc)}); no outcome is claimed.",
                "metadata": {"status": "failed", "error": str(exc), "created": False},
                "success": False,
            }


    async def request_cortex_web_ops(self) -> dict[str, Any]:
        """C9: real web-operations monitor via Cortex (read-only).

        GETs Cortex's FRIDAY health summary (/v1/friday/health_summary) and
        governed web-properties list (/v1/friday/properties): uptime
        indicator, incident counts, error rates, and every website under
        Cortex governance. No lead, outreach, or production operation is
        performed — this is monitoring only.
        """
        breaker = self.get_circuit_breaker("cortex")

        if not await breaker.can_execute():
            return {
                "reply": "🌐 [CORTEX // CIRCUIT OPEN] Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "cortex", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {"X-Friday-Api-Key": self.cortex_key}
        try:
            client = self.get_shared_client()
            r_health = await client.get(
                f"{self.cortex_url}/v1/friday/health_summary", headers=headers, timeout=30.0
            )
            if r_health.status_code != 200:
                if r_health.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": (
                        f"🌐 [CORTEX WEB OPS] Health summary answered HTTP {r_health.status_code} — "
                        "monitoring data could not be read. That is the real outcome."
                    ),
                    "metadata": {"agent_id": "cortex", "error": f"http_{r_health.status_code}"},
                    "success": False,
                }
            await breaker.record_success()
            health = r_health.json() if isinstance(r_health.json(), dict) else {}

            properties: list[dict[str, Any]] = []
            try:
                r_props = await client.get(
                    f"{self.cortex_url}/v1/friday/properties", headers=headers, timeout=30.0
                )
                if r_props.status_code == 200:
                    body = r_props.json()
                    if isinstance(body, dict):
                        raw = body.get("properties") or body.get("items") or body.get("websites") or []
                    elif isinstance(body, list):
                        raw = body
                    else:
                        raw = []
                    properties = [p for p in raw if isinstance(p, dict)][:10]
            except Exception:
                properties = []

            lines = [
                "🌐 [CORTEX WEB OPS MONITOR]",
                f"• Uptime indicator: {health.get('uptime_indicator', 'not reported')}",
                f"• Active incidents (24h): {health.get('recent_errors_24h', 'not reported')}"
                f" / total events {health.get('total_events_24h', 'not reported')}",
                f"• Cognitive loops today: {health.get('cognitive_loops_today', 'not reported')}",
            ]
            if properties:
                lines.append(f"• Governed web properties ({len(properties)}):")
                for p in properties:
                    lines.append(
                        f"  - {p.get('name') or p.get('property_id') or 'unnamed'} "
                        f"({p.get('url') or p.get('domain') or 'no url'})"
                        f" — {p.get('status', p.get('state', 'status not reported'))}"
                    )
            else:
                lines.append("• Governed web properties: none listed (or the properties endpoint did not respond)")
            lines.append("Read-only monitoring: no lead, outreach, or production operation was performed.")
            return {
                "reply": "\n".join(lines),
                "metadata": {
                    "agent_id": "cortex",
                    "agent_name": "Cortex",
                    "uptime_indicator": health.get("uptime_indicator"),
                    "properties_count": len(properties),
                    "read_only": True,
                },
                "success": True,
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🌐 [CORTEX WEB OPS] Error connecting to Cortex: {_error_text(e)}",
                "metadata": {"agent_id": "cortex", "error": str(e)},
                "success": False,
            }

    async def request_memora_memory_op(self, op: str, query: str = "", content: str = "", uri: str = "") -> dict[str, Any]:
        """C11: real memory operations on Memora as first-class tasks.

        op='search' -> GET /v1/context/search?query= (recall)
        op='write'  -> POST /v1/context/write {uri, content} (store)

        Every failure (auth, connection, non-2xx) is returned honestly. This
        is Memora's real context-database surface, not FRIDAY's local memory.
        """
        breaker = self.get_circuit_breaker("memora")
        if not await breaker.can_execute():
            return {
                "reply": "🧠 [MEMORA // CIRCUIT OPEN] Requests blocked to protect mesh stability.",
                "metadata": {"agent_id": "memora", "error": "circuit_open", "status": "degraded"},
                "success": False,
            }
        headers = {
            "Authorization": f"Bearer {self.memora_key}",
            "X-Agent-Name": "friday",
        }
        try:
            client = self.get_shared_client()
            if op == "write":
                resp = await client.post(
                    f"{self.memora_url}/v1/context/write",
                    json={"uri": uri or "viking://memory/friday-chat", "content": content, "tags": ["friday", "chat"]},
                    headers=headers,
                    timeout=8.0,
                )
            else:
                resp = await client.get(
                    f"{self.memora_url}/v1/context/search",
                    params={"query": query, "limit": 5},
                    headers=headers,
                    timeout=8.0,
                )
            if resp.status_code not in (200, 201):
                if resp.status_code >= 500:
                    await breaker.record_failure()
                return {
                    "reply": (
                        f"🧠 [MEMORA {op.upper()}] Memora answered HTTP {resp.status_code} — "
                        "the memory operation did not complete. That is the real outcome."
                    ),
                    "metadata": {"agent_id": "memora", "op": op, "error": f"http_{resp.status_code}"},
                    "success": False,
                }
            await breaker.record_success()
            data = resp.json() if isinstance(resp.json(), dict) else {}
            lines = [f"🧠 [MEMORA {op.upper()}] completed:"]
            if op == "write":
                lines.append(f"• Stored at: {data.get('uri', uri or 'viking://memory/friday-chat')}")
                size = data.get("bytes") or data.get("size")
                if size is not None:
                    lines.append(f"• Size: {size}")
            else:
                hits = data.get("hits") or []
                if hits:
                    lines.append(f"• {len(hits)} memory hit(s):")
                    for i, hit in enumerate(hits[:5], 1):
                        text = (hit.get("content") or hit.get("text") or hit.get("uri") or "")[:160]
                        lines.append(f"  {i}. {text}")
                else:
                    lines.append("• No memory matched that query (honest empty result).")
            return {
                "reply": "\n".join(lines),
                "metadata": {
                    "agent_id": "memora",
                    "agent_name": "Memora",
                    "op": op,
                    "hits": data.get("hits", []) if op == "search" else None,
                },
                "success": True,
            }
        except Exception as e:
            await breaker.record_failure(e)
            return {
                "reply": f"🧠 [MEMORA {op.upper()}] Error connecting to Memora: {_error_text(e)}",
                "metadata": {"agent_id": "memora", "op": op, "error": str(e)},
                "success": False,
            }


# Global singleton instance
fleet_client = FleetClient()


def get_shared_fleet_client() -> FleetClient:
    """TASK-REL-007D: the one shared FleetClient for tools and endpoints.

    Tools used to construct a fresh FleetClient per call — a cold probe
    cache and a brand-new httpx pool every time, on a 956MB box — so a
    simple status question re-probed all nine agents from scratch. The
    module singleton already exists; this is its accessor.
    """
    return fleet_client
