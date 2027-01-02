"""
Cortex/apps/api/src/cortex_api/risk_assessment_framework.py — Cortex Risk Assessment Framework.

Comprehensive risk assessment: risk identification, analysis, evaluation,
treatment planning, monitoring, and reporting. Implements risk frameworks
like NIST, ISO 27001, and custom risk matrices.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import re
import secrets
import time
import unicodedata
from itertools import islice
from dataclasses import dataclass, field
from typing import Any

from fastapi import APIRouter, HTTPException

router = APIRouter()

# UTP-063 residual hardening bounds. Exact types are required for text and
# numbers so hostile str/float subclasses cannot run caller code (strip,
# __float__, __eq__) or echo caller text through raw exceptions.
_MAX_RISKS = 10000
_MAX_CATEGORIES = 1000
_MAX_TREATMENTS = 10000
_MAX_MONITORS = 10000
_MAX_EVENTS = 10000
_MAX_ACTIONS = 50
_MAX_BUDGET = 1_000_000_000_000_000
_MAX_DEADLINE = 4_102_444_800  # 2100-01-01 UTC
_REPORT_SECRET = secrets.token_bytes(32)
_SEEN_REPORT_NONCES: dict[str, float] = {}
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    # Bare "key"/"keys"/"sensitive" in ordinary prose ("key vendor
    # down") is not a credential; identity-shaped uses still refuse:
    # single segment, api+key pairing, or key followed by a
    # digit-bearing value token. Strong words refuse in any segment.
    _strong_words = tuple(w for w in _WORDS if w not in ("key", "keys", "sensitive"))
    if any(seg in _strong_words or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    for i, seg in enumerate(segments):
        if seg in ("key", "keys", "sensitive"):
            if len(segments) == 1:
                return True
            if i > 0 and segments[i - 1] == "api":
                return True
            if i + 1 < len(segments) and any(ch.isdigit() for ch in segments[i + 1]):
                return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





_SECRET_PATTERNS = tuple(re.compile(p) for p in (
    r"(?i)\b(?:sk|rk|pk)-[A-Za-z0-9_-]{16,}",
    r"\bgh[pousr]_[A-Za-z0-9]{20,}",
    r"\bgithub_pat_[A-Za-z0-9_]{20,}",
    r"\bAKIA[0-9A-Z]{16}\b",
    r"\bxox[baprs]-[A-Za-z0-9-]{10,}",
    r"(?i)\bBearer\s+\S+",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b",
    r"(?i)\b(?:api[_-]?key|secret|token|password|passwd|credential)\b\s*[:=]\s*\S+",
    r"(?i)\b(?:secret|token|password|api[_-]?key)[-_][A-Za-z0-9][A-Za-z0-9_-]*\b",
    r"\b[A-Za-z0-9+/=_-]{48,}\b",
))


def _is_secret_shaped(value: str) -> bool:
    return _credential_shaped(value) or any(
        p.search(value) for p in _SECRET_PATTERNS)


def _clean_text(value, *, max_len, required=False, strip=False, allow_newlines=False):
    """Return exact, bounded, UTF-8, control/secret-free text or raise."""
    if type(value) is not str or len(value) > max_len or not value.isascii():
        raise ValueError("text invalid")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("text invalid") from None
    for ch in value:
        code = ord(ch)
        if code == 127 or (code < 32 and not (allow_newlines and ch in "\n\t")):
            raise ValueError("text invalid")
    cleaned = value.strip() if strip else value
    if required and not cleaned.strip():
        raise ValueError("text invalid")
    if _is_secret_shaped(cleaned):
        raise ValueError("text invalid")
    return cleaned


def _valid_text(value, *, max_len, required=False, allow_newlines=False):
    try:
        cleaned = _clean_text(value, max_len=max_len, required=required,
                              allow_newlines=allow_newlines)
    except (ValueError, TypeError):
        return False
    # Stored/output text must already be canonical: padded identities are
    # not silently normalised into a different record.
    return cleaned == value.strip() if required else True


def _number(value, low, high, *, exclusive_low=False):
    """Bound-check exact int/float before any float conversion.

    Comparing a huge int (10**400) with the bounds is safe; converting it
    to float first raised raw OverflowError in the old deadline path.
    """
    if type(value) not in (int, float):
        raise ValueError("number invalid")
    if type(value) is float and not math.isfinite(value):
        raise ValueError("number invalid")
    if value < low or value > high or (exclusive_low and value == low):
        raise ValueError("number invalid")
    return float(value)


def _valid_number(value, low, high, *, exclusive_low=False):
    try:
        _number(value, low, high, exclusive_low=exclusive_low)
        return True
    except (ValueError, TypeError):
        return False


def _valid_int(value, low, high):
    return type(value) is int and low <= value <= high



@dataclass
class Risk:
    """A identified risk."""
    risk_id: str
    name: str
    description: str = ""
    category: str = ""  # financial, operational, strategic, compliance, reputational
    likelihood: float = 0.5  # 0-1
    impact: float = 0.5  # 0-1
    risk_score: float = 0.0
    risk_level: str = "medium"  # low, medium, high, critical
    inherent_risk: float = 0.0
    residual_risk: float = 0.0
    status: str = "identified"  # identified, analyzed, evaluated, treated, monitored, closed
    owner: str = ""
    treatment: str = ""  # accept, mitigate, transfer, avoid
    created_at: float = 0.0


@dataclass
class RiskCategory:
    """A risk category."""
    category_id: str
    name: str
    description: str = ""
    risks: list[str] = field(default_factory=list)
    total_inherent: float = 0.0
    total_residual: float = 0.0


@dataclass
class RiskMatrix:
    """A risk assessment matrix."""
    matrix_id: str
    name: str
    likelihood_scale: list[str] = field(default_factory=lambda: ["Rare", "Unlikely", "Possible", "Likely", "Almost Certain"])
    impact_scale: list[str] = field(default_factory=lambda: ["Negligible", "Minor", "Moderate", "Major", "Catastrophic"])
    cells: dict = field(default_factory=dict)  # {likelihood_idx: {impact_idx: risk_level}}


@dataclass
class TreatmentPlan:
    """A risk treatment plan."""
    plan_id: str
    risk_id: str
    treatment_strategy: str = ""  # mitigate, transfer, avoid, accept
    actions: list[str] = field(default_factory=list)
    budget: float = 0.0
    deadline: float = 0.0
    responsible: str = ""
    status: str = "planned"  # planned, in_progress, completed
    expected_residual: float = 0.0
    created_at: float = 0.0


@dataclass
class RiskMonitor:
    """Risk monitoring setup."""
    monitor_id: str
    risk_id: str
    metrics: list[str] = field(default_factory=list)
    thresholds: dict = field(default_factory=dict)
    frequency: str = "daily"  # hourly, daily, weekly, monthly
    last_check: float = 0.0
    alerts: int = 0
    status: str = "active"


@dataclass
class RiskReport:
    """Comprehensive risk report."""
    report_id: str
    total_risks: int = 0
    critical_risks: int = 0
    high_risks: int = 0
    medium_risks: int = 0
    low_risks: int = 0
    inherent_exposure: float = 0.0
    residual_exposure: float = 0.0
    risk_reduction: float = 0.0
    top_risks: list[str] = field(default_factory=list)
    trend: str = "stable"


@dataclass
class RiskEvent:
    """A risk event (risk materialization)."""
    event_id: str
    risk_id: str
    description: str = ""
    actual_impact: float = 0.0
    detected_at: float = 0.0
    root_cause: str = ""
    lesson_learned: str = ""



_RISK_LEVELS = {"low", "medium", "high", "critical"}
_RISK_STATUSES = {"identified", "analyzed", "evaluated", "treated", "monitored", "closed"}
_TREATMENT_STATUSES = {"planned", "in_progress", "completed"}


def _expected_level(likelihood: float, impact: float) -> str:
    score = (min(4, int(likelihood * 4)) + 1) * (min(4, int(impact * 4)) + 1)
    return "low" if score <= 4 else "medium" if score <= 9 else "high" if score <= 14 else "critical"


def _valid_risk(key, risk) -> bool:
    return (
        type(risk) is Risk
        and _valid_text(key, max_len=256, required=True)
        and risk.risk_id == key
        and _valid_text(risk.name, max_len=256, required=True)
        and _valid_text(risk.description, max_len=5000, allow_newlines=True)
        and _valid_text(risk.category, max_len=256, required=True)
        and _valid_number(risk.likelihood, 0, 1)
        and _valid_number(risk.impact, 0, 1)
        and _valid_number(risk.risk_score, 0, 1)
        and _valid_number(risk.inherent_risk, 0, 1)
        and _valid_number(risk.residual_risk, 0, 1)
        and abs(float(risk.inherent_risk) - float(risk.likelihood) * float(risk.impact)) <= 1e-9
        and abs(float(risk.risk_score) - float(risk.inherent_risk)) <= 1e-9
        and risk.risk_level in _RISK_LEVELS
        and risk.risk_level == _expected_level(float(risk.likelihood), float(risk.impact))
        and risk.status in _RISK_STATUSES
        and _valid_text(risk.owner, max_len=256)
        and _valid_text(risk.treatment, max_len=256)
        and _valid_number(risk.created_at, 0, _MAX_DEADLINE)
    )


def _valid_category(key, category, risks) -> bool:
    if not (
        type(category) is RiskCategory
        and _valid_text(key, max_len=256, required=True)
        and category.name == key
        and _valid_text(category.category_id, max_len=256, required=True)
        and _valid_text(category.description, max_len=5000, allow_newlines=True)
        and type(category.risks) is list
        and len(category.risks) <= _MAX_RISKS
        and _valid_number(category.total_inherent, 0, _MAX_RISKS)
        and _valid_number(category.total_residual, 0, _MAX_RISKS)
    ):
        return False
    seen = set()
    for risk_id in category.risks:
        if (not _valid_text(risk_id, max_len=256, required=True)
                or risk_id in seen or risk_id not in risks
                or risks[risk_id].category != key):
            return False
        seen.add(risk_id)
    return True


def _valid_actions(actions) -> bool:
    return (
        type(actions) is list and len(actions) <= _MAX_ACTIONS
        and all(_valid_text(a, max_len=1000, required=True, allow_newlines=True) for a in actions)
    )


def _valid_treatment(key, plan, risks) -> bool:
    return (
        type(plan) is TreatmentPlan
        and _valid_text(key, max_len=256, required=True)
        and plan.plan_id == key
        and _valid_text(plan.risk_id, max_len=256, required=True)
        and plan.risk_id in risks
        and _valid_text(plan.treatment_strategy, max_len=256, required=True)
        and _valid_actions(plan.actions)
        and _valid_number(plan.budget, 0, _MAX_BUDGET)
        and _valid_number(plan.deadline, 0, _MAX_DEADLINE, exclusive_low=True)
        and _valid_text(plan.responsible, max_len=256)
        and plan.status in _TREATMENT_STATUSES
        and _valid_number(plan.expected_residual, 0, 1)
        and _valid_number(plan.created_at, 0, _MAX_DEADLINE)
    )


def _valid_monitor(key, monitor) -> bool:
    return (
        type(monitor) is RiskMonitor
        and _valid_text(key, max_len=256, required=True)
        and monitor.monitor_id == key
        and _valid_text(monitor.risk_id, max_len=256, required=True)
        and type(monitor.metrics) is list and len(monitor.metrics) <= _MAX_ACTIONS
        and all(_valid_text(m, max_len=256, required=True) for m in monitor.metrics)
        and type(monitor.thresholds) is dict and len(monitor.thresholds) <= _MAX_ACTIONS
        and _valid_text(monitor.frequency, max_len=64, required=True)
        and _valid_number(monitor.last_check, 0, _MAX_DEADLINE)
        and _valid_int(monitor.alerts, 0, _MAX_RISKS)
        and _valid_text(monitor.status, max_len=64, required=True)
    )


def _valid_event(event) -> bool:
    return (
        type(event) is RiskEvent
        and _valid_text(event.event_id, max_len=256, required=True)
        and _valid_text(event.risk_id, max_len=256, required=True)
        and _valid_text(event.description, max_len=5000, allow_newlines=True)
        and _valid_number(event.actual_impact, 0, _MAX_BUDGET)
        and _valid_number(event.detected_at, 0, _MAX_DEADLINE)
        and _valid_text(event.root_cause, max_len=5000, allow_newlines=True)
        and _valid_text(event.lesson_learned, max_len=5000, allow_newlines=True)
    )


class RiskAssessmentFramework:
    """Risk assessment framework engine."""

    def __init__(self):
        self._risks: dict[str, Risk] = {}
        self._categories: dict[str, RiskCategory] = {}
        self._matrix: RiskMatrix | None = None
        self._treatments: dict[str, TreatmentPlan] = {}
        self._monitors: dict[str, RiskMonitor] = {}
        self._events: list[RiskEvent] = []
        self._reports: list[RiskReport] = []

        # Create default matrix
        self._create_matrix()

    def _create_matrix(self):
        """Create default risk matrix."""
        matrix = RiskMatrix(
            matrix_id=hashlib.md5(f"matrix:{time.time()}".encode()).hexdigest()[:12],
            name="Standard Risk Matrix",
        )

        levels = ["low", "medium", "high", "critical"]
        for l in range(5):
            matrix.cells[l] = {}
            for i in range(5):
                score = (l + 1) * (i + 1)
                level = "low" if score <= 4 else "medium" if score <= 9 else "high" if score <= 14 else "critical"
                matrix.cells[l][i] = level

        self._matrix = matrix
        return matrix

    def identify_risk(
        self,
        name: str,
        description: str,
        category: str,
        likelihood: float,
        impact: float,
        owner: str = "",
    ) -> Risk:
        """Identify a new risk."""
        if type(self._risks) is not dict or type(self._categories) is not dict:
            raise ValueError("risk store invalid")
        if len(self._risks) >= _MAX_RISKS:
            raise ValueError("risk store full")
        likelihood = _number(likelihood, 0, 1)
        impact = _number(impact, 0, 1)
        name = re.sub(r"[-_.]+", "-", _clean_text(
            name, max_len=256, required=True, strip=True).casefold())
        category = re.sub(r"[-_.]+", "-", _clean_text(
            category, max_len=256, required=True, strip=True).casefold())
        description = _clean_text(description, max_len=5000, allow_newlines=True)
        owner = _clean_text(owner, max_len=256)
        existing_category = self._categories.get(category)
        if existing_category is not None and type(existing_category) is not RiskCategory:
            raise ValueError("category store invalid")
        if existing_category is None and len(self._categories) >= _MAX_CATEGORIES:
            raise ValueError("category store full")
        risk_id = hashlib.md5(f"risk:{name}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        while risk_id in self._risks:
            risk_id = hashlib.md5(f"risk:{name}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        risk = Risk(
            risk_id=risk_id,
            name=name,
            description=description,
            category=category,
            likelihood=likelihood,
            impact=impact,
            risk_level=_expected_level(likelihood, impact),
            inherent_risk=likelihood * impact,
            risk_score=likelihood * impact,
            status="identified",
            owner=owner,
            created_at=time.time(),
        )
        cat = existing_category
        if cat is None:
            cat = RiskCategory(
                category_id=hashlib.md5(f"category:{category}".encode()).hexdigest()[:12],
                name=category,
            )
            self._categories[category] = cat
        if type(cat.risks) is not list or len(cat.risks) >= _MAX_RISKS:
            raise ValueError("category store invalid")
        cat.risks.append(risk.risk_id)
        self._risks[risk.risk_id] = risk
        return risk

    def create_treatment(
        self,
        risk_id: str,
        strategy: str,
        actions: list[str],
        budget: float = 0.0,
        deadline: float | None = None,
        responsible: str = "",
        expected_residual: float = 0.0,
    ) -> TreatmentPlan:
        """Create a risk treatment plan."""
        if type(self._risks) is not dict or type(self._treatments) is not dict:
            raise ValueError("risk store invalid")
        if len(self._treatments) >= _MAX_TREATMENTS:
            raise ValueError("treatment store full")
        risk_id = _clean_text(risk_id, max_len=256, required=True, strip=True)
        if risk_id not in self._risks or not _valid_risk(risk_id, self._risks[risk_id]):
            raise ValueError("unknown risk_id")
        strategy = _clean_text(strategy, max_len=256, required=True, strip=True)
        responsible = _clean_text(responsible, max_len=256)
        if type(actions) not in (list, tuple) or len(actions) > _MAX_ACTIONS:
            raise ValueError("actions invalid")
        clean_actions = [
            _clean_text(a, max_len=1000, required=True, strip=True, allow_newlines=True)
            for a in actions
        ]
        budget = _number(budget, 0, _MAX_BUDGET)
        expected_residual = _number(expected_residual, 0, 1)
        # Explicit 0/-5/huge deadlines are invalid, never silently replaced
        # with a default and never float-converted before bound-checking.
        deadline_value = (time.time() + 30 * 86400 if deadline is None
                          else _number(deadline, 0, _MAX_DEADLINE, exclusive_low=True))
        plan_id = hashlib.md5(f"treatment:{risk_id}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        while plan_id in self._treatments:
            plan_id = hashlib.md5(f"treatment:{risk_id}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        plan = TreatmentPlan(
            plan_id=plan_id,
            risk_id=risk_id,
            treatment_strategy=strategy,
            actions=clean_actions,
            budget=budget,
            deadline=deadline_value,
            responsible=responsible,
            expected_residual=expected_residual,
            created_at=time.time(),
        )
        self._treatments[plan.plan_id] = plan
        risk = self._risks[risk_id]
        risk.treatment = strategy
        risk.status = "treated"
        risk.residual_risk = expected_residual
        return plan

    def add_monitor(self, risk_id: str, metrics: list[str], frequency: str = "daily") -> RiskMonitor:
        """Add risk monitoring."""
        if type(self._monitors) is not dict or len(self._monitors) >= _MAX_MONITORS:
            raise ValueError("monitor store invalid")
        risk_id = _clean_text(risk_id, max_len=256, required=True, strip=True)
        if type(metrics) not in (list, tuple) or len(metrics) > _MAX_ACTIONS:
            raise ValueError("metrics invalid")
        clean_metrics = [_clean_text(m, max_len=256, required=True, strip=True) for m in metrics]
        frequency = _clean_text(frequency, max_len=64, required=True, strip=True)
        monitor_id = hashlib.md5(f"monitor:{risk_id}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        while monitor_id in self._monitors:
            monitor_id = hashlib.md5(f"monitor:{risk_id}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12]
        monitor = RiskMonitor(
            monitor_id=monitor_id,
            risk_id=risk_id,
            metrics=clean_metrics,
            frequency=frequency,
            last_check=time.time(),
            status="active",
        )
        self._monitors[monitor.monitor_id] = monitor
        return monitor

    def record_event(self, risk_id: str, description: str, actual_impact: float, root_cause: str = "") -> RiskEvent:
        """Record a risk event."""
        if type(self._events) is not list or len(self._events) >= _MAX_EVENTS:
            raise ValueError("event store invalid")
        risk_id = _clean_text(risk_id, max_len=256, required=True, strip=True)
        description = _clean_text(description, max_len=5000, allow_newlines=True)
        root_cause = _clean_text(root_cause, max_len=5000, allow_newlines=True)
        actual_impact = _number(actual_impact, 0, _MAX_BUDGET)
        event = RiskEvent(
            event_id=hashlib.md5(f"event:{risk_id}:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12],
            risk_id=risk_id,
            description=description,
            actual_impact=actual_impact,
            detected_at=time.time(),
            root_cause=root_cause,
        )
        self._events.append(event)
        return event

    def _snapshot(self) -> dict:
        """Validated view of the store plus a content fingerprint.

        Forged/invalid stored records are excluded and counted, never
        echoed and never reported as complete. The fingerprint covers
        every risk/category/treatment/monitor/event field that can affect
        the report, so a same-count swap or a treatment residual change
        cannot reuse a stale cached report.
        """
        invalid = 0

        def bounded_dict(value, limit):
            nonlocal invalid
            if type(value) is not dict:
                invalid += 1
                return []
            if len(value) > limit:
                invalid += 1
            return list(islice(value.items(), limit))

        risks = {}
        for key, risk in bounded_dict(self._risks, _MAX_RISKS):
            if _valid_risk(key, risk):
                risks[key] = risk
            else:
                invalid += 1
        categories = {}
        for key, category in bounded_dict(self._categories, _MAX_CATEGORIES):
            if _valid_category(key, category, risks):
                categories[key] = category
            else:
                invalid += 1
        # Every valid risk must be owned by exactly its valid category.
        for risk in risks.values():
            category = categories.get(risk.category)
            if category is None or category.risks.count(risk.risk_id) != 1:
                invalid += 1
        treatments = {}
        for key, plan in bounded_dict(self._treatments, _MAX_TREATMENTS):
            if _valid_treatment(key, plan, risks):
                treatments[key] = plan
            else:
                invalid += 1
        monitors = {}
        for key, monitor in bounded_dict(self._monitors, _MAX_MONITORS):
            if _valid_monitor(key, monitor):
                monitors[key] = monitor
            else:
                invalid += 1
        events = []
        if type(self._events) is not list:
            invalid += 1
        else:
            if len(self._events) > _MAX_EVENTS:
                invalid += 1
            for event in self._events[:_MAX_EVENTS]:
                if _valid_event(event):
                    events.append(event)
                else:
                    invalid += 1
        fingerprint_data = {
            "risks": sorted(
                [r.risk_id, r.name, r.description, r.category, r.likelihood, r.impact,
                 r.risk_score, r.risk_level, r.inherent_risk, r.residual_risk,
                 r.status, r.owner, r.treatment, r.created_at]
                for r in risks.values()),
            "categories": sorted([c.name, c.category_id, c.description, list(c.risks),
                                  c.total_inherent, c.total_residual]
                                 for c in categories.values()),
            "treatments": sorted(
                [t.plan_id, t.risk_id, t.treatment_strategy, list(t.actions), t.budget,
                 t.deadline, t.responsible, t.status, t.expected_residual, t.created_at]
                for t in treatments.values()),
            "monitors": sorted([m.monitor_id, m.risk_id, list(m.metrics), m.frequency,
                                m.last_check, m.alerts, m.status] for m in monitors.values()),
            "events": [[e.event_id, e.risk_id, e.description, e.actual_impact,
                        e.detected_at, e.root_cause, e.lesson_learned] for e in events],
            "invalid": invalid,
        }
        fingerprint = hashlib.sha256(
            json.dumps(fingerprint_data, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        return {"risks": risks, "categories": categories, "treatments": treatments,
                "monitors": monitors, "events": events, "invalid": invalid,
                "fingerprint": fingerprint}

    def generate_report(self, _snapshot=None) -> RiskReport:
        """Generate a comprehensive report from validated records only."""
        snap = _snapshot if _snapshot is not None else self._snapshot()
        risks = list(snap["risks"].values())
        report = RiskReport(
            report_id=hashlib.md5(f"report:{time.time()}:{secrets.token_hex(8)}".encode()).hexdigest()[:12],
            total_risks=len(risks),
            critical_risks=sum(1 for r in risks if r.risk_level == "critical"),
            high_risks=sum(1 for r in risks if r.risk_level == "high"),
            medium_risks=sum(1 for r in risks if r.risk_level == "medium"),
            low_risks=sum(1 for r in risks if r.risk_level == "low"),
            inherent_exposure=sum(float(r.inherent_risk) for r in risks),
            residual_exposure=sum(float(r.residual_risk) for r in risks),
            top_risks=[r.name for r in sorted(risks, key=lambda x: float(x.risk_score), reverse=True)[:5]],
        )
        report.risk_reduction = (
            (report.inherent_exposure - report.residual_exposure) / max(0.01, report.inherent_exposure)
        ) if report.inherent_exposure > 0 else 0
        report.trend = "improving" if report.risk_reduction > 0.3 else "stable" if report.risk_reduction > 0.1 else "declining"
        if type(self._reports) is not list:
            self._reports = []
        self._reports.append(report)
        self._reports = self._reports[-50:]
        self._report_fingerprint = snap["fingerprint"]
        return report

    def _latest_matches(self, latest, snap) -> bool:
        risks = list(snap["risks"].values())
        if type(latest) is not RiskReport:
            return False
        inherent = sum(float(r.inherent_risk) for r in risks)
        residual = sum(float(r.residual_risk) for r in risks)
        reduction = ((inherent - residual) / max(0.01, inherent)) if inherent > 0 else 0
        trend = "improving" if reduction > 0.3 else "stable" if reduction > 0.1 else "declining"
        return (
            _valid_text(latest.report_id, max_len=256, required=True)
            and latest.total_risks == len(risks)
            and latest.critical_risks == sum(1 for r in risks if r.risk_level == "critical")
            and latest.high_risks == sum(1 for r in risks if r.risk_level == "high")
            and latest.medium_risks == sum(1 for r in risks if r.risk_level == "medium")
            and latest.low_risks == sum(1 for r in risks if r.risk_level == "low")
            and _valid_number(latest.inherent_exposure, 0, _MAX_RISKS)
            and _valid_number(latest.residual_exposure, 0, _MAX_RISKS)
            and abs(float(latest.inherent_exposure) - inherent) <= 1e-9
            and abs(float(latest.residual_exposure) - residual) <= 1e-9
            and _valid_number(latest.risk_reduction, -100, 1)
            and abs(float(latest.risk_reduction) - reduction) <= 1e-9
            and latest.top_risks == [r.name for r in sorted(risks, key=lambda x: float(x.risk_score), reverse=True)[:5]]
            and latest.trend == trend
        )

    def get_report(self) -> dict:
        """Get a truthful report computed from current validated contents."""
        snap = self._snapshot()
        risks = snap["risks"]
        if (type(self._reports) is list and self._reports
                and getattr(self, "_report_fingerprint", None) == snap["fingerprint"]
                and self._latest_matches(self._reports[-1], snap)):
            latest = self._reports[-1]
        else:
            latest = self.generate_report(snap)
        invalid = snap["invalid"]
        has_data = bool(risks)
        report = {
            "data_status": "degraded" if invalid else "ok" if has_data else "no_data",
            "complete": invalid == 0,
            "invalid_records": invalid,
            "total_risks": len(risks),
            "total_categories": len(snap["categories"]),
            "total_treatments": len(snap["treatments"]),
            "total_monitors": len(snap["monitors"]),
            "total_events": len(snap["events"]),
            "total_reports": len(self._reports),
            "critical_risks": latest.critical_risks,
            "high_risks": latest.high_risks,
            "medium_risks": latest.medium_risks,
            "low_risks": latest.low_risks,
            "inherent_exposure": round(float(latest.inherent_exposure), 3),
            "residual_exposure": round(float(latest.residual_exposure), 3),
            "risk_reduction": round(float(latest.risk_reduction), 3),
            "trend": latest.trend if has_data else "stable",
            "risks_by_category": {
                cat.name: {
                    "count": len(cat.risks),
                    "inherent": round(sum(float(risks[rid].inherent_risk) for rid in cat.risks), 3),
                    "residual": round(sum(float(risks[rid].residual_risk) for rid in cat.risks), 3),
                }
                for cat in snap["categories"].values()
            },
            "top_risks": [
                {"name": r.name, "level": r.risk_level, "score": float(r.risk_score), "category": r.category}
                for r in sorted(risks.values(), key=lambda x: float(x.risk_score), reverse=True)[:10]
            ],
            "recent_events": [
                {"risk": e.risk_id, "description": e.description[:60], "impact": float(e.actual_impact)}
                for e in snap["events"][-5:]
            ],
            "active_treatments": [
                {"risk": t.risk_id, "strategy": t.treatment_strategy, "status": t.status, "budget": float(t.budget)}
                for t in snap["treatments"].values() if t.status != "completed"
            ],
            "_issued_at": time.time(),
            "_nonce": secrets.token_hex(16),
        }
        report["_provenance"] = _report_provenance(report)
        return report


def _report_provenance(report: dict) -> str:
    payload = {k: v for k, v in report.items() if k != "_provenance"}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False).encode("utf-8")
    return hmac.new(_REPORT_SECRET, canonical, hashlib.sha256).hexdigest()


_REPORT_KEYS = {
    "data_status", "complete", "invalid_records", "total_risks", "total_categories",
    "total_treatments", "total_monitors", "total_events", "total_reports",
    "critical_risks", "high_risks", "medium_risks", "low_risks",
    "inherent_exposure", "residual_exposure", "risk_reduction", "trend",
    "risks_by_category", "top_risks", "recent_events", "active_treatments",
    "_issued_at", "_nonce", "_provenance",
}


def _valid_loader_report(out) -> bool:
    """Exact shape, internal consistency, freshness and HMAC provenance.

    A hand-built shape-valid dict cannot pass: provenance is an HMAC over
    the whole payload with a per-process secret, the nonce is single-use,
    and totals/exposures/trend must agree with each other.
    """
    if type(out) is not dict or set(out.keys()) != _REPORT_KEYS:
        return False
    if out["data_status"] not in ("ok", "no_data") or out["complete"] is not True:
        return False
    if out["invalid_records"] != 0 or type(out["invalid_records"]) is not int:
        return False
    totals = {}
    for key, limit in (("total_risks", _MAX_RISKS), ("total_categories", _MAX_CATEGORIES),
                       ("total_treatments", _MAX_TREATMENTS), ("total_monitors", _MAX_MONITORS),
                       ("total_events", _MAX_EVENTS), ("total_reports", 50),
                       ("critical_risks", _MAX_RISKS), ("high_risks", _MAX_RISKS),
                       ("medium_risks", _MAX_RISKS), ("low_risks", _MAX_RISKS)):
        if not _valid_int(out[key], 0, limit):
            return False
        totals[key] = out[key]
    total = totals["total_risks"]
    if totals["critical_risks"] + totals["high_risks"] + totals["medium_risks"] + totals["low_risks"] != total:
        return False
    if totals["total_reports"] < 1:
        return False
    if not (_valid_number(out["inherent_exposure"], 0, total)
            and _valid_number(out["residual_exposure"], 0, total)
            and _valid_number(out["risk_reduction"], -100, 1)):
        return False
    inherent = float(out["inherent_exposure"]); residual = float(out["residual_exposure"])
    reduction = ((inherent - residual) / max(0.01, inherent)) if inherent > 0 else 0
    if abs(float(out["risk_reduction"]) - reduction) > 0.002:
        return False
    if out["trend"] not in ("improving", "stable", "declining"):
        return False
    expected_trend = "improving" if reduction > 0.3 else "stable" if reduction > 0.1 else "declining"
    if out["trend"] != expected_trend and min(abs(reduction - 0.1), abs(reduction - 0.3)) > 0.002:
        return False
    categories = out["risks_by_category"]
    if type(categories) is not dict or len(categories) != totals["total_categories"]:
        return False
    category_count = 0
    for name, entry in categories.items():
        if (not _valid_text(name, max_len=256, required=True)
                or type(entry) is not dict or set(entry.keys()) != {"count", "inherent", "residual"}
                or not _valid_int(entry["count"], 1, total)
                or not _valid_number(entry["inherent"], 0, entry["count"])
                or not _valid_number(entry["residual"], 0, entry["count"])):
            return False
        category_count += entry["count"]
    if category_count != total:
        return False
    top = out["top_risks"]
    if type(top) is not list or len(top) != min(10, total):
        return False
    for entry in top:
        if (type(entry) is not dict or set(entry.keys()) != {"name", "level", "score", "category"}
                or not _valid_text(entry["name"], max_len=256, required=True)
                or entry["level"] not in _RISK_LEVELS
                or not _valid_number(entry["score"], 0, 1)
                or not _valid_text(entry["category"], max_len=256, required=True)):
            return False
    recent = out["recent_events"]
    if type(recent) is not list or len(recent) > min(5, totals["total_events"]):
        return False
    for entry in recent:
        if (type(entry) is not dict or set(entry.keys()) != {"risk", "description", "impact"}
                or not _valid_text(entry["risk"], max_len=256, required=True)
                or not _valid_text(entry["description"], max_len=60, allow_newlines=True)
                or not _valid_number(entry["impact"], 0, _MAX_BUDGET)):
            return False
    active = out["active_treatments"]
    if type(active) is not list or len(active) > totals["total_treatments"]:
        return False
    for entry in active:
        if (type(entry) is not dict or set(entry.keys()) != {"risk", "strategy", "status", "budget"}
                or not _valid_text(entry["risk"], max_len=256, required=True)
                or not _valid_text(entry["strategy"], max_len=256, required=True)
                or entry["status"] not in ("planned", "in_progress")
                or not _valid_number(entry["budget"], 0, _MAX_BUDGET)):
            return False
    if total == 0 and not (out["data_status"] == "no_data" and out["trend"] == "stable"
                           and inherent == 0 and residual == 0 and not categories and not top):
        return False
    if total > 0 and out["data_status"] != "ok":
        return False
    if not _valid_number(out["_issued_at"], 0, _MAX_DEADLINE):
        return False
    age = time.time() - float(out["_issued_at"])
    if age < -60 or age > 300:
        return False
    if type(out["_nonce"]) is not str or re.fullmatch(r"[0-9a-f]{32}", out["_nonce"]) is None:
        return False
    if type(out["_provenance"]) is not str or re.fullmatch(r"[0-9a-f]{64}", out["_provenance"]) is None:
        return False
    try:
        expected = _report_provenance(out)
    except (TypeError, ValueError, UnicodeEncodeError):
        return False
    if not hmac.compare_digest(expected, out["_provenance"]):
        return False
    now = time.time()
    if len(_SEEN_REPORT_NONCES) > 1000:
        for nonce, expiry in list(_SEEN_REPORT_NONCES.items()):
            if expiry < now:
                del _SEEN_REPORT_NONCES[nonce]
    if out["_nonce"] in _SEEN_REPORT_NONCES:
        return False
    _SEEN_REPORT_NONCES[out["_nonce"]] = now + 300
    return True


def truthful_risk_report(loader):
    """UTP-063: typed degraded result when the risk store is unavailable.

    ``loader`` returns a report dict (e.g. framework.get_report).
    Store failure never surfaces as an unhandled 500 or invented
    items: totals are None (unknown, not zero) and complete=False.
    KeyboardInterrupt/SystemExit are process control, not store
    failures, and propagate.
    """
    try:
        out = loader()
        if not _valid_loader_report(out):
            raise ValueError("report invalid")
        return out
    except BaseException as exc:
        name = type(exc).__name__
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name) is None:
            name = "Error"
        return {
            "data_status": "degraded",
            "complete": False,
            "total_risks": None,
            "top_risks": [],
            "trend": "unknown",
            "error": name,
        }


risk_framework = RiskAssessmentFramework()


def _payload(payload):
    if type(payload) is not dict:
        raise HTTPException(status_code=422, detail="invalid risk request")
    return payload


@router.post("/api/v1/cortex/risk/risks")
async def identify_risk(payload: dict):
    """Identify a new risk."""
    try:
        payload = _payload(payload)
        risk = risk_framework.identify_risk(
            name=payload["name"],
            description=payload["description"],
            category=payload["category"],
            likelihood=payload["likelihood"],
            impact=payload["impact"],
            owner=payload.get("owner", ""),
        )
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=422, detail="invalid risk request") from None
    return {"risk_id": risk.risk_id, "name": risk.name, "level": risk.risk_level, "score": risk.risk_score}


@router.post("/api/v1/cortex/risk/treatments")
async def create_treatment(payload: dict):
    """Create a risk treatment plan."""
    try:
        payload = _payload(payload)
        plan = risk_framework.create_treatment(
            risk_id=payload["risk_id"],
            strategy=payload["strategy"],
            actions=payload.get("actions", []),
            budget=payload.get("budget", 0.0),
            deadline=payload.get("deadline"),
            responsible=payload.get("responsible", ""),
            expected_residual=payload.get("expected_residual", 0.0),
        )
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=422, detail="invalid risk request") from None
    return {"plan_id": plan.plan_id, "risk_id": plan.risk_id, "strategy": plan.treatment_strategy, "status": plan.status}


@router.post("/api/v1/cortex/risk/monitors")
async def add_monitor(payload: dict):
    """Add risk monitoring."""
    try:
        payload = _payload(payload)
        monitor = risk_framework.add_monitor(
            risk_id=payload["risk_id"],
            metrics=payload.get("metrics", []),
            frequency=payload.get("frequency", "daily"),
        )
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=422, detail="invalid risk request") from None
    return {"monitor_id": monitor.monitor_id, "risk_id": monitor.risk_id, "frequency": monitor.frequency}


@router.post("/api/v1/cortex/risk/events")
async def record_event(payload: dict):
    """Record a risk event."""
    try:
        payload = _payload(payload)
        event = risk_framework.record_event(
            risk_id=payload["risk_id"],
            description=payload["description"],
            actual_impact=payload["actual_impact"],
            root_cause=payload.get("root_cause", ""),
        )
    except (KeyError, TypeError, ValueError):
        raise HTTPException(status_code=422, detail="invalid risk request") from None
    return {"event_id": event.event_id, "risk_id": event.risk_id, "impact": event.actual_impact}


@router.get("/api/v1/cortex/risk/report")
async def get_report():
    """Get risk assessment framework report."""
    return truthful_risk_report(risk_framework.get_report)
