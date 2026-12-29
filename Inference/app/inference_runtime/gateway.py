from __future__ import annotations

import asyncio
import math
import re
import time
import unicodedata
from dataclasses import replace
from typing import Protocol

from app.security.prompt_isolation import scrub_credentials

from .budget import BudgetLedger
from .cache import TenantCache
from .circuit import CircuitBreaker
from .config import RuntimeConfig
from .contracts import CompletionRequest, CompletionResult, ProviderEndpoint, content_capabilities
from .dedupe import RequestDeduper
from .errors import ProviderUnavailable, SchemaViolation
from .health import ProviderHealth
from .key_pool import SafeKeyPool
from .response_cache import CachePolicy, SafeResponseCache
from .retry import with_retries
from .router import CapabilityRouter
from .structured import validate_json
from .telemetry import TraceRecorder


_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "o", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "ꪰ": "a", "ꭰ": "a", "Ꮧ": "a", "ս": "u", "Ω": "o", "Υ": "u"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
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
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode)s?$", left):
            return True
    if re.match(r"(credential|token|secret|password|passwd|auth|apikey|seedphrase|otp|mnemonic|pin|recoveryphrase)[a-z]", skeleton) and not skeleton.startswith(("tokenizer", "secretary", "author")):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)\d*", skeleton) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes)\d*$",
            skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    return False





class ProviderTransport(Protocol):
    async def complete(self, request: CompletionRequest, endpoint: ProviderEndpoint, api_key: str | None): ...
    async def health(self) -> bool: ...


class HardenedGateway:
    def __init__(self, config: RuntimeConfig | None = None) -> None:
        self.config = config or RuntimeConfig()
        self.health = ProviderHealth()
        self.router = CapabilityRouter(self.health)
        self.budget = BudgetLedger(self.config.default_budget_usd)
        self.cache = TenantCache()
        # TASK-INF-006: completions are cached through the context-safe
        # response cache (per-class TTLs, context fingerprints, template
        # matching, generation invalidation). TenantCache remains for
        # generic tenant payloads; it no longer serves completions.
        self.response_cache = SafeResponseCache(
            CachePolicy(
                public_ttl_seconds=float(self.config.resp_cache_public_ttl_seconds),
                contextual_ttl_seconds=float(self.config.resp_cache_contextual_ttl_seconds),
                personalised_ttl_seconds=float(self.config.resp_cache_personalised_ttl_seconds),
                template_ttl_seconds=float(self.config.resp_cache_template_ttl_seconds),
                stochastic_ttl_cap_seconds=float(self.config.resp_cache_stochastic_ttl_cap_seconds),
                max_entries=self.config.resp_cache_max_entries,
                policy_version=self.config.resp_cache_policy_version,
                allow_personalised_storage=self.config.resp_cache_allow_personalised_storage,
            )
        )
        self.dedupe = RequestDeduper()
        self.trace = TraceRecorder()
        self.transports: dict[str, ProviderTransport] = {}
        self.keys: dict[str, SafeKeyPool] = {}
        self.breakers: dict[str, CircuitBreaker] = {}
        self._lock = asyncio.Lock()

    def register(self, endpoint: ProviderEndpoint, transport: ProviderTransport, keys: list[str] | None = None) -> None:
        self.router.register(endpoint)
        self.transports[endpoint.provider] = transport
        self.keys[endpoint.provider] = SafeKeyPool(endpoint.provider, keys)
        self.breakers.setdefault(endpoint.provider, CircuitBreaker())

    def _estimate_cost(self, request: CompletionRequest, endpoint: ProviderEndpoint) -> float:
        chars = sum(len(m.content) if isinstance(m.content, str) else len(str(m.content)) for m in request.messages)
        prompt = max(1, chars // 4)
        out = request.max_tokens or self.config.default_max_tokens
        return (prompt / 1000) * endpoint.cost_per_1k_input + (out / 1000) * endpoint.cost_per_1k_output

    def _cache_plan(self, request: CompletionRequest) -> dict | None:
        """Build the safe-cache plan for a request, or None when the
        request must not be cached at all (not flagged cacheable, or
        streaming). The plan carries the context classification and
        fingerprint that bind a cached answer to the context it was
        produced under (TASK-INF-006)."""
        if not request.cacheable or request.stream:
            return None
        prompt_text = " ".join(
            m.content for m in request.messages if isinstance(m.content, str)
        )
        context_class = self.response_cache.classify(
            declared=request.context_class,
            principal_id=request.principal_id,
            context=request.context,
            prompt_text=prompt_text,
        )
        stochastic = request.temperature > 0
        top_p = request.extra.get("top_p") if isinstance(request.extra, dict) else None
        if isinstance(top_p, (int, float)) and not isinstance(top_p, bool) and top_p < 1:
            stochastic = True
        return {
            "namespace": f"gateway:{request.tenant_id}",
            "payload": {
                "model": request.model,
                "messages": [m.__dict__ for m in request.messages],
                "temperature": request.temperature,
                "max_tokens": request.max_tokens,
                "schema": request.response_schema,
                "capabilities": sorted(capability.value for capability in request.capabilities),
                "extra": request.extra,
            },
            "context_class": context_class,
            "context_fingerprint": SafeResponseCache.context_fingerprint(
                request.context, request.principal_id
            ),
            "stochastic": stochastic,
        }

    async def complete(self, request: CompletionRequest) -> CompletionResult:
        # A structured modality is a routing requirement, even when a caller
        # forgot to declare it in ``request.capabilities``. Without this gate,
        # the default CHAT capability could select a text-only endpoint (notably
        # Groq) and silently lose or misrepresent image/audio/video input.
        inferred = frozenset().union(*(content_capabilities(message.content) for message in request.messages))
        if not inferred.issubset(request.capabilities):
            request = replace(request, capabilities=request.capabilities | inferred)

        # UTP-076: the provider always receives an actual bounded limit.
        # A caller-set limit passes through unchanged; an unset limit is
        # replaced by the configured default and reported, never silently
        # invented downstream.
        if type(request.model) is not str:
            raise ValueError("model must be text")
        cleaned_model = unicodedata.normalize("NFKC", request.model).strip()
        if not cleaned_model or len(cleaned_model) > 512 or any(
                unicodedata.category(ch).startswith("C") for ch in cleaned_model):
            raise ValueError("model invalid")
        try:
            cleaned_model.encode("utf-8")
        except UnicodeEncodeError:
            raise ValueError("model invalid") from None
        if _credential_shaped(cleaned_model):
            raise ValueError("model invalid")
        cleaned_model = re.sub(r"[-_.]+", "-", cleaned_model.casefold())
        request = replace(request, model=cleaned_model)
        if request.stream:
            raise ValueError("Use stream() for streaming requests")
        if request.max_tokens is None:
            if type(self.config.default_max_tokens) is not int or not 0 < self.config.default_max_tokens <= 1000000:
                raise ValueError("default_max_tokens must be a positive integer")
            request = replace(request, max_tokens=self.config.default_max_tokens)
            self.trace.emit(
                "token_budget_defaulted",
                request.request_id,
                model=request.model,
                tenant=request.tenant_id,
                max_tokens=request.max_tokens,
            )
        elif type(request.max_tokens) is not int or not 0 < request.max_tokens <= 1000000:
            raise ValueError("max_tokens must be a positive integer")
        self.trace.emit("admission", request.request_id, model=request.model, tenant=request.tenant_id)

        cache_plan = self._cache_plan(request)
        # Cache hits must remain available while providers are unhealthy and must not
        # reserve budget. Validate cached values just as strictly as fresh responses;
        # evict malformed entries and recompute rather than trusting stale payloads.
        if cache_plan:
            lookup = self.response_cache.lookup(
                namespace=cache_plan["namespace"],
                payload=cache_plan["payload"],
                context_class=cache_plan["context_class"],
                context_fingerprint=cache_plan["context_fingerprint"],
                template_id=request.template_id,
                template_slots=request.template_slots,
                stochastic=cache_plan["stochastic"],
            )
            if lookup.hit:
                try:
                    cached_fields = dict(lookup.value)
                    # UTP-076: a true hit retains original serving
                    # provenance and records cached status; an entry
                    # without provenance is evicted, never relabelled
                    # with the requested model.
                    def _clean_identity(value):
                        if type(value) is not str:
                            return None
                        cleaned = value.strip()
                        if not cleaned or len(cleaned) > 512 or any(
                                unicodedata.category(ch).startswith("C")
                                for ch in cleaned):
                            return None
                        if _credential_shaped(cleaned):
                            return None
                        return re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", cleaned).casefold())
                    class _Cred:
                        @staticmethod
                        def search(v):
                            return _credential_shaped(v)
                    _credential_like = _Cred()
                    provider = _clean_identity(cached_fields.get("provider"))
                    model = _clean_identity(cached_fields.get("model"))
                    if provider is None or model is None or model != request.model \
                            or _credential_like.search(provider) \
                            or _credential_like.search(model):
                        raise ValueError("cached entry missing serving provenance")
                    text = cached_fields.get("text")
                    if type(text) is not str or len(text) > 1000000:
                        raise ValueError("cached text invalid")
                    try:
                        text.encode("utf-8")
                    except UnicodeEncodeError:
                        raise ValueError("cached text invalid") from None
                    if _credential_like.search(text) or not any(
                            ch.isalnum() for ch in text) or any(
                            unicodedata.category(ch).startswith("C")
                            and ch not in "\n\t" for ch in text):
                        raise ValueError("cached text credential-like")
                    # UTP-076 residual: only the exact CompletionResult
                    # shape may be served from cache. Unknown keys
                    # (usage/cost aliases, junk) evict the entry; every
                    # numeric field is type- and bound-checked before
                    # any float conversion, so a forged 10**400 can
                    # never raise OverflowError or be served.
                    _allowed = {
                        "text", "provider", "model", "latency_seconds",
                        "prompt_tokens", "completion_tokens",
                        "total_tokens", "cost_usd", "cached", "fallback",
                        "finish_reason", "raw",
                    }
                    if not set(cached_fields) <= _allowed or not {
                            "text", "provider", "model",
                            "latency_seconds"} <= set(cached_fields):
                        raise ValueError("cached entry shape invalid")
                    def _bounded_number(value, upper):
                        return type(value) in (int, float) \
                            and 0 <= value <= upper \
                            and math.isfinite(value)
                    if not _bounded_number(
                            cached_fields["latency_seconds"], 86400):
                        raise ValueError("cached latency invalid")
                    for _tokens in ("prompt_tokens", "completion_tokens",
                                    "total_tokens"):
                        _value = cached_fields.get(_tokens, 0)
                        if type(_value) is not int \
                                or not 0 <= _value <= 10000000:
                            raise ValueError("cached tokens invalid")
                    if {"prompt_tokens", "completion_tokens",
                            "total_tokens"} <= set(cached_fields) and \
                            cached_fields["total_tokens"] < (
                            cached_fields["prompt_tokens"]
                            + cached_fields["completion_tokens"]):
                        raise ValueError("cached token total inconsistent")
                    if not _bounded_number(
                            cached_fields.get("cost_usd", 0.0), 1000000):
                        raise ValueError("cached cost invalid")
                    for _flag in ("cached", "fallback"):
                        if type(cached_fields.get(_flag, False)) is not bool:
                            raise ValueError("cached flag invalid")
                    finish = cached_fields.get("finish_reason", "stop")
                    if finish is not None:
                        finish = _clean_identity(finish)
                        if finish is None or _credential_like.search(finish):
                            raise ValueError(
                                "cached finish_reason invalid")
                        cached_fields["finish_reason"] = finish
                    def _valid_raw(value, depth=0):
                        if value is None or type(value) is bool:
                            return True
                        if type(value) is int:
                            return abs(value) <= 10 ** 15
                        if type(value) is float:
                            return math.isfinite(value) \
                                and abs(value) <= 10 ** 15
                        if type(value) is str:
                            if len(value) > 100000:
                                return False
                            try:
                                value.encode("utf-8")
                            except UnicodeEncodeError:
                                return False
                            return not _credential_like.search(value) and not any(
                                unicodedata.category(ch).startswith("C")
                                and ch not in "\n\t" for ch in value)
                        if depth >= 5:
                            return False
                        if type(value) is dict:
                            return len(value) <= 100 and all(
                                _clean_identity(k) is not None
                                and k == _clean_identity(k)
                                and _valid_raw(v, depth + 1)
                                for k, v in value.items())
                        if type(value) in (list, tuple):
                            return len(value) <= 100 and all(
                                _valid_raw(v, depth + 1) for v in value)
                        return False
                    raw = cached_fields.get("raw")
                    if raw is not None and (type(raw) is not dict
                                            or not _valid_raw(raw)):
                        raise ValueError("cached raw invalid")
                    cached_fields["provider"] = provider
                    cached_fields["model"] = model
                    cached_fields["cached"] = True
                    cached_result = CompletionResult(**cached_fields)
                    if request.response_schema is not None:
                        validate_json(cached_result.text, dict(request.response_schema))
                except (TypeError, ValueError, OverflowError, SchemaViolation):
                    self.response_cache.delete(lookup.key)
                else:
                    self.trace.emit(
                        "cache_hit",
                        request.request_id,
                        cached_result.provider,
                        cached_result.model,
                    )
                    return cached_result

        decision = self.router.choose(request)
        ep = decision.endpoint
        estimate = self._estimate_cost(request, ep)

        # One provider execution must own one reservation and one spend
        # reconciliation. Reserving/reconciling around dedupe.run() charges every
        # waiter for the same upstream call, even though the provider ran once.
        dedupe_key = self.dedupe.fingerprint(
            {
                "tenant_id": request.tenant_id,
                "request": request.__dict__,
            }
        )

        async def execute_and_account() -> CompletionResult:
            self.budget.reserve(request.tenant_id, estimate)
            reservation_held = True
            try:
                result = await self._execute(request, ep)

                # Validation gates caching, not billing: an invalid provider response
                # can still incur real cost. Reconcile it exactly once in this shared
                # operation before propagating the contract failure to every waiter.
                if request.response_schema is not None:
                    try:
                        validate_json(result.text, dict(request.response_schema))
                    except BaseException:
                        self.budget.reconcile(request.tenant_id, estimate, result.cost_usd)
                        reservation_held = False
                        raise

                self.budget.reconcile(request.tenant_id, estimate, result.cost_usd)
                reservation_held = False
                self.trace.emit(
                    "completed",
                    request.request_id,
                    result.provider,
                    result.model,
                    latency=result.latency_seconds,
                    tokens=result.total_tokens,
                    cost=result.cost_usd,
                )
                return result
            except BaseException:
                # The shared operation itself is shielded from individual waiters.
                # If every waiter leaves, the deduper cancels this factory and any
                # outstanding reservation is released here.
                if reservation_held:
                    self.budget.reconcile(request.tenant_id, estimate, 0.0)
                raise

        result = await self.dedupe.run(dedupe_key, execute_and_account)

        if cache_plan:
            self.response_cache.store(
                namespace=cache_plan["namespace"],
                payload=cache_plan["payload"],
                value=result.__dict__,
                context_class=cache_plan["context_class"],
                context_fingerprint=cache_plan["context_fingerprint"],
                principal_id=request.principal_id,
                original_latency_seconds=result.latency_seconds,
                template_id=request.template_id,
                template_slots=request.template_slots,
                stochastic=cache_plan["stochastic"],
            )
        return result

    async def _execute(self, request: CompletionRequest, ep: ProviderEndpoint) -> CompletionResult:
        provider = ep.provider
        transport = self.transports.get(provider)
        breaker = self.breakers.get(provider)
        if transport is None:
            raise ProviderUnavailable(f"No transport registered for {provider}")
        if breaker and not breaker.allow():
            raise ProviderUnavailable(f"Circuit open for {provider}")
        pool = self.keys.get(provider)
        key = pool.choose() if pool else None

        async def call():
            started = time.perf_counter()
            try:
                raw = await asyncio.wait_for(
                    transport.complete(request, ep, key),
                    timeout=request.timeout_seconds or self.config.request_timeout_seconds,
                )
                latency = time.perf_counter() - started
                self.health.success(provider, latency)
                self.router.record(ep, True, latency)
                breaker and breaker.success()
                return raw
            except asyncio.CancelledError:
                # A cancelled recovery probe must not leave the provider breaker
                # permanently half-open with its sole permit held.
                breaker and breaker.release_probe()
                raise
            except Exception as exc:
                latency = time.perf_counter() - started
                scrubbed = scrub_credentials(str(exc))
                self.health.failure(provider, scrubbed, latency)
                self.router.record(ep, False, latency)
                breaker and breaker.failure()
                pool and key and pool.quarantine(key)
                raise

        return await with_retries(call, self.config.max_retries)
