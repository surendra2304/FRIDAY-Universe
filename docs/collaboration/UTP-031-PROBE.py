#!/usr/bin/env python3
"""UTP-031 probe: tenant-scoped call outcome after an interrupted call (Cortex).

Loads the real ``Cortex/apps/api/src/cortex_api/public_gateway.py`` (the
normal CRM surface: ``/v1/leads``) with import-only stubs for
fastapi/sqlalchemy/cortex_* so it runs stdlib-only, backed by an in-memory
fake async DB that honours the tenant/target equality clauses the gateway
queries with. Two disposable tenants, one synthetic lead, a completion
event sent twice across a simulated disconnect (retry), an unrelated
tenant read/write, missing-tenant writes, and partial input.

Usage: UTP-031-PROBE.py [path-to-public_gateway.py]
"""

from __future__ import annotations

import asyncio
import importlib.util
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

UTC = timezone.utc
RESULTS: list[tuple[bool, str, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((bool(ok), name, detail))
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}".rstrip())


# ── Import stubs ─────────────────────────────────────────────────────────────


class HTTPException(Exception):
    def __init__(self, status_code: int, detail: str = ""):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class APIRouter:
    def __init__(self, *a, **k):
        self.routes = {}

    def _reg(self, method, path):
        def deco(fn):
            self.routes[(method, path)] = fn
            return fn

        return deco

    def get(self, path, *a, **k):
        return self._reg("GET", path)

    def post(self, path, *a, **k):
        return self._reg("POST", path)


class Col:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return ("eq", self.name, other)

    def __hash__(self):
        return hash(self.name)

    def in_(self, values):
        return ("in", self.name, list(values))


class Model:
    _cols: tuple = ()

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        for col in cls._cols:
            setattr(cls, col, Col(col))

    def __init__(self, **kw):
        for col in self._cols:
            setattr(self, col, kw.get(col))


class LeadModel(Model):
    _cols = ("id", "tenant_id", "profile_id", "score", "status", "source", "lead_metadata", "created_at")


class AuditRecordModel(Model):
    _cols = ("id", "tenant_id", "actor_id", "action", "target_resource", "changes",
             "verification_status", "trace_id", "timestamp")


class _Generic(Model):
    _cols = ("id", "tenant_id", "profile_id", "created_at", "occurred_at", "type", "status", "score")


class Query:
    def __init__(self, model):
        self.model = model
        self.clauses: list = []

    def where(self, *clauses):
        self.clauses.extend(clauses)
        return self

    def order_by(self, *a):
        return self

    def limit(self, *a):
        return self

    def offset(self, *a):
        return self


class Result:
    def __init__(self, rows):
        self._rows = rows

    def scalar_one_or_none(self):
        return self._rows[0] if self._rows else None

    def scalars(self):
        return self

    def all(self):
        return list(self._rows)


class FakeDB:
    """In-memory async DB honouring eq/in clauses on model attributes."""

    def __init__(self):
        self.rows: dict[type, list] = {}

    def add(self, obj):
        self.rows.setdefault(type(obj), []).append(obj)

    async def commit(self):
        return None

    async def refresh(self, obj):
        return None

    async def execute(self, query: Query) -> Result:
        rows = list(self.rows.get(query.model, []))
        for clause in query.clauses:
            if not isinstance(clause, tuple):
                continue
            op, name, value = clause
            if op == "eq":
                rows = [r for r in rows if getattr(r, name, None) == value]
            elif op == "in":
                rows = [r for r in rows if getattr(r, name, None) in value]
        return Result(rows)


def _stub(name: str, **attrs) -> types.ModuleType:
    mod = types.ModuleType(name)
    for key, value in attrs.items():
        setattr(mod, key, value)
    sys.modules[name] = mod
    return mod


def load_gateway(path: Path):
    _stub("fastapi", APIRouter=APIRouter, Depends=lambda *a, **k: None,
          HTTPException=HTTPException, Query=lambda *a, **k: None)
    _stub("sqlalchemy", desc=lambda c: c, select=lambda model: Query(model))
    _stub("sqlalchemy.ext")
    _stub("sqlalchemy.ext.asyncio", AsyncSession=object)
    _stub("cortex_agents", AgentInput=object, AgentRegistry=lambda: object(),
          )
    _stub("cortex_ai_universe_adapter", AIUniverseClient=lambda: object(),
          IntelligenceRequest=object)
    _stub("cortex_identity", IdentityService=lambda: object())
    _stub("cortex_api")
    _stub("cortex_api.auth", Role=types.SimpleNamespace(
        CORTEX_VIEWER="cortex_viewer", CORTEX_OPERATOR="cortex_operator"),
        require_role=lambda role: None)
    _stub("cortex_api.config", get_db_session=lambda: None)
    _stub("cortex_api.db_models", AuditRecordModel=AuditRecordModel,
          EventModel=_Generic, LeadModel=LeadModel, ProfileModel=_Generic,
          VisitorModel=_Generic)
    _stub("cortex_api.tracing", get_current_trace_id=lambda: "trace-utp031")
    spec = importlib.util.spec_from_file_location("public_gateway_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def call(fn, *args, **kwargs):
    """Return (status, body); HTTPException becomes its status/detail."""
    try:
        body = await fn(*args, **kwargs)
        if isinstance(body, dict) and "status_code" in body and "body" in body:
            return body["status_code"], body["body"]
        return 200, body
    except HTTPException as exc:
        return exc.status_code, {"detail": exc.detail}
    except Exception as exc:  # baseline: endpoint/helper absent
        return 0, {"error": f"{type(exc).__name__}: {exc}"}


async def main() -> int:
    default = Path(__file__).resolve().parents[3] / "Cortex/apps/api/src/cortex_api/public_gateway.py"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    gw = load_gateway(path)
    db = FakeDB()
    lead = LeadModel(id="lead_utp031", tenant_id="tenant_alpha", status="new",
                     source="probe", lead_metadata={}, created_at=datetime.now(UTC))
    db.add(lead)
    alpha = {"tenant_id": "tenant_alpha", "sub": "usr_alpha", "role": "cortex_operator"}
    beta = {"tenant_id": "tenant_beta", "sub": "usr_beta", "role": "cortex_operator"}
    event = {
        "event_id": "call_evt_utp031_1",
        "disposition": "connected_follow_up",
        "occurred_at": "2026-12-24T08:00:00+00:00",
        "follow_up_state": "scheduled",
    }
    post = getattr(gw, "record_call_outcome", None)
    get = getattr(gw, "list_call_outcomes", None)

    if post is None or get is None:
        for name in [
            "complete outcome recorded", "outcome retains lead/time/disposition/follow-up",
            "retry across disconnect creates no second outcome", "read back one outcome",
            "unrelated tenant sees nothing", "unrelated tenant write refused",
            "missing tenant identity prevents write", "blank tenant identity prevents write",
            "partial input marked incomplete, no guessed fields",
            "partial retry creates no second outcome", "missing event id rejected, no write",
            "invalid time marked incomplete, not guessed", "second lead has no outcomes",
        ]:
            check(name, False, "call-outcome endpoint absent")
        print(f"RESULT 0/{len(RESULTS)} PASS")
        return 1

    status, body = await call(post, "lead_utp031", dict(event), db=db, auth=alpha)
    check("complete outcome recorded", status == 200, f"status={status}")
    outcome = (body or {}).get("outcome") or {}
    check(
        "outcome retains lead/time/disposition/follow-up",
        outcome.get("lead_id") == "lead_utp031"
        and outcome.get("occurred_at") == event["occurred_at"]
        and outcome.get("disposition") == event["disposition"]
        and outcome.get("follow_up_state") == event["follow_up_state"]
        and outcome.get("complete") is True,
        f"outcome={outcome}",
    )

    # Simulated disconnect: the same completion event is delivered again.
    status2, body2 = await call(post, "lead_utp031", dict(event), db=db, auth=alpha)
    audits = [r for r in db.rows.get(AuditRecordModel, []) if r.action == "call_outcome"]
    check(
        "retry across disconnect creates no second outcome",
        status2 == 200 and (body2 or {}).get("duplicate") is True and len(audits) == 1,
        f"status={status2} duplicate={(body2 or {}).get('duplicate')} records={len(audits)}",
    )

    status3, body3 = await call(get, "lead_utp031", db=db, auth=alpha)
    check("read back one outcome", status3 == 200 and (body3 or {}).get("count") == 1,
          f"status={status3} count={(body3 or {}).get('count')}")

    status4, body4 = await call(get, "lead_utp031", db=db, auth=beta)
    check("unrelated tenant sees nothing",
          status4 == 404 or (body4 or {}).get("count") == 0, f"status={status4}")

    status5, _ = await call(post, "lead_utp031", {**event, "event_id": "call_evt_beta"}, db=db, auth=beta)
    audits = [r for r in db.rows.get(AuditRecordModel, []) if r.action == "call_outcome"]
    check("unrelated tenant write refused", status5 == 404 and len(audits) == 1,
          f"status={status5} records={len(audits)}")

    for label, auth in [("missing", {"sub": "usr_x", "role": "cortex_operator"}),
                        ("blank", {"tenant_id": "  ", "sub": "usr_x", "role": "cortex_operator"})]:
        s, _ = await call(post, "lead_utp031", {**event, "event_id": f"call_evt_{label}"}, db=db, auth=auth)
        audits = [r for r in db.rows.get(AuditRecordModel, []) if r.action == "call_outcome"]
        check(f"{label} tenant identity prevents write", s in (401, 403, 422) and len(audits) == 1,
              f"status={s} records={len(audits)}")

    partial = {"event_id": "call_evt_utp031_partial", "disposition": "no_answer"}
    s, b = await call(post, "lead_utp031", dict(partial), db=db, auth=alpha)
    o = (b or {}).get("outcome") or {}
    check(
        "partial input marked incomplete, no guessed fields",
        s == 200 and o.get("complete") is False and o.get("occurred_at") is None
        and o.get("follow_up_state") is None
        and set(o.get("missing_fields") or []) == {"occurred_at", "follow_up_state"},
        f"status={s} outcome={o}",
    )
    s, b = await call(post, "lead_utp031", dict(partial), db=db, auth=alpha)
    audits = [r for r in db.rows.get(AuditRecordModel, []) if r.action == "call_outcome"]
    check("partial retry creates no second outcome",
          s == 200 and (b or {}).get("duplicate") is True and len(audits) == 2,
          f"status={s} records={len(audits)}")

    s, _ = await call(post, "lead_utp031", {"disposition": "connected"}, db=db, auth=alpha)
    audits = [r for r in db.rows.get(AuditRecordModel, []) if r.action == "call_outcome"]
    check("missing event id rejected, no write", s == 422 and len(audits) == 2,
          f"status={s} records={len(audits)}")

    bad = {**event, "event_id": "call_evt_utp031_badtime", "occurred_at": "not-a-time"}
    s, b = await call(post, "lead_utp031", bad, db=db, auth=alpha)
    o = (b or {}).get("outcome") or {}
    check("invalid time marked incomplete, not guessed",
          s == 200 and o.get("complete") is False and o.get("occurred_at") is None
          and "occurred_at" in (o.get("missing_fields") or []),
          f"status={s} outcome={o}")

    db.add(LeadModel(id="lead_utp031_b", tenant_id="tenant_alpha", status="new",
                     source="probe", lead_metadata={}, created_at=datetime.now(UTC)))
    s, b = await call(get, "lead_utp031_b", db=db, auth=alpha)
    check("second lead has no outcomes", s == 200 and (b or {}).get("count") == 0,
          f"status={s} count={(b or {}).get('count')}")

    passed = sum(1 for ok, _, _ in RESULTS if ok)
    print(f"RESULT {passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
