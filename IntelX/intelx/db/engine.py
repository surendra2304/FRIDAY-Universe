"""Database engine configuration for INTELX.

INTELX persists to Oracle Autonomous Database only. A SQLite engine is built
only when the test suite passes an explicit URL, so a misconfigured deployment
fails closed instead of quietly writing to a local file.
"""

import logging
import os
import sys
import threading
from typing import Any

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.types import JSON

# Install Oracle JSON defaults before constructing python-oracledb dialects.
from intelx import oracle_dialect_compat as _oracle_dialect_compat  # noqa: F401
from intelx.core.settings import get_settings
from intelx.db.oracle_logon_gate import create_oracle_async_creator


@compiles(JSON, "oracle")
def _compile_json_oracle(_type, _compiler, **_kw):
    """Oracle 23ai natively supports the JSON data type."""
    return "JSON"


# Fallback safety patch for older compiler implementations
try:
    from sqlalchemy.dialects.oracle.base import OracleTypeCompiler

    OracleTypeCompiler.visit_JSON = lambda self, type_, **kw: "JSON"
    OracleTypeCompiler.visit_json = lambda self, type_, **kw: "JSON"
except Exception:
    pass

logger = logging.getLogger(__name__)

_engine: AsyncEngine | None = None
_engine_lock = threading.RLock()


def _is_test_environment() -> bool:
    return "pytest" in sys.modules or os.getenv("INTELX_ENV", "").lower() in {
        "test",
        "testing",
    }


def get_async_engine(db_url: str | None = None) -> AsyncEngine:
    """Create or return the process-wide async engine.

    ``db_url`` is honoured only by the test suite, which passes an explicit
    SQLite file. Runtime callers always resolve the Oracle DSN from settings.
    """
    with _engine_lock:
        return _get_async_engine_locked(db_url)


def _get_async_engine_locked(db_url: str | None) -> AsyncEngine:
    global _engine
    if _engine is not None:
        return _engine

    url = (db_url or get_settings().DB_URL).strip()
    if not url:
        raise RuntimeError(
            "INTELX_DB_URL is not configured. Set an oracle+oracledb:// DSN for "
            "Oracle Autonomous Database."
        )

    lowered = url.lower()
    if lowered.startswith("sqlite"):
        if db_url is None or not _is_test_environment():
            raise RuntimeError(
                "INTELX refuses to start on SQLite outside the test suite. "
                "Configure an oracle+oracledb:// DSN."
            )
        _engine = create_async_engine(url, echo=False, future=True)
        logger.info("Test database engine initialised on an explicit SQLite path.")
        return _engine

    if lowered.startswith(("postgres://", "postgresql")):
        raise RuntimeError(
            "PostgreSQL is not a supported backend. Configure an "
            "oracle+oracledb:// DSN for Oracle Autonomous Database."
        )

    if not lowered.startswith("oracle"):
        raise RuntimeError(
            f"Unsupported database backend in INTELX_DB_URL: {url.split('://')[0]}. "
            "Oracle Autonomous Database is the only supported backend."
        )

    engine_kwargs: dict[str, Any] = {
        "echo": False,
        "future": True,
        "pool_pre_ping": True,
        # One process uses one bounded core pool. Research case storage
        # has its own explicitly enabled pool; never multiply core overflow
        # across replicas against an Always Free database's session ceiling.
        "pool_size": 2,
        "max_overflow": 0,
        "pool_timeout": 5,
        "pool_use_lifo": True,
        # ADB closes idle sessions on its own schedule and the listener can
        # refuse bursty fresh logons. 30 minutes keeps the pool warm while
        # still replacing stale sessions (matches the other agents).
        "pool_recycle": 1800,
        # All new logons on this host go through the shared flock slot gate
        # with jittered backoff on DPY-6005/6000 and ORA-12523/12170/12537.
        # Existing pooled sessions never take this path.
        "async_creator": create_oracle_async_creator(url, agent="intelx"),
    }
    _engine = create_async_engine(url, **engine_kwargs)
    logger.info("Database engine initialised for: %s", url.split("@")[-1])
    return _engine


async def dispose_engine() -> None:
    """Gracefully dispose and close the async engine connections."""
    global _engine
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        logger.info("Database engine disposed.")
