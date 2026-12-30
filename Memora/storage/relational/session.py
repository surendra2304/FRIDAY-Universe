"""Database engine and session management for Memora.

Memora persists to Oracle Autonomous Database. There is no implicit SQLite or
PostgreSQL fallback: if the configured authoritative database cannot be
reached, engine creation raises instead of opening a process-local database
that would accept writes and lose them on restart.

SQLite remains available only as an explicitly-passed test backend, and only
inside a pytest run (``MEMORA_ENV=testing`` or an active pytest process).
"""
import contextlib
import json
import os
import logging
import sys
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Generator
from uuid import UUID
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import DatabaseError, OperationalError
from sqlalchemy.orm import sessionmaker, Session
from fastapi import HTTPException
from core.config import settings
from storage.relational.base import Base
from storage.relational.oracle_logon_gate import aligned_pool_kwargs, create_oracle_sync_creator

# Oracle 23ai JSON Dialect Compatibility Hook
try:
    from sqlalchemy.dialects.oracle.base import OracleDialect
    if not hasattr(OracleDialect, "_json_deserializer"):
        OracleDialect._json_deserializer = None
except Exception:
    pass

logger = logging.getLogger(__name__)
_active_storage_backend = "uninitialized"
_active_storage_durable = False

_ORACLE_PREFIXES = ("oracle", "oracle+oracledb")
_TEST_ENVS = {"testing", "test"}


def production_mode() -> bool:
    return (os.getenv("ENVIRONMENT", "") or settings.MEMORA_ENV).lower() == "production"


def _test_backend_allowed() -> bool:
    """True only inside an explicit test run; production never returns True."""
    env = (os.getenv("ENVIRONMENT", "") or settings.MEMORA_ENV).lower()
    return env in _TEST_ENVS or "pytest" in sys.modules


def storage_receipt() -> dict[str, str | bool]:
    """Describe the storage actually used by the ORM, not a configured replica."""
    return {
        "backend": _active_storage_backend,
        "durable": _active_storage_durable,
        "durability": "shared_durable" if _active_storage_durable else "process_local",
    }


def validate_production_database_url(url: str) -> None:
    """Fail closed unless the URL is an Oracle DSN or an explicit test backend."""
    value = (url or "").strip().lower()
    if value.startswith(_ORACLE_PREFIXES):
        return
    if _test_backend_allowed() and value.startswith("sqlite"):
        return
    raise RuntimeError(
        "Memora requires an Oracle Autonomous Database DSN "
        "(oracle+oracledb://user:password@host/service_name). PostgreSQL and "
        "SQLite are not supported backends."
    )


def storage_ready() -> bool:
    return not production_mode() or _active_storage_durable


def _unavailable(backend: str, exc: Exception) -> RuntimeError:
    """Build the fail-closed error used when an authoritative store is down."""
    return RuntimeError(
        f"Memora {backend} is unavailable; refusing to open a local SQLite fallback. "
        "Fix DATABASE_URL / network access and restart Memora."
    )


def _ensure_sqlite_dir(url: str):
    """Create the parent directory for an explicit test SQLite file."""
    if "sqlite:///" in url:
        path = url.replace("sqlite:///", "")
        if "?" in path:
            path = path.split("?")[0]
        if path and path != ":memory:":
            dirname = os.path.dirname(os.path.abspath(path))
            if dirname:
                os.makedirs(dirname, exist_ok=True)


def _new_sqlite_engine(url: str):
    """Build a SQLite engine for the test suite only."""
    if not _test_backend_allowed():
        raise RuntimeError(
            "SQLite is a test-only backend for Memora; configure an Oracle "
            "Autonomous Database DSN in DATABASE_URL."
        )
    _ensure_sqlite_dir(url)

    timeout_seconds = float(os.getenv("MEMORA_SQLITE_BUSY_TIMEOUT", "30"))

    engine = create_engine(
        url,
        connect_args={
            "check_same_thread": False,
            "timeout": timeout_seconds,
        },
        echo=settings.DB_ECHO,
    )

    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _record):  # pragma: no cover - driver hook
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA busy_timeout=5000;")
            cursor.execute("PRAGMA synchronous=NORMAL;")
        finally:
            cursor.close()

    return engine


def create_db_engine():
    """Create the authoritative engine: Oracle, or an explicit test backend."""
    global _active_storage_backend, _active_storage_durable
    db_url = (settings.DATABASE_URL or "").strip()
    validate_production_database_url(db_url)

    if db_url.startswith(_ORACLE_PREFIXES):
        try:
            def _env_int(name: str, default: int) -> int:
                try:
                    return int(os.getenv(name, str(default)))
                except (TypeError, ValueError):
                    return default

            _pool = aligned_pool_kwargs(
                max(1, min(_env_int("MEMORA_DB_POOL_SIZE", 3), 8)),
                max(0, min(_env_int("MEMORA_DB_MAX_OVERFLOW", 2), 8)),
            )
            pool_size = _pool["pool_size"]
            max_overflow = _pool["max_overflow"]
            engine = create_engine(
                db_url,
                pool_pre_ping=True,
                pool_size=pool_size,
                max_overflow=max_overflow,
                pool_timeout=15,
                pool_recycle=max(60, min(_env_int("MEMORA_DB_POOL_RECYCLE", 300), 1800)),
                creator=create_oracle_sync_creator(db_url, agent="memora"),
                echo=settings.DB_ECHO,
            )
            with engine.connect() as conn:
                conn.execute(text("SELECT 1 FROM DUAL"))
            logger.info("Successfully connected to Oracle Autonomous Database 23ai.")
            _active_storage_backend = "oracle"
            _active_storage_durable = True
            return engine
        except Exception as e:
            _active_storage_backend = "unavailable"
            _active_storage_durable = False
            raise _unavailable("Oracle database", e) from e

    if db_url.startswith("sqlite"):
        _active_storage_backend = "sqlite"
        _active_storage_durable = False
        return _new_sqlite_engine(db_url)

    raise RuntimeError(
        "Memora DATABASE_URL is not configured. Set an Oracle Autonomous "
        "Database DSN (oracle+oracledb://...)."
    )


_engine = None
_session_factory = None


def get_engine():
    """Return the authoritative engine, creating it on first use.

    Importing this module must not open a socket: the API server imports the
    ORM layer during startup, and a transient database outage should surface as
    a failing request (or a failing readiness probe), not as an import error
    that takes the whole process down before it can report anything.
    """
    global _engine
    if _engine is None:
        _engine = create_db_engine()
        _ensure_json_serializer(_engine)
    return _engine


def _json_default(value: Any) -> Any:
    """Default handler for values Memora's JSON columns legitimately carry
    that the stdlib JSON encoder cannot natively serialize.

    Oracle's driver decodes stored JSON numbers back as ``Decimal`` (and
    the contradiction detector computes in ``Decimal``), so a provenance
    dict that has round-tripped the database can hold ``Decimal`` leaves.
    Plain ``json.dumps`` raises ``TypeError`` on those — that is what
    turned the first capture-compress of a session into an HTTP 500 when
    ``promote_to_semantic`` flushed the copied provenance. ``Decimal``
    becomes ``float`` so numbers stay numbers and stored scores /
    confidences read back with the type they were written with;
    datetimes/dates and UUIDs take their canonical string forms; anything
    else falls back to ``str()``, matching the ``default=str`` convention
    used at Memora's other JSON boundaries (v1_events signing, the SDK,
    the export tooling).
    """
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, UUID):
        return str(value)
    return str(value)


def _json_dumps(value: Any) -> str:
    """The one JSON serializer for Memora's ORM JSON columns."""
    return json.dumps(value, default=_json_default)


def _ensure_json_serializer(engine) -> None:
    """Give the dialect the JSON serializer SQLAlchemy's JSON type expects.

    ``sqlalchemy.sql.sqltypes.JSON`` looks up ``dialect._json_serializer`` when
    it builds a bind processor. The Oracle dialect in the installed SQLAlchemy
    build does not define it, so inserting a JSON column fails at execution time
    with ``'OracleDialect_oracledb' object has no attribute '_json_serializer'``
    (this is what broke Memora's ``event_log`` writes). Supplying the two
    attributes is the documented extension point and keeps the JSON type usable.

    The serializer installed is :func:`_json_dumps`, not plain
    ``json.dumps``: JSON column values are assembled from database-loaded
    rows, and on Oracle those carry ``Decimal`` leaves (see
    :func:`_json_default`). It is installed on every dialect whose current
    serializer is not already ours, so the test (SQLite) boundary behaves
    exactly like the production (Oracle) one.
    """
    dialect = getattr(engine, "dialect", None)
    if dialect is None:
        return
    if getattr(dialect, "_json_serializer", None) is not _json_dumps:
        try:
            dialect._json_serializer = _json_dumps
        except Exception:  # pragma: no cover - defensive, dialect is a simple object
            pass
    import json as _json

    def _deserialize(value):
        # Oracle returns JSON columns already decoded (a dict/list). Only
        # parse when the driver handed back a raw string.
        if isinstance(value, (str, bytes, bytearray)):
            return _json.loads(value)
        return value

    if getattr(dialect, "_json_deserializer", None) is not _deserialize:
        try:
            dialect._json_deserializer = _deserialize
        except Exception:  # pragma: no cover
            pass


def get_session_factory():
    """Return the session factory bound to the authoritative engine."""
    global _session_factory
    if _session_factory is None:
        _session_factory = sessionmaker(
            class_=ResilientSession,
            autocommit=False,
            autoflush=False,
            bind=get_engine(),
        )
    return _session_factory


# Connection-level failures that mean the checked-out session's underlying
# Oracle connection is dead. They are NOT request errors: the pool slot must
# be discarded and the statement retried once on a fresh connection taken
# through the same logon gate. Anything not in this list propagates as-is.
_DEAD_CONNECTION_MARKERS = (
    "dpy-4011",
    "dpy-1010",
    "ora-03113",
    "ora-03135",
    "ora-12537",
    "ora-12523",
    "ora-12170",
)


def is_dead_connection(exc: BaseException) -> bool:
    """True when *exc* reports a dead pooled Oracle connection."""
    try:
        message = str(getattr(exc, "orig", exc)).lower()
    except Exception:  # pragma: no cover - defensive
        message = str(exc).lower()
    return any(marker in message for marker in _DEAD_CONNECTION_MARKERS)


class ResilientSession(Session):
    """A Session that retries one dead-connection failure on a fresh slot.

    When Oracle closes a pooled connection mid-query (DPY-4011 and friends),
    SQLAlchemy raises ``OperationalError``/``DatabaseError``. Without handling,
    that surfaces as a 500. Here the dead slot is invalidated (so the pool
    discards it and the gate opens a fresh one), and the statement is retried
    exactly once. A second failure, or a non-dead error, propagates so the
    caller can answer honestly (503 storage_unavailable).

    Reads and idempotent writes (those carrying an idempotency key) are safe
    to repeat; the retry re-runs the same statement. Writes that may have
    committed are NOT retried here - they surface as 503 and the client
    retries the whole request, relying on the idempotency key to avoid a
    double insert.
    """

    def execute(self, statement, *args, **kwargs):
        for attempt in (0, 1):
            try:
                return super().execute(statement, *args, **kwargs)
            except (OperationalError, DatabaseError) as exc:
                if attempt == 1 or not is_dead_connection(exc):
                    raise
                # Discard the dead slot so the pool (and the logon gate) opens
                # a fresh connection on the next checkout.
                try:
                    self.connection().invalidate()
                except Exception:  # pragma: no cover - best effort
                    pass
                try:
                    self.rollback()
                except Exception:  # pragma: no cover - best effort
                    pass
        # Unreachable: the loop either returns or raises.
        raise RuntimeError("unreachable")

    def commit(self):
        try:
            return super().commit()
        except (OperationalError, DatabaseError) as exc:
            if not is_dead_connection(exc):
                raise
            # The connection died during commit: we cannot know whether the
            # write committed, so never fake success. Invalidate the slot and
            # surface the failure so the handler maps it to 503.
            try:
                self.connection().invalidate()
            except Exception:  # pragma: no cover - best effort
                pass
            try:
                self.rollback()
            except Exception:  # pragma: no cover - best effort
                pass
            raise


class _EngineProxy:
    """Delegates to the lazily-created engine so ``from ... import engine`` works."""

    def __getattr__(self, name):
        return getattr(get_engine(), name)

    def __repr__(self) -> str:  # pragma: no cover - diagnostics only
        return f"<lazy engine proxy: {_active_storage_backend}>"


class _SessionFactoryProxy:
    """Callable stand-in for ``sessionmaker`` that binds on first use."""

    def __call__(self, *args, **kwargs):
        return get_session_factory()(*args, **kwargs)

    def __getattr__(self, name):
        return getattr(get_session_factory(), name)


engine = _EngineProxy()
SessionLocal = _SessionFactoryProxy()

# ``sqlalchemy.inspect`` dispatches on the exact type, so a delegating proxy is
# opaque to it. Register an inspector that resolves the lazily-created engine;
# without this, init_db()/tests that reflect the schema fail with
# NoInspectionAvailable instead of inspecting the real database.
from sqlalchemy import inspection as _sa_inspection


@_sa_inspection._inspects(_EngineProxy)
def _inspect_engine_proxy(proxy: _EngineProxy):
    return _sa_inspection.inspect(get_engine())


def _add_scope_columns(engine, columns: set[str], dialect: str) -> None:
    """Add the scope tier columns to a schema created before they existed.

    ``create_all`` never alters an existing table, so an upgrade from an older
    Memora schema would leave ``memory_records`` without the two columns every
    read path now selects. Add them here (idempotently) rather than requiring a
    manual DBA step. Values are backfilled immediately afterwards.
    """
    statements: list[str] = []
    if "scope" not in columns:
        if dialect == "oracle":
            statements.append(
                "ALTER TABLE memory_records ADD (scope VARCHAR2(9))"
            )
        else:
            statements.append(
                "ALTER TABLE memory_records ADD COLUMN scope VARCHAR(9)"
            )
    if "owner_agent" not in columns:
        if dialect == "oracle":
            statements.append(
                "ALTER TABLE memory_records ADD (owner_agent VARCHAR2(128))"
            )
        else:
            statements.append(
                "ALTER TABLE memory_records ADD COLUMN owner_agent VARCHAR(128)"
            )

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def _backfill_scope_columns(engine) -> None:
    """Derive scope/owner for rows that pre-date the columns, then constrain."""
    from storage.relational.models import SHARED_WITH_ALL_AGENTS

    dialect = engine.dialect.name
    with engine.begin() as connection:
        # owner_agent: the owning agent's name, resolved from the FK first and
        # from the identity-scope column as a fallback.
        connection.execute(text(
            "UPDATE memory_records SET owner_agent = ("
            "  SELECT LOWER(a.name) FROM agents a WHERE a.id = memory_records.owner_id"
            ") WHERE owner_agent IS NULL AND EXISTS ("
            "  SELECT 1 FROM agents a WHERE a.id = memory_records.owner_id"
            ")"
        ))
        connection.execute(text(
            "UPDATE memory_records SET owner_agent = LOWER(agent_id) "
            "WHERE owner_agent IS NULL AND agent_id IS NOT NULL"
        ))
        connection.execute(text(
            "UPDATE memory_records SET owner_agent = 'friday' WHERE owner_agent IS NULL"
        ))

        # scope: the namespace type already encoded the historical visibility.
        connection.execute(text(
            "UPDATE memory_records SET scope = 'UNIVERSAL' WHERE scope IS NULL "
            "AND namespace_id IN ("
            "  SELECT id FROM namespaces WHERE type IN ('universe-global', 'public')"
            ")"
        ))
        connection.execute(text(
            "UPDATE memory_records SET scope = 'SHARED' WHERE scope IS NULL "
            "AND namespace_id IN ("
            "  SELECT id FROM namespaces WHERE type = 'team-shared'"
            ")"
        ))
        connection.execute(text(
            "UPDATE memory_records SET scope = 'PRIVATE' WHERE scope IS NULL"
        ))

        # SHARED rows written under an open team namespace keep their historical
        # meaning: readable by every agent in the tenant.
        open_shared = [
            row[0]
            for row in connection.execute(text(
                "SELECT m.id FROM memory_records m "
                "JOIN namespaces n ON n.id = m.namespace_id "
                "WHERE m.scope = 'SHARED' AND n.type = 'team-shared'"
            )).fetchall()
        ]
        already_listed = {
            row[0]
            for row in connection.execute(text(
                "SELECT DISTINCT memory_id FROM memory_shared_agents"
            )).fetchall()
        }
        missing = [memory_id for memory_id in open_shared if memory_id not in already_listed]
        if missing:
            for memory_id in missing:
                connection.execute(
                    text(
                        "INSERT INTO memory_shared_agents "
                        "(id, tenant_id, memory_id, agent_name, granted_by, created_at) "
                        "SELECT :id, m.tenant_id, m.id, :agent_name, :granted_by, CURRENT_TIMESTAMP "
                        "FROM memory_records m WHERE m.id = :memory_id"
                    ),
                    {
                        "id": __import__("uuid").uuid4().hex,
                        "memory_id": memory_id,
                        "agent_name": SHARED_WITH_ALL_AGENTS,
                        "granted_by": "memora",
                    },
                )

    # Enforce NOT NULL where the dialect can do it in place. SQLite cannot
    # modify a column, and in any case the backfill above leaves no NULLs.
    if dialect == "oracle":
        with engine.begin() as connection:
            for column in ("scope", "owner_agent"):
                try:
                    if dialect == "oracle":
                        connection.execute(text(
                            f"ALTER TABLE memory_records MODIFY ({column} NOT NULL)"
                        ))
                    else:
                        connection.execute(text(
                            f"ALTER TABLE memory_records ALTER COLUMN {column} SET NOT NULL"
                        ))
                except Exception:
                    # Oracle raises ORA-01442 when the column is already NOT NULL.
                    logger.debug("NOT NULL already enforced for memory_records.%s", column)


def _ensure_scope_indexes(engine, tables: set[str]) -> None:
    """Create the (scope, owner_agent) index on pre-existing schemas."""
    if "memory_records" not in tables:
        return
    indexes = {
        (index["name"] or "").lower()
        for index in inspect(engine).get_indexes("memory_records")
    }
    if "ix_memory_scope_owner" in indexes:
        return

    dialect = engine.dialect.name
    if dialect == "oracle":
        ddl = """
        BEGIN
            EXECUTE IMMEDIATE 'CREATE INDEX ix_memory_scope_owner ON memory_records (scope, owner_agent)';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
        """
        with engine.begin() as connection:
            connection.execute(text(ddl))
    else:
        with engine.begin() as connection:
            connection.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_memory_scope_owner "
                "ON memory_records (scope, owner_agent)"
            ))


def _ensure_scope_constraint(engine, tables: set[str]) -> None:
    """Add the scope CHECK constraint where the dialect supports it in place."""
    if "memory_records" not in tables or engine.dialect.name != "oracle":
        return
    ddl = """
    BEGIN
        EXECUTE IMMEDIATE 'ALTER TABLE memory_records ADD CONSTRAINT ck_memory_scope CHECK (scope IN (''PRIVATE'', ''SHARED'', ''UNIVERSAL''))';
    EXCEPTION
        WHEN OTHERS THEN
            IF SQLCODE NOT IN (-2264, -2260) THEN RAISE; END IF;
    END;
    """
    with engine.begin() as connection:
        connection.execute(text(ddl))


@contextlib.contextmanager
def _preserve_logging_state():
    """Restore the process logging configuration after an Alembic stamp.

    Stamping loads migrations/env.py, whose ``fileConfig`` call reconfigures
    the root logger (level and handlers) to the migration CLI's preferences
    from alembic.ini — root drops to WARN with the alembic format — muting
    the host application's own logging for the rest of the process lifetime
    (TASK-REL-015). env.py now passes ``disable_existing_loggers=False`` so
    no logger is disabled, and this guard snapshots the root logger plus
    every existing logger's disabled flag before the stamp and restores
    them afterwards, so running migrations in-process can never change what
    the application logs.
    """
    root = logging.getLogger()
    saved_handlers = root.handlers[:]
    saved_level = root.level
    saved_disabled = [
        (registered, registered.disabled)
        for registered in logging.Logger.manager.loggerDict.values()
        if isinstance(registered, logging.Logger)
    ]
    try:
        yield
    finally:
        root.handlers[:] = saved_handlers
        root.setLevel(saved_level)
        for registered, was_disabled in saved_disabled:
            registered.disabled = was_disabled


def _ensure_event_log_shape(engine, tables: set[str]) -> None:
    """Converge a pre-existing event_log with the ORM shape (TASK-REL-015).

    Migration b1206b9e4a61 adds ``cloud_synced`` (and its index) to
    event_log, but production never runs ``alembic upgrade``: the live
    schema's version row sits past that revision while ``create_all`` —
    which never alters an existing table — had built event_log from a model
    without the column. Every event read then failed with ORA-00904 and the
    /v1/events endpoints returned 500 in a retry loop. Add what is missing,
    idempotently and additively, mirroring _ensure_scope_indexes /
    _ensure_scope_constraint; existing rows are backfilled by the column
    default and never otherwise touched. Dropping the column again is the
    (manual, never automatic) reverse operation.
    """
    if "event_log" not in tables:
        return
    columns = {
        column["name"].lower()
        for column in inspect(engine).get_columns("event_log")
    }
    dialect = engine.dialect.name
    if "cloud_synced" not in columns:
        if dialect == "oracle":
            ddl = (
                "ALTER TABLE event_log ADD "
                "(cloud_synced NUMBER(1) DEFAULT 0 NOT NULL)"
            )
        else:
            ddl = (
                "ALTER TABLE event_log ADD COLUMN cloud_synced "
                "BOOLEAN NOT NULL DEFAULT 0"
            )
        with engine.begin() as connection:
            connection.execute(text(ddl))
        logger.info(
            "Repaired event_log: added the cloud_synced column (TASK-REL-015)."
        )

    indexes = {
        (index["name"] or "").lower()
        for index in inspect(engine).get_indexes("event_log")
    }
    if "ix_event_log_cloud_synced" in indexes:
        return
    if dialect == "oracle":
        ddl = """
        BEGIN
            EXECUTE IMMEDIATE 'CREATE INDEX ix_event_log_cloud_synced ON event_log (cloud_synced)';
        EXCEPTION
            WHEN OTHERS THEN
                IF SQLCODE != -955 THEN RAISE; END IF;
        END;
        """
        with engine.begin() as connection:
            connection.execute(text(ddl))
    else:
        with engine.begin() as connection:
            connection.execute(text(
                "CREATE INDEX IF NOT EXISTS ix_event_log_cloud_synced "
                "ON event_log (cloud_synced)"
            ))
    logger.info(
        "Repaired event_log: added the ix_event_log_cloud_synced index "
        "(TASK-REL-015)."
    )


def init_db():
    """Initialize a fresh ORM schema without leaving it untracked by Alembic."""
    if not storage_ready():
        logger.error("Skipping local schema initialization: production storage is not durable and authoritative.")
        return

    # Ensure all mapped classes are registered before comparing the database to
    # metadata; importing this module alone does not register them.
    __import__("storage.relational.models")
    existing_tables = set(inspect(engine).get_table_names())
    has_memora_tables = bool(existing_tables & set(Base.metadata.tables))
    has_alembic_version = "alembic_version" in existing_tables
    Base.metadata.create_all(bind=engine)

    # A schema created before the scope tier existed needs the new columns and
    # their values before any ORM query selects them. `create_all` above only
    # created the new `memory_shared_agents` table.
    if "memory_records" in existing_tables:
        dialect = engine.dialect.name
        columns = {
            column["name"].lower()
            for column in inspect(engine).get_columns("memory_records")
        }
        added = bool({"scope", "owner_agent"} - columns)
        if added:
            _add_scope_columns(engine, columns, dialect)
        # Backfill is idempotent: it only touches NULL values, so running it on
        # every boot costs one indexed UPDATE.
        _backfill_scope_columns(engine)
        _ensure_scope_indexes(engine, existing_tables)
        _ensure_scope_constraint(engine, existing_tables)

    # A pre-existing event_log can predate the cloud_synced column for the
    # same create_all reason as the scope columns above (TASK-REL-015).
    _ensure_event_log_shape(engine, existing_tables)

    if not has_memora_tables and not has_alembic_version:
        # A brand-new database has no data migrations to replay. `create_all`
        # built its schema from the current ORM metadata, so record that exact
        # starting point. Otherwise a later `alembic upgrade head` would replay
        # historical CREATE TABLE operations over tables that already exist.
        from alembic import command
        from alembic.config import Config

        config_path = Path(__file__).resolve().parents[2] / "migrations" / "alembic.ini"
        if not config_path.is_file():
            raise RuntimeError("Packaged Alembic configuration is missing")
        config = Config(str(config_path))
        config.attributes["connection"] = engine
        with _preserve_logging_state():
            command.stamp(config, "head")
    elif has_memora_tables and not has_alembic_version:
        # Existing unversioned schemas may need historical data transforms;
        # never auto-stamp them based on table names alone.
        logger.warning(
            "Existing Memora tables have no Alembic version; refusing to auto-stamp an unverified schema."
        )

    # Bootstrap the vector store. On Oracle this creates the native
    # VECTOR(384, FLOAT32) table plus its HNSW neighbour-graph index; elsewhere
    # it creates the portable emulation table used by tests and local dev.
    try:
        from storage.vector.oracle_vector_adapter import oracle_vector_adapter

        oracle_vector_adapter.ensure_schema()
    except Exception as exc:  # pragma: no cover - defensive bootstrap
        logger.warning("Vector store bootstrap skipped: %s", exc)

def get_db() -> Generator[Session, None, None]:
    """Dependency for obtaining a database session."""
    if not storage_ready():
        raise HTTPException(
            status_code=503,
            detail={
                "message": "Memora production storage is unavailable: configure a supported durable authoritative database.",
                **storage_receipt(),
            },
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def checkpoint_wal():
    """Checkpoint SQLite WAL log to ensure all writes are flushed to disk before exit."""
    try:
        if "sqlite" in str(engine.url):
            with engine.connect() as conn:
                conn.execute(text("PRAGMA wal_checkpoint(TRUNCATE);"))
            logger.info("SQLite WAL checkpoint completed successfully.")
    except Exception as exc:
        logger.warning("SQLite WAL checkpoint failed: %s", exc)

