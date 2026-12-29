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
  ledger started, plus yesterday's and today's events replayed from
  the JSONL ledger after a restart. Usage of the same keys by other clients (e.g. FRIDAY's own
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
import json
import math
import os
import re
import threading
import time
import unicodedata
import uuid
from collections import deque
from datetime import date, datetime, timedelta, timezone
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

#: UTP-156 replay/record bounds. A persisted line outside these bounds is
#: corrupt or hostile input, never a measurement: it is skipped whole at
#: replay instead of being coerced, bucketed under a phantom provider, or
#: crashing startup/snapshot with a raw OverflowError.
MAX_TOKENS_PER_EVENT = 1_000_000_000
MAX_PROVIDER_CHARS = 64
MAX_MODEL_CHARS = 256
MAX_REPLAY_LINES = 200_000
MAX_REPLAY_LINE_CHARS = 4096
#: Clock-skew allowance for a replayed event stamped slightly ahead of
#: the restart clock; anything further in the future is not counted yet.
MAX_FUTURE_SKEW_SECONDS = 300.0
_PROVIDER_RE = re.compile(r"[a-z0-9][a-z0-9._-]*\Z")
_KEY_FP_RE = re.compile(r"[0-9a-f]{10}\Z")
_EVENT_ID_RE = re.compile(r"[0-9a-f]{32}\Z")
_EVENT_KEYS = frozenset({
    "ts", "date", "provider", "model", "key_fp", "outcome",
    "prompt_tokens", "completion_tokens", "total_tokens", "event_id",
})


def _valid_ts(value: Any) -> bool:
    """Exact int/float epoch that datetime can actually represent."""
    if type(value) not in (int, float):
        return False
    try:
        ts = float(value)
    except (OverflowError, ValueError):
        return False
    if not math.isfinite(ts):
        return False
    try:
        datetime.fromtimestamp(ts, tz=PACIFIC)
    except (OverflowError, OSError, ValueError):
        return False
    return True


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("passphrase", "passcode", "secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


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
    leet = decoded.casefold().translate(str.maketrans({"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s"}))
    if any(w in re.sub(r"[^a-z]+","",leet) for w in ("secret","token","password","passphrase","apikey","credential","accesstoken")):
        return True
    if len(re.sub(r"[^A-Za-z0-9]","",decoded)) >= 40:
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





def _clean_text(value: Any, max_chars: int) -> bool:
    """Bounded exact str with no surrogate/control/format characters."""
    if type(value) is not str or not value or len(value) > max_chars:
        return False
    if value != value.strip():
        return False
    for ch in value:
        if unicodedata.category(ch) in ("Cs", "Cc", "Cf"):
            return False
    return True


def _valid_provider(value: Any) -> bool:
    # Persisted providers are already canonical (record() lower/strips);
    # a padded, upper-case, blank, non-string or surrogate provider in
    # the file is corrupt and must not vanish into a phantom bucket.
    return (
        _clean_text(value, MAX_PROVIDER_CHARS)
        and value == value.lower()
        and _PROVIDER_RE.match(value) is not None
        and not _screen_shaped(value)
    )


def _valid_token_count(value: Any) -> bool:
    return value is None or (type(value) is int and 0 <= value <= MAX_TOKENS_PER_EVENT)


def _measured_tokens(value: Any) -> int | None:
    if type(value) is int and 0 < value <= MAX_TOKENS_PER_EVENT:
        return value
    return None


def key_fingerprint(api_key: str | None) -> str | None:
    """Stable, non-reversible identity for a key. Never returns the key."""
    if type(api_key) is not str or not api_key:
        return None
    try:
        return hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:10]
    except UnicodeEncodeError:
        return None


def pacific_date(ts: float) -> str:
    """The Pacific-calendar date (ISO) containing epoch ``ts``."""
    if not _valid_ts(ts):
        raise ValueError("ts must be a finite, representable epoch")
    return datetime.fromtimestamp(float(ts), tz=PACIFIC).date().isoformat()


def next_reset_ts(ts: float) -> float:
    """Epoch of the next Pacific midnight strictly after ``ts``."""
    if not _valid_ts(ts):
        raise ValueError("ts must be a finite, representable epoch")
    local = datetime.fromtimestamp(float(ts), tz=PACIFIC)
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
        "first_ts": None,
        "last_ts": None,
    }


class QuotaLedger:
    """Thread-safe in-memory ledger + append-only JSONL persistence."""

    def __init__(self, ledger_dir: Path | None = None, now: float | None = None) -> None:
        self._dir = Path(ledger_dir) if ledger_dir is not None else LEDGER_DIR
        self._lock = threading.Lock()
        # (provider, key_fp|"unattributed", model, pacific_date) -> counters
        self._daily: dict[tuple[str, str, str, str], dict[str, Any]] = {}
        # Rolling Groq window: (ts, total_tokens|None) for every Groq attempt.
        self._groq_window: deque[tuple[float, int | None]] = deque()
        self._events_recorded = 0
        self._events_replayed = 0
        self._persist_failures = 0
        if now is not None and not _valid_ts(now):
            raise ValueError("now must be a finite, representable epoch")
        self._load_today(time.time() if now is None else float(now))

    # ------------------------------------------------------------------
    # persistence
    # ------------------------------------------------------------------
    def _path_for(self, date_iso: str) -> Path:
        return self._dir / f"quota_ledger-{date_iso}.jsonl"

    def _validated_event(self, event: Any, file_day: str, now: float) -> dict[str, Any] | None:
        """Strict persisted-event schema; None means skip the line whole.

        UTP-156: replay is type-exact (no string/bool/NaN coercion), the
        provider must already be canonical, token counts are bounded
        exact ints, and file day, ``date`` field and ``ts`` must all
        agree — a future event in yesterday's file, or a yesterday-ts
        event carrying today's date, is corrupt, not today's usage.
        """
        if type(event) is not dict or not set(event) <= _EVENT_KEYS:
            return None
        if not {"ts", "date", "provider"} <= set(event):
            return None
        ts = event["ts"]
        if not _valid_ts(ts):
            return None
        ts = float(ts)
        if ts > now + MAX_FUTURE_SKEW_SECONDS:
            return None
        if type(event["date"]) is not str or event["date"] != file_day:
            return None
        if pacific_date(ts) != file_day:
            return None
        if not _valid_provider(event["provider"]):
            return None
        model = event.get("model", "unknown")
        if not _clean_text(model, MAX_MODEL_CHARS) or _screen_shaped(model):
            return None
        key_fp = event.get("key_fp")
        if key_fp is not None and not (type(key_fp) is str and _KEY_FP_RE.match(key_fp)):
            return None
        outcome = event.get("outcome", "error")
        if type(outcome) is not str or outcome not in OUTCOMES:
            return None
        for field in ("prompt_tokens", "completion_tokens", "total_tokens"):
            if not _valid_token_count(event.get(field)):
                return None
        event_id = event.get("event_id")
        if event_id is not None and not (type(event_id) is str and _EVENT_ID_RE.match(event_id)):
            return None
        return {
            "ts": ts,
            "date": file_day,
            "provider": event["provider"],
            "model": model,
            "key_fp": key_fp,
            "outcome": outcome,
            "prompt_tokens": event.get("prompt_tokens"),
            "completion_tokens": event.get("completion_tokens"),
            "total_tokens": event.get("total_tokens"),
            "event_id": event_id,
        }

    def _load_today(self, now: float) -> None:
        """Replay yesterday + today JSONL events (post-restart continuity).

        UTP-156: a restart just after Pacific midnight must preserve
        rolling-window attempts from before midnight. Yesterday's
        events rebuild the rolling window; their daily buckets keep
        yesterday's date and snapshot/prune exclude them from today.
        Identical lines (or a repeated event_id) replay once only, so
        a duplicated ledger line cannot double-count usage.
        """
        today = date.fromisoformat(pacific_date(now))
        seen: set[Any] = set()
        lines_read = 0
        for day in dict.fromkeys((today - timedelta(days=1), today)):
            file_day = day.isoformat()
            path = self._path_for(file_day)
            if path.is_symlink():
                continue
            try:
                fh = open(path, encoding="utf-8")
            except OSError:
                continue
            with fh:
                while True:
                    raw = fh.readline(MAX_REPLAY_LINE_CHARS + 2)
                    if not raw:
                        break
                    if len(raw) > MAX_REPLAY_LINE_CHARS + 1 and not raw.endswith(chr(10)):
                        while True:
                            chunk = fh.readline(MAX_REPLAY_LINE_CHARS + 2)
                            if not chunk or chunk.endswith(chr(10)):
                                break
                        continue
                    lines_read += 1
                    if lines_read > MAX_REPLAY_LINES:
                        break
                    line = raw.strip()
                    if not line or len(line) > MAX_REPLAY_LINE_CHARS:
                        continue
                    try:
                        event = self._validated_event(json.loads(line), file_day, now)
                    except (ValueError, KeyError, TypeError):
                        continue  # a torn/corrupt line must not kill startup
                    if event is None:
                        continue
                    dedup = event["event_id"] or tuple(
                        event[k] for k in (
                            "ts", "date", "provider", "model", "key_fp",
                            "outcome", "prompt_tokens", "completion_tokens",
                            "total_tokens",
                        )
                    )
                    if dedup in seen:
                        continue
                    seen.add(dedup)
                    self._apply(event)
                    self._events_replayed += 1
        # Replay order is file order; the rolling window prunes from
        # the left, so it must be chronological even if a file was not.
        self._groq_window = deque(sorted(self._groq_window))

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
        provider = event["provider"]
        key = (provider, event.get("key_fp") or "unattributed", event.get("model") or "unknown", event["date"])
        bucket = self._daily.get(key)
        if bucket is None:
            bucket = _new_bucket()
            self._daily[key] = bucket
        outcome = event.get("outcome") or "error"
        bucket["requests"] += 1
        if outcome == "success":
            bucket["successes"] += 1
        elif outcome == "rate_limited":
            bucket["rate_limited"] += 1
            if provider == "gemini":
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
        total = _measured_tokens(event.get("total_tokens"))
        if total is not None:
            bucket["tokens_measured_requests"] += 1
            bucket["total_tokens"] += total
        ts = float(event["ts"])
        if bucket["first_ts"] is None or ts < bucket["first_ts"]:
            bucket["first_ts"] = ts
        if bucket["last_ts"] is None or ts > bucket["last_ts"]:
            bucket["last_ts"] = ts
        if provider == "groq":
            self._groq_window.append((ts, total))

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
            when = time.time() if ts is None else ts
            if not _valid_ts(when):
                return
            when = float(when)
            prompt_tokens = prompt_tokens if _valid_token_count(prompt_tokens) else None
            completion_tokens = completion_tokens if _valid_token_count(completion_tokens) else None
            if not _valid_token_count(total_tokens):
                total_tokens = None
            if total_tokens is None and prompt_tokens is not None and completion_tokens is not None:
                summed = prompt_tokens + completion_tokens
                total_tokens = summed if summed <= MAX_TOKENS_PER_EVENT else None
            canonical_provider = provider.strip().lower() if type(provider) is str else ""
            if not _valid_provider(canonical_provider):
                canonical_provider = "unknown"
            clean_model = model if (_clean_text(model, MAX_MODEL_CHARS) and not _screen_shaped(model)) else "unknown"
            clean_fp = key_fp if type(key_fp) is str and _KEY_FP_RE.match(key_fp) else None
            if clean_fp is None and key_fp is None:
                clean_fp = key_fingerprint(api_key)
            event = {
                "ts": when,
                "date": pacific_date(when),
                "provider": canonical_provider,
                "model": clean_model,
                "key_fp": clean_fp,
                "outcome": outcome if type(outcome) is str and outcome in OUTCOMES else "error",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "event_id": uuid.uuid4().hex,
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
        if response is not None:
            p = getattr(response, "prompt_tokens", None)
            c = getattr(response, "completion_tokens", None)
            t = getattr(response, "total_tokens", None)
            if _measured_tokens(t) is not None:
                total = t
                prompt = p if _measured_tokens(p) is not None else None
                completion = c if _measured_tokens(c) is not None else None
            elif (
                _valid_token_count(p) and p is not None
                and _valid_token_count(c) and c is not None
                and 0 < p + c <= MAX_TOKENS_PER_EVENT
            ):
                prompt, completion, total = p, c, p + c
        self.record(
            provider=provider,
            model=(getattr(response, "model", None) or model),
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
    def _gemini_bucket_state(bucket: dict[str, Any]) -> str:
        if bucket["exhausted_by_provider_429"] or bucket["requests"] >= GEMINI_DAILY_REQUEST_LIMIT:
            return "exhausted"
        if bucket["requests"] >= WARN_FRACTION * GEMINI_DAILY_REQUEST_LIMIT:
            return "warning"
        return "ok"

    def _groq_rolling(self, now: float) -> dict[str, Any]:
        cutoff = now - 60.0
        window = [(ts, tok) for ts, tok in self._groq_window if cutoff <= ts <= now]
        measured = [tok for _, tok in window if tok is not None]
        tokens = sum(measured)
        fraction = (tokens / GROQ_FLEET_TPM_LIMIT) if GROQ_FLEET_TPM_LIMIT > 0 else 0.0
        state = "exhausted" if fraction >= 1.0 else "warning" if fraction >= WARN_FRACTION else "ok"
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
        if now is not None and not _valid_ts(now):
            raise ValueError("now must be a finite, representable epoch")
        when = time.time() if now is None else float(now)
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
            if provider == "gemini":
                state = self._gemini_bucket_state(b)
                row["limit_requests_per_day"] = GEMINI_DAILY_REQUEST_LIMIT
                row["used_fraction"] = round(b["requests"] / GEMINI_DAILY_REQUEST_LIMIT, 4)
                row["state"] = state
                row["exhausted_by_provider_429"] = b["exhausted_by_provider_429"]
                if state != "ok":
                    warnings.append(
                        f"gemini key {key_fp} model {model}: {b['requests']}/{GEMINI_DAILY_REQUEST_LIMIT} "
                        f"requests today — {state.upper()}"
                        + (" (provider returned 429)" if b["exhausted_by_provider_429"] else "")
                        + f"; window resets {_iso_utc(reset_ts)}"
                    )
            entry["daily_buckets"].append(row)

        for provider, entry in providers.items():
            entry["daily_buckets"].sort(key=lambda r: -r["requests"])
            if provider == "gemini":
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
                "warning_fraction": WARN_FRACTION,
            },
            "providers": providers,
            "warnings": warnings,
            "any_warning": any_warning,
            "any_exhausted": any_exhausted,
            "coverage": coverage,
            "honesty": {
                "basis": (
                    "Counts are provider attempts made through this Inference process since the "
                    "ledger started, plus yesterday's and today's JSONL events replayed after a restart. Usage of "
                    "the same keys by other clients (e.g. FRIDAY's own direct pool) is not visible "
                    "here. Unmeasured token counts are reported as null, never as zero."
                )
            },
        }


#: Process-wide singleton; the gateway records into this instance.
quota_ledger = QuotaLedger()
