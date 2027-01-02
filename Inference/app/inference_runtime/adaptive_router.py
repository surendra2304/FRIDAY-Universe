from __future__ import annotations

import math
from dataclasses import dataclass, field
from types import MappingProxyType

from .contracts import CompletionRequest, ProviderEndpoint
from .health import ProviderHealth


@dataclass
class Arm:
    attempts: int = 0
    successes: int = 0
    latency: float = 0.0


class DegradedNoEligibleModel(RuntimeError):
    """UTP-044: no catalogue model can serve; degraded 503, and no
    fabricated model identity is attached."""

    status_code = 503
    model = None

    def __init__(self, catalogue_version: str, tier: str):
        super().__init__(
            f"degraded: no eligible verified model in catalogue "
            f"{catalogue_version} for tier {tier}")
        self.catalogue_version = catalogue_version
        self.tier = tier
        self.reason = "no_eligible_model"


@dataclass(frozen=True)
class VerifiedCatalogue:
    """Fixed-version verified model catalogue: tier -> {(provider, model)}.

    Adaptive routing may only choose inside this set; anything else a
    caller passes in is invisible to the router, never a fallback.
    """

    version: str
    tiers: dict[str, frozenset] = field(default_factory=dict)

    def __post_init__(self):
        if not isinstance(self.version, str) or not self.version.strip():
            raise ValueError("catalogue version must be non-blank")
        object.__setattr__(self, "version", self.version.strip())
        if not isinstance(self.tiers, dict):
            raise ValueError("tiers must be a mapping")
        clean = {}
        for tier, members in self.tiers.items():
            if tier not in ("fast", "quality"):
                raise ValueError(f"unknown tier {tier!r}")
            if members is None or isinstance(members, (str, bytes)):
                raise ValueError("tier members must be a collection of pairs")
            try:
                member_list = list(members)
            except TypeError:
                raise ValueError("tier members must be a collection of pairs")
            cleaned = set()
            for member in member_list:
                if not isinstance(member, (tuple, list)) or len(member) != 2:
                    raise ValueError("tier members must be (provider, model) pairs")
                provider, model = member
                if not isinstance(provider, str) or not provider.strip() \
                        or not isinstance(model, str) or not model.strip():
                    raise ValueError("provider/model must be non-blank strings")
                cleaned.add((provider.strip(), model.strip()))
            clean[tier] = frozenset(cleaned)
        object.__setattr__(self, "tiers", MappingProxyType(clean))

    def advertised_models(self) -> tuple[str, ...]:
        return tuple(sorted({model for members in self.tiers.values()
                               for _, model in members}))

    def contains(self, ep: ProviderEndpoint) -> bool:
        return any((ep.provider, ep.model) in members
                   for members in self.tiers.values())


@dataclass(frozen=True)
class CataloguedDecision:
    endpoint: ProviderEndpoint
    tier: str
    catalogue_version: str
    fallback_reason: str | None = None


class AdaptiveRouter:
    def __init__(self, health: ProviderHealth):
        self.health = health
        self._arms: dict[tuple[str, str], Arm] = {}

    def _arm(self, ep):
        return self._arms.setdefault((ep.provider, ep.model), Arm())

    def score(self, ep: ProviderEndpoint, total_attempts: int) -> float:
        a = self._arm(ep)
        rate = (a.successes + 1) / (a.attempts + 2)
        exploration = math.sqrt(2 * math.log(max(2, total_attempts)) / (a.attempts + 1))
        latency = max(0.01, self.health.snapshot(ep.provider).ewma_latency or ep.base_latency_seconds)
        return rate + 0.15 * exploration - 0.03 * latency - 0.01 * (ep.cost_per_1k_input + ep.cost_per_1k_output)

    def choose(self, request: CompletionRequest, endpoints: list[ProviderEndpoint]) -> ProviderEndpoint:
        candidates = [
            e
            for e in endpoints
            if request.model in {"auto", e.model}
            and request.capabilities.issubset(e.capabilities)
            and self.health.snapshot(e.provider).healthy
        ]
        if not candidates:
            raise RuntimeError("no adaptive routing candidate")
        total = sum(self._arm(e).attempts for e in candidates)
        return max(candidates, key=lambda e: (self.score(e, total), e.provider, e.model))

    def record(self, ep: ProviderEndpoint, success: bool, latency: float):
        if not isinstance(success, bool):
            raise ValueError("success must be bool")
        if isinstance(latency, bool) or not isinstance(latency, (int, float)):
            raise ValueError("latency must be finite and non-negative")
        try:
            finite_latency = math.isfinite(float(latency))
        except OverflowError:
            finite_latency = False
        if not finite_latency or latency < 0:
            raise ValueError("latency must be finite and non-negative")
        a = self._arm(ep)
        a.attempts += 1
        a.successes += int(success)
        a.latency = latency if not a.latency else 0.8 * a.latency + 0.2 * latency

    def route_catalogued(self, request, endpoints, catalogue, *, complexity):
        """UTP-044: route inside the verified catalogue only.

        simple -> fast tier, complex -> quality tier; repetitions agree
        while policy/health are unchanged (deterministic score + tie
        break). If the preferred tier has no healthy catalogue model,
        fall back to another catalogue tier with a typed reason. No
        eligible catalogue model raises DegradedNoEligibleModel (503)
        with no fabricated model identity.
        """
        if request is None or endpoints is None or catalogue is None:
            raise ValueError("request, endpoints and catalogue are required")
        if complexity not in ("simple", "complex"):
            raise ValueError("complexity must be 'simple' or 'complex'")
        preferred = "fast" if complexity == "simple" else "quality"
        order = [preferred] + [t for t in ("fast", "quality") if t != preferred]
        for tier in order:
            members = catalogue.tiers.get(tier, frozenset())
            candidates = [
                e for e in endpoints
                if (e.provider, e.model) in members
                and request.model in {"auto", e.model}
                and request.capabilities.issubset(e.capabilities)
                and self.health.snapshot(e.provider).healthy
            ]
            if candidates:
                total = sum(self._arm(e).attempts for e in candidates)
                chosen = max(candidates,
                             key=lambda e: (self.score(e, total), e.provider, e.model))
                # Would-be preferred endpoint ignoring health: if it is
                # not the chosen one, this is a fallback and says so.
                eligible = [
                    e for e in endpoints
                    if (e.provider, e.model) in members
                    and request.model in {"auto", e.model}
                    and request.capabilities.issubset(e.capabilities)
                ]
                top = max(eligible,
                          key=lambda e: (self.score(e, total), e.provider, e.model))
                is_fallback = tier != preferred or top is not chosen
                return CataloguedDecision(
                    endpoint=chosen, tier=tier,
                    catalogue_version=catalogue.version,
                    fallback_reason="preferred_unavailable" if is_fallback else None)
        raise DegradedNoEligibleModel(catalogue.version, preferred)
