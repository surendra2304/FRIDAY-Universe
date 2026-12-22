"""Truthful process-local Cortex experiment conclusion; no actual promotions."""
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI
from fastapi.testclient import TestClient
from cortex_api import auth
from cortex_api.auth import Role
from cortex_api import advanced_operations_router as router_module
from cortex_analytics.experiments import ExperimentDefinition, ExperimentStatus, ExperimentVariant, ExperimentationEngine

SECRET = "fixture-cortex-ab-conclusion-secret-not-production-001"
TENANT = "tenant_fixture"
PATH = "/v1/experiments/promote"


def setup(monkeypatch):
    monkeypatch.setattr(auth, "JWT_SECRET", SECRET)
    monkeypatch.setattr(auth, "OIDC_JWKS_URL", "")
    monkeypatch.setattr(auth, "DEV_AUTH_BYPASS", False)
    monkeypatch.setattr(auth, "APP_ENV", "development")
    monkeypatch.delenv("RENDER", raising=False)
    engine = ExperimentationEngine()
    monkeypatch.setattr(router_module, "global_experiment_engine", engine)
    app = FastAPI()
    app.include_router(router_module.router)
    client = TestClient(app)
    def post(iid="exp", winner="t", tenant=TENANT, role=Role.CORTEX_ADMIN, approval=None, signed=True):
        payload = {"experiment_id": iid, "winning_variant": winner}
        if approval is not None:
            payload["approval_id"] = approval
        claims = {"sub": "fixture-admin", "role": role.value,
                  "exp": datetime.now(timezone.utc) + timedelta(minutes=10)}
        if tenant is not None:
            claims["tenant_id"] = tenant
        headers = {"Authorization": "Bearer " + jwt.encode(claims, SECRET, algorithm="HS256")} if signed else {}
        return client.post(PATH, json=payload, headers=headers)
    return engine, post


def seed(engine, *, tenant=TENANT, state=ExperimentStatus.ACTIVE, a=50, b=100, n=1000, control="c"):
    exp = ExperimentDefinition(
        id="exp", name="synthetic only", hypothesis="fixture",
        tenant_id=tenant, status=state, control_variant_id=control, min_sample_size=100,
        variants=[ExperimentVariant(id="c", name="control", visitors_count=n, conversions_count=a),
                  ExperimentVariant(id="t", name="treatment", visitors_count=n, conversions_count=b)],
    )
    engine.experiments["exp"] = exp
    return exp


def test_unknown_foreign_and_unbound_are_not_found(monkeypatch):
    engine, post = setup(monkeypatch)
    assert post().status_code == 404
    assert engine.experiments == {}
    unbound = seed(engine, tenant=None)
    assert post().status_code == 404
    assert unbound.status == ExperimentStatus.ACTIVE
    foreign = seed(engine, tenant="other-tenant")
    res = post()
    assert res.status_code == 404 and res.json()["detail"]["code"] == "experiment_not_found"
    assert foreign.status == ExperimentStatus.ACTIVE


def test_authentication_explicit_tenant_and_role_required(monkeypatch):
    engine, post = setup(monkeypatch)
    exp = seed(engine)
    assert post(signed=False).status_code == 401
    for role in (Role.CORTEX_VIEWER, Role.CORTEX_OPERATOR, Role.FRIDAY_SYSTEM):
        assert post(role=role).status_code == 403
    assert post(tenant=None).status_code == 403
    assert post(tenant="tenant_default").status_code == 403
    assert exp.status == ExperimentStatus.ACTIVE and exp.winner_variant_id is None


def test_uncertain_or_invalid_results_never_mutate(monkeypatch):
    engine, post = setup(monkeypatch)
    for a, b, n, reason in [
        (5, 20, 30, "insufficient_samples"),
        (0, 1, 1000, "sparse_observations"),
        (100, 100, 1000, "treatment_not_better"),
        (100, 105, 1000, "no_significant_difference"),
        (1001, 20, 1000, "invalid_observation_counts"),
    ]:
        exp = seed(engine, a=a, b=b, n=n)
        res = post()
        assert res.status_code == 409 and res.json()["detail"]["code"] == reason
        assert exp.status == ExperimentStatus.ACTIVE and exp.winner_variant_id is None


def test_wrong_variant_unbound_control_and_unverified_approval_rejected(monkeypatch):
    engine, post = setup(monkeypatch)
    exp = seed(engine)
    for winner in ("c", "unknown"):
        assert post(winner=winner).status_code == 409
    assert post(approval="caller-asserted-approval").status_code == 409
    exp.control_variant_id = None
    assert post().status_code == 409
    assert exp.status == ExperimentStatus.ACTIVE


def test_scoped_significant_receipt_is_process_local_and_idempotent(monkeypatch):
    engine, post = setup(monkeypatch)
    exp = seed(engine)
    result = post()
    assert result.status_code == 200, result.text
    body = result.json()
    assert body["status"] == "concluded" and body["winning_variant"] == "t"
    assert body["evidence"]["p_value"] < 0.05 and body["idempotent_replay"] is False
    assert body["state_scope"] == "process_local" and body["durable"] is False
    assert body["approval_verified"] is False and body["deployment_performed"] is False
    assert body["traffic_promotion_performed"] is False
    assert exp.status == ExperimentStatus.CONCLUDED and exp.winner_variant_id == "t"
    repeated = post().json()
    assert repeated == {**body, "idempotent_replay": True}
    assert post(winner="c").status_code == 409
    assert post(tenant="other-tenant").status_code == 404


def test_legacy_concluded_without_receipt_not_replayed(monkeypatch):
    engine, post = setup(monkeypatch)
    exp = seed(engine, state=ExperimentStatus.CONCLUDED)
    exp.winner_variant_id = "t"
    assert post().status_code == 409
    assert exp.conclusion_evidence is None
    # Forged-looking model fields are not an internally recorded receipt.
    exp.concluded_by = "fixture-admin"
    exp.concluded_at = datetime.now(timezone.utc)
    exp.conclusion_evidence = {"p_value": 0.001}
    assert post().status_code == 409
