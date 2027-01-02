"""
Cortex/apps/api/src/cortex_api/ab_experiment_framework.py — Cortex A/B Experiment Framework.

Manages A/B tests and experiments: experiment design, traffic splitting,
statistical analysis, significance testing, and automated experiment
optimization with Bayesian and frequentist approaches.
"""
from __future__ import annotations

import copy
import hashlib
import math
import re
import statistics
import time
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, HTTPException

router = APIRouter()


@dataclass
class Experiment:
    """An A/B experiment."""
    experiment_id: str
    name: str
    description: str = ""
    variants: list[dict] = field(default_factory=list)  # [{name, allocation, config}]
    metric: str = ""
    target_sample_size: int = 10000
    significance_level: float = 0.05
    status: str = "draft"  # draft, running, paused, completed, archived
    start_date: str = ""
    end_date: str = ""
    created_at: float = 0.0
    started_at: float = 0.0
    completed_at: float = 0.0


@dataclass
class ExperimentVariant:
    """A variant in an experiment."""
    variant_id: str
    experiment_id: str
    name: str
    allocation: float = 0.5
    configuration: dict = field(default_factory=dict)
    sample_count: int = 0
    conversion_count: int = 0
    conversion_rate: float = 0.0
    confidence_interval: list[float] = field(default_factory=list)


@dataclass
class ExperimentResult:
    """Results of an experiment."""
    experiment_id: str
    total_participants: int
    variant_results: list[dict] = field(default_factory=list)
    winning_variant: str = ""
    p_value: float = 0.0
    statistical_significance: bool = False
    lift_pct: float = 0.0
    confidence_level: float = 0.0
    recommended_action: str = ""
    analysis_method: str = "frequentist"
    # UTP-062: winning_variant is set only when decision == "winner".
    # decision: winner / no_winner / insufficient_data / invalid_input.
    decision: str = "no_winner"
    difference: float = 0.0
    difference_ci: list[float] = field(default_factory=list)
    min_sample_size: int = 100


@dataclass
class ExperimentAnalysis:
    """Statistical analysis of an experiment."""
    experiment_id: str
    variant_a: str
    variant_b: str
    conversion_rate_a: float = 0.0
    conversion_rate_b: float = 0.0
    lift: float = 0.0
    p_value: float = 0.0
    confidence_interval: list[float] = field(default_factory=list)
    significant: bool = False
    method: str = "z_test"


@dataclass
class BayesianAnalysis:
    """Bayesian analysis results."""
    experiment_id: str
    variant_a: str
    variant_b: str
    probability_a_wins: float = 0.5
    expected_loss_a: float = 0.0
    expected_loss_b: float = 0.0
    posterior_a: list[float] = field(default_factory=list)
    posterior_b: list[float] = field(default_factory=list)
    map_estimate: str = ""
    confidence: float = 0.0
    # UTP-062: map_estimate is a winner label only under the same
    # predeclared rule as the frequentist decision.
    decision: str = "no_winner"
    method: str = "beta_posterior_normal_approximation"
    counts: dict = field(default_factory=dict)
    min_sample_size: int = 100


@dataclass
class ExperimentTimeline:
    """Timeline of experiment events."""
    timeline_id: str
    experiment_id: str
    events: list[dict] = field(default_factory=list)
    milestones: list[dict] = field(default_factory=list)


def _two_proportion_p_value(conv_a: int, n_a: int, conv_b: int, n_b: int) -> float:
    """Two-sided p-value of the pooled two-proportion z-test.

    Returns 1.0 (no evidence of a difference) when either side has no
    observations or the pooled standard error is zero.
    """
    if n_a <= 0 or n_b <= 0:
        return 1.0
    p_pool = (conv_a + conv_b) / (n_a + n_b)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
    if se <= 0:
        return 1.0
    z = (conv_b / n_b - conv_a / n_a) / se
    return max(0.0, min(1.0, 1.0 - math.erf(abs(z) / math.sqrt(2))))


def _beta_posterior(conversions: int, samples: int) -> tuple[float, float, float, float]:
    """Beta(conversions+1, samples-conversions+1) posterior.

    Returns (alpha, beta, mean, variance) of the posterior.
    """
    alpha = conversions + 1
    beta = samples - conversions + 1
    total = alpha + beta
    mean = alpha / total
    variance = alpha * beta / (total * total * (total + 1))
    return alpha, beta, mean, variance


def _normal_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2)))


# UTP-062 predeclared minimum per variant before any winner label,
# matching ABTestFramework.create_test's default min_sample_size.
# A caller may strengthen the rule (smaller alpha) but never weaken
# it: significance_level above 0.05 clamps to 0.05.
MIN_SAMPLE_PER_VARIANT = 100
ALPHA_CEILING = 0.05
MAX_COUNT = 10_000_000
MAX_VARIANTS = 20

_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y",
    "х": "x", "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d",
    "ɡ": "g", "ⅼ": "l", "ο": "o", "α": "a",
})
_CREDENTIAL_PATTERNS = (
    re.compile(r"\bsk-(?:proj-)?[a-z0-9_-]{16,}"),
    re.compile(r"\bgh[pousr]_[a-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[a-z0-9_]{20,}"),
    re.compile(r"\bxox[baprs]-[a-z0-9-]{10,}"),
    re.compile(r"\bAIza[a-z0-9_-]{20,}"),
    re.compile(r"\beyj[a-z0-9_-]{8,}\.[a-z0-9_-]{8,}\.[a-z0-9_-]{8,}"),
    re.compile(r"\bbearer\s+\S{8,}"),
    re.compile(
        r"(?:api[_-]?key|secret[_-]?key|access[_-]?token|password|passwd|"
        r"credential|private[_-]?key)\s*[:=]\s*\S+"
    ),
)


def _folded(value: str) -> str:
    text = value
    for _ in range(32):
        decoded = urllib.parse.unquote(text)
        if decoded == text:
            break
        text = decoded
    folded = unicodedata.normalize("NFKC", text).casefold()
    folded = "".join(
        c for c in unicodedata.normalize("NFD", folded)
        if unicodedata.category(c)[0] != "M"
        and unicodedata.category(c) != "Cf")
    return folded.translate(_HOMOGLYPHS)



_CRED_KEYWORDS = ("secret", "token", "password", "passwd", "apikey",
                  "bearer", "credential", "privatekey", "auth", "key",
                  "pwd", "accesstoken", "authtoken", "secretkey")


def _canonical_identity(value: str) -> str:
    """Shadow identity: case/width/mark/separator variants are one
    identity (a, A, a., a_1-without-digit... canonical form drops
    every non-alphanumeric), stated here and in evidence."""
    return re.sub(r"[^a-z0-9]+", "", _folded(value))


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    if any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not skeleton.startswith(benign) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False





def _credential_shaped(value: str) -> bool:
    if re.fullmatch(r"(secretary|token|password|api-key)-\d+", value):
        return False
    if _screen_shaped(value):
        return True
    folded = _folded(value)
    # Benign label+number ids pass; marker ids do not.
    if re.fullmatch(r"(token|password|api[-_ ]?key)[-_ ]?\d+", folded):
        return False
    if any(p.search(folded) for p in _CREDENTIAL_PATTERNS):
        return True
    if re.search(r"\bAKIA[0-9A-Z]{16}\b", value):
        return True
    # Plain / separator-split / percent / homoglyph marker variants:
    # secret-1, s.e.c.r.e.t-1, %73ecret-1, homoglyph secret-1,
    # auth-1, key-1 refuse; secretary/tokenizer (keyword followed
    # by a letter) pass.
    for keyword in _CRED_KEYWORDS:
        shadow = r"[-_.\s/]*".join(keyword)
        if re.search(r"(?<![a-z])" + shadow + r"(?![a-z])", folded):
            return True
    compact = re.sub(r"[^a-z0-9]+", "", folded)
    if re.match(r"(secret|auth|key|pwd|bearer|credential|passwd)(\d|$)",
                compact):
        return True
    # Long mixed opaque token is credential-shaped, including when
    # split by ./:/ into shorter segments or at 24+ chars joined.
    if (len(compact) >= 24 and any(c.isdigit() for c in compact)
            and any(c.isalpha() for c in compact)
            and " " not in folded.strip()):
        return True
    for token in re.split(r"[^A-Za-z0-9_-]+", value):
        if (len(token) >= 24 and any(c.isdigit() for c in token)
                and any(c.isalpha() for c in token)):
            return True
    return False


def _safe_text(value: Any, max_len: int = 512, *, allow_empty: bool = False) -> bool:
    """Exact bounded text: no surrogates, controls, zero-width
    characters, padding, or credential-shaped content."""
    if type(value) is not str:
        return False
    if not allow_empty and not value:
        return False
    if len(value) > max_len or value != value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    for char in value:
        if unicodedata.category(char) in ("Cc", "Cf", "Cs"):
            return False
    if value and not any(
            unicodedata.category(c)[0] in "LN" for c in value):
        return False
    return not _credential_shaped(value)


def _safe_config(value: Any, depth: int = 0) -> bool:
    """Variant config is stored and returned, so it is screened like
    any other caller text: bounded exact containers, safe keys and
    string values (credential-shaped values refuse whole, never
    echoed), finite numbers, bool/None only otherwise."""
    if depth > 3:
        return False
    if type(value) is dict:
        return len(value) <= 32 and all(
            _safe_text(k, 128) and _safe_config(v, depth + 1)
            for k, v in value.items())
    if type(value) in (list, tuple):
        return len(value) <= 32 and all(
            _safe_config(v, depth + 1) for v in value)
    if type(value) is str:
        return _safe_text(value, 512, allow_empty=True)
    if type(value) in (int, float):
        return math.isfinite(value)
    return value is None or type(value) is bool


def _clamped_alpha(alpha: Any) -> float:
    if (
        type(alpha) not in (int, float)
        or not math.isfinite(alpha)
        or not (0 < alpha <= 0.1)
    ):
        return ALPHA_CEILING
    return min(float(alpha), ALPHA_CEILING)


def _valid_variant_counts(variant: "ExperimentVariant") -> bool:
    return (
        type(variant.sample_count) is int
        and type(variant.conversion_count) is int
        and 0 <= variant.conversion_count <= variant.sample_count <= MAX_COUNT
    )


def _difference_ci(rate_a, n_a, rate_b, n_b, alpha):
    """Wald CI for rate_b - rate_a (unpooled SE), [] when undefined."""
    if n_a <= 0 or n_b <= 0:
        return []
    se = math.sqrt(rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b)
    zcrit = statistics.NormalDist().inv_cdf(1 - alpha / 2)
    diff = rate_b - rate_a
    return [diff - zcrit * se, diff + zcrit * se]


def _expected_loss_normal(mu: float, sd: float) -> float:
    """E[max(X, 0)] for X ~ N(mu, sd^2) — the Bayesian expected loss of
    choosing the other variant when the true difference is X."""
    if sd <= 0:
        return max(0.0, mu)
    phi = math.exp(-0.5 * (mu / sd) ** 2) / math.sqrt(2 * math.pi)
    return sd * phi + mu * _normal_cdf(mu / sd)


class ABExperimentFramework:
    """A/B experiment framework engine."""

    def __init__(self):
        self._experiments: dict[str, Experiment] = {}
        self._variants: dict[str, ExperimentVariant] = {}
        self._results: dict[str, ExperimentResult] = {}
        self._analyses: dict[str, ExperimentAnalysis] = {}
        self._bayesian: dict[str, BayesianAnalysis] = {}
        # Counts of record live here, updated only by
        # record_participant; ExperimentVariant count fields are a
        # synced view, so mutating a variant object cannot forge
        # counts into an analysis. In-process trusted code can
        # still reach mangled names; that is not a security
        # boundary and no unforgeable claim is made.
        self.__counts: dict[str, list[int]] = {}

    def create_experiment(
        self,
        name: str,
        description: str = "",
        metric: str = "conversion_rate",
        variants: list[dict] | None = None,
        target_sample_size: int = 10000,
        significance_level: float = 0.05,
    ) -> Experiment:
        """Create an A/B experiment.

        Malformed variants (non-list, non-dict rows, missing/extra
        keys, missing name or allocation, junk allocation,
        surrogate/control/credential-shaped names, duplicates)
        raise a typed ValueError that never echoes caller text.
        significance_level clamps to the 0.05 ceiling.
        """
        if not _safe_text(name, 512):
            raise ValueError("text invalid")
        if not _safe_text(description, 512, allow_empty=True):
            raise ValueError("text invalid")
        if not _safe_text(metric, 128):
            raise ValueError("text invalid")
        if type(target_sample_size) is not int or not (
            MIN_SAMPLE_PER_VARIANT <= target_sample_size <= MAX_COUNT
        ):
            raise ValueError("target sample size invalid")
        significance_level = _clamped_alpha(significance_level)
        if variants is None or (type(variants) is list and not variants):
            variants = [
                {"name": "control", "allocation": 0.5, "config": {}},
                {"name": "treatment", "allocation": 0.5, "config": {}},
            ]
        if type(variants) is not list or not (2 <= len(variants) <= MAX_VARIANTS):
            raise ValueError("variants invalid")
        seen_names: set[str] = set()
        total_allocation = 0.0
        clean_variants: list[dict] = []
        for variant in variants:
            if type(variant) is not dict or not (
                {"name", "allocation"} <= set(variant) <= {"name", "allocation", "config"}
            ):
                raise ValueError("variants invalid")
            vname = variant["name"]
            allocation = variant["allocation"]
            config = variant.get("config", {})
            if not _safe_text(vname, 128):
                raise ValueError("variants invalid")
            folded_name = _canonical_identity(vname)
            if folded_name in seen_names:
                raise ValueError("duplicate variant names")
            seen_names.add(folded_name)
            if (
                type(allocation) not in (int, float)
                or not math.isfinite(allocation)
                or not (0 < allocation <= 1)
            ):
                raise ValueError("variants invalid")
            if type(config) is not dict or not _safe_config(config):
                raise ValueError("variants invalid")
            total_allocation += float(allocation)
            clean_variants.append(
                {"name": vname, "allocation": float(allocation), "config": copy.deepcopy(config)}
            )
        if abs(total_allocation - 1.0) > 1e-6:
            raise ValueError("variant allocations must sum to 1")
        experiment = Experiment(
            experiment_id=hashlib.md5(
                f"experiment:{name}:{time.time()}".encode()
            ).hexdigest()[:12],
            name=name,
            description=description,
            metric=metric,
            target_sample_size=target_sample_size,
            significance_level=significance_level,
            created_at=time.time(),
            variants=clean_variants,
        )
        self._experiments[experiment.experiment_id] = experiment

        # Create variants
        for v in experiment.variants:
            variant = ExperimentVariant(
                variant_id=hashlib.md5(
                    f"variant:{experiment.experiment_id}:{v['name']}:{time.time()}".encode()
                ).hexdigest()[:12],
                experiment_id=experiment.experiment_id,
                name=v["name"],
                allocation=v["allocation"],
                configuration=copy.deepcopy(v.get("config", {})),
            )
            self._variants[variant.variant_id] = variant
            self.__counts[variant.variant_id] = [0, 0]

        return experiment


    def __sync_counts(self, variants) -> None:
        for v in variants:
            counts = self.__counts.get(v.variant_id)
            if counts is None:
                v.sample_count = -1
                v.conversion_count = -1
            else:
                v.sample_count, v.conversion_count = counts
            v.conversion_rate = (
                v.conversion_count / v.sample_count
                if v.sample_count and v.sample_count > 0 else 0.0)

    def start_experiment(self, experiment_id: str) -> dict:
        """Start an experiment."""
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            raise HTTPException(404, "Experiment not found")

        experiment.status = "running"
        experiment.started_at = time.time()

        return {"experiment_id": experiment_id, "status": "running"}

    def record_participant(
        self,
        experiment_id: str,
        variant_name: str,
        converted: bool = False,
    ) -> dict:
        """Record a participant in an experiment."""
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            raise HTTPException(404, "Experiment not found")

        if not _safe_text(variant_name, 128) or type(converted) is not bool:
            raise HTTPException(422, "participant invalid")
        variant = None
        for v in self._variants.values():
            if v.experiment_id == experiment_id and v.name == variant_name:
                variant = v
                break

        if not variant:
            raise HTTPException(404, "Variant not found in experiment")
        self.__sync_counts([variant])
        if not _valid_variant_counts(variant) or variant.sample_count >= MAX_COUNT:
            raise HTTPException(422, "participant invalid")

        counts = self.__counts[variant.variant_id]
        counts[0] += 1
        if converted is True:
            counts[1] += 1
        self.__sync_counts([variant])

        return {
            "experiment_id": experiment_id,
            "variant": variant_name,
            "sample_count": variant.sample_count,
            "conversion_rate": variant.conversion_rate,
        }

    def analyze_experiment(
        self,
        experiment_id: str,
        method: str = "frequentist",
    ) -> ExperimentResult:
        """Analyze experiment results.

        UTP-062: the highest observed rate is not a winner. A winner is
        declared only under the predeclared rule — control and the best
        non-control variant each reach MIN_SAMPLE_PER_VARIANT, the
        pooled two-proportion p-value (TASK-REL-030) is below the
        experiment significance level, and the difference CI excludes
        zero. Close rates report p-value, difference and CI with
        decision "no_winner"; insufficient/invalid counts return an
        explicit non-decision with winning_variant "".
        """
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            raise HTTPException(404, "Experiment not found")

        variants = [v for v in self._variants.values() if v.experiment_id == experiment_id]
        self.__sync_counts(variants)
        alpha = _clamped_alpha(experiment.significance_level)
        # Method is an allowlist; anything else (including
        # credential-shaped text) is invalid and never echoed.
        method_valid = method in ("frequentist", "bayesian")
        names_valid = all(_safe_text(v.name, 128) for v in variants)
        counts_valid = all(_valid_variant_counts(v) for v in variants)
        total_participants = (
            sum(v.sample_count for v in variants) if counts_valid else 0
        )
        variant_results = [
            {
                "variant": v.name if _safe_text(v.name, 128) else "",
                "sample_count": v.sample_count if _valid_variant_counts(v) else 0,
                "conversion_rate": (
                    v.conversion_count / v.sample_count
                    if _valid_variant_counts(v) and v.sample_count
                    else 0.0
                ),
                "conversions": v.conversion_count if _valid_variant_counts(v) else 0,
            }
            for v in variants
        ]

        control = next((v for v in variants if v.name == "control"), None)
        others = [v for v in variants if v is not control]
        # Only variants meeting the predeclared minimum are eligible
        # to win or to block: a tiny variant (e.g. 1/1) neither
        # declares nor vetoes a separated eligible comparison.
        eligible = [
            v for v in others if v.sample_count >= MIN_SAMPLE_PER_VARIANT
        ] if counts_valid else []
        treatment = (
            max(eligible, key=lambda v: v.conversion_count / v.sample_count)
            if eligible
            else None
        )

        decision = "insufficient_data"
        winning_variant = ""
        significant = False
        p_value = 1.0
        lift = 0.0
        difference = 0.0
        ci: list[float] = []
        action = "Insufficient data — no decision; continue collecting data"

        if not method_valid or not names_valid or not counts_valid:
            decision = "invalid_input"
            action = "Invalid input — no decision"
        elif control is None or sum(1 for v in variants if v.name == "control") != 1:
            decision = "invalid_input"
            action = "Invalid experiment — exactly one control required; no decision"
        elif (
            control.sample_count >= MIN_SAMPLE_PER_VARIANT
            and treatment is not None
        ):
            rate_c = control.conversion_count / control.sample_count
            rate_t = treatment.conversion_count / treatment.sample_count
            difference = rate_t - rate_c
            lift = difference / max(0.01, rate_c) * 100
            p_value = _two_proportion_p_value(
                control.conversion_count,
                control.sample_count,
                treatment.conversion_count,
                treatment.sample_count,
            )
            ci = _difference_ci(
                rate_c, control.sample_count,
                rate_t, treatment.sample_count, alpha,
            )
            # Bonferroni across all non-control comparisons.
            if p_value < alpha / max(1, len(others)) and ci and (ci[0] > 0 or ci[1] < 0):
                significant = True
                decision = "winner"
                if difference > 0:
                    winning_variant = treatment.name
                    action = f"Launch variant {winning_variant}"
                else:
                    winning_variant = control.name
                    action = "Revert to control, discard treatment"
            else:
                decision = "no_winner"
                action = "Continue collecting data"

        result = ExperimentResult(
            experiment_id=experiment_id,
            total_participants=total_participants,
            variant_results=variant_results,
            winning_variant=winning_variant,
            p_value=p_value,
            statistical_significance=significant,
            lift_pct=lift,
            confidence_level=1 - alpha,
            recommended_action=action,
            analysis_method=(
                "pooled_two_proportion_z_test"
                if method == "frequentist"
                else "beta_posterior_normal_approximation"
                if method == "bayesian"
                else "invalid_method"
            ),
            decision=decision,
            difference=difference,
            difference_ci=ci,
            min_sample_size=MIN_SAMPLE_PER_VARIANT,
        )
        self._results[experiment_id] = result

        if method == "bayesian":
            bayesian = self._bayesian_analysis(experiment_id, variants)
            self._bayesian[experiment_id] = bayesian

        return result

    def _bayesian_analysis(
        self,
        experiment_id: str,
        variants: list[ExperimentVariant],
    ) -> BayesianAnalysis:
        """Perform Bayesian analysis.

        Invalid counts or unsafe names are an explicit
        invalid_input non-decision; fewer than two variants meeting
        the predeclared minimum is insufficient_data. Rates are
        computed from counts, never from a stored conversion_rate.
        """
        self.__sync_counts(variants)
        if (
            not variants
            or not all(_safe_text(v.name, 128) for v in variants)
            or not all(_valid_variant_counts(v) for v in variants)
        ):
            return BayesianAnalysis(
                experiment_id=experiment_id,
                variant_a="",
                variant_b="",
                probability_a_wins=0.5,
                map_estimate="",
                confidence=0.0,
                decision="invalid_input",
                counts={},
                min_sample_size=MIN_SAMPLE_PER_VARIANT,
            )
        eligible = [
            v for v in variants if v.sample_count >= MIN_SAMPLE_PER_VARIANT
        ]
        if len(eligible) < 2:
            first = variants[0]
            second = variants[1] if len(variants) > 1 else variants[0]
            return BayesianAnalysis(
                experiment_id=experiment_id,
                variant_a=first.name,
                variant_b=second.name,
                probability_a_wins=0.5,
                map_estimate="",
                confidence=0.0,
                decision="insufficient_data",
                counts={
                    v.name: {
                        "conversions": v.conversion_count,
                        "samples": v.sample_count,
                    }
                    for v in variants
                },
                min_sample_size=MIN_SAMPLE_PER_VARIANT,
            )
        sorted_variants = sorted(
            eligible,
            key=lambda v: v.conversion_count / v.sample_count,
            reverse=True,
        )
        variant_a = sorted_variants[0]
        variant_b = sorted_variants[1]

        # Probability A wins: normal approximation to the Beta posteriors
        # (the same approximation ab_test_framework.bayesian_test uses).
        # TASK-REL-030: this was a linear formula in the raw rate gap —
        # 0.5 + 10 * (rate_a - rate_b), clamped — labelled "simulated"
        # only in a code comment while the API presented it as a measured
        # probability.
        alpha_a, beta_a, mean_a, var_a = _beta_posterior(
            variant_a.conversion_count, variant_a.sample_count
        )
        alpha_b, beta_b, mean_b, var_b = _beta_posterior(
            variant_b.conversion_count, variant_b.sample_count
        )
        diff_sd = math.sqrt(var_a + var_b)
        if diff_sd > 0:
            prob_a_wins = _normal_cdf((mean_a - mean_b) / diff_sd)
        else:
            prob_a_wins = 0.5
        prob_a_wins = max(0.0, min(1.0, prob_a_wins))

        # Expected loss of shipping a variant = E[max(other - own, 0)]
        # under the normal approximation to the posterior difference.
        expected_loss_a = _expected_loss_normal(mean_b - mean_a, diff_sd)
        expected_loss_b = _expected_loss_normal(mean_a - mean_b, diff_sd)

        # UTP-062: MAP label only under the predeclared rule.
        if (
            variant_a.sample_count < MIN_SAMPLE_PER_VARIANT
            or variant_b.sample_count < MIN_SAMPLE_PER_VARIANT
        ):
            decision = "insufficient_data"
            map_estimate = ""
        elif prob_a_wins > 0.95:
            decision = "winner"
            map_estimate = variant_a.name
        elif prob_a_wins < 0.05:
            decision = "winner"
            map_estimate = variant_b.name
        else:
            decision = "no_winner"
            map_estimate = ""
        bayesian = BayesianAnalysis(
            experiment_id=experiment_id,
            variant_a=variant_a.name,
            variant_b=variant_b.name,
            probability_a_wins=prob_a_wins,
            expected_loss_a=expected_loss_a,
            expected_loss_b=expected_loss_b,
            posterior_a=[float(alpha_a), float(beta_a)],
            posterior_b=[float(alpha_b), float(beta_b)],
            map_estimate=map_estimate,
            confidence=abs(prob_a_wins - 0.5) * 2,
            decision=decision,
            counts={
                variant_a.name: {
                    "conversions": variant_a.conversion_count,
                    "samples": variant_a.sample_count,
                },
                variant_b.name: {
                    "conversions": variant_b.conversion_count,
                    "samples": variant_b.sample_count,
                },
            },
            min_sample_size=MIN_SAMPLE_PER_VARIANT,
        )

        return bayesian

    def complete_experiment(self, experiment_id: str) -> dict:
        """Complete an experiment."""
        experiment = self._experiments.get(experiment_id)
        if not experiment:
            raise HTTPException(404, "Experiment not found")

        result = self.analyze_experiment(experiment_id)

        experiment.status = "completed"
        experiment.completed_at = time.time()

        return {
            "experiment_id": experiment_id,
            "status": "completed",
            "winning_variant": result.winning_variant,
            "decision": result.decision,
            "lift_pct": result.lift_pct,
            "significant": result.statistical_significance,
            "p_value": result.p_value,
            "difference": result.difference,
            "difference_ci": result.difference_ci,
            "analysis_method": result.analysis_method,
            "recommended_action": result.recommended_action,
        }

    def get_report(self) -> dict:
        """Get A/B experiment framework report."""
        return {
            "total_experiments": len(self._experiments),
            "total_variants": len(self._variants),
            "total_results": len(self._results),
            "total_bayesian_analyses": len(self._bayesian),
            "experiments_by_status": {
                s: sum(1 for e in self._experiments.values() if e.status == s)
                for s in ["draft", "running", "paused", "completed", "archived"]
            },
            "experiments": [
                {
                    "name": e.name,
                    "metric": e.metric,
                    "status": e.status,
                    "variants": len(e.variants),
                    "target_sample": e.target_sample_size,
                }
                for e in self._experiments.values()
            ],
        }


# Module-level singleton
ab_framework = ABExperimentFramework()


# ── API Routes ──────────────────────────────────────────────────────────────


@router.post("/api/v1/cortex/ab/experiments")
async def create_experiment(payload: dict):
    """Create an A/B experiment."""
    if type(payload) is not dict or "name" not in payload:
        raise HTTPException(422, "experiment invalid")
    try:
        experiment = ab_framework.create_experiment(
            name=payload["name"],
            description=payload.get("description", ""),
            metric=payload.get("metric", "conversion_rate"),
            variants=payload.get("variants", []),
            target_sample_size=payload.get("target_sample_size", 10000),
            significance_level=payload.get("significance_level", 0.05),
        )
    except ValueError:
        raise HTTPException(422, "experiment invalid") from None
    return {"experiment_id": experiment.experiment_id, "name": experiment.name, "status": experiment.status}


@router.post("/api/v1/cortex/ab/experiments/{experiment_id}/start")
async def start_experiment(experiment_id: str):
    """Start an experiment."""
    return ab_framework.start_experiment(experiment_id)


@router.post("/api/v1/cortex/ab/experiments/{experiment_id}/participants")
async def record_participant(experiment_id: str, payload: dict):
    """Record a participant."""
    return ab_framework.record_participant(
        experiment_id=experiment_id,
        variant_name=payload["variant_name"],
        converted=payload.get("converted", False),
    )


@router.get("/api/v1/cortex/ab/experiments/{experiment_id}/analyze")
async def analyze_experiment(experiment_id: str, method: str = "frequentist"):
    """Analyze experiment results."""
    result = ab_framework.analyze_experiment(experiment_id, method)
    return {
        "experiment_id": result.experiment_id,
        "winning_variant": result.winning_variant,
        "decision": result.decision,
        "p_value": result.p_value,
        "difference": result.difference,
        "difference_ci": result.difference_ci,
        "analysis_method": result.analysis_method,
        "min_sample_size": result.min_sample_size,
        "lift_pct": result.lift_pct,
        "significant": result.statistical_significance,
        "confidence_level": result.confidence_level,
        "recommended_action": result.recommended_action,
        "variant_results": result.variant_results,
    }


@router.post("/api/v1/cortex/ab/experiments/{experiment_id}/complete")
async def complete_experiment(experiment_id: str):
    """Complete an experiment."""
    return ab_framework.complete_experiment(experiment_id)


@router.get("/api/v1/cortex/ab/report")
async def get_report():
    """Get A/B experiment framework report."""
    return ab_framework.get_report()
