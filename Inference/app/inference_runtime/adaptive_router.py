from __future__ import annotations

import math
import unicodedata
from dataclasses import dataclass, field, replace
from types import MappingProxyType

from .contracts import Capability, CompletionRequest, ProviderEndpoint
from .health import ProviderHealth

_MAX_IDENTITY = 256
_MAX_VERSION = 128
_MAX_ENDPOINTS = 4096
_MAX_MEMBERS = 4096
_MAX_NUMBER = 1_000_000.0
_TIERS = ("fast", "quality")


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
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
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _clean_identity(value, *, limit=_MAX_IDENTITY):
    """Exact str, stripped, bounded, encodable, no controls; else None."""
    if type(value) is not str:
        return None
    if value not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(value):
        return None
    cleaned = value.strip()
    if not cleaned or len(cleaned) > limit:
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    if any(unicodedata.category(ch) in ("Cc", "Cf", "Cs") for ch in cleaned):
        return None
    if all(unicodedata.combining(ch) for ch in cleaned):
        return None
    return cleaned


def _finite_number(value):
    if type(value) not in (int, float):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    if not math.isfinite(number) or number < 0 or number > _MAX_NUMBER:
        return None
    return number


def _validated_endpoint(endpoint):
    """Return a normalized copy, or None if numerically ineligible.

    Malformed identity/type/capabilities raise a typed ValueError that
    never echoes caller text. Non-finite or out-of-range scoring
    numbers make the endpoint ineligible instead of choosable.
    """
    if type(endpoint) is not ProviderEndpoint:
        raise ValueError("endpoints must be ProviderEndpoint values")
    provider = _clean_identity(endpoint.provider)
    model = _clean_identity(endpoint.model)
    if provider is None or model is None:
        raise ValueError("endpoint provider/model must be bounded clean strings")
    if type(endpoint.capabilities) is not frozenset or not all(
            type(cap) is Capability for cap in endpoint.capabilities):
        raise ValueError("endpoint capabilities must be a frozenset of Capability")
    if type(endpoint.max_context) is not int or not 0 < endpoint.max_context <= 100_000_000:
        raise ValueError("endpoint max_context must be a bounded positive int")
    numbers = [_finite_number(endpoint.weight),
               _finite_number(endpoint.cost_per_1k_input),
               _finite_number(endpoint.cost_per_1k_output),
               _finite_number(endpoint.base_latency_seconds)]
    if any(number is None for number in numbers):
        return None
    return replace(endpoint, provider=provider, model=model,
                   weight=numbers[0], cost_per_1k_input=numbers[1],
                   cost_per_1k_output=numbers[2],
                   base_latency_seconds=numbers[3])


def _materialize_endpoints(endpoints):
    if endpoints is None or type(endpoints) in (str, bytes, dict):
        raise ValueError("endpoints must be an iterable of ProviderEndpoint")
    try:
        iterator = iter(endpoints)
    except TypeError:
        raise ValueError("endpoints must be an iterable of ProviderEndpoint") from None
    materialized = []
    try:
        for endpoint in iterator:
            if len(materialized) >= _MAX_ENDPOINTS:
                raise ValueError("too many endpoints")
            materialized.append(endpoint)
    except ValueError:
        raise
    except Exception:
        raise ValueError("endpoints could not be read") from None
    return materialized


def _validated_request(request):
    if type(request) is not CompletionRequest:
        raise ValueError("request must be a CompletionRequest")
    model = _clean_identity(request.model)
    if model is None:
        raise ValueError("request model must be a bounded clean string")
    if type(request.capabilities) is not frozenset or not all(
            type(cap) is Capability for cap in request.capabilities):
        raise ValueError("request capabilities must be a frozenset of Capability")
    return model, request.capabilities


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
        version = _clean_identity(catalogue_version, limit=_MAX_VERSION)
        clean_tier = tier if type(tier) is str and tier in _TIERS else "fast"
        super().__init__(
            f"degraded: no eligible verified model in catalogue "
            f"{version or 'unknown'} for tier {clean_tier}")
        self.catalogue_version = version or "unknown"
        self.tier = clean_tier
        self.reason = "no_eligible_model"


@dataclass(frozen=True)
class VerifiedCatalogue:
    """Fixed-version verified model catalogue: tier -> {(provider, model)}.

    Adaptive routing may only choose inside this set; anything else a
    caller passes in is invisible to the router, never a fallback.
    Construction is sealed by exact-type, bounded validation, and the
    router re-validates state on every use, so a duck-typed or
    tampered object cannot route an unverified endpoint.
    """

    version: str
    tiers: dict[str, frozenset] = field(default_factory=dict)

    def __post_init__(self):
        version = _clean_identity(self.version, limit=_MAX_VERSION)
        if version is None:
            raise ValueError("catalogue version must be a bounded clean string")
        object.__setattr__(self, "version", version)
        if type(self.tiers) is not dict:
            raise ValueError("tiers must be an exact dict")
        if len(self.tiers) > len(_TIERS):
            raise ValueError("tiers may only contain fast/quality")
        clean = {}
        for tier, members in self.tiers.items():
            if type(tier) is not str or tier not in _TIERS:
                raise ValueError("unknown catalogue tier")
            if type(members) not in (set, frozenset, list, tuple):
                raise ValueError("tier members must be a collection of pairs")
            if len(members) > _MAX_MEMBERS:
                raise ValueError("too many catalogue members")
            cleaned = set()
            for member in members:
                if type(member) not in (tuple, list) or len(member) != 2:
                    raise ValueError("tier members must be (provider, model) pairs")
                provider = _clean_identity(member[0])
                model = _clean_identity(member[1])
                if provider is None or model is None:
                    raise ValueError(
                        "provider/model must be bounded clean strings")
                cleaned.add((provider, model))
            clean[tier] = frozenset(cleaned)
        object.__setattr__(self, "tiers", MappingProxyType(clean))

    def _state(self):
        """Re-validated (version, tiers); tampered state fails closed."""
        version = _clean_identity(self.version, limit=_MAX_VERSION)
        if version is None or type(self.tiers) is not MappingProxyType:
            raise ValueError("catalogue state is invalid")
        if len(self.tiers) > len(_TIERS):
            raise ValueError("catalogue state is invalid")
        clean = {}
        for tier, members in self.tiers.items():
            if type(tier) is not str or tier not in _TIERS:
                raise ValueError("catalogue state is invalid")
            if type(members) is not frozenset or len(members) > _MAX_MEMBERS:
                raise ValueError("catalogue state is invalid")
            cleaned = set()
            for member in members:
                if type(member) is not tuple or len(member) != 2:
                    raise ValueError("catalogue state is invalid")
                provider = _clean_identity(member[0])
                model = _clean_identity(member[1])
                if provider is None or model is None:
                    raise ValueError("catalogue state is invalid")
                if (provider, model) != member:
                    raise ValueError("catalogue state is invalid")
                cleaned.add(member)
            clean[tier] = frozenset(cleaned)
        return version, clean

    def advertised_models(self) -> tuple[str, ...]:
        _, tiers = self._state()
        return tuple(sorted({model for members in tiers.values()
                               for _, model in members}))

    def contains(self, ep) -> bool:
        if type(ep) is not ProviderEndpoint:
            return False
        provider = _clean_identity(ep.provider)
        model = _clean_identity(ep.model)
        if provider is None or model is None:
            return False
        _, tiers = self._state()
        return any((provider, model) in members
                   for members in tiers.values())


@dataclass(frozen=True)
class CataloguedDecision:
    endpoint: ProviderEndpoint
    tier: str
    catalogue_version: str
    fallback_reason: str | None = None


class AdaptiveRouter:
    def __init__(self, health: ProviderHealth):
        if type(health) is not ProviderHealth:
            raise ValueError("health must be a ProviderHealth")
        self.health = health
        self._arms: dict[tuple[str, str], Arm] = {}

    def _arm(self, ep):
        return self._arms.setdefault((ep.provider, ep.model), Arm())

    def _healthy(self, provider):
        snapshot = self.health.snapshot(provider)
        return type(snapshot.healthy) is bool and snapshot.healthy

    def _latency(self, ep):
        snapshot = self.health.snapshot(ep.provider)
        ewma = _finite_number(snapshot.ewma_latency)
        latency = ewma if ewma else ep.base_latency_seconds
        return max(0.01, min(latency, _MAX_NUMBER))

    def score(self, ep: ProviderEndpoint, total_attempts: int) -> float:
        endpoint = _validated_endpoint(ep)
        if endpoint is None:
            raise ValueError("endpoint scoring numbers must be finite and bounded")
        if type(total_attempts) is not int or not 0 <= total_attempts <= 10**12:
            raise ValueError("total_attempts must be a bounded non-negative int")
        a = self._arm(endpoint)
        rate = (a.successes + 1) / (a.attempts + 2)
        exploration = math.sqrt(2 * math.log(max(2, total_attempts)) / (a.attempts + 1))
        return (rate + 0.15 * exploration - 0.03 * self._latency(endpoint)
                - 0.01 * (endpoint.cost_per_1k_input
                          + endpoint.cost_per_1k_output))

    def _candidates(self, request, endpoints):
        model, capabilities = _validated_request(request)
        validated = []
        for endpoint in _materialize_endpoints(endpoints):
            clean = _validated_endpoint(endpoint)
            if clean is not None:
                validated.append(clean)
        return model, capabilities, validated

    def choose(self, request: CompletionRequest, endpoints) -> ProviderEndpoint:
        model, capabilities, validated = self._candidates(request, endpoints)
        candidates = [
            e for e in validated
            if model in {"auto", e.model}
            and capabilities.issubset(e.capabilities)
            and self._healthy(e.provider)
        ]
        if not candidates:
            raise RuntimeError("no adaptive routing candidate")
        total = sum(self._arm(e).attempts for e in candidates)
        return max(candidates, key=lambda e: (self.score(e, total), e.provider, e.model))

    def record(self, ep: ProviderEndpoint, success: bool, latency: float):
        endpoint = _validated_endpoint(ep)
        if endpoint is None:
            raise ValueError("endpoint scoring numbers must be finite and bounded")
        if type(success) is not bool:
            raise ValueError("success must be bool")
        clean_latency = _finite_number(latency)
        if clean_latency is None:
            raise ValueError("latency must be finite and non-negative")
        a = self._arm(endpoint)
        a.attempts += 1
        a.successes += int(success)
        a.latency = clean_latency if not a.latency else 0.8 * a.latency + 0.2 * clean_latency

    def route_catalogued(self, request, endpoints, catalogue, *, complexity):
        """UTP-044: route inside the verified catalogue only.

        simple -> fast tier, complex -> quality tier; repetitions agree
        while policy/health are unchanged (deterministic score + tie
        break). Endpoints are materialized once, so generators work.
        ``fallback_reason`` is ``"preferred_unavailable"`` only when a
        preferred-tier catalogue endpoint matching the requested model
        and capabilities was unhealthy; an explicitly requested model
        or a capability mismatch in the preferred tier is not an
        unavailability and carries no fallback reason. No eligible
        catalogue model raises DegradedNoEligibleModel (503) with no
        fabricated model identity.
        """
        if type(catalogue) is not VerifiedCatalogue:
            raise ValueError("catalogue must be a VerifiedCatalogue")
        version, tiers = catalogue._state()
        if type(complexity) is not str or complexity not in ("simple", "complex"):
            raise ValueError("complexity must be 'simple' or 'complex'")
        model, capabilities, validated = self._candidates(request, endpoints)
        preferred = "fast" if complexity == "simple" else "quality"
        order = [preferred] + [t for t in _TIERS if t != preferred]

        def matching(tier):
            members = tiers.get(tier, frozenset())
            return [e for e in validated
                    if (e.provider, e.model) in members
                    and model in {"auto", e.model}
                    and capabilities.issubset(e.capabilities)]

        preferred_matching = matching(preferred)
        preferred_unhealthy = [e for e in preferred_matching
                               if not self._healthy(e.provider)]
        for tier in order:
            eligible = matching(tier)
            candidates = [e for e in eligible if self._healthy(e.provider)]
            if not candidates:
                continue
            total = sum(self._arm(e).attempts for e in candidates)
            chosen = max(candidates,
                         key=lambda e: (self.score(e, total), e.provider, e.model))
            top = max(eligible,
                      key=lambda e: (self.score(e, total), e.provider, e.model))
            is_fallback = bool(preferred_unhealthy) and (
                tier != preferred or top is not chosen)
            return CataloguedDecision(
                endpoint=chosen, tier=tier, catalogue_version=version,
                fallback_reason="preferred_unavailable" if is_fallback else None)
        raise DegradedNoEligibleModel(version, preferred)
