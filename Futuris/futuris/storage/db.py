"""Async SQLAlchemy engine, session factory, and FastAPI dependencies.

The only supported store is the Oracle Autonomous Database. There is no local
file database and no PostgreSQL path: ``DATABASE_URL`` must name an
``oracle+oracledb://`` DSN and configuration fails closed when it does not.
"""

import asyncio
import re
import time
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Any

from sqlalchemy import event as sa_event
from sqlalchemy.exc import TimeoutError as SQLATimeoutError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from futuris import oracle_dialect_compat as _oracle_dialect_compat  # noqa: F401  (TASK-REL-007: installs the Oracle JSON dialect shim before any engine exists; without it every generic JSON() column read raises AttributeError '_json_deserializer' and /v1/friday/forecast 500s)
from futuris.infra.config import settings
from futuris.infra.logging import get_logger

logger = get_logger("futuris.storage.db")

DATABASE_URL: str = settings.resolve_database_url()


def ensure_storage_directories(object_store_path: str | None = None) -> None:
    """Create the directories the application needs before anything opens them.

    Only the object/evidence store is a local directory now; the relational
    store lives in Oracle and never touches the filesystem.
    """
    store = Path(object_store_path or settings.OBJECT_STORE_PATH)
    store.mkdir(parents=True, exist_ok=True)


ensure_storage_directories()

# Bounded fresh-connection policy.  The production DSN used to carry
# (retry_count=20)(retry_delay=3): one refused connect then held a request for
# 60-80 s inside the Oracle driver, far longer than any request or health
# budget.  Futuris strips that driver loop and applies its own small bounded
# retry with backoff for transient connect failures (listener refused,
# cannot connect).
DB_TCP_CONNECT_TIMEOUT_SECONDS = 2
DB_CONNECT_ATTEMPTS = 3
DB_CONNECT_BACKOFF_SECONDS = 0.2
DB_CONNECT_TOTAL_BUDGET_SECONDS = 5.0
POOL_PREWARM_CONNECTIONS = 10
POOL_PREWARM_BUDGET_SECONDS = 4.0
STARTUP_DB_BUDGET_SECONDS = 4.0

_TRANSIENT_CONNECT_MARKERS = (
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
_DRIVER_RETRY_PARAM_RE = re.compile(
    r"\(\s*(?:retry_count|retry_delay)\s*=\s*\d+\s*\)", re.IGNORECASE
)


def strip_driver_retry_params(database_url: str) -> str:
    """Remove the Oracle driver's own retry loop from the DSN."""
    return _DRIVER_RETRY_PARAM_RE.sub("", database_url)


def normalize_database_url(database_url: str) -> str:
    """Return the async Oracle URL without the unbounded driver retry loop."""
    url = (database_url or "").strip()
    if url.startswith("oracle+oracledb://"):
        url = "oracle+oracledb_async://" + url[len("oracle+oracledb://") :]
    return strip_driver_retry_params(url)


def is_transient_connect_error(exc: BaseException) -> bool:
    """True when a fresh connect failed in a way that is usually transient."""
    message = str(getattr(exc, "orig", exc)).lower()
    return any(marker in message for marker in _TRANSIENT_CONNECT_MARKERS)


def _oracle_connect_params(normalized_url: str) -> dict[str, Any]:
    from sqlalchemy.dialects.oracle import oracledb as oracle_oracledb
    from sqlalchemy.engine import make_url

    dialect = oracle_oracledb.dialect_async()
    if getattr(dialect, "dbapi", None) is None:
        # host:port/service URLs need the driver's makedsn; a manually built
        # dialect has no dbapi until an engine is created.
        import oracledb

        adapt = getattr(oracle_oracledb, "OracledbAdaptDBAPI", None)
        dialect.dbapi = adapt(oracledb) if adapt is not None else oracledb
    _, cparams = dialect.create_connect_args(make_url(normalized_url))
    return dict(cparams)


async def connect_with_bounded_retry(
    connect_fn: Any,
    params: dict[str, Any],
    *,
    attempts: int | None = None,
    backoff_seconds: float | None = None,
    total_budget_seconds: float | None = None,
) -> Any:
    """Open one Oracle async connection with a bounded timeout and small retry.

    ``connect_fn`` is ``oracledb.connect_async`` in production and an async
    fake in tests.  ``params`` carries ``tcp_connect_timeout``.  Only transient
    connect failures are retried, with exponential backoff; auth or schema
    errors fail on the first attempt.
    """
    max_attempts = DB_CONNECT_ATTEMPTS if attempts is None else attempts
    base_backoff = DB_CONNECT_BACKOFF_SECONDS if backoff_seconds is None else backoff_seconds
    budget = (
        DB_CONNECT_TOTAL_BUDGET_SECONDS
        if total_budget_seconds is None
        else total_budget_seconds
    )
    started = time.monotonic()
    last_exc: BaseException | None = None
    for attempt in range(1, max(1, max_attempts) + 1):
        t0 = time.monotonic()
        try:
            conn = await connect_fn(**params)
            if attempt > 1:
                logger.info(
                    "db_connect_retry_succeeded",
                    attempt=attempt,
                    elapsed_s=round(time.monotonic() - t0, 2),
                )
            return conn
        except Exception as exc:  # noqa: BLE001 - re-raised with a stable classification
            last_exc = exc
            text = str(exc)
            first_line = text.splitlines()[0][:160] if text else ""
            transient = is_transient_connect_error(exc)
            logger.warning(
                "db_connect_attempt_failed",
                attempt=attempt,
                max_attempts=max_attempts,
                transient=transient,
                elapsed_s=round(time.monotonic() - t0, 2),
                error=type(exc).__name__,
                detail=first_line,
            )
            if not transient or attempt >= max_attempts:
                break
            backoff = base_backoff * (2 ** (attempt - 1))
            if (time.monotonic() - started) + backoff >= budget:
                break
            await asyncio.sleep(backoff)
    if last_exc is None:
        raise RuntimeError("database connection attempt failed without an exception")
    raise last_exc


def _make_retrying_async_creator(cparams: dict[str, Any]) -> Any:
    def _creator() -> Any:
        async def _connect() -> Any:
            import oracledb

            call_params = dict(cparams)
            call_params["tcp_connect_timeout"] = DB_TCP_CONNECT_TIMEOUT_SECONDS
            return await connect_with_bounded_retry(oracledb.connect_async, call_params)

        return _connect()

    return _creator


def create_db_engine(database_url: str, **kwargs: Any) -> AsyncEngine:
    """Create the async engine with bounded, retrying fresh connections."""
    normalized = normalize_database_url(database_url)
    if normalized.startswith("oracle+oracledb_async://"):
        try:
            cparams = _oracle_connect_params(normalized)
        except Exception as exc:  # noqa: BLE001 - fall back to the plain driver path
            logger.warning("db_connect_args_unavailable", error=type(exc).__name__)
            return create_async_engine(normalized, **kwargs)
        return create_async_engine(
            normalized, async_creator=_make_retrying_async_creator(cparams), **kwargs
        )
    return create_async_engine(normalized, **kwargs)


engine_kwargs: dict[str, object] = {
    "echo": (settings.LOG_LEVEL.upper() == "DEBUG"),
    "future": True,
    # Oracle: size the pool for a burst of concurrent forecast requests (each
    # holds a session across its pipeline run), recycle stale connections and
    # fail fast with a ping when a connection sat idle too long. Pool checkout
    # timeouts are mapped to 503 by the API error layer.
    "pool_size": 10,
    "max_overflow": 20,
    "pool_timeout": 15,
    "pool_recycle": 1800,
    "pool_pre_ping": True,
}

_effective_db_url = normalize_database_url(DATABASE_URL)

engine: AsyncEngine = create_db_engine(DATABASE_URL, **engine_kwargs)


def install_sqlite_pragmas(target_engine: AsyncEngine) -> None:
    """Install the WAL / busy-timeout / foreign-key PRAGMAs on a SQLite engine.

    Test support only: the health-contract tests build throwaway SQLite
    engines that must behave like the old production one — in particular
    ``PRAGMA foreign_keys=ON``, which makes the flush-ordering contract in
    ``futuris/storage/models.py`` real instead of decorative. Production is
    Oracle-only; this installs nothing on the Oracle engine, and is defined
    here (not in the test conftest) because the health-contract tests import
    it from this module — TASK-TRUST-001 repair: the Oracle-only persistence
    sweep removed it from here and left those tests with a dead import.
    """

    @sa_event.listens_for(target_engine.sync_engine, "connect")
    def _sqlite_pragmas(dbapi_connection: object, _record: object) -> None:
        cursor = dbapi_connection.cursor()  # type: ignore[attr-defined]
        try:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
            cursor.execute("PRAGMA busy_timeout=30000;")
            cursor.execute("PRAGMA foreign_keys=ON;")
        finally:
            cursor.close()


async def checkpoint_and_close_db() -> None:
    """Dispose database handles cleanly on shutdown."""
    try:
        await engine.dispose()
        logger.info("database_checkpoint_and_close_success")
    except Exception as exc:
        logger.warning("database_checkpoint_failed", error=str(exc))


async_session_factory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def safe_rollback(session: AsyncSession) -> None:
    """Roll a session back without letting a teardown failure escape.

    ``Session.rollback`` can itself raise (a closed or broken DBAPI connection,
    a failed flush that left the transaction unusable).  Teardown runs *after*
    the response has been produced, so an exception raised there cannot be
    turned into an error envelope any more -- it only aborts the connection.
    """
    try:
        await session.rollback()
    except Exception as exc:  # noqa: BLE001 - teardown must never raise
        logger.warning("session_rollback_failed", error=type(exc).__name__)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency yielding an async database session for request lifecycle."""
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await safe_rollback(session)
            raise
        finally:
            await session.close()


def _pool_status_text(target_engine: AsyncEngine) -> str:
    try:
        return str(target_engine.pool.status())
    except Exception:  # noqa: BLE001 - diagnostics must never fail
        return "unavailable"


async def recover_starved_pool(reason: str) -> bool:
    """Rebuild the pool when a checkout timeout proves its slots were lost.

    Cancelling an async task while it waits for a pooled connection can drop
    the connection slot without returning it to the pool.  The pool then
    reports a checkout timeout for 15 s even though nothing holds a
    connection -- the service answers 503 ``server_busy`` with zero Oracle
    sockets open.  A genuine concurrency timeout has every slot checked out
    (``checkedout() >= pool_size``); a timeout with fewer than ``pool_size``
    checked out is impossible while the accounting is healthy, so the pool is
    starved.  Disposing it rebuilds fresh slots.  Returns True when rebuilt.
    """
    # Resolved at call time: the test suite swaps the process-wide engine.
    target_engine = engine
    pool = getattr(target_engine, "pool", None)
    if pool is None:
        return False
    try:
        pool_size = pool.size()
        checked_out = pool.checkedout()
        checked_in = pool.checkedin()
    except Exception:  # noqa: BLE001 - static pools do not expose these counters
        return False
    if pool_size <= 0 or checked_out >= pool_size:
        return False
    logger.warning(
        "db_pool_slots_lost_rebuilding",
        reason=reason,
        pool_status=_pool_status_text(target_engine),
        checked_out=checked_out,
        checked_in=checked_in,
        pool_size=pool_size,
    )
    try:
        await target_engine.dispose()
    except Exception as exc:  # noqa: BLE001 - recovery is best-effort
        logger.warning("db_pool_slots_lost_rebuild_failed", error=type(exc).__name__)
        return False
    logger.info("db_pool_rebuilt", reason=reason)
    return True


def _consume_background_exception(task: asyncio.Task) -> None:
    """Consume a background task's exception so asyncio never warns about it."""
    if task.cancelled():
        return
    exc = task.exception()
    if exc is not None:
        logger.warning("db_background_task_failed", error=type(exc).__name__)


async def warm_pool(
    target_connections: int | None = None,
    *,
    budget_seconds: float | None = None,
) -> dict[str, int]:
    """Pre-open pooled connections so the first burst does not create them all.

    Called once at startup.  Each connection is checked out concurrently and
    returned to the pool.  The wait is bounded; checkouts still running when
    the budget expires keep running (never cancelled) and join the pool when
    they finish.
    """
    target_engine = engine  # resolved at call time: tests swap this attribute
    pool = getattr(target_engine, "pool", None)
    if pool is None:
        return {"requested": 0, "warmed": 0, "pending": 0, "failed": 0}
    try:
        size = int(pool.size())
        existing = int(pool.checkedin())
    except Exception:  # noqa: BLE001 - static pools do not expose these counters
        return {"requested": 0, "warmed": 0, "pending": 0, "failed": 0}
    target = POOL_PREWARM_CONNECTIONS if target_connections is None else target_connections
    if size > 0:
        target = min(target, size)
    needed = max(0, target - existing)
    if needed == 0:
        return {"requested": 0, "warmed": 0, "pending": 0, "failed": 0}
    budget = POOL_PREWARM_BUDGET_SECONDS if budget_seconds is None else budget_seconds

    async def _one() -> bool:
        try:
            async with target_engine.connect():
                pass
            return True
        except Exception as exc:  # noqa: BLE001 - warmup is best-effort
            logger.warning("db_prewarm_connect_failed", error=type(exc).__name__)
            return False

    tasks = [asyncio.create_task(_one()) for _ in range(needed)]
    done, pending = await asyncio.wait(tasks, timeout=budget)
    warmed = 0
    failed = 0
    for task in done:
        try:
            if task.result():
                warmed += 1
            else:
                failed += 1
        except Exception:  # noqa: BLE001
            failed += 1
    for task in pending:
        task.add_done_callback(_consume_background_exception)
    if pending:
        logger.warning("db_prewarm_pending", pending=len(pending), budget_seconds=budget)
    return {"requested": needed, "warmed": warmed, "pending": len(pending), "failed": failed}


async def verify_schema() -> dict[str, object]:
    """Report whether every table the ORM declares exists.

    Startup uses this instead of trusting ``create_all``: a read-only or locked
    database can accept the DDL call and still have no usable schema, and the
    process must know that before it starts answering requests.
    """
    from sqlalchemy import inspect as sa_inspect

    from futuris.storage.models import Base

    expected = {table.name for table in Base.metadata.sorted_tables}

    def _present(sync_conn: object) -> set[str]:
        inspector = sa_inspect(sync_conn)
        return set(inspector.get_table_names())

    try:
        async with engine.connect() as conn:
            present = await conn.run_sync(_present)
    except Exception as exc:  # noqa: BLE001 - reported, not raised
        # The full message stays server-side (log only): a payload must never
        # carry raw exception text, which can contain a DSN fragment (§2.2
        # rule 8 / criterion 5). The payload keeps the stable type name.
        logger.warning("schema_verify_failed", error=f"{type(exc).__name__}: {exc}")
        if isinstance(exc, SQLATimeoutError):
            await recover_starved_pool("verify_schema_pool_timeout")
        return {
            "ready": False,
            "expected": len(expected),
            "present": 0,
            "missing": sorted(expected),
            "error": type(exc).__name__,
        }

    missing = sorted(expected - present)
    return {
        "ready": not missing,
        "expected": len(expected),
        "present": len(present & expected),
        "missing": missing,
        "error": None,
    }


#: Wall-clock bound on the /health schema probe.  The probe used to wait for
#: the 15 s pool checkout timeout when the pool was starved; health must stay
#: fast and honest (unknown, not down) while a probe is still running.  Five
#: seconds tolerates a cold ADB connect (~3.5 s measured) while still bounding
#: a starved pool well below the 15 s checkout timeout.
_SCHEMA_PROBE_TIMEOUT_SECONDS = 5.0
#: A shared schema probe still running after this age is abandoned (not
#: cancelled) and replaced. Otherwise one hung driver call keeps /health in
#: STORAGE_CHECK_PENDING forever even after the database has recovered.
_SCHEMA_PROBE_MAX_AGE_SECONDS = 15.0
_schema_probe_task: asyncio.Task | None = None
_schema_probe_started: float = 0.0


def _retrieve_probe_outcome(task: asyncio.Task) -> None:
    """Consume a background probe's exception so asyncio never warns about it."""
    if task.cancelled():
        return
    exc = task.exception()
    if exc is not None:
        logger.warning("schema_probe_failed", error=type(exc).__name__)


def _probe_error_report(exc: BaseException) -> dict[str, object]:
    return {
        "ready": False,
        "expected": 0,
        "present": 0,
        "missing": [],
        "error": type(exc).__name__,
    }


async def verify_schema_bounded(timeout_seconds: float | None = None) -> dict[str, object]:
    """Live schema verdict inside a fixed wall-clock budget, never cancelling.

    A ``verify_schema()`` run that does not finish inside the budget is left
    running in the background -- cancelling DB work during checkout is what
    lost pool slots in the first place -- and this call reports ``pending``
    (unknown, not down).  Concurrent polls share one in-flight probe, so a
    burst of /health calls runs at most one schema inspection.
    """
    global _schema_probe_task, _schema_probe_started
    if timeout_seconds is None:
        timeout_seconds = _SCHEMA_PROBE_TIMEOUT_SECONDS
    loop = asyncio.get_running_loop()
    task = _schema_probe_task
    if task is not None and task.get_loop() is not loop:
        # A probe bound to another (closed) event loop cannot be awaited here.
        _schema_probe_task = None
        _schema_probe_started = 0.0
        task = None
    if task is not None and task.done():
        _schema_probe_task = None
        _schema_probe_started = 0.0
        if task.cancelled():
            return _probe_error_report(asyncio.CancelledError())
        try:
            return task.result()
        except BaseException as exc:  # noqa: BLE001 - reported as a stable type name
            return _probe_error_report(exc)
    if (
        task is not None
        and not task.done()
        and _SCHEMA_PROBE_MAX_AGE_SECONDS > 0
        and (time.monotonic() - _schema_probe_started) > _SCHEMA_PROBE_MAX_AGE_SECONDS
    ):
        logger.warning(
            "schema_probe_stale_abandoned",
            age_s=round(time.monotonic() - _schema_probe_started, 1),
        )
        task.add_done_callback(_retrieve_probe_outcome)
        _schema_probe_task = None
        _schema_probe_started = 0.0
        task = None
    if task is None:
        task = loop.create_task(verify_schema())
        task.add_done_callback(_retrieve_probe_outcome)
        _schema_probe_task = task
        _schema_probe_started = time.monotonic()
    done, _ = await asyncio.wait({task}, timeout=timeout_seconds)
    if task in done:
        if _schema_probe_task is task:
            _schema_probe_task = None
            _schema_probe_started = 0.0
        if task.cancelled():
            return _probe_error_report(asyncio.CancelledError())
        try:
            return task.result()
        except BaseException as exc:  # noqa: BLE001 - reported as a stable type name
            return _probe_error_report(exc)
    return {
        "ready": False,
        "expected": 0,
        "present": 0,
        "missing": [],
        "error": None,
        "pending": True,
    }


async def ensure_schema() -> dict[str, object]:
    """Create any missing tables in the Oracle schema and verify the result.

    Oracle is bootstrapped from SQLAlchemy metadata because a freshly
    provisioned FUTURIS schema starts empty. ``create_all`` is idempotent and
    only creates tables that are absent.
    """
    from futuris.storage.models import Base

    create_error: Exception | None = None
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception as exc:  # noqa: BLE001
        create_error = exc
        logger.warning("schema_create_failed", error=f"{type(exc).__name__}: {exc}")
    if create_error is not None and is_transient_connect_error(create_error):
        # The listener refused / was unreachable: a second full connect budget
        # just to confirm the same outage would double startup latency.
        expected = {table.name for table in Base.metadata.sorted_tables}
        return {
            "ready": False,
            "expected": len(expected),
            "present": 0,
            "missing": sorted(expected),
            "error": type(create_error).__name__,
        }
    report = await verify_schema()
    if report["ready"]:
        logger.info("schema_verified", tables=report["present"])
    else:
        logger.error("schema_incomplete", missing=report["missing"], error=report["error"])
    return report


_repair_task: asyncio.Task | None = None


def schedule_schema_repair() -> None:
    """Queue one bounded schema repair for the running loop.

    Called when a request discovers the schema is missing -- for example an ASGI
    host that skipped the lifespan hook. At most one repair runs at a time, so a
    burst of failing requests cannot stampede ``create_all``.
    """
    global _repair_task
    if _repair_task is not None and not _repair_task.done():
        return
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return
    _repair_task = loop.create_task(ensure_schema())
