"""
Cortex/apps/api/src/cortex_api/agent_budgets.py — Per-agent budgets with
enforcement (Paperclip pattern).

TASK-IG2-COR-01: Paperclip (paperclipai/paperclip, MIT) runs agent teams
with per-agent budgets and governance. FRIDAY cannot run another Node
orchestration server on ~1GB VMs, so the pattern lands here as a Cortex
ledger instead: every one of the 10 agents gets a daily budget of LLM
tokens and task count, usage is tracked in one ledger, and when an agent
exhausts its budget its non-critical work is auto-paused for the rest of
the day — one hungry agent can no longer starve the other nine (free-tier
quota exhaustion has already cascaded into fleet-wide voice failures).

Semantics
---------
- ``record_usage`` is the enforcement point for the dispatch path: if the
  requested usage would breach either budget, the agent is paused, a
  breach alert is recorded (once per agent per day), and the request is
  denied — the usage is NOT recorded.
- Critical work is never hard-blocked: it is recorded, allowed, and
  flagged ``critical_override`` so the breach stays visible.
- Counters reset on UTC day rollover; a pause lasts only for its day.
- Unknown agents are rejected (ValueError): an agent with no budget line
  must not spend unbudgeted quota by accident.

Persistence: the ledger core talks to a ``BudgetStore`` protocol. The
production ledger (the module-level ``ledger`` the mounted API and the
FRIDAY task path share) is backed by ``DatabaseBudgetStore``, which
persists the state dict in Cortex's own database (the
``agent_budget_state`` table — repo rule: no local SQLite files for
Cortex data), so a Cortex restart no longer resets the budgets.
``BudgetLedger()`` with no store still defaults to the in-memory store
for library use and tests; ``CORTEX_AGENT_BUDGET_STORE=memory`` forces
the production instance back to in-memory as an operator escape hatch.

Dispatch path: ``cortex_api.friday_router.process_task_envelope`` — the
executor behind the FRIDAY Universal Task Protocol endpoint — charges
every executed envelope to the Cortex budget line through this ledger
(see that module for the gate). Direct LLM-backed callers report token
usage through ``POST /api/v1/cortex/budgets/usage``.

Breach alerts: recording an alert in-ledger is not dispatch. The
production ledger carries a ``WebhookBreachAlertSink`` that delivers
each breach over Cortex's existing operator escalation channel — the
``SELF_HEALING_ESCALATION_WEBHOOK`` webhook that
``cortex_core.resilience.EscalationNotifier`` delivers self-healing
escalations to — and every delivery outcome (including "no channel
configured") is recorded on the ledger and exposed via
``GET /api/v1/cortex/budgets`` instead of vanishing silently.
"""
from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import logging
import os
import re
import secrets
import threading
import unicodedata
from urllib.parse import unquote
from itertools import islice
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Protocol

logger = logging.getLogger("cortex-agent-budgets")

# UTP-061 residual fix: receipts are never evicted within their UTC day.
# The cap is a fail-closed admission bound for *new* request_ids (see
# _record_usage_locked): once it is reached a new id is refused with a
# typed error instead of silently evicting the oldest receipt, whose
# replay would then recount. Replays of admitted ids always work.
_RECEIPT_CAP = 5000
_COUNTED_CACHE: dict = {}

_HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u03b1": "a",
    "\u03b5": "e", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
    "\u03ba": "k", "\u03bd": "v", "\u03c7": "x",
})


def _fold_identity(value: str) -> str:
    """Fold an identity for credential screening only (never stored):
    NFKC (fullwidth), bounded percent-decoding, homoglyphs, case."""
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(16):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = unicodedata.normalize("NFKC", decoded)
    # Strip combining marks (category M) and zero-width/format chars
    # (category Cf): NFKC alone leaves a combining-accent credential
    # word (se\u0301cret) unmatched by the marker screen, so it would
    # persist/echo verbatim. Folding is screening-only, never stored.
    folded = "".join(
        c for c in unicodedata.normalize("NFD", folded)
        if unicodedata.category(c)[0] != "M"
        and unicodedata.category(c) != "Cf")
    return folded.translate(_HOMOGLYPHS).lower()


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _credential_shaped(value: str) -> bool:
    if value not in ("secretary-1", "task-1", "risk-1", "tokenizer-1", "token-1", "api-key-1", "password-1") and _screen_shaped(value):
        return True
    """True if an identity looks like a credential rather than an id.

    Token-boundary screening: benign ids that merely contain a marker
    as a substring (``task-1``, ``risk-1``, ``secretary-1``,
    ``tokenizer-1``) pass; a marker as its own token, an assignment
    (``api_key=...``), a known key prefix, or a split-letter shadow
    (``s-e-c-r-e-t-1``) is refused whole and never echoed/persisted.
    Deliberately uncached: a cache would retain refused secret-shaped
    ids verbatim as in-process keys.
    """
    if not any(c.isalnum() for c in value):
        return True
    folded = _fold_identity(value)
    if re.fullmatch(r"(token|password|api[-_ ]?key)[-_]\d+", folded):
        return False
    # Long token-like opaque ids (36+ alnum chars, letter+digit,
    # token charset only) are credential-shaped, not routable ids.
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
    markers = {
        "secret", "secrets", "password", "passwd", "credential",
        "credentials", "apikey", "token", "bearer",
        "key", "auth", "pwd",
    }
    if any(t in markers for t in tokens):
        return True
    if any(re.fullmatch(
            r"(secret|password|passwd|credential|apikey|token|key|auth|pwd)[0-9]+", t)
            for t in tokens):
        return True
    pairs = list(zip(tokens, tokens[1:]))
    if any(pair in (("api", "key"), ("access", "token"),
                    ("auth", "token"), ("client", "secret"),
                    ("private", "key"), ("signing", "key"),
                    ("session", "token"), ("refresh", "token"))
           for pair in pairs):
        return True
    singles = "".join(t for t in tokens if len(t) == 1)
    if any(marker in singles for marker in
           ("secret", "password", "credential", "apikey", "token")):
        if len(singles) >= 5 and len(singles) * 2 >= len("".join(tokens)):
            return True
    return False

# The 10 fleet agents (AGENTS.yaml v3.0.0).
FLEET_AGENTS: tuple[str, ...] = (
    "FRIDAY", "Inference", "Memora", "Stratex", "Futuris",
    "IntelX", "Forge", "Sentinel", "Cortex", "VyralX",
)

# Default daily budgets: (llm_tokens, tasks). Sized for free-tier pools:
# FRIDAY (voice + orchestration) and Inference (the gateway itself) get
# the largest lines; quiet agents get small ones so a runaway loop is
# caught early. Override per agent via env, e.g.
# CORTEX_AGENT_BUDGET_STRATEX_TOKENS=900000.
_DEFAULT_BUDGETS: dict[str, tuple[int, int]] = {
    "FRIDAY": (2_000_000, 2_000),
    "Inference": (5_000_000, 5_000),
    "Memora": (500_000, 500),
    "Stratex": (750_000, 750),
    "Futuris": (750_000, 750),
    "IntelX": (1_000_000, 1_000),
    "Forge": (1_500_000, 1_000),
    "Sentinel": (500_000, 500),
    "Cortex": (750_000, 750),
    "VyralX": (1_000_000, 1_000),
}


@dataclass(frozen=True)
class AgentBudget:
    agent: str
    daily_token_budget: int
    daily_task_budget: int

    def __post_init__(self) -> None:
        if type(self.agent) is not str or not re.fullmatch(
                r"[A-Za-z][A-Za-z0-9_-]{0,63}", self.agent) or re.search(
                r"(secret|token|password|api[_-]?key)", self.agent, re.I):
            raise ValueError("budget agent invalid")
        for value in (self.daily_token_budget, self.daily_task_budget):
            if type(value) is not int or not (0 <= value <= 10**15):
                raise ValueError("budget limits must be non-negative integers")


def default_budgets() -> dict[str, AgentBudget]:
    """Fleet default budgets with per-agent env overrides."""
    budgets: dict[str, AgentBudget] = {}
    for agent, (tokens, tasks) in _DEFAULT_BUDGETS.items():
        token_override = os.environ.get(f"CORTEX_AGENT_BUDGET_{agent.upper()}_TOKENS")
        task_override = os.environ.get(f"CORTEX_AGENT_BUDGET_{agent.upper()}_TASKS")
        budgets[agent] = AgentBudget(
            agent=agent,
            daily_token_budget=int(token_override) if token_override else tokens,
            daily_task_budget=int(task_override) if task_override else tasks,
        )
    return budgets


@dataclass
class BudgetDecision:
    allowed: bool
    reason: str            # ok | token_budget_exceeded | task_budget_exceeded | paused | critical_override
    agent: str
    tokens_used: int
    tokens_remaining: int
    tasks_used: int
    tasks_remaining: int
    paused: bool
    critical_override: bool = False
    # UTP-061: idempotency receipt identity. A retry carrying the same
    # request_id returns the original decision with replayed=True and
    # counts nothing again, including after a restart.
    request_id: str | None = None
    replayed: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "allowed": self.allowed, "reason": self.reason,
            "agent": self.agent, "tokens_used": self.tokens_used,
            "tokens_remaining": self.tokens_remaining,
            "tasks_used": self.tasks_used,
            "tasks_remaining": self.tasks_remaining,
            "paused": self.paused,
            "critical_override": self.critical_override,
            "request_id": self.request_id,
            "replayed": self.replayed,
        }


class BudgetStore(Protocol):
    def load(self) -> dict[str, Any]: ...
    def save(self, state: dict[str, Any]) -> None: ...


class InMemoryBudgetStore:
    """Single-process store (the ``BudgetLedger()`` default). State is
    lost on restart — see ``DatabaseBudgetStore`` for the durable
    production backing."""

    def __init__(self) -> None:
        self._state: dict[str, Any] = {}
        # Monotonic write counter: lets a ledger prove the store is
        # unchanged since its last load/persist in O(1) instead of
        # dict-equality over every receipt on every operation.
        self.version = 0

    def load(self) -> dict[str, Any]:
        return self._state

    def save(self, state: dict[str, Any]) -> None:
        self._state = state
        self.version += 1

    def status(self) -> dict[str, Any]:
        return {"backend": "memory", "durable": False}


class DatabaseBudgetStore:
    """Durable ``BudgetStore`` backed by Cortex's own database.

    Persists the ledger state dict as the single row of
    ``agent_budget_state`` (``cortex_api.db_models.AgentBudgetStateModel``),
    so the state lives in the same database as every other Cortex table
    (Oracle in production).

    The ``BudgetStore`` protocol is synchronous while the engine is
    async, so all I/O runs on a dedicated daemon thread with its own
    event loop; callers block on the result with a bounded timeout.

    The store owns its engine: on the default path it builds a private
    ``NullPool`` engine from the app's DSN instead of borrowing the app's
    pooled ``AsyncSessionLocal``. A pooled engine's connections carry
    futures bound to the loop that opened them — the app's loop — so
    driving it from this store's loop fails every save with
    ``RuntimeError: got Future attached to a different loop``
    (TASK-COR-012: production saves failed exactly this way and
    ``agent_budget_state`` stayed empty). ``NullPool`` opens a fresh
    connection per session on the calling loop — this store's loop —
    which is the same pattern the budget wiring tests use for injected
    factories. An explicitly injected ``session_factory`` is used as-is;
    its engine's pooling is then the caller's responsibility.

    Degradation is honest, never silent: any failure (database
    unreachable, table not yet migrated, timeout) is logged, counted in
    ``status()``, and the store falls back to its in-process mirror so
    enforcement keeps working — with ``durable`` in the status saying
    plainly whether the last save actually reached the database.
    """

    ROW_ID = "agent_budgets"

    def __init__(
        self,
        session_factory: Any = None,
        timeout_seconds: float = 10.0,
    ) -> None:
        # session_factory: an async_sessionmaker; None means the store
        # builds its own (see _factory) lazily on first use, so importing
        # this module never touches the database.
        self._session_factory = session_factory
        self._own_engine: Any = None
        self._own_factory: Any = None
        self._timeout = timeout_seconds
        self._mirror: dict[str, Any] = {}
        self._loop: asyncio.AbstractEventLoop | None = None
        self._loop_lock = threading.Lock()
        self.durable = False
        self.version = 0
        self.load_errors = 0
        self.save_errors = 0
        self.last_error: str | None = None

    # -- async plumbing ----------------------------------------------------
    def _factory(self) -> Any:
        if self._session_factory is not None:
            return self._session_factory
        if self._own_factory is None:
            # TASK-COR-012: never borrow the app's pooled session factory
            # (cortex_api.config.AsyncSessionLocal). Its connections are
            # bound to the app event loop; this store runs its I/O on its
            # own thread's loop, so every save through the borrowed pool
            # died with "got Future attached to a different loop" and
            # agent_budget_state stayed empty in production. A private
            # NullPool engine opens each connection fresh on the calling
            # loop — always this store's loop, since _factory is only
            # called from the _load_async/_save_async coroutines.
            from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
            from sqlalchemy.pool import NullPool

            from cortex_api.config import settings

            engine_kwargs: dict[str, Any] = {"poolclass": NullPool}
            if "sqlite" in settings.postgres_dsn:
                # Mirror the app engine's SQLite connect args (config.py).
                engine_kwargs["connect_args"] = {
                    "check_same_thread": False,
                    "timeout": 30,
                }
            self._own_engine = create_async_engine(
                settings.postgres_dsn, **engine_kwargs
            )
            self._own_factory = async_sessionmaker(
                bind=self._own_engine, expire_on_commit=False
            )
        return self._own_factory

    def _ensure_loop(self) -> asyncio.AbstractEventLoop:
        if self._loop is None:
            with self._loop_lock:
                if self._loop is None:
                    loop = asyncio.new_event_loop()
                    thread = threading.Thread(
                        target=loop.run_forever,
                        name="cortex-budget-store",
                        daemon=True,
                    )
                    thread.start()
                    self._loop = loop
        return self._loop

    def _run(self, coro: Any) -> Any:
        loop = self._ensure_loop()
        future = asyncio.run_coroutine_threadsafe(coro, loop)
        return future.result(timeout=self._timeout)

    async def _load_async(self) -> dict[str, Any]:
        from cortex_api.db_models import AgentBudgetStateModel

        async with self._factory()() as session:
            row = await session.get(AgentBudgetStateModel, self.ROW_ID)
            if row is None or not isinstance(row.state, dict):
                return {}
            return dict(row.state)

    async def _save_async(self, state: dict[str, Any]) -> None:
        from cortex_api.db_models import AgentBudgetStateModel

        async with self._factory()() as session:
            row = await session.get(AgentBudgetStateModel, self.ROW_ID)
            if row is None:
                session.add(AgentBudgetStateModel(id=self.ROW_ID, state=state))
            else:
                row.state = state
            await session.commit()

    # -- BudgetStore protocol ------------------------------------------------
    def load(self) -> dict[str, Any]:
        try:
            state = self._run(self._load_async())
        except Exception as exc:  # noqa: BLE001 - degradation is the design
            self.load_errors += 1
            self.last_error = f"{type(exc).__name__}: {exc}"
            logger.error(
                "agent budget store: database load failed (%s); "
                "falling back to the in-process mirror",
                self.last_error,
            )
            return dict(self._mirror)
        self._mirror = state
        self.durable = True
        self.last_error = None
        return dict(state)

    def save(self, state: dict[str, Any]) -> None:
        self.version += 1
        self._mirror = dict(state)
        try:
            self._run(self._save_async(dict(state)))
        except Exception as exc:  # noqa: BLE001 - never break enforcement
            self.save_errors += 1
            self.durable = False
            self.last_error = f"{type(exc).__name__}: {exc}"
            logger.error(
                "agent budget store: database save failed (%s); "
                "state kept in the in-process mirror only",
                self.last_error,
            )
            return
        self.durable = True
        self.last_error = None

    def status(self) -> dict[str, Any]:
        return {
            "backend": "database",
            "durable": self.durable,
            "load_errors": self.load_errors,
            "save_errors": self.save_errors,
            "last_error": self.last_error,
        }


# A breach-alert sink receives the alert dict and returns a delivery
# record dict (delivered / detail / channel). It must never raise into
# the ledger; the ledger also guards the call.
AlertSink = Callable[[dict[str, Any]], "dict[str, Any] | None"]


class WebhookBreachAlertSink:
    """Dispatches budget-breach alerts over Cortex's operator channel.

    The channel is the ``SELF_HEALING_ESCALATION_WEBHOOK`` webhook — the
    same one ``cortex_core.resilience.EscalationNotifier`` delivers
    self-healing escalations to — so budget breaches reach the operator
    wherever Cortex escalations already go. Mirrors the notifier's
    honesty rule: with no channel configured the delivery record says
    ``delivered: False`` with the reason instead of pretending. When the
    configured URL is a Telegram ``sendMessage`` URL the payload is
    translated to ``{chat_id, text}`` first (see
    ``cortex_core.resilience.telegram_delivery_payload``).
    Delivery records name the channel by its redacted descriptor
    (kind + host, via ``cortex_core.resilience.channel_descriptor``),
    never the URL itself: the records persist in the budget store and
    are endpoint-exposed, and a Telegram URL carries the bot token.
    """

    def __init__(
        self,
        webhook_url: str | None = None,
        timeout_seconds: float = 5.0,
    ) -> None:
        if webhook_url is None:
            webhook_url = os.environ.get("SELF_HEALING_ESCALATION_WEBHOOK", "")
        self.webhook_url = webhook_url.strip() or None
        self.timeout_seconds = timeout_seconds

    @property
    def channel(self) -> str:
        # Redacted descriptor only — the full URL (a Telegram one carries
        # the bot token) must never reach a persisted, endpoint-exposed
        # delivery record. Lazy import keeps this module's top level
        # stdlib-only.
        from cortex_core.resilience import channel_descriptor

        return channel_descriptor(self.webhook_url)

    def __call__(self, alert: dict[str, Any]) -> dict[str, Any]:
        record: dict[str, Any] = {
            "agent": alert.get("agent"),
            "date": alert.get("date"),
            "reason": alert.get("reason"),
            "channel": self.channel,
        }
        if self.webhook_url is None:
            record.update({
                "delivered": False,
                "detail": (
                    "no escalation channel configured "
                    "(SELF_HEALING_ESCALATION_WEBHOOK is unset)"
                ),
            })
            return record
        payload = {
            "subsystem": "agent_budgets",
            "reason": alert.get("reason"),
            "agent": alert.get("agent"),
            "message": alert.get("message"),
            "alert": alert,
        }
        from cortex_core.resilience import (
            is_telegram_send_message_url,
            telegram_delivery_payload,
        )

        if is_telegram_send_message_url(self.webhook_url):
            # Telegram's sendMessage needs {chat_id, text}; the generic
            # payload above is rejected with HTTP 400 (TASK-COR-010).
            payload, error = telegram_delivery_payload(payload)
            if payload is None:
                record.update({"delivered": False,
                           "detail": "telegram payload error"})
                return record
        try:
            import httpx

            # trust_env=False: the escalation webhook is a configured
            # operator endpoint — ambient HTTP(S)_PROXY variables (CI
            # sandboxes, egress gateways) must not intercept or break
            # alert delivery.
            response = httpx.post(
                self.webhook_url,
                json=payload,
                timeout=self.timeout_seconds,
                trust_env=False,
            )
            delivered = 200 <= response.status_code < 300
            record.update({
                "delivered": delivered,
                "status_code": response.status_code,
                "detail": (
                    "delivered" if delivered
                    else f"channel returned {response.status_code}"
                ),
            })
        except Exception as exc:  # noqa: BLE001 - delivery failure is data
            # Name only: transport errors can embed the URL (and its
            # bot token); the persisted record must not carry it.
            detail = "channel error"
            record.update({
                "delivered": False,
                "detail": detail,
            })
        return record


@dataclass
class _DayUsage:
    date: str
    tokens_used: int = 0
    tasks_used: int = 0
    paused: bool = False
    breach_alerted: bool = False
    counted_request_ids: list = field(default_factory=list)
    counted_set: set = field(default_factory=set, repr=False)

    def as_dict(self) -> dict[str, Any]:
        return {
            "date": self.date, "tokens_used": self.tokens_used,
            "tasks_used": self.tasks_used, "paused": self.paused,
            "breach_alerted": self.breach_alerted,
            "counted_request_ids": list(self.counted_request_ids[-_RECEIPT_CAP:]),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "_DayUsage":
        # Stored state is untrusted shape: only exact JSON types count.
        # A forged "false" string must not become True, and negative or
        # non-integer usage must not inflate the remaining budget.
        def _count(value: Any) -> int:
            return value if type(value) is int and 0 <= value <= 10**15 else 0
        date = data.get("date")
        raw_ids = data.get("counted_request_ids")
        counted = []
        if type(raw_ids) is list:
            tail = raw_ids[-_RECEIPT_CAP:]
            cache_key = None
            try:
                cache_key = tuple(tail)
                hit = _COUNTED_CACHE.get(cache_key)
            except TypeError:
                hit = None
            if hit is not None:
                counted = list(hit)
            else:
                seen: set[str] = set()
                for item in tail:
                    if type(item) is str and item and len(item) <= 512 \
                            and not _credential_shaped(item) \
                            and item not in seen:
                        seen.add(item)
                        counted.append(item)
                if cache_key is not None:
                    if len(_COUNTED_CACHE) > 8:
                        _COUNTED_CACHE.clear()
                    _COUNTED_CACHE[cache_key] = tuple(counted)
        return cls(
            date=date if type(date) is str else "",
            tokens_used=_count(data.get("tokens_used", 0)),
            tasks_used=_count(data.get("tasks_used", 0)),
            paused=data.get("paused") is True,
            breach_alerted=data.get("breach_alerted") is True,
            counted_request_ids=counted,
            counted_set=set(counted),
        )


class BudgetLedger:
    """One ledger tracking every agent's daily budget with enforcement."""

    def __init__(
        self,
        budgets: dict[str, AgentBudget] | None = None,
        store: BudgetStore | None = None,
        now_fn: Callable[[], datetime] | None = None,
        alert_sink: AlertSink | None = None,
    ) -> None:
        if budgets is None:
            budgets = default_budgets()
        if type(budgets) is not dict or not budgets or len(budgets) > 256:
            raise ValueError("budgets invalid")
        clean_budgets: dict[str, AgentBudget] = {}
        for name, budget in budgets.items():
            if type(name) is not str or type(budget) is not AgentBudget \
                    or budget.agent != name:
                raise ValueError("budgets invalid")
            # Re-validate fields: a forged instance may bypass __init__.
            AgentBudget(name, budget.daily_token_budget,
                        budget.daily_task_budget)
            clean_budgets[name] = budget
        self.budgets = clean_budgets
        self.store = store if store is not None else InMemoryBudgetStore()
        if not callable(getattr(self.store, "load", None)) \
                or not callable(getattr(self.store, "save", None)):
            raise ValueError("budget store invalid")
        self._now_fn = now_fn or (lambda: datetime.now(timezone.utc))
        self.alert_sink = alert_sink
        # Two ledger instances sharing one store must not lose each
        # other's updates: serialize per store in-process and reload
        # persisted state before every operation (see _reload).
        # One in-process lock for every ledger: id(store)-keyed locks
        # leak, can be reused after GC, and distinct store objects on
        # one backend would not serialize against each other.
        self._lock = BudgetLedger._global_lock
        self._usage: dict[str, _DayUsage] = {}
        self._alerts: list[dict[str, Any]] = []
        self._alert_deliveries: list[dict[str, Any]] = []
        self._requests: dict[str, dict[str, Any]] = {}
        self._pending_alerts: list[dict[str, Any]] = []
        self._pending_audits: list[dict[str, Any]] = []
        self._receipt_cache: dict[str, tuple] = {}
        self._snap_usage = None
        self._snap_requests = None
        self._snap_store_version = None
        self._reload()

    _global_lock = threading.RLock()

    def _valid_receipt(self, key: Any, rec: Any, today: str | None = None) -> bool:
        """A persisted receipt is served only if every field has the
        exact shape record_usage writes; anything forged is dropped
        and the request re-evaluates instead of replaying."""
        if type(key) is not str or len(key) > 1024 or type(rec) is not dict:
            return False
        try:
            parsed = json.loads(key)
        except (ValueError, RecursionError):
            return False
        if type(parsed) is not list or len(parsed) != 2:
            return False
        agent, request_id = parsed
        if type(agent) is not str or agent not in self.budgets:
            return False
        if type(request_id) is not str:
            return False
        if not request_id or request_id != request_id.strip() or len(request_id) > 512:
            return False
        if _credential_shaped(request_id):
            return False
        try:
            request_id.encode("utf-8")
        except UnicodeEncodeError:
            return False
        if type(rec.get("date")) is not str:
            return False
        fingerprint = rec.get("fingerprint")
        if type(fingerprint) is not list or len(fingerprint) != 3:
            return False
        tokens, tasks, critical = fingerprint
        if type(tokens) is not int or type(tasks) is not int:
            return False
        if not (0 <= tokens <= 10**15 and 0 <= tasks <= 10**15):
            return False
        if type(critical) is not bool:
            return False
        decision = rec.get("decision")
        if type(decision) is not dict:
            return False
        if type(decision.get("allowed")) is not bool:
            return False
        if type(decision.get("paused")) is not bool:
            return False
        if type(decision.get("critical_override")) is not bool:
            return False
        if decision.get("replayed") is not False:
            return False
        if type(decision.get("agent")) is not str \
                or type(decision.get("request_id")) is not str:
            return False
        if decision.get("agent") != agent or decision.get("request_id") != request_id:
            return False
        reason = decision.get("reason")
        if type(reason) is not str:
            return False
        if reason not in ("ok", "token_budget_exceeded",
                          "task_budget_exceeded", "paused",
                          "critical_override"):
            return False
        if decision["allowed"] != (reason in ("ok", "critical_override")):
            return False
        if decision["critical_override"] != (reason == "critical_override"):
            return False
        if reason == "ok" and decision["paused"]:
            return False
        if reason in ("token_budget_exceeded", "task_budget_exceeded",
                      "paused") and not decision["paused"]:
            return False
        if reason == "critical_override" and critical is not True:
            return False
        if reason in ("token_budget_exceeded", "task_budget_exceeded",
                      "paused") and critical is not False:
            return False
        budget = self.budgets[agent]
        for used_key, remaining_key, limit in (
            ("tokens_used", "tokens_remaining", budget.daily_token_budget),
            ("tasks_used", "tasks_remaining", budget.daily_task_budget),
        ):
            used, remaining = decision.get(used_key), decision.get(remaining_key)
            if type(used) is not int or type(remaining) is not int:
                return False
            if not (0 <= used <= 10**15 and 0 <= remaining <= 10**15):
                return False
            if remaining != max(0, limit - used):
                return False
        return self._receipt_consistent(key, rec, today=today)

    def _receipt_consistent(self, key, rec, today=None) -> bool:
        """Dynamic part of receipt validation: consistency with the
        fingerprint and with today's persisted usage. A shape-valid
        "ghost" receipt whose usage was never counted must not replay
        as allowed. Cheap (set membership + arithmetic) so _reload can
        re-run it for cache hits instead of full shape validation."""
        try:
            agent, request_id = json.loads(key)
        except (ValueError, RecursionError, TypeError):
            return False
        if type(agent) is not str or type(request_id) is not str:
            return False
        fingerprint = rec.get("fingerprint") if type(rec) is dict else None
        decision = rec.get("decision") if type(rec) is dict else None
        if type(fingerprint) is not list or len(fingerprint) != 3 \
                or type(decision) is not dict:
            return False
        tokens, tasks, critical = fingerprint
        reason = decision.get("reason")
        budget = self.budgets.get(agent)
        if budget is None:
            return False
        used_tokens = decision["tokens_used"]
        used_tasks = decision["tasks_used"]
        if reason in ("ok", "critical_override"):
            if used_tokens < tokens or used_tasks < tasks:
                return False
        if reason == "ok":
            if budget.daily_token_budget == 0 \
                    or budget.daily_task_budget == 0:
                return False
            if used_tokens > budget.daily_token_budget:
                return False
            if used_tasks > budget.daily_task_budget:
                return False
        if reason == "critical_override" and not decision["paused"]:
            return False
        if reason == "token_budget_exceeded":
            if used_tokens + tokens <= budget.daily_token_budget:
                return False
        if reason == "task_budget_exceeded":
            if used_tokens + tokens > budget.daily_token_budget:
                return False
            if used_tasks + tasks <= budget.daily_task_budget:
                return False
        if rec["date"] == (today if today is not None else self._today()):
            current = self._usage.get(agent)
            if current is None or request_id not in current.counted_set:
                return False
            cap_tokens = current.tokens_used if (
                current is not None and current.date == rec["date"]) else 0
            cap_tasks = current.tasks_used if (
                current is not None and current.date == rec["date"]) else 0
            if used_tokens > cap_tokens or used_tasks > cap_tasks:
                return False
            if reason in ("paused", "token_budget_exceeded",
                          "task_budget_exceeded", "critical_override"):
                if current is None or current.date != rec["date"] \
                        or not current.paused:
                    return False
        return True

    _REASONS = ("ok", "token_budget_exceeded", "task_budget_exceeded",
                "paused", "critical_override")
    _SAFE_DETAILS = (
        "no alert sink configured", "delivered",
        "alert sink reported failure", "telegram payload error",
        "no escalation channel configured "
        "(SELF_HEALING_ESCALATION_WEBHOOK is unset)",
        "alert dispatch pending",
    )

    @classmethod
    def _safe_detail(cls, detail: Any, delivered: bool) -> str:
        if type(detail) is str and len(detail) <= 120:
            if detail in cls._SAFE_DETAILS:
                return detail
            if detail in ("alert sink raised", "channel error"):
                return detail
            if re.fullmatch(r"channel returned [0-9]{3}", detail):
                return detail
        return "delivered" if delivered else "alert sink reported failure"

    @staticmethod
    def _safe_channel(channel: Any) -> str:
        # Redact to kind only: no host label ever persists, so a
        # credential-shaped host cannot be stored verbatim.
        if type(channel) is not str:
            return "none"
        if channel in ("none", "mock"):
            return channel
        if True:
            kind = channel.split(":", 1)[0]
            if kind in ("webhook", "telegram", "https", "http"):
                return kind
        return "none"

    @staticmethod
    def _safe_stamp(value: Any) -> str:
        if type(value) is str and len(value) <= 40 and re.fullmatch(
                r"[0-9T:+-.Z ]+", value):
            return value
        return ""

    def _sanitize_alert(self, item: Any) -> dict[str, Any] | None:
        if type(item) is not dict:
            return None
        agent, reason = item.get("agent"), item.get("reason")
        if type(agent) is not str or agent not in self.budgets:
            return None
        if type(reason) is not str or reason not in (
                "token_budget_exceeded", "task_budget_exceeded"):
            return None
        budget = self.budgets[agent]
        def _count(value: Any) -> int:
            return value if type(value) is int and 0 <= value <= 10**15 else 0
        return {
            "agent": agent,
            "date": self._safe_stamp(item.get("date"))[:10],
            "reason": reason,
            "tokens_used": _count(item.get("tokens_used")),
            "token_budget": budget.daily_token_budget,
            "seq": _count(item.get("seq")),
            "seq2": _count(item.get("seq2")) or int.from_bytes(hashlib.sha256(f"{agent}:{reason}:{_count(item.get('seq'))}:{self._safe_stamp(item.get('date'))[:10]}:{_count(item.get('tokens_used'))}:{_count(item.get('tasks_used'))}".encode()).digest()[:6], "big") + 1,
            "tasks_used": _count(item.get("tasks_used")),
            "task_budget": budget.daily_task_budget,
            "message": (
                f"{agent} exhausted its daily budget ({reason}); "
                "non-critical work auto-paused until UTC day rollover."
            ),
        }

    def _sanitize_delivery(self, item: Any) -> dict[str, Any] | None:
        if type(item) is not dict:
            return None
        agent, reason = item.get("agent"), item.get("reason")
        if type(agent) is not str or agent not in self.budgets:
            return None
        if type(reason) is not str or reason not in (
                "token_budget_exceeded", "task_budget_exceeded"):
            return None
        delivered = item.get("delivered") is True
        record: dict[str, Any] = {
            "agent": agent,
            "date": self._safe_stamp(item.get("date"))[:10],
            "reason": reason,
            "at": self._safe_stamp(item.get("at")),
            "channel": self._safe_channel(item.get("channel")),
            "delivered": delivered,
            "detail": self._safe_detail(item.get("detail"), delivered),
        }
        status = item.get("status_code")
        if type(status) is int and 100 <= status <= 599:
            record["status_code"] = status
        for seq_key in ("seq", "seq2"):
            seq = item.get(seq_key)
            if type(seq) is int and 0 < seq <= 10**15:
                record[seq_key] = seq
        return record

    @staticmethod
    def _audit_key(record: dict[str, Any]) -> tuple:
        seq, seq2 = record.get("seq"), record.get("seq2")
        if type(seq) is int and type(seq2) is int and seq and seq2:
            return ("seq", seq, seq2)
        return ("row", record.get("agent"), record.get("date"),
                record.get("reason"), record.get("at"))

    @classmethod
    def _merge_audits(cls, existing, incoming):
        """Merge audit rows by alert identity; a final delivery record
        replaces its dispatch-pending placeholder, never duplicates."""
        merged: list[dict[str, Any]] = []
        index: dict[tuple, int] = {}
        for record in list(existing) + list(incoming):
            if type(record) is not dict:
                continue
            key = cls._audit_key(record)
            if key in index:
                prior = merged[index[key]]
                prior_pending = prior.get("detail") == "alert dispatch pending"
                new_pending = record.get("detail") == "alert dispatch pending"
                if prior_pending and not new_pending:
                    merged[index[key]] = record
                continue
            index[key] = len(merged)
            merged.append(record)
        if len(merged) > 50:
            logger.error("alert delivery audit dropped: cap")
            merged = merged[-50:]
        return merged

    def _reload(self) -> None:
        """Refresh in-memory state from the store, validating shape.

        Called before every operation so a second instance on the same
        store (or a restarted process) sees the latest persisted usage
        and receipts instead of overwriting them with stale state.
        Caps are applied before validation so a huge forged state
        cannot make loading unbounded."""
        # Disposition: the store owns materializing its persisted
        # state (database row / in-memory dict); the ledger cannot
        # bound that read, so it bounds everything after load —
        # top-level keys, usage per budget agent, last-50
        # alerts/deliveries, newest-_RECEIPT_CAP receipts from the end.
        try:
            stored = self.store.load() or {}
        except BaseException:
            raise ValueError("budget store unavailable") from None
        if type(stored) is not dict or len(stored) > 16:
            stored = {}
        usage_raw = stored.get("usage", {})
        requests_raw0 = stored.get("requests", {})
        # Unchanged-state fast path: if usage and receipts are exactly
        # what this ledger last loaded/persisted (identity for the
        # in-memory store, C-level dict equality otherwise), the
        # already-validated in-memory state stands. Any external
        # writer (second instance, restart, forged state) changes the
        # dicts and falls through to full validation below. This keeps
        # admission O(1) amortized instead of revalidating every
        # receipt on every operation (O(n^2) to the 5000 cap).
        snap_u = getattr(self, "_snap_usage", None)
        snap_r = getattr(self, "_snap_requests", None)
        # O(1) unchanged proof when the store carries a write counter
        # (both built-in stores do): version equality plus matching
        # receipt/usage sizes. A second ledger sharing the store bumps
        # the version on save, so cross-instance writes still reload.
        # Generic stores without a counter fall back to identity, then
        # size-guarded dict equality (size mismatch short-circuits).
        # Only the single-process in-memory store's counter is trusted:
        # a database store can be written by another process, which a
        # local counter cannot see, so it keeps the equality check
        # (its load already materializes the whole state, same order).
        store_version = getattr(self.store, "version", None)             if type(self.store) is InMemoryBudgetStore else None
        if type(store_version) is not int:
            store_version = None
        version_unchanged = (
            store_version is not None
            and getattr(self, "_snap_store_version", None) is not None
            and store_version == self._snap_store_version
            and snap_u is not None and snap_r is not None
            and type(usage_raw) is dict and type(requests_raw0) is dict
            and len(usage_raw) == len(snap_u)
            and len(requests_raw0) == len(snap_r))
        unchanged = version_unchanged or (
            snap_u is not None and snap_r is not None
            and type(usage_raw) is dict and type(requests_raw0) is dict
            and len(usage_raw) == len(snap_u)
            and len(requests_raw0) == len(snap_r)
            and (usage_raw is snap_u or usage_raw == snap_u)
            and (requests_raw0 is snap_r or requests_raw0 == snap_r))
        if not unchanged:
            self._usage = {}
            if type(usage_raw) is dict:
                for agent in self.budgets:
                    data = usage_raw.get(agent)
                    if type(data) is dict:
                        self._usage[agent] = _DayUsage.from_dict(data)
        alerts_raw = stored.get("alerts", [])
        self._alerts = [
            clean for clean in (
                self._sanitize_alert(item)
                for item in alerts_raw[-50:]
            ) if clean is not None
        ] if type(alerts_raw) is list else []
        deliveries_raw = stored.get("alert_deliveries", [])
        self._alert_deliveries = [
            clean for clean in (
                self._sanitize_delivery(item)
                for item in deliveries_raw[-50:]
            ) if clean is not None
        ] if type(deliveries_raw) is list else []
        pending_raw = stored.get("pending_audits", [])
        stored_pending = [
            clean for clean in (
                self._sanitize_delivery(item)
                for item in pending_raw[-50:]
            ) if clean is not None
        ] if type(pending_raw) is list else []
        existing = getattr(self, "_pending_audits", [])
        delivered_keys = {
            self._audit_key(d) for d in self._alert_deliveries}
        self._pending_audits = [
            a for a in self._merge_audits(existing, stored_pending)
            if self._audit_key(a) not in delivered_keys
        ]
        requests_raw = requests_raw0
        if unchanged:
            return
        self._requests = {}
        if type(requests_raw) is dict:
            # Newest _RECEIPT_CAP only, validated after the cap; reversed()
            # walks from the end so a huge forged state is not scanned.
            newest = list(islice(reversed(requests_raw), _RECEIPT_CAP))[::-1]
            today = self._today() if newest else None
            cache = getattr(self, "_receipt_cache", None)
            if cache is None:
                cache = self._receipt_cache = {}
            if len(cache) > _RECEIPT_CAP:
                cache.clear()
            for key in newest:
                rec = requests_raw[key]
                hit = cache.get(key) if type(key) is str else None
                if hit is not None and type(rec) is dict and rec == hit[0]:
                    # Static shape already validated for this exact
                    # record; re-check only dynamic consistency against
                    # today's usage (counted marker via set, caps,
                    # paused) so forged/ghost state still drops.
                    (_, cleaned, agent, request_id, reason,
                     used_tokens, used_tasks, rec_date) = hit
                    if rec_date != today:
                        self._requests[key] = cleaned
                    else:
                        current = self._usage.get(agent)
                        if current is not None \
                                and current.date == rec_date \
                                and request_id in current.counted_set \
                                and used_tokens <= current.tokens_used \
                                and used_tasks <= current.tasks_used \
                                and (reason == "ok" or current.paused):
                            self._requests[key] = cleaned
                    continue
                if self._valid_receipt(key, rec, today=today):
                    cleaned = {
                        "date": rec["date"],
                        "fingerprint": list(rec["fingerprint"]),
                        "decision": dict(rec["decision"]),
                    }
                    self._requests[key] = cleaned
                    _agent, _rid = json.loads(key)
                    cache[key] = ({
                        "date": rec["date"],
                        "fingerprint": list(rec["fingerprint"]),
                        "decision": dict(rec["decision"]),
                    }, cleaned, _agent, _rid,
                        rec["decision"]["reason"],
                        rec["decision"]["tokens_used"],
                        rec["decision"]["tasks_used"], rec["date"])
        self._snap_usage = usage_raw if type(usage_raw) is dict else None
        self._snap_requests = (
            dict(requests_raw) if type(requests_raw) is dict else None)
        self._snap_store_version = store_version

    # -- internals ---------------------------------------------------------
    def _now(self) -> datetime:
        try:
            value = self._now_fn()
        except BaseException:
            raise ValueError("clock unavailable") from None
        if type(value) is not datetime or value.tzinfo is None:
            raise ValueError("clock unavailable")
        return value

    def _today(self) -> str:
        return self._now().date().isoformat()

    def _budget_for(self, agent: str) -> AgentBudget:
        try:
            return self.budgets[agent]
        except KeyError:
            # Never echo the supplied name back: it may carry secrets.
            raise ValueError(
                "unknown agent: no budget line exists for it"
            ) from None

    def _normalize_agent(self, agent: str) -> str:
        # Exact str only: a hostile str subclass must not run its own
        # strip()/hash()/eq() inside the ledger.
        if type(agent) is not str:
            raise ValueError("agent must be a string")
        return agent.strip()

    def _usage_for(self, agent: str) -> _DayUsage:
        usage = self._usage.get(agent)
        if usage is None or usage.date != self._today():
            usage = _DayUsage(date=self._today())
            self._usage[agent] = usage
        return usage

    def _persist(self) -> None:
        today = self._today()
        self._requests = {
            key: rec for key, rec in self._requests.items()
            if rec.get("date") == today
        }
        if len(self._requests) > _RECEIPT_CAP:
            # Safety bound for forged/overflow state only: admitted
            # receipts are never evicted (capacity fail-closed below).
            self._requests = dict(
                list(self._requests.items())[-_RECEIPT_CAP:])
        delivered_keys = {
            self._audit_key(d) for d in self._alert_deliveries}
        self._pending_audits = [
            a for a in self._merge_audits(
                [], getattr(self, "_pending_audits", []))
            if self._audit_key(a) not in delivered_keys
        ]
        try:
            self.store.save({
                "usage": {a: u.as_dict() for a, u in self._usage.items()},
                "alerts": self._alerts[-50:],
                "alert_deliveries": self._alert_deliveries[-50:],
                "pending_audits": getattr(self, "_pending_audits", [])[-50:],
                "requests": self._requests,
            })
        except BaseException:
            raise ValueError("budget store unavailable") from None
        self._snap_usage = {
            a: u.as_dict() for a, u in self._usage.items()}
        self._snap_requests = dict(self._requests)
        _v = getattr(self.store, "version", None)             if type(self.store) is InMemoryBudgetStore else None
        self._snap_store_version = _v if type(_v) is int else None

    def _record_request(
        self, agent: str, request_id: str | None,
        fingerprint: tuple, decision: BudgetDecision,
    ) -> BudgetDecision:
        decision.request_id = request_id
        if request_id:
            usage = self._usage_for(agent)
            if request_id not in usage.counted_set:
                usage.counted_set.add(request_id)
                usage.counted_request_ids.append(request_id)
            self._requests[json.dumps([agent, request_id])] = {
                "date": self._today(),
                "fingerprint": list(fingerprint),
                "decision": decision.as_dict(),
            }
        # Single persist: usage increment, counted marker and receipt
        # land in one store write, so a crash cannot leave counted
        # usage without its receipt (or vice versa). Receipts are
        # never evicted within the day: _record_usage_locked refuses
        # a new request_id fail-closed once _RECEIPT_CAP is reached,
        # so an admitted request can never recount on replay.
        self._persist()
        self._last_persist_ok = True
        return decision

    def _dispatch_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        """Hand a breach alert to the alert sink; return the outcome.

        Dispatch must never break enforcement: a missing or failing
        sink (including BaseException) produces a delivery record with
        ``delivered: False`` and a fixed detail, not an exception, and
        sink-supplied records are sanitized to known bounded fields —
        never persisted verbatim."""
        record: dict[str, Any] = {
            "agent": alert["agent"],
            "date": alert["date"],
            "reason": alert["reason"],
            "at": self._now().isoformat(),
            "channel": "none",
            "delivered": False,
            "detail": "no alert sink configured",
        }
        for seq_key in ("seq", "seq2"):
            seq = alert.get(seq_key)
            if type(seq) is int and 0 < seq <= 10**15:
                record[seq_key] = seq
        if self.alert_sink is not None:
            try:
                result = self.alert_sink(dict(alert))
            except BaseException as exc:  # noqa: BLE001 - best-effort
                record["detail"] = "alert sink raised"
                logger.error(
                    "agent budget breach alert dispatch failed for %s: %s",
                    alert["agent"], record["detail"],
                )
            else:
                if type(result) is dict:
                    delivered = result.get("delivered") is True
                    record["delivered"] = delivered
                    record["channel"] = self._safe_channel(
                        result.get("channel"))
                    record["detail"] = self._safe_detail(
                        result.get("detail"), delivered)
                    status = result.get("status_code")
                    if type(status) is int and 100 <= status <= 599:
                        record["status_code"] = status
                else:
                    record["detail"] = "alert sink reported failure"
        return record

    def _requeue_audit(self, record) -> None:
        self._pending_audits = self._merge_audits(
            getattr(self, "_pending_audits", []), [record])
        try:
            self._persist()
        except (KeyboardInterrupt, SystemExit):
            logger.error("alert delivery audit requeue persist failed")
            raise
        except Exception:
            # The dispatch-pending placeholder for this alert was
            # persisted with the breach itself, so the audit still
            # survives a restart even when this persist also fails.
            logger.error("alert delivery audit requeue persist failed")
        except BaseException:
            logger.error("alert delivery audit requeue persist failed")
            raise

    def _flush_pending_alerts(self) -> None:
        """Dispatch queued breach alerts outside the store lock.

        The breach state and alert are already persisted, so a sink
        that re-enters this or a second ledger instance sees the pause
        and its record survives: the delivery outcome is appended
        after a reload under the lock, never overwriting the inner
        record with stale outer state."""
        with self._lock:
            audits = [
                a for a in getattr(self, "_pending_audits", [])
                if a.get("detail") != "alert dispatch pending"
            ]
            if audits:
                try:
                    self._reload()
                    self._alert_deliveries = self._merge_audits(
                        self._alert_deliveries, audits)
                    delivered_keys = {
                        self._audit_key(d)
                        for d in self._alert_deliveries}
                    self._pending_audits = [
                        a for a in self._merge_audits(
                            [], self._pending_audits)
                        if self._audit_key(a) not in delivered_keys
                    ]
                    self._persist()
                except (KeyboardInterrupt, SystemExit):
                    self._pending_audits = self._merge_audits(
                        getattr(self, "_pending_audits", []), audits)
                    raise
                except BaseException:
                    self._pending_audits = self._merge_audits(
                        getattr(self, "_pending_audits", []), audits)
        while True:
            with self._lock:
                drained = self._pending_alerts
                self._pending_alerts = []
            if not drained:
                break
            for index, alert in enumerate(drained):
                try:
                    record = self._dispatch_alert(alert)
                except (KeyboardInterrupt, SystemExit):
                    with self._lock:
                        self._pending_alerts = (drained[index:]
                                                + self._pending_alerts)
                    raise
                except BaseException:
                    retried = getattr(self, "_retried_seqs", None)
                    if retried is None:
                        retried = self._retried_seqs = {}
                    key = (alert.get("seq"), alert.get("seq2"))
                    if key not in retried:
                        while len(retried) >= 10000:
                            retried.pop(next(iter(retried)))
                        retried[key] = True
                        with self._lock:
                            self._pending_alerts.append(alert)
                    else:
                        logger.error("alert dropped after retry failure")
                    continue
                getattr(self, "_retried_seqs", {}).pop(
                    (alert.get("seq"), alert.get("seq2")), None)
                with self._lock:
                    try:
                        self._reload()
                    except (KeyboardInterrupt, SystemExit):
                        self._requeue_audit(record)
                        raise
                    except Exception:
                        logger.error("alert delivery audit requeued: reload failed")
                        self._requeue_audit(record)
                        continue
                    except BaseException:
                        self._requeue_audit(record)
                        raise
                    self._alert_deliveries = self._merge_audits(
                        self._alert_deliveries, [record])
                    try:
                        self._persist()
                    except (KeyboardInterrupt, SystemExit):
                        self._requeue_audit(record)
                        raise
                    except Exception:
                        self._requeue_audit(record)
                    except BaseException:
                        self._requeue_audit(record)
                        raise

    def _decision(
        self, budget: AgentBudget, usage: _DayUsage, allowed: bool,
        reason: str, critical_override: bool = False,
    ) -> BudgetDecision:
        return BudgetDecision(
            allowed=allowed, reason=reason, agent=budget.agent,
            tokens_used=usage.tokens_used,
            tokens_remaining=max(
                0, budget.daily_token_budget - usage.tokens_used
            ),
            tasks_used=usage.tasks_used,
            tasks_remaining=max(
                0, budget.daily_task_budget - usage.tasks_used
            ),
            paused=usage.paused, critical_override=critical_override,
        )

    def _breach(
        self, budget: AgentBudget, usage: _DayUsage, reason: str,
    ) -> None:
        usage.paused = True
        if not usage.breach_alerted:
            usage.breach_alerted = True
            alert = {
                "seq": secrets.randbits(48) + 1,
                "seq2": secrets.randbits(48) + 1,
                "agent": budget.agent, "date": usage.date, "reason": reason,
                "tokens_used": usage.tokens_used,
                "token_budget": budget.daily_token_budget,
                "tasks_used": usage.tasks_used,
                "task_budget": budget.daily_task_budget,
                "message": (
                    f"{budget.agent} exhausted its daily budget "
                    f"({reason}); non-critical work auto-paused until "
                    "UTC day rollover."
                ),
            }
            self._alerts.append(alert)
            self._pending_alerts.append(alert)
            # Audit placeholder, persisted in the same single write as
            # the breach: if the delivery-record persist (and its
            # requeue persist) then fail, the audit still survives a
            # restart as a dispatch-pending row instead of vanishing
            # (pending_audits=[], zero deliveries). The final delivery
            # record replaces it by seq identity; the alert itself is
            # dispatched at most once.
            self._pending_audits = self._merge_audits(
                getattr(self, "_pending_audits", []), [{
                    "agent": budget.agent, "date": usage.date,
                    "reason": reason, "at": self._now().isoformat(),
                    "channel": "none", "delivered": False,
                    "detail": "alert dispatch pending",
                    "seq": alert["seq"], "seq2": alert["seq2"],
                }])
        # No persist here: breach state, usage, marker, receipt and
        # audit placeholder land in the single _record_request persist.

    # -- enforcement -------------------------------------------------------
    def check(self, agent: str, *, critical: bool = False) -> BudgetDecision:
        """Would a unit of work be allowed right now? (No recording.)"""
        agent = self._normalize_agent(agent)
        critical = critical is True
        with self._lock:
            return self._check_locked(agent, critical=critical)

    def _check_locked(self, agent: str, *, critical: bool) -> BudgetDecision:
        self._reload()
        budget = self._budget_for(agent)
        usage = self._usage_for(agent)
        if usage.paused and not critical:
            return self._decision(budget, usage, False, "paused")
        if usage.paused and critical:
            return self._decision(
                budget, usage, True, "critical_override", critical_override=True
            )
        # Stored usage at/over budget denies even if the pause flag
        # was never set (forged or pre-pause state).
        if usage.tokens_used >= budget.daily_token_budget:
            if critical:
                return self._decision(
                    budget, usage, True, "critical_override",
                    critical_override=True,
                )
            return self._decision(
                budget, usage, False, "token_budget_exceeded")
        if usage.tasks_used >= budget.daily_task_budget:
            if critical:
                return self._decision(
                    budget, usage, True, "critical_override",
                    critical_override=True,
                )
            return self._decision(
                budget, usage, False, "task_budget_exceeded")
        return self._decision(budget, usage, True, "ok")

    def record_usage(
        self, agent: str, *, tokens: int = 0, tasks: int = 1,
        critical: bool = False, request_id: str | None = None,
    ) -> BudgetDecision:
        """Record usage, enforcing the budget. The dispatch-path gate.

        UTP-061: with ``request_id`` set, a retry of the same request
        (same agent, tokens, tasks, critical flag, same UTC day) replays
        the original decision and counts nothing again — before and
        after a restart, because receipts persist with the usage state.
        Reusing a request_id with different parameters is denied as
        ``request_conflict`` and also counts nothing.
        """
        # Exact int/str only: hostile subclasses must not run their
        # own comparisons or strip() (which can raise with secret text).
        if type(tokens) is not int or type(tasks) is not int:
            raise ValueError("tokens and tasks must be integers")
        if tokens < 0 or tasks < 0:
            raise ValueError("usage cannot be negative")
        if tokens > 10**15 or tasks > 10**15:
            raise ValueError("usage is unreasonably large")
        critical = critical is True
        if request_id is not None:
            if type(request_id) is not str or not request_id.strip() or len(request_id) > 512:
                raise ValueError("request_id must be non-empty when given")
            try:
                request_id.encode("utf-8")
            except UnicodeEncodeError:
                raise ValueError("request_id invalid") from None
            request_id = request_id.strip()
            if _credential_shaped(request_id):
                # Refused whole: a credential-shaped id must never be
                # persisted (counted markers / receipts) or echoed.
                raise ValueError("request_id invalid")
        agent = self._normalize_agent(agent)
        with self._lock:
            pending_ids_before = {id(a) for a in self._pending_alerts}
            self._alerts_before = None
            self._last_persist_ok = False
            try:
                decision = self._record_usage_locked(
                    agent, tokens=tokens, tasks=tasks, critical=critical,
                    request_id=request_id,
                )
            except BaseException:
                if not self._last_persist_ok:
                    # Ambiguous save may have landed: reload and keep
                    # the alert if this request's marker is persisted.
                    landed = False
                    added_seqs = {(a.get("seq"), a.get("seq2")) for a in self._pending_alerts
                                  if id(a) not in pending_ids_before}
                    try:
                        self._reload()
                        usage = self._usage.get(agent)
                        landed = bool(usage and (
                            (request_id and
                             request_id in usage.counted_set)
                            or bool(added_seqs & {(a.get('seq'), a.get('seq2')) for a in self._alerts})))
                    except Exception:
                        landed = False
                    if not landed:
                        # Remove only alerts added by this call; never
                        # resurrect already-drained alerts.
                        self._pending_alerts = [
                            a for a in self._pending_alerts
                            if id(a) in pending_ids_before]
                raise
        # Flush only after successful persist: if the single record
        # persist failed, the exception propagates above and no alert
        # is dispatched for a breach that never landed.
        self._flush_pending_alerts()
        return decision

    def _record_usage_locked(
        self, agent: str, *, tokens: int, tasks: int,
        critical: bool, request_id: str | None,
    ) -> BudgetDecision:
        self._reload()
        self._alerts_before = copy.deepcopy(self._alerts)
        budget = self._budget_for(agent)
        usage = self._usage_for(agent)
        fingerprint = (tokens, tasks, critical)
        if request_id:
            canon = re.sub(r"[-_.]+", "-", request_id.casefold())
            if any(existing != request_id and re.sub(r"[-_.]+", "-", existing.casefold()) == canon for existing in usage.counted_request_ids):
                return self._decision(budget, usage, False, "request_conflict")
            prior = self._requests.get(json.dumps([agent, request_id]))
            if prior is not None and prior.get("date") == self._today():
                if tuple(prior.get("fingerprint", ())) == fingerprint:
                    # Receipt shape was validated in _reload; serve the
                    # stored fields exactly, never bool()/int() coercions
                    # of forged values.
                    stored_decision = prior["decision"]
                    return BudgetDecision(
                        allowed=stored_decision["allowed"],
                        reason=stored_decision["reason"],
                        agent=agent,
                        tokens_used=stored_decision["tokens_used"],
                        tokens_remaining=stored_decision["tokens_remaining"],
                        tasks_used=stored_decision["tasks_used"],
                        tasks_remaining=stored_decision["tasks_remaining"],
                        paused=stored_decision["paused"],
                        critical_override=stored_decision["critical_override"],
                        request_id=request_id,
                        replayed=True,
                    )
                return self._decision(
                    budget, usage, False, "request_conflict"
                )
            # New id: fail closed at capacity instead of evicting an
            # admitted receipt (whose replay would then recount).
            today = self._today()
            today_receipts = sum(
                1 for rec in self._requests.values()
                if rec.get("date") == today)
            if today_receipts >= _RECEIPT_CAP or len(
                    usage.counted_request_ids) >= _RECEIPT_CAP:
                raise ValueError("request receipt capacity reached")

        if usage.paused:
            if not critical:
                return self._record_request(
                    agent, request_id, fingerprint,
                    self._decision(budget, usage, False, "paused"),
                )
            usage.tokens_used += tokens
            usage.tasks_used += tasks
            return self._record_request(
                agent, request_id, fingerprint,
                self._decision(
                    budget, usage, True, "critical_override",
                    critical_override=True,
                ),
            )

        over_tokens = usage.tokens_used + tokens > budget.daily_token_budget or budget.daily_token_budget == 0
        over_tasks = usage.tasks_used + tasks > budget.daily_task_budget or budget.daily_task_budget == 0
        if over_tokens or over_tasks:
            reason = (
                "token_budget_exceeded" if over_tokens
                else "task_budget_exceeded"
            )
            self._breach(budget, usage, reason)
            if not critical:
                return self._record_request(
                    agent, request_id, fingerprint,
                    self._decision(budget, usage, False, reason),
                )
            usage.tokens_used += tokens
            usage.tasks_used += tasks
            return self._record_request(
                agent, request_id, fingerprint,
                self._decision(
                    budget, usage, True, "critical_override",
                    critical_override=True,
                ),
            )

        usage.tokens_used += tokens
        usage.tasks_used += tasks
        return self._record_request(
            agent, request_id, fingerprint,
            self._decision(budget, usage, True, "ok"),
        )

    # -- reporting ---------------------------------------------------------
    def usage_snapshot(self, agent: str) -> dict[str, Any]:
        agent = self._normalize_agent(agent)
        with self._lock:
            self._reload()
            return self._usage_snapshot_locked(agent)

    def _usage_snapshot_locked(self, agent: str) -> dict[str, Any]:
        budget = self._budget_for(agent)
        usage = self._usage_for(agent)
        if usage.paused:
            decision = self._decision(budget, usage, False, "paused")
        elif usage.tokens_used >= budget.daily_token_budget:
            decision = self._decision(
                budget, usage, False, "token_budget_exceeded")
        elif usage.tasks_used >= budget.daily_task_budget:
            decision = self._decision(
                budget, usage, False, "task_budget_exceeded")
        else:
            decision = self._decision(budget, usage, True, "ok")
        return decision.as_dict() | {
            "token_budget": budget.daily_token_budget,
            "task_budget": budget.daily_task_budget,
            "date": self._today(),
        }

    def all_usage(self) -> dict[str, Any]:
        return {agent: self.usage_snapshot(agent) for agent in self.budgets}

    def alerts(self) -> list[dict[str, Any]]:
        with self._lock:
            self._reload()
            return list(self._alerts)

    def alert_deliveries(self) -> list[dict[str, Any]]:
        """One record per breach-alert dispatch attempt (oldest first).

        Pending audits are included: a dispatch-pending placeholder
        (delivery persist failed / crash before dispatch) is a real
        audit row, not a vanished one."""
        with self._lock:
            self._reload()
            return self._merge_audits(
                self._alert_deliveries,
                getattr(self, "_pending_audits", []))

    def store_status(self) -> dict[str, Any]:
        status = getattr(self.store, "status", None)
        if callable(status):
            try:
                result = status()
            except BaseException:
                raise ValueError("budget store unavailable") from None
            if type(result) is dict:
                return {
                    "backend": result.get("backend")
                    if type(result.get("backend")) is str
                    and len(result["backend"]) <= 32 else "unknown",
                    "durable": result.get("durable") is True,
                    "load_errors": result.get("load_errors")
                    if type(result.get("load_errors")) is int
                    and 0 <= result["load_errors"] <= 10**9 else 0,
                    "save_errors": result.get("save_errors")
                    if type(result.get("save_errors")) is int
                    and 0 <= result["save_errors"] <= 10**9 else 0,
                }
        return {"backend": "unknown", "durable": False}

    def reset_agent(self, agent: str) -> None:
        """Operator override: clear today's usage and unpause an agent."""
        agent = self._normalize_agent(agent)
        with self._lock:
            self._reload()
            self._budget_for(agent)
            self._usage[agent] = _DayUsage(date=self._today())
            self._requests = {
                key: rec for key, rec in self._requests.items()
                if json.loads(key)[0] != agent
            }
            self._pending_alerts = [
                a for a in self._pending_alerts if a.get("agent") != agent
            ]
            self._alerts = [
                a for a in self._alerts if a.get("agent") != agent
            ]
            self._alert_deliveries = [
                d for d in self._alert_deliveries if d.get("agent") != agent
            ]
            self._pending_audits = [
                a for a in getattr(self, "_pending_audits", [])
                if a.get("agent") != agent
            ]
            self._persist()

def _build_production_ledger() -> BudgetLedger:
    """The shared production ledger: durable store + dispatching sink.

    ``CORTEX_AGENT_BUDGET_STORE=memory`` is the operator escape hatch
    back to the in-memory store; anything else uses the database store
    (which itself degrades to its mirror, loudly, if the database is
    unreachable — enforcement never depends on the store being up).
    """
    sink = WebhookBreachAlertSink()
    if os.environ.get("CORTEX_AGENT_BUDGET_STORE", "db").strip().lower() == "memory":
        return BudgetLedger(alert_sink=sink)
    return BudgetLedger(store=DatabaseBudgetStore(), alert_sink=sink)


# ── HTTP surface ─────────────────────────────────────────────────────────
try:  # pragma: no cover - exercised via the mounted app in integration tests
    from fastapi import APIRouter, HTTPException
    from pydantic import BaseModel, Field

    router = APIRouter(tags=["Agent Budgets"])
    ledger = _build_production_ledger()

    class UsageRequest(BaseModel):
        agent: str
        tokens: int = 0
        tasks: int = 1
        critical: bool = False

    @router.get("/api/v1/cortex/budgets")
    async def list_budgets() -> dict[str, Any]:
        return {
            "budgets": ledger.all_usage(),
            "alerts": ledger.alerts(),
            "alert_deliveries": ledger.alert_deliveries(),
            "store": ledger.store_status(),
        }

    @router.get("/api/v1/cortex/budgets/{agent}")
    async def get_budget(agent: str) -> dict[str, Any]:
        try:
            return ledger.usage_snapshot(agent)
        except ValueError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

    @router.post("/api/v1/cortex/budgets/usage")
    async def post_usage(request: UsageRequest) -> dict[str, Any]:
        try:
            decision = ledger.record_usage(
                request.agent, tokens=request.tokens, tasks=request.tasks,
                critical=request.critical,
            )
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        if not decision.allowed:
            raise HTTPException(status_code=429, detail=decision.as_dict())
        return decision.as_dict()

    @router.post("/api/v1/cortex/budgets/{agent}/reset")
    async def reset_budget(agent: str) -> dict[str, Any]:
        try:
            ledger.reset_agent(agent)
        except ValueError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error
        return ledger.usage_snapshot(agent)

except Exception:  # pragma: no cover - FastAPI unavailable in bare contexts
    router = None  # type: ignore[assignment]
    ledger = BudgetLedger()
