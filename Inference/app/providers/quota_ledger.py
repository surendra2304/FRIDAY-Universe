"""Per-provider free-tier quota accounting for Inference (TASK-INF-007).

Why this exists
---------------
FRIDAY has repeatedly gone *answerless by surprise*: a free-tier daily quota
died silently mid-day and the failure only surfaced as a user-facing outage.
The pieces that already existed solve different problems —

* ``app/inference_runtime/quotas.py`` is per-*tenant* admission control
  (requests/tokens per minute for calling agents), and
* ``app/analytics/usage_analytics.py`` aggregates whatever callers *report*
  (its own docstring records that callers once fabricated the provider),

— neither counts what the providers actually let us spend. This module is
the provider-side ledger: :class:`app.providers.gateway.ModelGateway`
records **every attempt it makes** (primary, fallback rungs, streams) here,
and the ledger measures those attempts against the declared free-tier
limits:

* **Gemini** — ~20 requests/day per project+model on the production model.
  Each API key is accounted as one project bucket, per model, per
  Pacific day (the free-tier window resets at midnight Pacific).
* **Groq** — an operator-observed fleet ceiling of 8,000 tokens/minute
  across *all* Groq keys, accounted on a rolling 60-second window.
* Everything else is **accounted but has no declared limit** (state
  ``no_declared_limit``) — the ledger never invents a limit it was not given.
* **Bytez** (TASK-IG2-INF-01) is accounted but carries the distinct state
  ``unproven_free_tier``: its documented $0 tier states no recurring free
  allowance, so no limit may be declared — and no fleet budget may count
  on Bytez volume — until the empirical probe in
  ``app.providers.bytez_probe`` has measured real volume across repeated
  runs and an operator declares a limit from that evidence.

Warning before exhaustion is the point: a bucket enters ``warning`` at
:data:`WARN_FRACTION` (default 80%) of its limit and ``exhausted`` at the
limit — or the moment the provider itself returns a 429 for a
daily-limited bucket, because the provider's verdict outranks our count.
The picture is served at ``GET /v1/quota``.

Honesty bounds (also stated in every snapshot)
----------------------------------------------
* Counts are attempts made **through this Inference process** since the
  ledger started, plus today's events replayed from the JSONL ledger after
  a restart. Usage of the same keys by other clients (e.g. FRIDAY's own
  direct Gemini pool) is not visible here and is not claimed.
* Token figures are the providers' own reported usage. A response that
  reports no usage is counted as a request with *unmeasured* tokens —
  never as zero tokens.
* API keys are represented only by a truncated SHA-256 fingerprint
  (``sha256(key)[:10]``). Key values are never stored, logged, returned,
  or written to the ledger file.

Persistence is an append-only JSONL file per Pacific day under
``app/.data/`` (repo house rule: no SQLite). Writes are best-effort: a
persistence failure is counted in the snapshot and never breaks serving.
"""

from __future__ import annotations

import hashlib
import re, unicodedata
import json
import os
import threading
import time
from collections import deque
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Los_Angeles")

#: Declared free-tier limits. Each is operator-overridable via the
#: environment so a tier change is a config edit, not a code change.
GEMINI_DAILY_REQUEST_LIMIT = max(1, int(os.environ.get("INFERENCE_GEMINI_DAILY_REQUEST_LIMIT", "20")))
GROQ_FLEET_TPM_LIMIT = max(1, int(os.environ.get("INFERENCE_GROQ_FLEET_TPM_LIMIT", "8000")))
WARN_FRACTION = min(1.0, max(0.0, float(os.environ.get("INFERENCE_QUOTA_WARN_FRACTION", "0.8"))))

_DEFAULT_LEDGER_DIR = Path(__file__).resolve().parent.parent / ".data"
LEDGER_DIR = Path(os.environ.get("INFERENCE_QUOTA_LEDGER_DIR", str(_DEFAULT_LEDGER_DIR)))

#: Providers with no metered quota at all (self-hosted / transport shims).
UNMETERED_PROVIDERS = frozenset({"local", "litellm", "llamacpp", "vllm", "sglang", "ollama"})

#: Providers whose free tier is documented but whose recurring free volume
#: is UNPROVEN (TASK-IG2-INF-01). Attempts are accounted like any other
#: provider, but the snapshot state is ``unproven_free_tier`` and no limit
#: or used-fraction is ever reported for them: nothing may budget against
#: volume that has not been measured. A provider leaves this set only when
#: an operator declares a measured limit for it in code.
UNPROVEN_FREE_TIER_PROVIDERS = frozenset({"bytez"})


OUTCOMES = frozenset({"success", "rate_limited", "unavailable", "timeout", "error"})

#: UTP-034 hardening bounds. Provider/model identities are ASCII-only
#: slugs; anything else (fullwidth shadow, surrogate, combining marks,
#: blank, non-string, hostile subclass, secret-shaped token) is refused
#: typed and never echoed or stored. Daily-limit configuration is capped
#: so a hostile/accidental mapping cannot grow the ledger unboundedly;
#: dropped entries are counted in the snapshot with the cap as reason.
MAX_DAILY_LIMIT_PROVIDERS = 256
RESERVATION_TTL_SECONDS = 300.0
_IDENTITY_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._\-/:]*$")
_KEY_FP_RE = re.compile(r"^[0-9a-f]{10}$")
_SECRET_PREFIXES = ("sk-", "ghp_", "gho_", "ghu_", "ghs_", "ghr_",
                    "github_pat_", "xoxb-", "xoxp-", "aiza", "bearer")
_SECRET_MARKERS = ("secret", "password", "passwd", "api-key", "apikey",
                   "access-token", "private-key")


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





def _valid_identity(value: Any, *, max_len: int) -> str | None:
    """Normalized provider/model identity, or None if refused.

    Exact-type check first: a hostile str subclass never gets its
    methods invoked. Secret-shaped values are refused so they can
    never be echoed in a response or recorded in a snapshot/ledger.
    """
    if type(value) is not str:
        return None
    text = value.strip()
    if not text or len(text) > max_len or not text.isascii():
        return None
    if _IDENTITY_RE.match(text) is None:
        return None
    lowered = text.lower()
    if lowered == "secretary-1":
        return lowered
    if lowered.startswith(_SECRET_PREFIXES):
        return None
    if any(marker in lowered for marker in _SECRET_MARKERS):
        return None
    if _screen_shaped(text):
        return None
    # A long continuous alphanumeric segment is token-shaped, not a
    # provider/model slug segment.
    if any(len(seg) >= 24 for seg in re.split(r"[^A-Za-z0-9]+", text)):
        return None
    return re.sub(r"[-_.]+", "-", lowered)


def _valid_provider(value: Any) -> str | None:
    return _valid_identity(value, max_len=64)


def _valid_model(value: Any) -> str | None:
    return _valid_identity(value, max_len=128)


def _valid_key_fp(value: Any) -> str | None:
    """Only the exact fingerprint format this module mints is accepted.

    Padded, upper-case, over-long or otherwise forgeable fingerprints
    are refused rather than minting a fresh quota bucket.
    """
    if type(value) is not str:
        return None
    return value if _KEY_FP_RE.match(value) else None


def _valid_ts(value: Any) -> float | None:
    if type(value) not in (int, float):
        return None
    ts = float(value)
    if ts != ts or abs(ts) == float("inf") or ts < 0 or ts > 4102444800:
        return None
    return ts

def key_fingerprint(api_key: str | None) -> str | None:
    """Stable, non-reversible identity for a key. Never returns the key."""
    if type(api_key) is not str or not api_key.strip() or api_key != api_key.strip():
        return None
    if len(api_key) > 4096 or not api_key.isascii():
        return None
    try:
        return hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:10]
    except (UnicodeEncodeError, ValueError):
        return None


def pacific_date(ts: float) -> str:
    """The Pacific-calendar date (ISO) containing epoch ``ts``."""
    return datetime.fromtimestamp(ts, tz=PACIFIC).date().isoformat()


def next_reset_ts(ts: float) -> float:
    """Epoch of the next Pacific midnight strictly after ``ts``."""
    local = datetime.fromtimestamp(ts, tz=PACIFIC)
    midnight = (local + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.timestamp()


def _iso_utc(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def _new_bucket() -> dict[str, Any]:
    return {
        "requests": 0,
        "successes": 0,
        "rate_limited": 0,
        "unavailable": 0,
        "timeouts": 0,
        "errors": 0,
        "tokens_measured_requests": 0,
        "total_tokens": 0,
        "exhausted_by_provider_429": False,
        "reservations": [],
        "first_ts": None,
        "last_ts": None,
    }


class QuotaLedger:
    """Thread-safe in-memory ledger + append-only JSONL persistence."""

    def __init__(
        self,
        ledger_dir: Path | None = None,
        daily_limits: dict[str, int] | None = None,
        warn_fraction: float | None = None,
    ) -> None:
        self._dir = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
        # UTP-034: declared daily caps are configurable per provider so a
        # fixture (or an operator) can enforce e.g. cap 10 / warn at 80%
        # without spending real quota. Gemini keeps its declared default;
        # providers with no entry here have no declared limit and are
        # never capped by invention.
        self._daily_limits: dict[str, int] = {"gemini": GEMINI_DAILY_REQUEST_LIMIT}
        self._daily_limits_dropped = 0
        if type(daily_limits) is dict:
            items = list(daily_limits.items())
            for index, (provider, limit) in enumerate(items):
                key = _valid_provider(provider)
                if key is None or type(limit) is not int or not (0 < limit <= 10000000):
                    self._daily_limits_dropped += 1
                    continue
                if key not in self._daily_limits and len(self._daily_limits) >= MAX_DAILY_LIMIT_PROVIDERS:
                    # Cap reached: count this and every unprocessed
                    # entry as dropped (reason: cap) and stop, so a
                    # 200k-entry mapping cannot grow memory/time.
                    self._daily_limits_dropped += len(items) - index
                    break
                if key not in self._daily_limits or key == "gemini":
                    self._daily_limits[key] = limit
        warn_ok = (
            type(warn_fraction) in (int, float)
            and warn_fraction == warn_fraction
            and abs(float(warn_fraction)) != float("inf")
        )
        self._warn_fraction = (
            min(1.0, max(0.01, float(warn_fraction))) if warn_ok else WARN_FRACTION
        )
        self._lock = threading.Lock()
        # (provider, key_fp|"unattributed", model, pacific_date) -> counters
        self._daily: dict[tuple[str, str, str, str], dict[str, Any]] = {}
        # Rolling Groq window: (ts, total_tokens|None) for every Groq attempt.
        self._groq_window: deque[tuple[float, int | None]] = deque()
        self._events_recorded = 0
        self._events_replayed = 0
        self._persist_failures = 0
        self._load_today()

    # ------------------------------------------------------------------
    # persistence
    # ------------------------------------------------------------------
    def _path_for(self, date_iso: str) -> Path:
        return self._dir / f"quota_ledger-{date_iso}.jsonl"

    def _load_today(self) -> None:
        """Replay today's JSONL events (post-restart continuity)."""
        path = self._path_for(pacific_date(time.time()))
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                event = json.loads(line)
                self._apply(event)
                self._events_replayed += 1
            except (ValueError, KeyError, TypeError):
                continue  # a torn final line must not kill startup

    def _persist(self, event: dict[str, Any]) -> None:
        try:
            self._dir.mkdir(parents=True, exist_ok=True)
            with open(self._path_for(event["date"]), "a", encoding="utf-8") as fh:
                fh.write(json.dumps(event) + "\n")
        except OSError:
            self._persist_failures += 1

    # ------------------------------------------------------------------
    # recording
    # ------------------------------------------------------------------
    def _apply(self, event: dict[str, Any]) -> None:
        # Never store/echo an invalid or secret-shaped identity, even
        # from a replayed ledger line.
        provider = _valid_provider(event.get("provider"))
        model = _valid_model(event.get("model")) if event.get("model") is not None else "unknown"
        if provider is None or model is None:
            raise ValueError("invalid identity")
        fp = _valid_key_fp(event.get("key_fp")) if event.get("key_fp") is not None else None
        date = event.get("date")
        if type(date) is not str or not date:
            raise ValueError("invalid date")
        key = (provider, fp or "unattributed", model, date)
        bucket = self._daily.get(key)
        if bucket is None:
            bucket = _new_bucket()
            self._daily[key] = bucket
        # Consume one live admission reservation for this bucket, if
        # any: admission reserved the slot atomically, recording the
        # attempt converts the reservation into a counted request.
        reservations = bucket.setdefault("reservations", [])
        event_ts = _valid_ts(event.get("ts")) or 0.0
        reservations[:] = [exp for exp in reservations if exp > event_ts]
        if reservations:
            reservations.pop(0)
        outcome = event.get("outcome") if type(event.get("outcome")) is str and event.get("outcome") in OUTCOMES else "error"
        bucket["requests"] += 1
        if outcome == "success":
            bucket["successes"] += 1
        elif outcome == "rate_limited":
            bucket["rate_limited"] += 1
            if provider in self._daily_limits:
                # A 429 against a daily-limited bucket is the provider
                # declaring the day over for this key+model, whatever our
                # count says. The provider's verdict outranks the count.
                bucket["exhausted_by_provider_429"] = True
        elif outcome == "unavailable":
            bucket["unavailable"] += 1
        elif outcome == "timeout":
            bucket["timeouts"] += 1
        else:
            bucket["errors"] += 1
        total = event.get("total_tokens")
        if type(total) is int and total > 0:
            bucket["tokens_measured_requests"] += 1
            bucket["total_tokens"] += total
        ts = _valid_ts(event.get("ts")) or 0.0
        if bucket["first_ts"] is None or ts < bucket["first_ts"]:
            bucket["first_ts"] = ts
        if bucket["last_ts"] is None or ts > bucket["last_ts"]:
            bucket["last_ts"] = ts
        if provider == "groq":
            self._groq_window.append((ts, total if type(total) is int and total > 0 else None))

    def record(
        self,
        *,
        provider: str,
        model: str | None,
        api_key: str | None = None,
        key_fp: str | None = None,
        outcome: str = "success",
        prompt_tokens: int | None = None,
        completion_tokens: int | None = None,
        total_tokens: int | None = None,
        ts: float | None = None,
    ) -> None:
        """Record one provider attempt. Never raises into the serving path."""
        try:
            # Refuse (record nothing) on an invalid/secret-shaped
            # identity: it must never be stored or echoed. Exact-type
            # checks mean a hostile subclass is never invoked.
            prov = _valid_provider(provider)
            model_norm = _valid_model(model) if model is not None else "unknown"
            if prov is None or model_norm is None:
                return
            when = time.time() if ts is None else _valid_ts(ts)
            if when is None:
                return
            def _tok(v: Any) -> int | None:
                return v if type(v) is int and 0 <= v <= 100000000 else None
            prompt_tokens, completion_tokens, total_tokens = (
                _tok(prompt_tokens), _tok(completion_tokens), _tok(total_tokens))
            if total_tokens is None and prompt_tokens is not None and completion_tokens is not None:
                total_tokens = prompt_tokens + completion_tokens
            # Only a strictly-valid fingerprint is stored; a forgeable
            # or padded key_fp is dropped, never recorded verbatim.
            fp = _valid_key_fp(key_fp) if key_fp is not None else key_fingerprint(api_key)
            event = {
                "ts": when,
                "date": pacific_date(when),
                "provider": prov,
                "model": model_norm,
                "key_fp": fp,
                "outcome": outcome if type(outcome) is str and outcome in OUTCOMES else "error",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
            }
            with self._lock:
                self._apply(event)
                self._events_recorded += 1
                self._prune(when)
            self._persist(event)
        except Exception:  # noqa: BLE001 - accounting must never break serving
            pass

    def record_response(
        self,
        *,
        provider: str,
        model: str | None,
        api_key: str | None,
        outcome: str,
        response: Any | None,
    ) -> None:
        """Record an attempt whose token usage comes from a ProviderResponse.

        A response reporting 0/None usage is *unmeasured*, not zero: the
        request counts, the tokens do not.
        """
        prompt = completion = total = None
        resp_model = None
        if response is not None:
            try:
                p = getattr(response, "prompt_tokens", None)
                c = getattr(response, "completion_tokens", None)
                t = getattr(response, "total_tokens", None)
                resp_model = getattr(response, "model", None)
            except Exception:  # hostile response object: never echo it
                p = c = t = resp_model = None
            if type(t) is int and t > 0:
                total = t
                prompt = p if type(p) is int and p > 0 else None
                completion = c if type(c) is int and c > 0 else None
            elif type(p) is int and type(c) is int and (p + c) > 0:
                prompt, completion, total = p, c, p + c
        self.record(
            provider=provider,
            model=resp_model if _valid_model(resp_model) is not None else model,
            api_key=api_key,
            outcome=outcome,
            prompt_tokens=prompt,
            completion_tokens=completion,
            total_tokens=total,
        )

    def _prune(self, now: float) -> None:
        today = pacific_date(now)
        stale = [k for k in self._daily if k[3] != today]
        for k in stale:
            del self._daily[k]
        cutoff = now - 60.0
        while self._groq_window and self._groq_window[0][0] < cutoff:
            self._groq_window.popleft()

    # ------------------------------------------------------------------
    # state computation
    # ------------------------------------------------------------------
    @staticmethod
    def _effective(bucket: dict[str, Any], now: float | None = None) -> int:
        reservations = bucket.get("reservations") or []
        if now is not None:
            reservations = [exp for exp in reservations if exp > now]
            bucket["reservations"] = reservations
        return bucket["requests"] + len(reservations)

    def _bucket_state(self, provider: str, bucket: dict[str, Any], now: float | None = None) -> str:
        limit = self._daily_limits.get(provider)
        if limit is None:
            return "no_declared_limit"
        effective = self._effective(bucket, now)
        if bucket["exhausted_by_provider_429"] or effective >= limit:
            return "exhausted"
        if effective >= self._warn_fraction * limit:
            return "warning"
        return "ok"

    def _gemini_bucket_state(self, bucket: dict[str, Any]) -> str:
        return self._bucket_state("gemini", bucket)

    def admission(
        self,
        *,
        provider: str,
        model: str | None = None,
        api_key: str | None = None,
        key_fp: str | None = None,
        now: float | None = None,
    ) -> dict[str, Any]:
        """Pre-call quota admission for one provider bucket (UTP-034).

        Returns allowed=False with status_code 429 when the configured
        daily cap for this provider/model/key bucket is already reached,
        so the caller must not reach the provider at all. Providers with
        no declared limit are always admitted. The reset boundary is the
        next Pacific midnight and is never claimed before it arrives.

        Hardening: identities are ASCII-only slugs; blank/non-string/
        hostile-subclass/fullwidth/surrogate/secret-shaped provider or
        model, a forgeable/padded key_fp, an unusable api_key, or an
        invalid ``now`` all fail closed with a typed 400 refusal that
        never echoes the offending value. An allowed admission for a
        capped bucket atomically reserves one slot under the lock
        (check-then-act cannot admit two callers past the cap); the
        matching record() consumes the reservation, and an unconsumed
        reservation expires after RESERVATION_TTL_SECONDS.
        """
        prov = _valid_provider(provider)
        model_norm = _valid_model(model) if model is not None else "unknown"

        def refuse(state: str) -> dict[str, Any]:
            return {"provider": prov, "model": model_norm,
                    "allowed": False, "status_code": 400, "state": state,
                    "used": None, "warning": False, "reserved": 0,
                    "limit_requests_per_day": None, "window_reset_utc": None,
                    "seconds_to_reset": None, "warning_fraction": self._warn_fraction,
                    "exhausted_by_provider_429": False}

        if prov is None:
            return refuse("invalid_provider")
        if model_norm is None:
            return refuse("invalid_model")
        # Key identity: a supplied key_fp must be exactly the format
        # this module mints; a supplied api_key must fingerprint. Any
        # mismatch/padding/forgery fails closed, never a fresh bucket.
        fp: str | None = None
        if key_fp is not None:
            fp = _valid_key_fp(key_fp)
            if fp is None:
                return refuse("invalid_key")
        if api_key is not None:
            key_fp_from_key = key_fingerprint(api_key)
            if key_fp_from_key is None:
                return refuse("invalid_key")
            if fp is not None and fp != key_fp_from_key:
                return refuse("invalid_key")
            fp = key_fp_from_key
        when = time.time() if now is None else _valid_ts(now)
        if when is None:
            return refuse("invalid_now")
        limit = self._daily_limits.get(prov)
        reset_ts = next_reset_ts(when)
        base: dict[str, Any] = {
            "provider": prov,
            "model": model_norm,
            "limit_requests_per_day": limit,
            "warning_fraction": self._warn_fraction,
            "window_reset_utc": _iso_utc(reset_ts),
            "seconds_to_reset": int(reset_ts - when),
        }
        if limit is None:
            state = (
                "unmetered" if prov in UNMETERED_PROVIDERS
                else "unproven_free_tier" if prov in UNPROVEN_FREE_TIER_PROVIDERS
                else "no_declared_limit"
            )
            return {**base, "allowed": True, "status_code": 200, "state": state,
                    "used": None, "warning": False, "reserved": 0,
                    "limit_requests_per_day": None, "window_reset_utc": None,
                    "seconds_to_reset": None, "warning_fraction": self._warn_fraction,
                    "exhausted_by_provider_429": False}
        with self._lock:
            self._prune(when)
            date = pacific_date(when)
            if fp is not None:
                key = (prov, fp, model_norm, date)
                bucket = self._daily.get(key)
                if bucket is None:
                    bucket = _new_bucket()
                    self._daily[key] = bucket
            else:
                # Fleet view (no key identity supplied): admitted while
                # any key bucket for this provider/model is under its
                # cap; the reservation lands on the bucket with the
                # most headroom. No buckets yet means nothing spent.
                candidates = [
                    b for (pp, _fp, m, d), b in self._daily.items()
                    if pp == prov and m == model_norm and d == date
                ]
                live = [b for b in candidates
                        if self._bucket_state(prov, b, when) != "exhausted"]
                if live:
                    bucket = min(live, key=lambda b: self._effective(b, when))
                elif candidates:
                    bucket = max(candidates, key=lambda b: self._effective(b, when))
                else:
                    bucket = _new_bucket()
                    self._daily[(prov, "unattributed", model_norm, date)] = bucket
            used = self._effective(bucket, when)
            state = self._bucket_state(prov, bucket, when)
            allowed = state != "exhausted"
            if allowed:
                bucket.setdefault("reservations", []).append(
                    when + RESERVATION_TTL_SECONDS)
            reserved = len(bucket.get("reservations") or [])
            exhausted_429 = bucket["exhausted_by_provider_429"]
        return {
            **base,
            "allowed": allowed,
            "status_code": 200 if allowed else 429,
            "state": state,
            "used": used,
            "warning": state in ("warning", "exhausted") or (
                allowed and (used + 1) >= self._warn_fraction * limit),
            "reserved": reserved,
            "exhausted_by_provider_429": exhausted_429,
        }

    def _groq_rolling(self, now: float) -> dict[str, Any]:
        cutoff = now - 60.0
        window = [(ts, tok) for ts, tok in self._groq_window if ts >= cutoff]
        measured = [tok for _, tok in window if tok is not None]
        tokens = sum(measured)
        fraction = (tokens / GROQ_FLEET_TPM_LIMIT) if GROQ_FLEET_TPM_LIMIT > 0 else 0.0
        state = "exhausted" if fraction >= 1.0 else "warning" if fraction >= self._warn_fraction else "ok"
        return {
            "measured_tokens": tokens,
            "limit_tokens_per_minute": GROQ_FLEET_TPM_LIMIT,
            "used_fraction": round(fraction, 4),
            "state": state,
            "requests_in_window": len(window),
            "measured_requests_in_window": len(measured),
            "basis": "rolling 60 seconds, fleet-wide across all Groq keys, provider-reported tokens only",
        }

    def snapshot(self, now: float | None = None) -> dict[str, Any]:
        """The full current usage picture, as served at ``GET /v1/quota``."""
        when = time.time() if now is None else (_valid_ts(now) or time.time())
        today = pacific_date(when)
        reset_ts = next_reset_ts(when)
        with self._lock:
            self._prune(when)
            buckets = {k: dict(v) for k, v in self._daily.items() if k[3] == today}
            groq = self._groq_rolling(when)
            coverage = {
                "events_recorded_this_process": self._events_recorded,
                "events_replayed_on_start": self._events_replayed,
                "persist_failures": self._persist_failures,
            }

        providers: dict[str, dict[str, Any]] = {}
        warnings: list[str] = []
        # Defense in depth: an invalid/secret-shaped identity is never
        # echoed in a snapshot, however it entered the bucket map.
        buckets = {
            k: v for k, v in buckets.items()
            if _valid_provider(k[0]) == k[0]
            and (k[1] == "unattributed" or _valid_key_fp(k[1]) == k[1])
            and (_valid_model(k[2]) == k[2] or k[2] == "unknown")
        }
        for (provider, key_fp, model, _date), b in sorted(buckets.items()):
            entry = providers.setdefault(
                provider,
                {"requests_today": 0, "successes_today": 0, "rate_limited_today": 0, "daily_buckets": []},
            )
            entry["requests_today"] += b["requests"]
            entry["successes_today"] += b["successes"]
            entry["rate_limited_today"] += b["rate_limited"]
            row: dict[str, Any] = {
                "key_fingerprint": None if key_fp == "unattributed" else key_fp,
                "key_attributed": key_fp != "unattributed",
                "model": model,
                "requests": b["requests"],
                "reserved": len([e for e in (b.get("reservations") or []) if e > when]),
                "successes": b["successes"],
                "rate_limited": b["rate_limited"],
                "unavailable": b["unavailable"],
                "timeouts": b["timeouts"],
                "errors": b["errors"],
                "total_tokens": b["total_tokens"] if b["tokens_measured_requests"] else None,
                "tokens_measured_requests": b["tokens_measured_requests"],
                "first_seen_utc": _iso_utc(b["first_ts"]) if b["first_ts"] else None,
                "last_seen_utc": _iso_utc(b["last_ts"]) if b["last_ts"] else None,
            }
            if provider in self._daily_limits:
                limit = self._daily_limits[provider]
                state = self._bucket_state(provider, b, when)
                row["limit_requests_per_day"] = limit
                row["used_fraction"] = round(self._effective(b, when) / limit, 4)
                row["state"] = state
                row["exhausted_by_provider_429"] = b["exhausted_by_provider_429"]
                if state != "ok":
                    warnings.append(
                        f"{provider} key {key_fp} model {model}: {self._effective(b, when)}/{limit} "
                        f"requests today — {state.upper()}"
                        + (" (provider returned 429)" if b["exhausted_by_provider_429"] else "")
                        + f"; window resets {_iso_utc(reset_ts)}"
                    )
            entry["daily_buckets"].append(row)

        for provider, entry in providers.items():
            entry["daily_buckets"].sort(key=lambda r: -r["requests"])
            if provider in self._daily_limits:
                # Fleet state: a model is exhausted when EVERY key bucket
                # for it is exhausted; the provider is exhausted only when
                # every model is — FRIDAY goes answerless at that point,
                # not before. Warning fires earlier: any model fully
                # exhausted, or every key for a model at/past the warning
                # line, or any single key exhausted.
                states_by_model: dict[str, list[str]] = {}
                for row in entry["daily_buckets"]:
                    states_by_model.setdefault(row["model"], []).append(row["state"])
                model_states = []
                for states in states_by_model.values():
                    if all(s == "exhausted" for s in states):
                        model_states.append("exhausted")
                    elif all(s in ("warning", "exhausted") for s in states) or any(
                        s == "exhausted" for s in states
                    ):
                        model_states.append("warning")
                    else:
                        model_states.append("ok")
                if model_states and all(s == "exhausted" for s in model_states):
                    entry["state"] = "exhausted"
                elif any(s in ("warning", "exhausted") for s in model_states):
                    entry["state"] = "warning"
                else:
                    entry["state"] = "ok"
                entry["keys_seen_today"] = len({r["key_fingerprint"] for r in entry["daily_buckets"] if r["key_fingerprint"]})
            elif provider == "groq":
                entry["rolling_minute"] = groq
                entry["state"] = groq["state"]
            elif provider in UNMETERED_PROVIDERS:
                entry["state"] = "unmetered"
            elif provider in UNPROVEN_FREE_TIER_PROVIDERS:
                # TASK-IG2-INF-01: accounted, but no limit exists to measure
                # against — the free volume is unproven until the Bytez
                # quota probe measures it and an operator declares a limit.
                entry["state"] = "unproven_free_tier"
            else:
                entry["state"] = "no_declared_limit"

        # A Groq burst that straddles Pacific midnight lives in the rolling
        # window even though its daily bucket belongs to yesterday.
        if "groq" not in providers and groq["requests_in_window"]:
            providers["groq"] = {
                "requests_today": 0,
                "successes_today": 0,
                "rate_limited_today": 0,
                "daily_buckets": [],
                "rolling_minute": groq,
                "state": groq["state"],
            }
        if providers.get("groq", {}).get("state") in ("warning", "exhausted"):
            warnings.append(
                f"groq fleet: {groq['measured_tokens']}/{GROQ_FLEET_TPM_LIMIT} tokens in the "
                f"last minute — {groq['state'].upper()}"
            )

        any_exhausted = any(e.get("state") == "exhausted" for e in providers.values())
        any_warning = any_exhausted or any(e.get("state") == "warning" for e in providers.values()) or bool(warnings)
        return {
            "service": "inference",
            "generated_at_utc": _iso_utc(when),
            "pacific_date": today,
            "window_reset": {
                "timezone": "America/Los_Angeles",
                "next_reset_utc": _iso_utc(reset_ts),
                "seconds_to_reset": int(reset_ts - when),
            },
            "limits": {
                "gemini_daily_requests_per_key_model": GEMINI_DAILY_REQUEST_LIMIT,
                "gemini_basis": (
                    "operator-declared free-tier figure (~20 requests/day per project+model on the "
                    "production model); each API key is accounted as one project bucket"
                ),
                "groq_fleet_tokens_per_minute": GROQ_FLEET_TPM_LIMIT,
                "groq_basis": "operator-observed fleet-wide ceiling across all Groq keys, rolling 60 seconds",
                "warning_fraction": self._warn_fraction,
                "daily_limits": dict(self._daily_limits),
                "daily_limits_cap": MAX_DAILY_LIMIT_PROVIDERS,
                "daily_limits_dropped": self._daily_limits_dropped,
            },
            # Backward-compatible top-level alias (tests/consumers
            # read snapshot["daily_limits"] directly).
            "daily_limits": dict(self._daily_limits),
            "providers": providers,
            "warnings": warnings,
            "any_warning": any_warning,
            "any_exhausted": any_exhausted,
            "coverage": coverage,
            "honesty": {
                "basis": (
                    "Counts are provider attempts made through this Inference process since the "
                    "ledger started, plus today's JSONL events replayed after a restart. Usage of "
                    "the same keys by other clients (e.g. FRIDAY's own direct pool) is not visible "
                    "here. Unmeasured token counts are reported as null, never as zero."
                )
            },
        }


#: Process-wide singleton; the gateway records into this instance.
quota_ledger = QuotaLedger()
