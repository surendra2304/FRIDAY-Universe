"""
FRIDAY/apps/core/src/friday_core/universe_dispatch_bus.py — FRIDAY Universe Dispatch Bus.

Unified task dispatch to all 9 specialist agents with circuit breakers,
retry logic, timeout enforcement, and receipt-verified delivery via real HTTP.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, TYPE_CHECKING

import ssl
import threading

import httpx
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

if TYPE_CHECKING:  # runtime import not needed: the store is duck-typed and
    # annotations are lazy (from __future__ import annotations), so loading
    # this file via importlib keeps working without the package on sys.path.
    from friday_core.task_records import TaskRecordStore
else:
    # TASK-ORCH-002: the module-level engine is wired to the shared store at
    # import time; the fallback preserves importlib single-file loading.
    try:
        from friday_core.task_records import get_shared_task_records
    except ImportError:  # pragma: no cover - importlib single-file loading
        def get_shared_task_records():  # type: ignore[misc]
            return None

router = APIRouter()


class DispatchCircuitOpen(HTTPException):
    """This attempt was rejected before handoff to the specialist."""

    def __init__(self, agent: str) -> None:
        super().__init__(status_code=503, detail=f"Circuit open for {agent}")


class AgentCompletionRequest(BaseModel):
    """Terminal execution result reported by an authenticated specialist."""

    task_id: str = Field(min_length=1, max_length=128)
    status: str = Field(min_length=1, max_length=32)
    result: str = Field(default="", max_length=20_000)
    error: str = Field(default="", max_length=3_000)


# httpx.post() builds a new client (and a new SSL context) on every call, which costs about 135 ms.
# One pooled client and one shared SSL context make a dispatch about 20x cheaper.
_SSL_CONTEXT = ssl.create_default_context()
_SYNC_CLIENT: "httpx.Client | None" = None
_SYNC_CLIENT_LOCK = threading.Lock()


def _sync_client() -> "httpx.Client":
    """Return the shared, thread-safe client used for synchronous dispatch."""
    global _SYNC_CLIENT
    if _SYNC_CLIENT is None:
        with _SYNC_CLIENT_LOCK:
            if _SYNC_CLIENT is None:
                _SYNC_CLIENT = httpx.Client(
                    verify=_SSL_CONTEXT,
                    timeout=30.0,
                    limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
                )
    return _SYNC_CLIENT


@dataclass
class TaskEnvelope:
    """A task envelope for dispatch."""
    task_id: str
    agent: str
    action: str
    payload: dict[str, Any] = field(default_factory=dict)
    priority: int = 100
    timeout_sec: float = 30.0
    created_at: float = field(default_factory=time.time)
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class TaskReceipt:
    """A receipt for a completed task."""
    task_id: str
    agent: str
    status: str  # accepted, completed, failed, timeout, error
    result: str = ""
    latency_ms: float = 0.0
    completed_at: float = 0.0
    error: str = ""


@dataclass
class AgentDispatchConfig:
    """Dispatch configuration for an agent."""
    agent_name: str
    base_url: str
    health_url: str = ""
    timeout_sec: float = 30.0
    max_retries: int = 3
    circuit_open: bool = False
    consecutive_failures: int = 0
    last_success: float = 0.0
    api_key: str = ""
    auth_header: str = "x-api-key"
    action_path: str = ""
    extra_headers: dict[str, str] = field(default_factory=dict)


class UniverseDispatchBus:
    """Unified dispatch bus for all specialist agents with real HTTP delivery.

    ``task_records`` (TASK-CORE-003) is an optional shared
    ``TaskRecordStore``. When provided, every dispatch records its lifecycle:
    ``submitted`` -> ``dispatched`` on hand-off, then ``completed`` (with the
    receipt/result summary) or ``failed`` (with the error) once the receipt
    is in. An ``accepted`` receipt (agent queued the work asynchronously)
    deliberately leaves the record at ``dispatched`` — recording completion
    would fabricate success. When the store is None (the default), dispatch
    behavior is exactly as before; retries and the circuit breaker are
    untouched either way.
    """

    def __init__(self, task_records: "TaskRecordStore | None" = None) -> None:
        self._task_records = task_records
        self._configs: dict[str, AgentDispatchConfig] = {}
        self._tasks: dict[str, TaskEnvelope] = {}
        self._receipts: dict[str, TaskReceipt] = {}
        self._dispatch_state_lock = threading.Lock()
        self._circuit_threshold: int = 3
        self._register_default_agents()

    def resolve_agent_by_capability(self, capability: str) -> str | None:
        """Resolve which agent owns a capability through the central registry."""
        try:
            from mesh.registry import AgentRegistry
            reg = AgentRegistry()
            manifests = reg.discover_by_capability(capability)
            if manifests:
                return manifests[0].name
        except Exception:
            pass
        return None

    def resolve_agent_by_intent(self, intent: str) -> str | None:
        """Resolve which agent handles an intent through the central registry."""
        try:
            from mesh.registry import AgentRegistry
            reg = AgentRegistry()
            manifests = reg.discover_by_intent(intent)
            if manifests:
                return manifests[0].name
        except Exception:
            pass
        return None

    def _register_default_agents(self) -> None:
        """Register default agent dispatch configurations."""
        # Real fleet endpoints from AGENTS.yaml (single source of truth for ports).
        # Deployed layout (TASK-VAL-006, 2026-11-22; TASK-P15-04 F1 fix,
        # 2026-11-30): S1 = 10.0.0.121 (Inference, Memora, Forge) + loopback
        # Sentinel and Cortex (127.0.0.1:8009); server 6 = 32.236.185.237
        # (IntelX :8005, Futuris :8004) — IntelX/Futuris moved off S2
        # (10.0.0.120, nothing listens there); Stratex on AWS U1 via the S1
        # SSH tunnel 127.0.0.1:18003; VyralX on AWS 16.176.9.247:8010.
        # Every value is overridable with FRIDAY_DISPATCH_<NAME>_URL.
        agents = [
            ("Inference", "http://10.0.0.121:8001"), ("Memora", "http://10.0.0.121:8002"),
            ("Stratex", "http://127.0.0.1:18003"), ("Futuris", "http://32.236.185.237:8004"),
            ("IntelX", "http://32.236.185.237:8005"), ("Forge", "http://10.0.0.121:8006"),
            ("Sentinel", "http://127.0.0.1:8008"), ("Cortex", "http://127.0.0.1:8009"),
            ("VyralX", "http://16.176.9.247:8010"),
        ]
        for name, default_base in agents:
            service = name.lower()
            key = name.upper()
            base = (
                os.getenv(f"FRIDAY_DISPATCH_{key}_URL")
                or os.getenv(f"FRIDAY_{key}_URL")
                or os.getenv(f"{key}_URL")
                or default_base
            ).rstrip("/")
            if service == "memora":
                # TASK-P19-22 (F2): Memora authenticates the CALLER identity
                # (X-Agent-Name + that agent's per-agent key, see
                # Memora/apps/api/dependencies.py AGENT_API_KEY_ENV_VARS).
                # The bus calls as FRIDAY, so resolve FRIDAY's key only.
                # The generic {KEY}_API_KEY fallback would pick
                # MEMORA_API_KEY -- Memora's own identity key -- which
                # Memora rightly rejects as "Invalid agent credentials"
                # for the friday identity. Fail closed (no key) instead.
                api_key = (
                    os.getenv("FRIDAY_DISPATCH_MEMORA_API_KEY")
                    or os.getenv("FRIDAY_API_KEY")
                    or ""
                )
            else:
                api_key = (
                    os.getenv(f"FRIDAY_DISPATCH_{key}_API_KEY")
                    or os.getenv(f"FRIDAY_{key}_API_KEY")
                    or os.getenv(f"{key}_API_KEY")
                    or ""
                )
            auth_header = os.getenv(
                f"FRIDAY_DISPATCH_{key}_AUTH_HEADER", "x-api-key"
            ).strip() or "x-api-key"
            # Every agent serves POST /v1/task/execute (see fleet_client); VyralX has its own API.
            default_action_path = "/api/v1/tasks" if service == "vyralx" else "/v1/task/execute"
            action_path = os.getenv(
                f"FRIDAY_DISPATCH_{key}_ACTION_PATH", default_action_path,
            )
            # TASK-P19-22 (F2): Memora resolves the expected key by
            # X-Agent-Name, so the bus must name its caller identity by
            # default instead of depending on an optional env header.
            extra_headers: dict[str, str] = (
                {"X-Agent-Name": "FRIDAY"} if service == "memora" else {}
            )
            # Optional extra header override, e.g.
            # FRIDAY_DISPATCH_MEMORA_EXTRA_HEADER="X-Agent-Name: FRIDAY"
            extra = os.getenv(f"FRIDAY_DISPATCH_{key}_EXTRA_HEADER", "").strip()
            if extra and ":" in extra:
                hn, hv = extra.split(":", 1)
                extra_headers[hn.strip()] = hv.strip()
            self.register_agent(
                name, base, f"{base}/health", api_key=api_key,
                auth_header=auth_header, action_path=action_path,
                extra_headers=extra_headers,
            )

    def register_agent(self, agent_name: str, base_url: str,
                       health_url: str = "", timeout_sec: float = 30.0,
                       max_retries: int = 3, api_key: str = "",
                       auth_header: str = "x-api-key",
                       action_path: str = "",
                       extra_headers: dict[str, str] | None = None) -> AgentDispatchConfig:
        """Register an agent with its endpoint and optional credential."""
        config = AgentDispatchConfig(
            agent_name=agent_name, base_url=base_url,
            health_url=health_url, timeout_sec=timeout_sec, max_retries=max_retries,
            api_key=api_key, auth_header=auth_header, action_path=action_path,
            extra_headers=dict(extra_headers or {}),
        )
        self._configs[agent_name] = config
        return config

    def _build_action_url(self, config: AgentDispatchConfig, action: str) -> str:
        """Build a configured action URL."""
        from urllib.parse import quote

        if (
            config.agent_name.lower() == "futuris"
            and action.strip().lower() in {"forecast", "create_forecast"}
            and config.action_path.rstrip("/") == "/v1/task/execute"
        ):
            # Futuris' generic task route truthfully rejects forecasts; use its
            # authenticated, evidence-gated API that persists real forecasts.
            return f"{config.base_url.rstrip('/')}/v1/forecasts"
        path = config.action_path or f"/agent/{config.agent_name.lower()}/{{action}}"
        return f"{config.base_url.rstrip('/')}/{path.lstrip('/').replace('{action}', quote(action, safe=''))}"

    @staticmethod
    def _headers(config: AgentDispatchConfig) -> dict[str, str]:
        """Attach a configured service credential when present."""
        headers = {config.auth_header: config.api_key} if config.api_key else {}
        headers.update(config.extra_headers or {})
        return headers

    @staticmethod
    def _request_payload(envelope: TaskEnvelope, config: AgentDispatchConfig) -> dict[str, Any]:
        """Adapt FRIDAY's task envelope to VyralX's documented durable task API."""
        if (
            config.agent_name.lower() == "futuris"
            and envelope.action.strip().lower() in {"forecast", "create_forecast"}
            and config.action_path.rstrip("/") == "/v1/task/execute"
        ):
            # Keep the dedicated forecast API's input validation, evidence,
            # confidence and persistence gates intact.
            return envelope.payload
        if config.agent_name.lower() == "vyralx" and config.action_path.rstrip("/") == "/api/v1/tasks":
            return {
                "task_id": envelope.task_id,
                "task_type": envelope.action,
                "input": envelope.payload,
                "correlation_id": envelope.task_id,
            }
        if config.action_path.rstrip("/") == "/v1/task/execute":
            return {
                "task_id": envelope.task_id,
                "agent": envelope.agent,
                "action": envelope.action,
                "payload": envelope.payload,
                "priority": str(envelope.priority),  # Cortex validates priority as a string
                "timeout_sec": envelope.timeout_sec,
                "source_agent": "FRIDAY",
            }
        return envelope.payload

    @staticmethod
    def _receipt_for_response(envelope: TaskEnvelope, response: httpx.Response) -> TaskReceipt | None:
        """Distinguish asynchronous acceptance from completed work."""
        if (response.status_code == 422 and envelope.agent.casefold() == "cortex"
                and envelope.action.casefold() == "recommend"):
            # The direct recommendation endpoint logs an incomplete matrix as
            # a terminal application decision. Do not retry and duplicate it,
            # or turn an ordinary incomplete request into a transport outage.
            peer_id = response.headers.get("x-cortex-decision-id", "")
            if len(peer_id) == 12 and all(c in "0123456789abcdef" for c in peer_id):
                return TaskReceipt(
                    task_id=envelope.task_id, agent=envelope.agent, status="failed",
                    latency_ms=(time.time() - envelope.created_at) * 1000,
                    completed_at=time.time(), error=f"Cortex rejected the recommendation (decision {peer_id}).",
                )
        if response.status_code == 202:
            try:
                body = response.json()
            except (ValueError, TypeError):
                body = {}
            if not isinstance(body, dict):
                body = {}
            return TaskReceipt(
                task_id=envelope.task_id, agent=envelope.agent, status="accepted",
                result=str(body.get("task_id", body.get("id", "accepted"))),
                latency_ms=(time.time() - envelope.created_at) * 1000,
            )
        if response.status_code not in (200, 201, 204):
            return None
        try:
            body = response.json() if response.content else {}
        except (ValueError, TypeError):
            body = {}
        state = str(body.get("status", "")).strip().lower() if isinstance(body, dict) else ""
        if state in {"accepted", "queued", "pending", "running"}:
            return TaskReceipt(
                task_id=envelope.task_id, agent=envelope.agent, status="accepted",
                result=str(body.get("task_id", body.get("id", body.get("status")))),
                latency_ms=(time.time() - envelope.created_at) * 1000,
            )
        if state in {"failed", "error", "timeout", "blocked", "rejected", "cancelled", "canceled"}:
            detail = body.get("error") or body.get("detail") or f"peer reported {state}"
            return TaskReceipt(
                task_id=envelope.task_id, agent=envelope.agent, status="failed",
                latency_ms=(time.time() - envelope.created_at) * 1000,
                completed_at=time.time(), error=str(detail)[:3000],
            )
        return TaskReceipt(
            task_id=envelope.task_id, agent=envelope.agent, status="completed",
            result=str(body.get("result", body.get("detail", body))) if isinstance(body, dict) else str(body),
            latency_ms=(time.time() - envelope.created_at) * 1000,
            completed_at=time.time(),
        )

    def _record_success(self, config: AgentDispatchConfig, latency_ms: float) -> None:
        """Record a successful dispatch."""
        config.last_success = time.time()
        config.consecutive_failures = 0
        config.circuit_open = False

    def _record_failure(self, config: AgentDispatchConfig) -> None:
        """Record a failed dispatch and check circuit breaker."""
        config.consecutive_failures += 1
        if config.consecutive_failures >= self._circuit_threshold:
            config.circuit_open = True

    def _record_dispatch_lifecycle(self, envelope: TaskEnvelope) -> None:
        """Create if needed, then claim the dispatch before sending."""
        if self._task_records is None:
            return
        if self._task_records.get(envelope.task_id) is None:
            try:
                self._task_records.create(
                    envelope.task_id,
                    description=f"Dispatch {envelope.action} to {envelope.agent}",
                    owner_agent=envelope.agent,
                )
            except ValueError:
                # A sibling worker may have inserted the same ID.
                if self._task_records.get(envelope.task_id) is None:
                    raise
        self._task_records.claim_dispatch(envelope.task_id, envelope.agent, envelope.created_at)

    @staticmethod
    def _receipt_summary(receipt: TaskReceipt) -> dict[str, Any]:
        """Compact, JSON-friendly summary of a receipt for a task record."""
        return {
            "task_id": receipt.task_id,
            "agent": receipt.agent,
            "status": receipt.status,
            "result": receipt.result,
            "latency_ms": receipt.latency_ms,
            "completed_at": receipt.completed_at,
            "error": receipt.error,
        }

    @staticmethod
    def _bound_dispatch(record: Any) -> dict[str, Any] | None:
        """Use an explicit dispatch claim; routing ownership alone is not enough."""
        if record is None:
            return None
        summary = record.result
        if not isinstance(summary, dict):
            return None
        source = {"dispatched": "dispatch_handoff", "completed": "dispatch_terminal_receipt",
                  "failed": "dispatch_terminal_receipt"}.get(record.status)
        if (
            source is None or summary.get("source") != source
            or summary.get("task_id") != record.task_id
            or not record.owner_agent or summary.get("agent") != record.owner_agent
            or type(summary.get("started_at")) not in (int, float)
        ):
            return None
        if source == "dispatch_terminal_receipt" and summary.get("status") != record.status:
            return None
        return summary

    @classmethod
    def _terminal_dispatch_receipt(cls, record: Any) -> TaskReceipt | None:
        summary = cls._bound_dispatch(record)
        if summary is None or summary["source"] != "dispatch_terminal_receipt":
            return None
        return TaskReceipt(**{k: summary[k] for k in (
            "task_id", "agent", "status", "result", "latency_ms", "completed_at", "error"
        )})

    def _start_dispatch(self, envelope: TaskEnvelope) -> None:
        # Receipt lookup, not a second POST, recovers an existing handoff.
        duplicate = ("Task already handed off; not sent again. Check its receipt. "
                     "Without a receipt, the outcome is unknown.")
        with self._dispatch_state_lock:
            if envelope.task_id in self._tasks:
                raise HTTPException(status_code=409, detail=duplicate)
            try:
                self._record_dispatch_lifecycle(envelope)
            except ValueError as exc:
                if str(exc) == "Task already handed off":
                    raise HTTPException(status_code=409, detail=duplicate) from exc
                if str(exc) == "The task is assigned to a different specialist":
                    raise HTTPException(status_code=409, detail=str(exc)) from exc
                raise
            self._tasks[envelope.task_id] = envelope

    def _finish_dispatch(self, receipt: TaskReceipt, started_at: float) -> TaskReceipt:
        if self._task_records is None:
            return receipt
        try:
            record = self._task_records.finish_dispatch(
                receipt.task_id, self._receipt_summary(receipt), started_at,
            )
        except (KeyError, ValueError) as exc:
            raise HTTPException(status_code=409, detail="The dispatch binding changed") from exc
        bound = self._terminal_dispatch_receipt(record)
        if bound is None:
            raise RuntimeError("Dispatch finished without a durable terminal receipt")
        return bound

    def _remember_dispatch_receipt(self, receipt: TaskReceipt) -> TaskReceipt:
        # A specialist can complete before acceptance arrives, including on
        # a different bus that has reopened the same ledger.
        with self._dispatch_state_lock:
            existing = self._receipts.get(receipt.task_id)
            if existing is not None and existing.status in {"completed", "failed"}:
                return existing
            if receipt.status in {"completed", "failed"}:
                receipt = self._finish_dispatch(receipt, self._tasks[receipt.task_id].created_at)
            elif self._task_records is not None:
                receipt = self._terminal_dispatch_receipt(
                    self._task_records.get(receipt.task_id)
                ) or receipt
            self._receipts[receipt.task_id] = receipt
            return receipt

    async def _dispatch_http(self, envelope: TaskEnvelope, config: AgentDispatchConfig) -> TaskReceipt:
        """Send real HTTP request to the agent with retry logic."""
        url = self._build_action_url(config, envelope.action)
        timeout = envelope.timeout_sec
        last_error = ""

        for attempt in range(envelope.max_retries + 1):
            envelope.retry_count = attempt
            try:
                async with httpx.AsyncClient(timeout=timeout, verify=_SSL_CONTEXT) as client:
                    resp = await client.post(
                        url, json=self._request_payload(envelope, config), headers=self._headers(config)
                    )
                    receipt = self._receipt_for_response(envelope, resp)
                    if receipt is not None:
                        # A peer's explicit negative outcome is still a valid
                        # response; it fails the task, not the transport.
                        self._record_success(config, receipt.latency_ms)
                        return receipt
                    if resp.status_code == 404:
                        last_error = f"Action '{envelope.action}' not found on {envelope.agent}"
                        break  # Don't retry 404s
                    else:
                        last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
            except httpx.TimeoutException:
                last_error = f"Timeout after {timeout}s"
            except httpx.ConnectError:
                last_error = f"Connection refused - agent not running"
            except Exception as e:
                last_error = f"{type(e).__name__}: {e}"

            if attempt < envelope.max_retries:
                await asyncio.sleep(0.5 * (attempt + 1))  # Exponential backoff

        self._record_failure(config)
        return TaskReceipt(
            task_id=envelope.task_id,
            agent=envelope.agent,
            status="failed",
            result="",
            latency_ms=(time.time() - envelope.created_at) * 1000,
            completed_at=time.time(),
            error=last_error,
        )

    @staticmethod
    def _resolve_task_id(task_id: str | None) -> str:
        """TASK-CORE-003-R1: honor a caller-threaded (router) task_id.

        One production task ID must survive router -> dispatch -> peer ->
        receipt/status, so when the caller supplies the router's ID the bus
        must not mint its own ``disp_`` ID. Without one, behavior is exactly
        as before. A blank ID fails loud instead of silently re-minting.
        """
        if task_id is None:
            return f"disp_{uuid.uuid4().hex[:12]}"
        if not str(task_id).strip():
            raise HTTPException(status_code=422, detail="task_id must be non-empty when provided")
        return str(task_id)

    async def dispatch_async(self, agent: str, action: str, payload: dict[str, Any],
                              priority: int = 100, timeout_sec: float = 0.0,
                              task_id: str | None = None) -> TaskReceipt:
        """Dispatch a task to an agent via real HTTP with retry logic."""
        config = self._configs.get(agent)
        if not config:
            raise HTTPException(status_code=404, detail=f"Agent {agent} not registered")
        if config.circuit_open:
            raise DispatchCircuitOpen(agent)

        task_id = self._resolve_task_id(task_id)
        envelope = TaskEnvelope(
            task_id=task_id, agent=agent, action=action, payload=payload,
            priority=priority,
            timeout_sec=timeout_sec or config.timeout_sec,
            max_retries=config.max_retries,
        )
        self._start_dispatch(envelope)

        receipt = await self._dispatch_http(envelope, config)
        return self._remember_dispatch_receipt(receipt)

    def dispatch(self, agent: str, action: str, payload: dict[str, Any],
                 priority: int = 100, timeout_sec: float = 0.0,
                 task_id: str | None = None) -> TaskReceipt:
        """Dispatch a task to an agent (synchronous wrapper)."""
        config = self._configs.get(agent)
        if not config:
            raise HTTPException(status_code=404, detail=f"Agent {agent} not registered")
        if config.circuit_open:
            raise HTTPException(status_code=503, detail=f"Circuit open for {agent}")

        task_id = self._resolve_task_id(task_id)
        envelope = TaskEnvelope(
            task_id=task_id, agent=agent, action=action, payload=payload,
            priority=priority,
            timeout_sec=timeout_sec or config.timeout_sec,
            max_retries=config.max_retries,
        )
        self._start_dispatch(envelope)

        start = time.time()
        # Use real HTTP with retry logic
        url = self._build_action_url(config, action)
        timeout = envelope.timeout_sec
        last_error = ""

        for attempt in range(envelope.max_retries + 1):
            envelope.retry_count = attempt
            try:
                resp = _sync_client().post(
                    url, json=self._request_payload(envelope, config), timeout=timeout,
                    headers=self._headers(config),
                )
                receipt = self._receipt_for_response(envelope, resp)
                if receipt is not None:
                    self._record_success(config, receipt.latency_ms)
                    return self._remember_dispatch_receipt(receipt)
                elif resp.status_code == 404:
                    last_error = f"Action '{action}' not found on {agent}"
                    break
                else:
                    last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
            except Exception as e:
                last_error = f"{type(e).__name__}: {e}"

            if attempt < envelope.max_retries:
                time.sleep(0.5 * (attempt + 1))

        receipt = TaskReceipt(
            task_id=task_id, agent=agent, status="failed",
            latency_ms=(time.time() - start) * 1000,
            completed_at=time.time(),
            error=last_error,
        )
        self._record_failure(config)
        return self._remember_dispatch_receipt(receipt)

    def dispatch_batch(self, tasks: list[dict[str, Any]]) -> list[TaskReceipt]:
        """Dispatch multiple tasks."""
        receipts = []
        for task in tasks:
            receipt = self.dispatch(
                task["agent"], task["action"], task.get("payload", {}),
                task.get("priority", 100), task.get("timeout_sec", 0),
                task_id=task.get("task_id"),
            )
            receipts.append(receipt)
        return receipts

    def check_circuit(self, agent: str) -> bool:
        """Check if circuit is open for an agent."""
        config = self._configs.get(agent)
        if not config:
            return True
        if config.consecutive_failures >= self._circuit_threshold:
            config.circuit_open = True
        return config.circuit_open

    def reset_circuit(self, agent: str) -> bool:
        """Reset circuit for an agent."""
        config = self._configs.get(agent)
        if not config:
            return False
        config.circuit_open = False
        config.consecutive_failures = 0
        return True

    def record_agent_completion(
        self, task_id: str, status: str, result: str = "", error: str = "",
        *, credentials: tuple[str, str] | None = None,
    ) -> TaskReceipt:
        """TASK-ORCH-002: record an agent's own completion signal.

        An ``accepted`` receipt means the agent queued the work; until now
        nothing ever closed that loop, so the task record stayed ``dispatched``
        forever. This is the agent-side callback: the agent (or the owner on
        its behalf) POSTs the final outcome and the record moves to
        ``completed``/``failed`` truthfully.

        * unknown ``task_id`` -> 404 (fail loud, never silently no-op);
        * a repeated signal for an already-terminal record is idempotent and
          returns the current receipt (agents retry callbacks; the store
          appends history, it never rewrites it);
        * only ``completed``/``failed`` are terminal outcomes; anything else
          is rejected with 422.
        """
        with self._dispatch_state_lock:
            agent, started_at = self._completion_target(task_id)
            if credentials is not None:
                self._check_completion_credentials(agent, *credentials)
            if status not in {"completed", "failed"}:
                raise HTTPException(
                    status_code=422,
                    detail=f"status must be 'completed' or 'failed', got {status!r}",
                )
            existing = self._receipts.get(task_id)
            if existing is not None and existing.status in {"completed", "failed"}:
                return existing
            now = time.time()
            receipt = self._finish_dispatch(TaskReceipt(
                task_id=task_id,
                agent=agent,
                status=status,
                result=result if status == "completed" else "",
                latency_ms=(now - started_at) * 1000,
                completed_at=now,
                error=(error or "agent reported failure") if status == "failed" else "",
            ), started_at)
            self._receipts[task_id] = receipt
            if receipt.status == "completed":
                config = self._configs.get(agent)
                if config is not None:
                    self._record_success(config, receipt.latency_ms)
            return receipt

    def _completion_target(self, task_id: str) -> tuple[str, float]:
        if self._task_records is not None:
            binding = self._bound_dispatch(self._task_records.get(task_id))
            if binding is not None:
                return binding["agent"], binding["started_at"]
        else:
            envelope = self._tasks.get(task_id)
            if envelope is not None:
                return envelope.agent, envelope.created_at
        raise HTTPException(status_code=404, detail="Task not found")

    def authorize_agent_completion(
        self, task_id: str, agent_name: str, api_key: str,
    ) -> None:
        """Authenticate the same configured specialist before and after reopen."""
        agent, _ = self._completion_target(task_id)
        self._check_completion_credentials(agent, agent_name, api_key)

    def _check_completion_credentials(self, agent: str, agent_name: str, api_key: str) -> None:
        if agent.casefold() != str(agent_name or "").strip().casefold():
            raise HTTPException(status_code=403, detail="Agent identity does not own this task")
        config = self._configs.get(agent)
        expected_key = config.api_key.strip() if config is not None else ""
        if not expected_key:
            raise HTTPException(
                status_code=503,
                detail="Completion callbacks are disabled until this agent's dispatch key is configured",
            )
        if not api_key or not hmac.compare_digest(expected_key.encode(), api_key.encode()):
            raise HTTPException(status_code=401, detail="Invalid agent completion credentials")

    def get_task_records_report(self) -> dict[str, Any]:
        """TASK-ORCH-002: expose the shared task-record lifecycle report."""
        if self._task_records is None:
            return {"enabled": False, "note": "no shared task record store wired"}
        return {"enabled": True, **self._task_records.report()}

    def get_receipt(self, task_id: str) -> dict[str, Any]:
        """Get a task receipt from memory or its durable completed record."""
        receipt = self._receipts.get(task_id)
        if receipt is not None and receipt.status in {"completed", "failed"}:
            return self._receipt_summary(receipt)

        # Another worker may have finished while this process still has an
        # earlier accepted receipt in memory.
        record = self._task_records.get(task_id) if self._task_records else None
        terminal = self._terminal_dispatch_receipt(record)
        if terminal is not None:
            return self._receipt_summary(terminal)
        if receipt is not None:
            return self._receipt_summary(receipt)

        # Older terminal records remain available for lookups.
        summary = getattr(record, "result", None)
        if record is not None and record.status == "completed" and isinstance(summary, dict):
            if (
                summary.get("task_id") == task_id
                and summary.get("agent") == record.owner_agent
                and summary.get("status") == "completed"
            ):
                return {
                    "task_id": task_id,
                    "agent": summary["agent"],
                    "status": "completed",
                    "result": summary.get("result", ""),
                    "latency_ms": summary.get("latency_ms"),
                    "completed_at": summary.get("completed_at"),
                    "error": summary.get("error", ""),
                }
            if summary.get("source") == "agent_completion_callback" and record.owner_agent:
                return {
                    "task_id": task_id,
                    "agent": record.owner_agent,
                    "status": "completed",
                    "result": summary.get("result", ""),
                    "latency_ms": summary.get("latency_ms"),
                    "completed_at": record.completed_at,
                    "error": "",
                }
        if record is not None and record.status == "failed" and record.owner_agent:
            return {
                "task_id": task_id,
                "agent": record.owner_agent,
                "status": "failed",
                "result": "",
                "latency_ms": None,
                "completed_at": record.completed_at,
                "error": record.error,
            }
        raise HTTPException(status_code=404, detail="Receipt not found")

    def get_agent_status(self, agent: str) -> dict[str, Any]:
        """Get dispatch status for an agent."""
        config = self._configs.get(agent)
        if not config:
            raise HTTPException(status_code=404, detail="Agent not found")
        return {
            "agent_name": config.agent_name,
            "base_url": config.base_url,
            "circuit_open": config.circuit_open,
            "consecutive_failures": config.consecutive_failures,
            "last_success": config.last_success,
        }

    def get_all_agent_status(self) -> list[dict[str, Any]]:
        """Get status of all registered agents."""
        return [
            {
                "agent_name": c.agent_name,
                "circuit_open": c.circuit_open,
                "consecutive_failures": c.consecutive_failures,
                "last_success": c.last_success > 0,
            }
            for c in self._configs.values()
        ]

    def get_report(self) -> dict[str, Any]:
        """Get dispatch bus report."""
        open_circuits = sum(1 for c in self._configs.values() if c.circuit_open)
        completed = sum(1 for r in self._receipts.values() if r.status == "completed")
        accepted = sum(1 for r in self._receipts.values() if r.status == "accepted")
        failed = sum(1 for r in self._receipts.values() if r.status == "failed")
        total = len(self._receipts)
        success_rate = ((completed + accepted) / total * 100) if total > 0 else 100
        return {
            "total_agents": len(self._configs),
            "circuit_open": open_circuits,
            "total_dispatches": total,
            "accepted": accepted,
            "completed": completed,
            "failed": failed,
            "success_rate_pct": round(success_rate, 1),
            "engine_status": "operational" if open_circuits == 0 else "degraded",
        }


# TASK-ORCH-002: the bus records dispatch/execution into the same
# process-wide store the task router records submission/assignment into.
engine = UniverseDispatchBus(task_records=get_shared_task_records())


@router.post("/dispatch/send")
async def dispatch_task(agent: str, action: str, payload: dict[str, Any],
                         priority: int = 100, timeout_sec: float = 0.0,
                         task_id: str | None = None):
    """Dispatch a task to a specialist agent via real HTTP.

    TASK-CORE-003-R1: pass the router task_id through so the dispatch,
    peer envelope, receipt and status all carry the one production ID.
    """
    receipt = await engine.dispatch_async(
        agent, action, payload, priority, timeout_sec, task_id=task_id,
    )
    return {
        "task_id": receipt.task_id,
        "agent": receipt.agent,
        "status": receipt.status,
        "latency_ms": receipt.latency_ms,
        "result": receipt.result,
        "error": receipt.error,
    }


@router.post("/dispatch/batch")
async def dispatch_batch(tasks: list[dict[str, Any]]):
    """Dispatch independent tasks and report a circuit-open skip for its lane."""
    outcomes: list[dict[str, Any]] = []
    for task in tasks:
        try:
            receipt = await engine.dispatch_async(
                task["agent"], task["action"], task.get("payload", {}),
                task.get("priority", 100), task.get("timeout_sec", 0),
                task_id=task.get("task_id"),
            )
        except DispatchCircuitOpen as exc:
            # An attempt outcome, not a persisted receipt: do not mark an
            # existing task failed or claim the specialist ran this attempt.
            outcomes.append({
                "task_id": task.get("task_id"), "agent": task["agent"],
                "status": "not_dispatched", "result": "", "error": exc.detail,
            })
            continue
        outcomes.append({
            "task_id": receipt.task_id, "agent": receipt.agent, "status": receipt.status,
            "result": receipt.result, "error": receipt.error,
        })
    return {"receipts": outcomes, "total": len(outcomes)}


@router.get("/dispatch/receipts/{task_id}")
async def get_receipt(task_id: str):
    """Get a task receipt."""
    return engine.get_receipt(task_id)


@router.get("/dispatch/agents")
async def list_agent_status():
    """List all agent dispatch status."""
    return {"agents": engine.get_all_agent_status()}


@router.get("/dispatch/agents/{agent_name}")
async def get_agent_status(agent_name: str):
    """Get dispatch status for a specific agent."""
    return engine.get_agent_status(agent_name)


@router.post("/dispatch/agents/{agent_name}/reset")
async def reset_circuit(agent_name: str):
    """Reset circuit for an agent."""
    if not engine.reset_circuit(agent_name):
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"agent_name": agent_name, "circuit_reset": True}


@router.get("/dispatch/report")
async def dispatch_report():
    """Get dispatch bus report."""
    return engine.get_report()


@router.post("/dispatch/completions")
async def record_agent_completion(
    body: AgentCompletionRequest,
    agent_name: str = Header(default="", alias="X-Agent-Name"),
    api_key: str = Header(default="", alias="X-API-Key"),
):
    """TASK-ORCH-002: agent-side completion callback.

    After an ``accepted`` (asynchronous) dispatch, the agent POSTs its final
    outcome here so the shared task record truthfully reaches
    ``completed``/``failed`` instead of lingering at ``dispatched`` forever.
    """
    receipt = engine.record_agent_completion(
        body.task_id, body.status, body.result, body.error,
        credentials=(agent_name, api_key),
    )
    return {
        "task_id": receipt.task_id,
        "agent": receipt.agent,
        "status": receipt.status,
        "result": receipt.result,
        "error": receipt.error,
        "recorded_via": "agent_completion_callback",
    }


@router.get("/dispatch/records/report")
async def task_records_report():
    """TASK-ORCH-002: shared task-record lifecycle report (router + bus)."""
    return engine.get_task_records_report()
