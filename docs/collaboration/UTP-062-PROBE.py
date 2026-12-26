"""UTP-062 probe: A/B uncertainty instead of a spurious winner.

Run from repo root: python3 docs/collaboration/UTP-062-PROBE.py
Fixed synthetic counts only. Expected p-values / CIs are computed here
independently (pooled two-proportion z-test; Wald difference CI) and
compared with both Cortex frameworks through their normal APIs.
"""

import math
import statistics
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Cortex/apps/api/src"))

# Stub web/auth deps when running outside the Cortex venv; the
# statistics under test do not use them.
try:
    import fastapi  # noqa: F401
except ImportError:
    fastapi = types.ModuleType("fastapi")

    class _Router:
        def post(self, *a, **k):
            return lambda f: f

        def get(self, *a, **k):
            return lambda f: f

    class HTTPException(Exception):
        def __init__(self, status_code, detail=""):
            super().__init__(detail)
            self.status_code = status_code
            self.detail = detail

    fastapi.APIRouter = _Router
    fastapi.Depends = lambda *a, **k: None
    fastapi.HTTPException = HTTPException
    sys.modules["fastapi"] = fastapi
    sa = types.ModuleType("sqlalchemy")
    sa_async = types.ModuleType("sqlalchemy.ext.asyncio")
    sa_async.AsyncSession = object
    sys.modules.setdefault("sqlalchemy", sa)
    sys.modules.setdefault("sqlalchemy.ext", types.ModuleType("sqlalchemy.ext"))
    sys.modules["sqlalchemy.ext.asyncio"] = sa_async
    pkg = types.ModuleType("cortex_api")
    pkg.__path__ = [str(Path(__file__).resolve().parents[2] / "Cortex/apps/api/src/cortex_api")]
    sys.modules["cortex_api"] = pkg
    config = types.ModuleType("cortex_api.config")
    config.get_db_session = lambda: None
    sys.modules["cortex_api.config"] = config
    auth = types.ModuleType("cortex_api.auth")
    auth.Role = types.SimpleNamespace(CORTEX_ADMIN="admin", CORTEX_OPERATOR="op", CORTEX_VIEWER="viewer")
    auth.require_role = lambda *a, **k: (lambda: None)
    sys.modules["cortex_api.auth"] = auth

from cortex_api.ab_experiment_framework import ABExperimentFramework  # noqa: E402
from cortex_api.ab_test_framework import ABTestFramework  # noqa: E402


def reference(conv_a, n_a, conv_b, n_b, alpha=0.05):
    """Independent pooled z-test p-value and Wald difference CI."""
    rate_a, rate_b = conv_a / n_a, conv_b / n_b
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se_pool = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    z = (rate_b - rate_a) / se_pool if se_pool else 0.0
    p_value = 1.0 - math.erf(abs(z) / math.sqrt(2))
    se = math.sqrt(rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b)
    zcrit = statistics.NormalDist().inv_cdf(1 - alpha / 2)
    diff = rate_b - rate_a
    return p_value, diff, [diff - zcrit * se, diff + zcrit * se]


def seed(fw, counts):
    exp = fw.create_experiment(name="utp062-probe")
    for variant in fw._variants.values():
        if variant.experiment_id != exp.experiment_id:
            continue
        samples, conversions = counts[variant.name]
        variant.sample_count = samples
        variant.conversion_count = conversions
        variant.conversion_rate = conversions / samples if samples else 0.0
    return exp.experiment_id


checks = []
fw = ABTestFramework()

# 1. Close rates: uncertainty reported, no winner, matches reference.
r = fw.calculate_significance(
    {"conversions": 500, "visitors": 1000},
    {"conversions": 520, "visitors": 1000},
)
p_ref, diff_ref, ci_ref = reference(500, 1000, 520, 1000)
checks.append((
    "close-rate cohort: no winner, p/CI match independent reference",
    r.decision == "no_winner" and r.winner == ""
    and abs(r.p_value - p_ref) < 1e-12
    and abs(r.difference - diff_ref) < 1e-12
    and all(abs(a - b) < 1e-12 for a, b in zip(r.difference_ci, ci_ref))
    and r.difference_ci[0] < 0 < r.difference_ci[1]
    and r.counts["variant_a"]["visitors"] == 1000
    and r.method == "pooled_two_proportion_z_test",
))

# 2. Clearly separated fixture: winner under the predeclared rule.
r = fw.calculate_significance(
    {"conversions": 100, "visitors": 1000},
    {"conversions": 200, "visitors": 1000},
)
p_ref, _, ci_ref = reference(100, 1000, 200, 1000)
checks.append((
    "separated fixture: winner B, CI excludes zero, matches reference",
    r.decision == "winner" and r.winner == "B"
    and abs(r.p_value - p_ref) < 1e-15
    and all(abs(a - b) < 1e-12 for a, b in zip(r.difference_ci, ci_ref))
    and r.difference_ci[0] > 0,
))

# 3. Tiny separated sample: p is small but minimum unmet -> non-decision.
r = fw.calculate_significance(
    {"conversions": 0, "visitors": 5},
    {"conversions": 5, "visitors": 5},
)
checks.append((
    "insufficient data (5/variant): explicit non-decision, no winner",
    r.decision == "insufficient_data" and r.status == "inconclusive"
    and r.winner == "" and r.p_value < 0.05,
))

# 4. Zero-size group and missing counts: non-decision, nothing invented.
r_zero = fw.calculate_significance(
    {"conversions": 0, "visitors": 0},
    {"conversions": 10, "visitors": 100},
)
r_missing = fw.calculate_significance(
    {"conversions": 10},
    {"conversions": 20, "visitors": 100},
)
checks.append((
    "zero-size group / missing visitors: non-decision, no default sample",
    r_zero.decision == "insufficient_data" and r_zero.winner == ""
    and r_missing.decision == "invalid_input" and r_missing.winner == ""
    and r_missing.sample_size == 0,
))

# 5. Experiment framework: close rates name no winning variant.
efw = ABExperimentFramework()
exp_id = seed(efw, {"control": (1000, 500), "treatment": (1000, 520)})
res = efw.analyze_experiment(exp_id)
p_ref, diff_ref, ci_ref = reference(500, 1000, 520, 1000)
checks.append((
    "experiment close rates: winning_variant empty, uncertainty recorded",
    res.decision == "no_winner" and res.winning_variant == ""
    and res.statistical_significance is False
    and abs(res.p_value - p_ref) < 1e-12
    and abs(res.difference - diff_ref) < 1e-12
    and all(abs(a - b) < 1e-12 for a, b in zip(res.difference_ci, ci_ref))
    and res.variant_results[0]["sample_count"] == 1000
    and res.analysis_method == "pooled_two_proportion_z_test",
))

# 6. Experiment insufficient/zero + separated control-better case.
exp_id = seed(efw, {"control": (5, 0), "treatment": (5, 5)})
res_small = efw.analyze_experiment(exp_id)
exp_id = seed(efw, {"control": (0, 0), "treatment": (100, 10)})
res_zero = efw.analyze_experiment(exp_id)
exp_id = seed(efw, {"control": (1000, 200), "treatment": (1000, 100)})
res_ctrl = efw.analyze_experiment(exp_id)
checks.append((
    "experiment insufficient/zero non-decision; separated control wins",
    res_small.decision == "insufficient_data"
    and res_small.winning_variant == ""
    and res_zero.decision == "insufficient_data"
    and res_zero.winning_variant == ""
    and res_ctrl.decision == "winner"
    and res_ctrl.winning_variant == "control"
    and res_ctrl.difference_ci[1] < 0,
))

passed = 0
for name, ok in checks:
    print(("PASS" if ok else "FAIL"), name)
    passed += bool(ok)
print(f"{passed}/{len(checks)}")
sys.exit(0 if passed == len(checks) else 1)
