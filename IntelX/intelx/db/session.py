import asyncio
import os
import time
import logging
from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from intelx.db.engine import get_async_engine
from intelx.db.models import ResearchRun

logger = logging.getLogger(__name__)

_sessionmaker: async_sessionmaker[AsyncSession] | None = None
# Serialises write transactions. Oracle handles concurrent writers, but the
# research pipeline still stages long external calls between flushes; holding
# one writer at a time keeps transaction boundaries predictable and bounded.
_WRITE_LOCK = asyncio.Lock()


def get_write_lock() -> asyncio.Lock:
    """Return the process-wide mutex that serialises research write transactions."""
    return _WRITE_LOCK


def get_sqlite_write_lock() -> asyncio.Lock:
    """Backwards-compatible alias for :func:`get_write_lock`."""
    return _WRITE_LOCK


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    """Get or initialize the async session maker."""
    global _sessionmaker
    if _sessionmaker is None:
        engine = get_async_engine()
        _sessionmaker = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
    return _sessionmaker


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an async database session."""
    session_factory = get_sessionmaker()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


_HEALTH_DB_ATTEMPTS = 3
_HEALTH_CACHE_SECONDS = float(os.getenv("INTELX_HEALTH_CACHE_SECONDS", "15"))
_health_ok_until = 0.0
_HEALTH_DB_RETRY_BACKOFF_SECONDS = 0.25
_TRANSIENT_DB_MARKERS = (
    "dpy-6005", "dpy-6000", "dpy-6001", "dpy-4011", "ora-12523",
    "ora-12514", "ora-12170", "ora-12537", "connection refused",
    "closed the connection",
)


def _is_transient_db_error(exc: BaseException) -> bool:
    text = str(exc).lower()
    return any(marker in text for marker in _TRANSIENT_DB_MARKERS)


async def check_database_health() -> bool:
    """Verify database connectivity by executing a lightweight query.

    Retries transient connect/reset failures (listener refusals, DPY-4011
    drops) up to three times with a short bounded backoff. Non-transient
    errors fail immediately; a real outage still returns False and /health 503.
    """
    global _health_ok_until
    if time.monotonic() < _health_ok_until:
        return True
    last_error: Exception | None = None
    for attempt in range(_HEALTH_DB_ATTEMPTS):
        try:
            session_factory = get_sessionmaker()
            async with session_factory() as session:
                bind = session.get_bind()
                dialect = getattr(bind, "dialect", None)
                statement = (
                    "SELECT 1 FROM DUAL" if dialect is not None and dialect.name == "oracle" else "SELECT 1"
                )
                result = await session.execute(text(statement))
                ok = result.scalar() == 1
                if ok:
                    _health_ok_until = time.monotonic() + _HEALTH_CACHE_SECONDS
                return ok
        except Exception as e:
            last_error = e
            if _is_transient_db_error(e) and attempt + 1 < _HEALTH_DB_ATTEMPTS:
                logger.debug(
                    "Database health check retry %s/%s after transient failure: %s",
                    attempt + 2, _HEALTH_DB_ATTEMPTS, e,
                )
                await asyncio.sleep(_HEALTH_DB_RETRY_BACKOFF_SECONDS * (2 ** attempt))
                continue
            break
    logger.warning(f"Database health check failed: {last_error}")
    return False


async def release_writer_lock(session: AsyncSession, run: ResearchRun) -> ResearchRun:
    """End the open write transaction so the writer lock is released."""
    async with get_write_lock():
        await session.commit()
    return run
