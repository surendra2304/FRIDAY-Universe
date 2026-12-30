"""Shared per-host gate for new Oracle logons.

All agent processes on one host use the same lock files under
``FRIDAY_ORACLE_LOGON_GATE_DIR`` (default ``/tmp/friday-oracle-logon-gate``).
A new logon takes one per-agent slot and one host-wide slot. The slots use
``flock``, so separate processes and separate asyncio tasks cannot open a
burst of new sessions together.

Environment settings:
- ``FRIDAY_ORACLE_LOGON_AGENT_SLOTS`` default ``1``: concurrent new logons per agent.
- ``FRIDAY_ORACLE_LOGON_HOST_SLOTS`` default ``2``: concurrent new logons for the whole host.
- ``FRIDAY_ORACLE_LOGON_ATTEMPTS`` default ``3``: total connect attempts per new logon.
- ``FRIDAY_ORACLE_LOGON_BACKOFF_SECONDS`` default ``0.35``: first jittered backoff.
- ``FRIDAY_ORACLE_LOGON_MAX_BACKOFF_SECONDS`` default ``2.0``.
- ``FRIDAY_ORACLE_LOGON_BUDGET_SECONDS`` default ``5.0``: total wall-clock budget.
- ``FRIDAY_ORACLE_LOGON_CONNECT_TIMEOUT_SECONDS`` default ``3.0``: max time one
  connect attempt may hold a gate slot.
- ``FRIDAY_ORACLE_TCP_CONNECT_TIMEOUT`` default ``2`` seconds.
"""

from __future__ import annotations

import asyncio
import contextlib
import fcntl
import os
import random
import re
import threading
import time
from collections.abc import AsyncIterator, Callable, Iterator
from pathlib import Path
from typing import Any

DEFAULT_GATE_DIR = "/tmp/friday-oracle-logon-gate"
DRIVER_RETRY_PARAM_RE = re.compile(
    r"\(\s*(?:retry_count|retry_delay)\s*=\s*\d+\s*\)", re.IGNORECASE
)
TRANSIENT_LISTENER_MARKERS = (
    "dpy-6005",
    "dpy-6000",
    "dpy-6001",
    "ora-12523",
    "ora-12541",
    "ora-12514",
    "ora-12170",
    "ora-12537",
    "connection refused",
    "connect call failed",
)

# Default test/observability hooks; production uses the real functions.
_clock = time.monotonic
_sleep_sync = time.sleep
_sleep_async = asyncio.sleep
_random_uniform = random.uniform


class LogonGateBudgetExceeded(TimeoutError):
    """No logon slot or retry budget was available within the bound."""


class LogonGateConnectTimeout(TimeoutError):
    """One connect attempt exceeded its bounded slot-hold time."""


def _env_int(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except (TypeError, ValueError):
        return default


def agent_slots() -> int:
    return _env_int("FRIDAY_ORACLE_LOGON_AGENT_SLOTS", 1)


def host_slots() -> int:
    return _env_int("FRIDAY_ORACLE_LOGON_HOST_SLOTS", 2)


def aligned_pool_kwargs(pool_size: int, max_overflow: int) -> dict[str, int]:
    """Clamp total pool demand to the host logon-gate capacity."""
    capacity = max(1, host_slots())
    try:
        size = int(pool_size)
    except (TypeError, ValueError):
        size = 1
    try:
        overflow = int(max_overflow)
    except (TypeError, ValueError):
        overflow = 0
    size = max(1, min(capacity, size))
    overflow = max(0, min(capacity - size, overflow))
    return {"pool_size": size, "max_overflow": overflow}


def gate_dir() -> Path:
    path = Path(os.getenv("FRIDAY_ORACLE_LOGON_GATE_DIR", DEFAULT_GATE_DIR))
    path.mkdir(parents=True, exist_ok=True)
    return path


def connect_attempts() -> int:
    return _env_int("FRIDAY_ORACLE_LOGON_ATTEMPTS", 3)


def connect_backoff_seconds() -> float:
    try:
        return max(0.0, float(os.getenv("FRIDAY_ORACLE_LOGON_BACKOFF_SECONDS", "0.35")))
    except (TypeError, ValueError):
        return 0.35


def connect_max_backoff_seconds() -> float:
    try:
        return max(0.0, float(os.getenv("FRIDAY_ORACLE_LOGON_MAX_BACKOFF_SECONDS", "2.0")))
    except (TypeError, ValueError):
        return 2.0


def connect_budget_seconds() -> float:
    try:
        return max(0.05, float(os.getenv("FRIDAY_ORACLE_LOGON_BUDGET_SECONDS", "5.0")))
    except (TypeError, ValueError):
        return 5.0


def tcp_connect_timeout_seconds() -> float:
    try:
        return max(0.1, float(os.getenv("FRIDAY_ORACLE_TCP_CONNECT_TIMEOUT", "2")))
    except (TypeError, ValueError):
        return 2.0


def connect_attempt_timeout_seconds() -> float:
    try:
        return max(0.1, float(os.getenv("FRIDAY_ORACLE_LOGON_CONNECT_TIMEOUT_SECONDS", "3.0")))
    except (TypeError, ValueError):
        return 3.0


def strip_driver_retry_params(database_url: str) -> str:
    """Remove the Oracle driver's own long retry loop from a DSN."""
    return DRIVER_RETRY_PARAM_RE.sub("", database_url or "")


def normalize_async_oracle_url(database_url: str) -> str:
    url = strip_driver_retry_params(database_url.strip())
    if url.startswith("oracle+oracledb://"):
        url = "oracle+oracledb_async://" + url[len("oracle+oracledb://") :]
    return url


def is_transient_listener_error(exc: BaseException) -> bool:
    """True for listener refusal / transient connect errors, not auth errors."""
    message = str(getattr(exc, "orig", exc)).lower()
    return any(marker in message for marker in TRANSIENT_LISTENER_MARKERS)


def _safe_agent(agent: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", agent or "oracle")


def _lock_path(prefix: str, index: int) -> Path:
    return gate_dir() / f"{prefix}-{index}.lock"


def _try_lock(path: Path) -> int | None:
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except OSError:
        os.close(fd)
        return None


def _release(fd: int | None) -> None:
    if fd is None:
        return
    try:
        fcntl.flock(fd, fcntl.LOCK_UN)
    finally:
        os.close(fd)


def _connect_delay(base: float, attempt: int, max_backoff: float) -> float:
    raw = min(max_backoff, base * (2 ** (attempt - 1)))
    return raw * _random_uniform(0.85, 1.25)


def _acquire_sync(prefix: str, slots: int, deadline: float) -> int:
    while True:
        for index in range(slots):
            fd = _try_lock(_lock_path(prefix, index))
            if fd is not None:
                return fd
        now = _clock()
        if now >= deadline:
            raise LogonGateBudgetExceeded(f"Oracle logon slot wait exceeded for {prefix}")
        _sleep_sync(min(_random_uniform(0.02, 0.06), max(0.0, deadline - now)))


async def _acquire_async(prefix: str, slots: int, deadline: float) -> int:
    while True:
        task = asyncio.current_task()
        if task is not None and task.cancelling():
            raise asyncio.CancelledError
        for index in range(slots):
            fd = _try_lock(_lock_path(prefix, index))
            if fd is not None:
                return fd
        now = _clock()
        if now >= deadline:
            raise LogonGateBudgetExceeded(f"Oracle logon slot wait exceeded for {prefix}")
        try:
            await _sleep_async(min(_random_uniform(0.02, 0.06), max(0.0, deadline - now)))
        except asyncio.CancelledError:
            raise


@contextlib.contextmanager
def logon_slot_sync(agent: str, deadline: float) -> Iterator[None]:
    agent_fd = _acquire_sync(f"agent-{_safe_agent(agent)}", agent_slots(), deadline)
    host_fd: int | None = None
    try:
        host_fd = _acquire_sync("host", host_slots(), deadline)
        yield
    finally:
        _release(host_fd)
        _release(agent_fd)


@contextlib.asynccontextmanager
async def logon_slot_async(agent: str, deadline: float) -> AsyncIterator[None]:
    agent_fd = await _acquire_async(f"agent-{_safe_agent(agent)}", agent_slots(), deadline)
    host_fd: int | None = None
    try:
        host_fd = await _acquire_async("host", host_slots(), deadline)
        yield
    finally:
        _release(host_fd)
        _release(agent_fd)


def _reap_late_connection(task: asyncio.Task) -> None:
    """Close a connection whose connect attempt completed after its timeout."""
    if task.cancelled():
        return
    try:
        conn = task.result()
    except BaseException:  # noqa: BLE001 - late failure needs no action
        return
    close = getattr(conn, "close", None)
    if close is None:
        return
    try:
        result = close()
        if asyncio.iscoroutine(result):
            close_task = asyncio.ensure_future(result)
            close_task.add_done_callback(lambda t: None if t.cancelled() else t.exception())
    except Exception:  # noqa: BLE001 - best-effort cleanup
        pass


async def _bounded_connect_attempt(
    connect_fn: Callable[..., Any],
    params: dict[str, Any],
    deadline: float,
) -> Any:
    """Run one connect attempt with a hard timeout so it cannot pin a slot."""
    remaining = deadline - _clock()
    if remaining <= 0:
        raise LogonGateConnectTimeout("Oracle logon attempt exceeded total budget")
    timeout = min(connect_attempt_timeout_seconds(), remaining)
    task = asyncio.ensure_future(connect_fn(**params))
    try:
        done, _ = await asyncio.wait({task}, timeout=timeout)
        if task in done:
            return task.result()
        task.cancel()
        task.add_done_callback(_reap_late_connection)
        raise LogonGateConnectTimeout(
            f"Oracle logon attempt did not finish within {timeout:.1f}s"
        )
    except asyncio.CancelledError:
        if not task.done():
            task.cancel()
            task.add_done_callback(_reap_late_connection)
        raise


async def connect_oracle_async(
    connect_fn: Callable[..., Any],
    params: dict[str, Any],
    *,
    agent: str = "oracle",
    attempts: int | None = None,
    backoff_seconds: float | None = None,
    total_budget_seconds: float | None = None,
) -> Any:
    """Open one new Oracle async connection through the host gate.

    The gate slot is held only during one bounded connect attempt. On a
    transient listener refusal or a hung attempt the slot is released, a
    jittered backoff runs, and the next attempt waits for a slot again.
    Existing pooled sessions never touch this path.
    """
    max_attempts = connect_attempts() if attempts is None else max(1, int(attempts))
    base = connect_backoff_seconds() if backoff_seconds is None else max(0.0, backoff_seconds)
    max_backoff = connect_max_backoff_seconds()
    budget = connect_budget_seconds() if total_budget_seconds is None else max(0.05, total_budget_seconds)
    deadline = _clock() + budget
    last_exc: BaseException | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            async with logon_slot_async(agent, deadline):
                return await _bounded_connect_attempt(connect_fn, params, deadline)
        except LogonGateBudgetExceeded as exc:
            raise exc from last_exc
        except Exception as exc:  # noqa: BLE001 - classified below
            last_exc = exc
            transient = isinstance(exc, LogonGateConnectTimeout) or is_transient_listener_error(exc)
            if not transient or attempt >= max_attempts:
                raise
            delay = _connect_delay(base, attempt, max_backoff)
            remaining = deadline - _clock()
            if remaining <= 0:
                raise
            await _sleep_async(min(delay, remaining))
    if last_exc is not None:
        raise last_exc
    raise LogonGateBudgetExceeded("Oracle logon attempts exhausted")


def _bounded_connect_attempt_sync(
    connect_fn: Callable[..., Any],
    params: dict[str, Any],
    deadline: float,
) -> Any:
    """Run one sync connect attempt with a hard timeout.

    tcp_connect_timeout bounds only the TCP handshake, not Oracle logon,
    so a stalled logon previously held its gate slot (and the Forge
    probe guard) without bound. Mirror the async path: run the attempt
    in a daemon thread, abandon it at the attempt timeout, and close a
    late connection if the abandoned attempt eventually succeeds. The
    caller is released at the bound; the abandoned thread cannot pin
    the gate slot or the probe guard.
    """
    remaining = deadline - _clock()
    if remaining <= 0:
        raise LogonGateConnectTimeout("Oracle logon attempt exceeded total budget")
    timeout = min(connect_attempt_timeout_seconds(), remaining)
    outcome: dict[str, Any] = {}
    abandoned = threading.Event()
    outcome_lock = threading.Lock()

    def _attempt() -> None:
        try:
            conn = connect_fn(**params)
        except BaseException as exc:  # noqa: BLE001 - re-raised in caller
            with outcome_lock:
                outcome["error"] = exc
            return
        with outcome_lock:
            late = abandoned.is_set()
            if not late:
                outcome["conn"] = conn
        if late:
            # Late success after the caller timed out: reap it here so
            # the abandoned logon does not leak a session.
            try:
                conn.close()
            except Exception:  # noqa: BLE001 - best-effort cleanup
                pass

    thread = threading.Thread(
        target=_attempt, name="oracle-logon-connect", daemon=True
    )
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        with outcome_lock:
            abandoned.set()
            late_conn = outcome.pop("conn", None)
        if late_conn is not None:
            try:
                late_conn.close()
            except Exception:  # noqa: BLE001 - best-effort cleanup
                pass
        raise LogonGateConnectTimeout(
            f"Oracle logon attempt did not finish within {timeout:.1f}s"
        )
    if "error" in outcome:
        raise outcome["error"]
    return outcome.get("conn")


def connect_oracle_sync(
    connect_fn: Callable[..., Any],
    params: dict[str, Any],
    *,
    agent: str = "oracle",
    attempts: int | None = None,
    backoff_seconds: float | None = None,
    total_budget_seconds: float | None = None,
) -> Any:
    """Synchronous variant used by Memora's sync SQLAlchemy pool."""
    max_attempts = connect_attempts() if attempts is None else max(1, int(attempts))
    base = connect_backoff_seconds() if backoff_seconds is None else max(0.0, backoff_seconds)
    max_backoff = connect_max_backoff_seconds()
    budget = connect_budget_seconds() if total_budget_seconds is None else max(0.05, total_budget_seconds)
    deadline = _clock() + budget
    last_exc: BaseException | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            with logon_slot_sync(agent, deadline):
                return _bounded_connect_attempt_sync(connect_fn, params, deadline)
        except LogonGateBudgetExceeded as exc:
            raise exc from last_exc
        except Exception as exc:  # noqa: BLE001 - classified below
            last_exc = exc
            transient = isinstance(
                exc, LogonGateConnectTimeout
            ) or is_transient_listener_error(exc)
            if not transient or attempt >= max_attempts:
                raise
            delay = _connect_delay(base, attempt, max_backoff)
            remaining = deadline - _clock()
            if remaining <= 0:
                raise
            _sleep_sync(min(delay, remaining))
    if last_exc is not None:
        raise last_exc
    raise LogonGateBudgetExceeded("Oracle logon attempts exhausted")


def _oracle_connect_params(url: str, *, asynchronous: bool) -> tuple[str, dict[str, Any]]:
    from sqlalchemy.dialects.oracle import oracledb as oracle_oracledb
    from sqlalchemy.engine import make_url

    normalized = normalize_async_oracle_url(url) if asynchronous else strip_driver_retry_params(url.strip())
    dialect = oracle_oracledb.dialect_async() if asynchronous else oracle_oracledb.dialect()
    if getattr(dialect, "dbapi", None) is None:
        import oracledb

        adapt = getattr(oracle_oracledb, "OracledbAdaptDBAPI", None)
        dialect.dbapi = adapt(oracledb) if adapt is not None else oracledb
    _, cparams = dialect.create_connect_args(make_url(normalized))
    params = dict(cparams)
    params["tcp_connect_timeout"] = tcp_connect_timeout_seconds()
    return normalized, params


def create_oracle_async_creator(url: str, *, agent: str = "oracle") -> Callable[[], Any]:
    """Return a SQLAlchemy ``async_creator`` that opens gated async connections."""
    normalized, params = _oracle_connect_params(url, asynchronous=True)

    def _creator() -> Any:
        async def _connect() -> Any:
            import oracledb

            return await connect_oracle_async(oracledb.connect_async, params, agent=agent)

        return _connect()

    return _creator


def create_oracle_sync_creator(url: str, *, agent: str = "oracle") -> Callable[[], Any]:
    """Return a SQLAlchemy ``creator`` that opens gated sync connections."""
    _, params = _oracle_connect_params(url, asynchronous=False)

    def _creator() -> Any:
        import oracledb

        return connect_oracle_sync(oracledb.connect, params, agent=agent)

    return _creator
