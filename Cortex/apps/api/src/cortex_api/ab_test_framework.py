"""
cortex_api/ab_test_framework.py — Cortex A/B Test Framework.

Extends Cortex's capabilities with:
1. Multi-Variate Testing: test multiple variants simultaneously
2. Statistical Significance: calculate p-values and confidence intervals
3. Bayesian A/B Testing: Bayesian approach to A/B testing
4. Sequential Testing: test while traffic is flowing
5. Holdout Groups: control group management
6. Test Automation: auto-run tests and get results
"""
from __future__ import annotations

import math
import statistics
import time
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from cortex_api.config import get_db_session
from cortex_api.auth import Role, require_role

router = APIRouter()


@dataclass
class TestVariant:
    """A test variant."""
    variant_id: str
    name: str
    description: str = ""
    allocation: float = 0.5  # Percentage of traffic
    is_control: bool = False


@dataclass
class TestMetric:
    """A metric to measure in an A/B test."""
    metric_id: str
    name: str
    type: str = "binary"  # binary, continuous, ratio
    target: float = 0.0
    unit: str = ""


@dataclass
class TestResult:
    """A test result."""
    test_id: str
    status: str  # running, significant, not_significant, inconclusive
    p_value: float
    confidence: float
    lift: float
    winner: str = ""
    recommendation: str = ""
    days_elapsed: int = 0
    sample_size: int = 0
    significance_threshold: float = 0.05
    # UTP-062: uncertainty is reported, not hidden behind a winner label.
    # decision is one of winner / no_winner / insufficient_data /
    # invalid_input; winner is set only when decision == "winner".
    decision: str = "no_winner"
    method: str = "pooled_two_proportion_z_test"
    counts: dict = field(default_factory=dict)
    difference: float = 0.0
    difference_ci: list[float] = field(default_factory=list)
    confidence_level: float = 0.95
    min_sample_size: int = 100


@dataclass
class BayesianResult:
    """Bayesian A/B test result."""
    test_id: str
    variant_a_prob: float
    variant_b_prob: float
    lift_prob: float
    expected_loss_a: float
    expected_loss_b: float
    recommendation: str
    confidence: float
    # UTP-062: same non-decision discipline as the frequentist result.
    decision: str = "no_winner"
    method: str = "beta_posterior_normal_approximation"
    counts: dict = field(default_factory=dict)
    min_sample_size: int = 100


def _valid_counts(data: dict) -> tuple[int, int] | None:
    """Return (conversions, visitors) or None for missing/invalid input.

    UTP-062: missing visitors used to default to 1000, inventing a
    sample the caller never supplied. A confidence value cannot be
    promoted to a recommendation with missing inputs.
    """
    if type(data) is not dict or set(data) != {"conversions", "visitors"}:
        return None
    conv = data.get("conversions")
    visitors = data.get("visitors")
    for value in (conv, visitors):
        if type(value) is not int:
            return None
    if visitors <= 0 or conv < 0 or conv > visitors or visitors > 10_000_000 or conv > 10_000_000:
        return None
    return conv, visitors


def _difference_ci(rate_a, n_a, rate_b, n_b, alpha):
    """Wald CI for rate_b - rate_a (unpooled SE), [] when undefined."""
    if n_a <= 0 or n_b <= 0:
        return []
    se = math.sqrt(rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b)
    zcrit = statistics.NormalDist().inv_cdf(1 - alpha / 2)
    diff = rate_b - rate_a
    return [diff - zcrit * se, diff + zcrit * se]


class ABTestFramework:
    """A/B testing framework with statistical rigor."""

    def __init__(self):
        self._tests: dict[str, dict] = {}
        self._results: dict[str, TestResult] = {}
        self._bayesian_results: dict[str, BayesianResult] = {}

    # ── Test Management ─────────────────────────────────────────────────────

    def create_test(
        self,
        test_id: str,
        name: str,
        variants: list[TestVariant],
        metrics: list[TestMetric],
        significance_threshold: float = 0.05,
        min_sample_size: int = 100,
    ) -> dict:
        """Create an A/B test."""
        test = {
            "test_id": test_id,
            "name": name,
            "variants": variants,
            "metrics": metrics,
            "significance_threshold": significance_threshold,
            "min_sample_size": min_sample_size,
            "status": "running",
            "created_at": time.time(),
            "results": {},
        }

        self._tests[test_id] = test
        return test

    # ── Statistical Significance ─────────────────────────────────────────────

    def calculate_significance(
        self,
        variant_a_data: dict,
        variant_b_data: dict,
        *,
        min_sample_size: int = 100,
        significance_threshold: float = 0.05,
    ) -> TestResult:
        """Calculate statistical significance between two variants.

        Pooled two-proportion z-test (TASK-REL-030 corrected the inverted
        p-value). UTP-062: a winner is declared only under the predeclared
        rule — both variants reach ``min_sample_size``, p < threshold,
        and the difference CI excludes zero. Close rates report their
        uncertainty with decision "no_winner"; insufficient or invalid
        input returns an explicit non-decision (status "inconclusive"),
        never a winner and never an invented sample size. Counts and
        method are recorded on the result, not only a score.
        """
        alpha = significance_threshold
        if type(alpha) not in (int, float) or not (0 < alpha <= 0.1) or type(min_sample_size) is not int or min_sample_size < 30:
            alpha = 0.05; min_sample_size = 100
        counts_a = _valid_counts(variant_a_data)
        counts_b = _valid_counts(variant_b_data)
        base = dict(
            test_id=f"test_{int(time.time())}",
            method="pooled_two_proportion_z_test",
            confidence_level=1 - alpha,
            min_sample_size=min_sample_size,
            significance_threshold=alpha,
        )
        if counts_a is None or counts_b is None:
            return TestResult(
                status="inconclusive",
                p_value=1.0,
                confidence=0.0,
                lift=0.0,
                winner="",
                decision="invalid_input",
                recommendation=(
                    "Invalid input: conversions and visitors must be "
                    "integers with 0 <= conversions <= visitors for both "
                    "variants; no decision"
                ),
                sample_size=0,
                counts={},
                **base,
            )
        conv_a, visitors_a = counts_a
        conv_b, visitors_b = counts_b
        counts = {
            "variant_a": {"conversions": conv_a, "visitors": visitors_a},
            "variant_b": {"conversions": conv_b, "visitors": visitors_b},
        }
        if visitors_a <= 0 or visitors_b <= 0:
            return TestResult(
                status="inconclusive",
                p_value=1.0,
                confidence=0.0,
                lift=0.0,
                winner="",
                decision="insufficient_data",
                recommendation=(
                    "Insufficient data: both variants need visitors "
                    "before significance can be assessed; no decision"
                ),
                sample_size=visitors_a + visitors_b,
                counts=counts,
                **base,
            )

        rate_a = conv_a / visitors_a
        rate_b = conv_b / visitors_b
        counts["variant_a"]["rate"] = rate_a
        counts["variant_b"]["rate"] = rate_b
        p_pool = (conv_a + conv_b) / (visitors_a + visitors_b)
        se = math.sqrt(
            p_pool * (1 - p_pool) * (1 / visitors_a + 1 / visitors_b)
        )
        z = (rate_b - rate_a) / se if se > 0 else 0.0
        # Two-sided p-value: 2 * (1 - Phi(|z|)); Phi via erf.
        p_value = 1.0 - math.erf(abs(z) / math.sqrt(2))
        confidence = 1.0 - p_value
        lift = (rate_b - rate_a) / rate_a if rate_a > 0 else 0.0
        ci = _difference_ci(rate_a, visitors_a, rate_b, visitors_b, alpha)
        difference = rate_b - rate_a

        if visitors_a < min_sample_size or visitors_b < min_sample_size:
            status = "inconclusive"
            decision = "insufficient_data"
            winner = ""
            recommendation = (
                f"Insufficient data: {visitors_a}/{visitors_b} visitors "
                f"per variant is below the predeclared minimum "
                f"{min_sample_size}; p={p_value:.4f} and difference CI "
                f"reported for uncertainty only; no decision"
            )
        elif p_value < alpha and ci and (ci[0] > 0 or ci[1] < 0):
            winner = "B" if rate_b > rate_a else "A"
            status = "significant"
            decision = "winner"
            recommendation = (
                f"Variant {winner} is significantly better "
                f"(p={p_value:.4f}, difference {difference:.4f}, "
                f"CI [{ci[0]:.4f}, {ci[1]:.4f}])"
            )
        else:
            status = "not_significant"
            decision = "no_winner"
            winner = ""
            recommendation = (
                f"No significant difference (p={p_value:.4f}, "
                f"difference {difference:.4f}, CI "
                f"[{ci[0]:.4f}, {ci[1]:.4f}]); no winner declared"
            )

        return TestResult(
            status=status,
            p_value=p_value,
            confidence=confidence,
            lift=lift,
            winner=winner,
            decision=decision,
            recommendation=recommendation,
            sample_size=visitors_a + visitors_b,
            counts=counts,
            difference=difference,
            difference_ci=ci,
            **base,
        )

    # ── Bayesian A/B Testing ────────────────────────────────────────────────

    def bayesian_test(
        self,
        variant_a_data: dict,
        variant_b_data: dict,
        *,
        min_sample_size: int = 100,
    ) -> BayesianResult:
        """Bayesian A/B test (Beta posteriors, normal approximation).

        UTP-062: a "choose variant" recommendation requires the
        predeclared minimum sample on both variants and posterior
        probability beyond 0.95/0.05; anything else is an explicit
        non-decision. Missing counts are invalid, never defaulted.
        """
        if type(min_sample_size) is not int or min_sample_size < 30:
            min_sample_size = 100
        counts_a = _valid_counts(variant_a_data)
        counts_b = _valid_counts(variant_b_data)
        if counts_a is None or counts_b is None:
            return BayesianResult(
                test_id=f"bayesian_{int(time.time())}",
                variant_a_prob=0.5,
                variant_b_prob=0.5,
                lift_prob=0.5,
                expected_loss_a=0.0,
                expected_loss_b=0.0,
                recommendation="Invalid input: no decision",
                confidence=0.0,
                decision="invalid_input",
                counts={},
                min_sample_size=min_sample_size,
            )
        a_conversions, a_visitors = counts_a
        b_conversions, b_visitors = counts_b
        counts = {
            "variant_a": {"conversions": a_conversions, "visitors": a_visitors},
            "variant_b": {"conversions": b_conversions, "visitors": b_visitors},
        }
        if a_visitors <= 0 or b_visitors <= 0:
            return BayesianResult(
                test_id=f"bayesian_{int(time.time())}",
                variant_a_prob=0.5,
                variant_b_prob=0.5,
                lift_prob=0.5,
                expected_loss_a=0.0,
                expected_loss_b=0.0,
                recommendation="Insufficient data: no decision",
                confidence=0.0,
                decision="insufficient_data",
                counts=counts,
                min_sample_size=min_sample_size,
            )

        a_alpha = a_conversions + 1
        a_beta = a_visitors - a_conversions + 1
        b_alpha = b_conversions + 1
        b_beta = b_visitors - b_conversions + 1
        a_rate = a_alpha / (a_alpha + a_beta)
        b_rate = b_alpha / (b_alpha + b_beta)
        a_var = a_alpha * a_beta / ((a_alpha + a_beta) ** 2 * (a_alpha + a_beta + 1))
        b_var = b_alpha * b_beta / ((b_alpha + b_beta) ** 2 * (b_alpha + b_beta + 1))
        diff_mean = b_rate - a_rate
        diff_std = math.sqrt(a_var + b_var)
        if diff_std > 0:
            prob_b_better = math.erf(diff_mean / (diff_std * math.sqrt(2))) / 2 + 0.5
        else:
            prob_b_better = 0.5
        expected_loss_a = max(0, b_rate - a_rate) * a_visitors
        expected_loss_b = max(0, a_rate - b_rate) * b_visitors

        if a_visitors < min_sample_size or b_visitors < min_sample_size:
            decision = "insufficient_data"
            recommendation = (
                "Insufficient data: below the predeclared minimum "
                f"{min_sample_size} visitors per variant; posterior "
                "reported for uncertainty only; no decision"
            )
        elif prob_b_better > 0.95:
            decision = "winner"
            recommendation = "Choose variant B - high confidence"
        elif prob_b_better < 0.05:
            decision = "winner"
            recommendation = "Choose variant A - high confidence"
        else:
            decision = "no_winner"
            recommendation = "Continue testing - insufficient data"

        return BayesianResult(
            test_id=f"bayesian_{int(time.time())}",
            variant_a_prob=1.0 - prob_b_better,
            variant_b_prob=prob_b_better,
            lift_prob=prob_b_better,
            expected_loss_a=expected_loss_a,
            expected_loss_b=expected_loss_b,
            recommendation=recommendation,
            confidence=abs(prob_b_better - 0.5) * 2,
            decision=decision,
            counts=counts,
            min_sample_size=min_sample_size,
        )

    # ── Sequential Testing ───────────────────────────────────────────────────

    def sequential_test(
        self,
        test_id: str,
        daily_data: list[dict],
        alpha: float = 0.05,
        max_days: int = 30,
    ) -> TestResult:
        """Sequential A/B test that can stop early."""
        if type(alpha) not in (int, float) or not (0 < alpha <= 0.1):
            alpha = 0.05
        if type(max_days) is not int or max_days < 0:
            max_days = 30
        if not isinstance(daily_data, list) or not daily_data:
            return self.calculate_significance({"conversions": 0, "visitors": 0}, {"conversions": 0, "visitors": 0}, significance_threshold=alpha)
        cum_a = 0
        cum_b = 0
        cum_visitors_a = 0
        cum_visitors_b = 0

        for day, data in enumerate(daily_data):
            if day > max_days:
                break

            if not isinstance(data, dict):
                return self.calculate_significance({"conversions": "x", "visitors": 0}, {"conversions": 0, "visitors": 0}, significance_threshold=alpha)
            vals = [data.get(k) for k in ("a_conversions", "b_conversions", "a_visitors", "b_visitors")]
            if any(type(v) is not int or v < 0 for v in vals):
                return self.calculate_significance({"conversions": "x", "visitors": 0}, {"conversions": 0, "visitors": 0}, significance_threshold=alpha)
            cum_a += vals[0]; cum_b += vals[1]
            cum_visitors_a += vals[2]; cum_visitors_b += vals[3]

            # Check significance at each step
            result = self.calculate_significance(
                {"conversions": cum_a, "visitors": cum_visitors_a},
                {"conversions": cum_b, "visitors": cum_visitors_b},
                significance_threshold=alpha,
            )

            result.days_elapsed = day + 1

            if result.status == "significant":
                result.recommendation += f" - stopped early at day {day + 1}"
                return result

        return result

    # ── Holdout Management ──────────────────────────────────────────────────

    def create_holdout(
        self,
        test_id: str,
        holdout_size: float = 0.1,
    ) -> dict:
        """Create a holdout/control group."""
        return {
            "test_id": test_id,
            "holdout_size": holdout_size,
            "holdout_id": f"holdout_{test_id}",
            "created_at": time.time(),
        }

    # ── Test Automation ──────────────────────────────────────────────────────

    def auto_run_test(
        self,
        test_id: str,
        variant_a_data: dict,
        variant_b_data: dict,
    ) -> dict:
        """Auto-run an A/B test and return results."""
        test = self._tests.get(test_id)
        if not test:
            return {"status": "NOT_FOUND"}

        # Run both frequentist and Bayesian
        freq_result = self.calculate_significance(
            variant_a_data,
            variant_b_data,
            min_sample_size=test.get("min_sample_size", 100),
            significance_threshold=test.get("significance_threshold", 0.05),
        )
        bayes_result = self.bayesian_test(
            variant_a_data,
            variant_b_data,
            min_sample_size=test.get("min_sample_size", 100),
        )

        self._results[test_id] = freq_result
        self._bayesian_results[test_id] = bayes_result

        return {
            "test_id": test_id,
            "frequentist": freq_result.__dict__,
            "bayesian": bayes_result.__dict__,
        }

    # ── Reporting ──────────────────────────────────────────────────────────

    def get_ab_test_report(self) -> dict[str, Any]:
        """Generate an A/B test report."""
        total = len(self._results)
        significant = sum(1 for r in self._results.values() if r.status == "significant")

        return {
            "total_tests": len(self._tests),
            "completed_tests": total,
            "significant_tests": significant,
            "bayesian_tests": len(self._bayesian_results),
        }


# Module-level singleton
ab_test_framework = ABTestFramework()


# ── API Routes ──────────────────────────────────────────────────────────────


@router.post("/api/v1/ab-test/create")
async def create_ab_test(
    payload: dict,
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(require_role(Role.CORTEX_ADMIN)),
):
    """Create an A/B test."""
    variants = [TestVariant(**v) for v in payload["variants"]]
    metrics = [TestMetric(**m) for m in payload["metrics"]]

    test = ab_test_framework.create_test(
        test_id=payload["test_id"],
        name=payload["name"],
        variants=variants,
        metrics=metrics,
        significance_threshold=payload.get("significance_threshold", 0.05),
        min_sample_size=payload.get("min_sample_size", 100),
    )

    return {"test_id": test["test_id"], "status": "created"}


@router.post("/api/v1/ab-test/{test_id}/run")
async def run_ab_test(
    test_id: str,
    payload: dict,
    user: dict = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    """Run an A/B test."""
    return ab_test_framework.auto_run_test(
        test_id=test_id,
        variant_a_data=payload["variant_a"],
        variant_b_data=payload["variant_b"],
    )


@router.get("/api/v1/ab-test/{test_id}/result")
async def get_ab_test_result(
    test_id: str,
    user: dict = Depends(require_role(Role.CORTEX_VIEWER)),
):
    """Get A/B test result."""
    result = ab_test_framework._results.get(test_id)
    if not result:
        return {"status": "NOT_FOUND"}

    return result.__dict__


@router.post("/api/v1/ab-test/bayesian")
async def bayesian_ab_test(
    payload: dict,
    user: dict = Depends(require_role(Role.CORTEX_OPERATOR)),
):
    """Run Bayesian A/B test."""
    result = ab_test_framework.bayesian_test(
        payload["variant_a"],
        payload["variant_b"],
    )
    return result.__dict__


@router.get("/api/v1/ab-test/report")
async def ab_test_report(
    user: dict = Depends(require_role(Role.CORTEX_VIEWER)),
):
    """Get A/B test report."""
    return ab_test_framework.get_ab_test_report()
