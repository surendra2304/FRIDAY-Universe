"""Scoped Oracle case-store routing; existing core is authoritative until cutover.

Importing or resolving configuration performs no database I/O. A process
gets one bounded case pool, shared by dynamic investigation module loads.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import os
import re
import threading
from typing import Any, Mapping

_ORACLE_PREFIXES = ("oracle://", "oracle+oracledb://", "oracledb://")
_POOL_LOCK = threading.RLock()
_POOL: tuple["CaseRoute", Any] | None = None


@dataclass(frozen=True)
class CaseRoute:
    dsn: str = field(repr=False)
    role: str = "core"  # "research" is opt-in and requires an existing schema.


def oracle_dsn(value: str | None) -> str | None:
    value = (value or "").strip()
    if not value.lower().startswith(_ORACLE_PREFIXES):
        return None
    _, _, rest = value.partition("://")
    return "oracle+oracledb://" + rest


def _target_identity(dsn: str) -> tuple[str, str]:
    """Best-effort non-secret target identity; reject ambiguous URL aliases.

    Connection descriptors can have many forms. This is a configuration
    guard, not a verification of the OCI resource identity. Split routing
    requires an explicit service name or alias that can be compared; the
    operator must still verify distinct targets from OCI.
    """
    from sqlalchemy.engine import make_url

    try:
        url = make_url(dsn)
        host = (url.host or "").strip().lower()
        service = str(url.query.get("service_name") or url.database or "").strip().lower()
    except Exception:
        raise RuntimeError("Invalid Oracle case database URL") from None
    if not host:
        raise RuntimeError("Oracle case database URL must identify an explicit target")
    # ADB's low/medium/high/tp/tpurgent aliases on the same database are
    # still one database. Normalize the service tier before comparison.
    service = re.sub(r"_(?:high|medium|low|tpurgent|tp)(?=\.|$)", "", service)
    if not service:
        # TNS aliases can be supplied as the host without a service_name.
        # They are comparable, but never a proof of target isolation.
        service = re.sub(r"_(?:high|medium|low|tpurgent|tp)(?=\.|$)", "", host)
    return host, service


def resolve_case_route(
    explicit: str | None,
    *,
    testing: bool = False,
    environ: Mapping[str, str] | None = None,
) -> CaseRoute | None:
    env = os.environ if environ is None else environ
    explicit_dsn = oracle_dsn(explicit)
    if explicit and not explicit_dsn and testing:
        return None  # pre-existing explicit local fixture backend only
    core_raw = (env.get("INTELX_DB_URL") or env.get("DATABASE_URL") or "").strip()
    core = oracle_dsn(core_raw)
    research_raw = (env.get("INTELX_RESEARCH_DB_URL") or "").strip()
    enabled = (env.get("INTELX_RESEARCH_CASES_CUTOVER") or "").strip().lower()
    if enabled not in ("", "off", "verified"):
        raise RuntimeError("INTELX_RESEARCH_CASES_CUTOVER must be off or verified")
    if research_raw or enabled == "verified":
        # An operator must explicitly activate the already verified migration.
        # A configured secondary URL alone cannot silently divert writes.
        if enabled != "verified":
            raise RuntimeError("Research case target is configured without verified cutover")
        research = oracle_dsn(research_raw)
        if not core or not research:
            raise RuntimeError("Verified research case cutover requires two Oracle DSNs")
        core_target = _target_identity(core)
        research_target = _target_identity(research)
        if core_target == research_target or core_target[1] == research_target[1]:
            raise RuntimeError("Research and core case targets must be distinct")
        if explicit_dsn and explicit_dsn != research:
            raise RuntimeError("Explicit case database conflicts with configured research route")
        return CaseRoute(research, "research")

    # Legacy behavior remains only when there is no configured split.
    resolved = explicit_dsn or core
    if not resolved:
        raise RuntimeError("IntelX investigation cases require an Oracle DSN")
    return CaseRoute(resolved, "core")


def _validate_existing_case_schema(engine: Any) -> None:
    """On research cutover never auto-create an empty replacement store."""
    from sqlalchemy import text

    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT column_name, data_type FROM user_tab_columns "
            "WHERE table_name = 'INVESTIGATION_CASES'"
        )).fetchall()
        columns = {str(name).upper(): str(kind).upper() for name, kind in rows}
        expected = {"ID": "VARCHAR2", "STARTED": "NUMBER", "QUERY_TEXT": "VARCHAR2", "BODY": "CLOB"}
        if any(columns.get(name) != kind for name, kind in expected.items()):
            raise RuntimeError("Research investigation schema is missing or incompatible")
        key_rows = conn.execute(text(
            "SELECT c.column_name FROM user_constraints k "
            "JOIN user_cons_columns c ON c.constraint_name = k.constraint_name "
            "AND c.table_name = k.table_name "
            "WHERE k.table_name = 'INVESTIGATION_CASES' "
            "AND k.constraint_type = 'P' AND k.status = 'ENABLED' "
            "ORDER BY c.position"
        )).fetchall()
        if [str(row[0]).upper() for row in key_rows] != ["ID"]:
            raise RuntimeError("Research investigation schema lacks the expected primary key")


def _ensure_legacy_case_schema(engine: Any) -> None:
    """Preserve existing core initialization behavior only before split cutover."""
    from sqlalchemy import text

    with engine.begin() as conn:
        present = conn.execute(text(
            "SELECT COUNT(*) FROM user_tables WHERE table_name = 'INVESTIGATION_CASES'"
        )).scalar_one()
        if not present:
            conn.exec_driver_sql(
                """CREATE TABLE investigation_cases (
                    id VARCHAR2(64) PRIMARY KEY,
                    started NUMBER NOT NULL,
                    query_text VARCHAR2(4000),
                    body CLOB NOT NULL
                )"""
            )


def case_engine(route: CaseRoute):
    """Process-wide single pool, with finite checkout and no overflow."""
    global _POOL
    from sqlalchemy import create_engine

    with _POOL_LOCK:
        if _POOL is not None:
            bound_route, engine = _POOL
            if bound_route != route:
                raise RuntimeError("Investigation database route changed; controlled cutover required")
            return engine
        engine = create_engine(
            route.dsn, pool_pre_ping=True, pool_size=1, max_overflow=0,
            pool_timeout=5, pool_recycle=1800, pool_use_lifo=True,
        )
        try:
            if route.role == "research":
                _validate_existing_case_schema(engine)
            elif route.role == "core":
                _ensure_legacy_case_schema(engine)
            else:
                raise RuntimeError("Unknown investigation database role")
        except BaseException:
            # Failed candidate initialization must not leave a retained pool.
            engine.dispose()
            raise
        _POOL = (route, engine)
        return engine
