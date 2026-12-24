"""UTP-065: fit-cost cap respected while scoring."""
from futuris.services.fit_cost_cap import FitCostBudget


def test_below_at_over_cap_and_replay():
    budget = FitCostBudget(cap_units=10)
    fitted = []
    def fit(job):
        fitted.append(job)
        return {"score_receipt": f"score-{job}"}
    r1 = budget.submit("job-a", cost_units=4, fit=fit)
    r2 = budget.submit("job-b", cost_units=6, fit=fit)
    r3 = budget.submit("job-c", cost_units=1, fit=fit)
    assert r1["status"] == r2["status"] == "admitted"
    assert budget.spent_units == 10
    assert r3["status"] == "deferred_over_cap"
    assert "job-c" not in fitted and r3["score_receipt"] is None
    replay = budget.submit("job-a", cost_units=4, fit=fit)
    assert replay["status"] == "duplicate"
    assert budget.spent_units == 10 and fitted.count("job-a") == 1
    assert budget.cap_units == 10
    assert r1["accuracy_claimed"] is False
