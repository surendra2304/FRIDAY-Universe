"""UTP-062: real A/B report must distinguish observed lead and justified winner."""
import asyncio

import httpx
from fastapi import FastAPI

from cortex_api import ab_experiment_framework as framework


def run(scenario):
    # Exercise the actual route with an isolated synthetic experiment registry.
    previous = framework.ab_framework
    framework.ab_framework = framework.ABExperimentFramework()
    app = FastAPI()
    app.include_router(framework.router)
    async def wrapped():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            async def create(target=40, variants=None):
                body = {"name": "synthetic", "target_sample_size": target}
                if variants is not None:
                    body["variants"] = variants
                result = await client.post("/api/v1/cortex/ab/experiments", json=body)
                assert result.status_code == 200, result.text
                iid = result.json()["experiment_id"]
                return "/api/v1/cortex/ab/experiments/" + iid
            async def record(path, name, n, converted):
                for i in range(n):
                    res = await client.post(path + "/participants", json={"variant_name": name, "converted": i < converted})
                    assert res.status_code == 200, res.text
            async def analyze(path, method="frequentist"):
                res = await client.get(path + "/analyze", params={"method": method})
                assert res.status_code == 200, res.text
                return res.json()
            await scenario(client, create, record, analyze)
    try:
        asyncio.run(wrapped())
    finally:
        framework.ab_framework = previous


def test_no_observations_or_single_arm_never_has_a_winner():
    async def scenario(client, create, record, analyze):
        path = await create()
        no_data = await analyze(path)
        assert no_data["winning_variant"] == ""
        assert no_data["observed_leading_variant"] is None
        assert no_data["p_value_available"] is False
        assert no_data["analysis_status"] == "inconclusive"
        await record(path, "treatment", 25, 25)
        one_arm = await analyze(path)
        assert one_arm["winning_variant"] == "" and not one_arm["significant"]
    run(scenario)


def test_predeclared_target_not_met_does_not_promote_raw_leader():
    async def scenario(client, create, record, analyze):
        path = await create(1000)
        await record(path, "control", 20, 3)
        await record(path, "treatment", 20, 17)
        body = await analyze(path)
        assert body["observed_leading_variant"] == "treatment"
        assert body["p_value"] < 0.05 and body["p_value_available"] is True
        assert body["winning_variant"] == "" and not body["significant"]
        assert body["reason"] == "predeclared_sample_target_not_met"
    run(scenario)


def test_comparison_can_favor_control_or_treatment_when_target_met():
    async def scenario(client, create, record, analyze):
        for c, t, winner in [(17, 3, "control"), (3, 17, "treatment")]:
            path = await create()
            await record(path, "control", 20, c)
            await record(path, "treatment", 20, t)
            body = await analyze(path)
            assert body["significant"] and body["winning_variant"] == winner
            assert body["analysis_status"] == "significant"
            assert "no automatic promotion" in body["recommended_action"]
    run(scenario)


def test_equal_observations_are_not_a_winner():
    async def scenario(client, create, record, analyze):
        path = await create()
        await record(path, "control", 20, 10)
        await record(path, "treatment", 20, 10)
        body = await analyze(path)
        assert body["winning_variant"] == ""
        assert body["observed_leading_variant"] is None and body["p_value"] == 1
        assert body["analysis_status"] == "not_significant"
    run(scenario)


def test_sparse_and_multiple_arm_data_do_not_claim_significance():
    async def scenario(client, create, record, analyze):
        sparse = await create()
        await record(sparse, "control", 20, 0)
        await record(sparse, "treatment", 20, 1)
        body = await analyze(sparse)
        assert body["analysis_status"] == "inconclusive" and body["winning_variant"] == ""
        assert not body["p_value_available"]
        multi = await create(60, [{"name": name, "allocation": 1/3} for name in ("control", "one", "two")])
        for name, conversions in [("control", 3), ("one", 10), ("two", 17)]:
            await record(multi, name, 20, conversions)
        body = await analyze(multi)
        assert body["winning_variant"] == "" and body["reason"] == "requires_exactly_two_variants"
    run(scenario)


def test_false_boolean_is_not_counted_as_conversion_and_bayesian_is_descriptive():
    async def scenario(client, create, record, analyze):
        path = await create()
        bad = await client.post(path + "/participants", json={"variant_name": "control", "converted": "false"})
        assert bad.status_code == 422
        await record(path, "control", 20, 3)
        await record(path, "treatment", 20, 17)
        body = await analyze(path, "bayesian")
        assert body["winning_variant"] == "" and not body["significant"]
        assert body["reason"] == "bayesian_approximation_not_a_promotion_rule"
        assert body["variant_results"][0]["sample_count"] == 20
    run(scenario)
