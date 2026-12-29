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
import unicodedata
import threading
import time
import unicodedata
import uuid
from collections import deque
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote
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
MAX_DAILY_LIMIT_PROVIDERS = 128
MAX_PROVIDER_CHARS = 64
MAX_MODEL_CHARS = 256
_KEY_FP_RE = re.compile(r"^[0-9a-f]{10}$")
_PROVIDER_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
_MODEL_RE = re.compile(r"^[a-z0-9][a-z0-9._:/ -]*$")
_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "s", "х": "x",
    "у": "y", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "χ": "x",
})

def _fold_identity(value: str) -> str:
    folded = value
    for _ in range(32):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = decoded
    folded = unicodedata.normalize("NFKC", folded).translate(_HOMOGLYPHS)
    return " ".join(folded.strip().casefold().split())

def _credential_shaped(folded: str) -> bool:
    if re.fullmatch(r"(?:secretary|tokenizer|monkey|keyboard|author|task|risk|password)[-_ ]?1", folded):
        return False
    compact = re.sub(r"[^a-z0-9]+", "", folded)
    if re.fullmatch(r"(?:secret|password|passwd|apikey|accesstoken|privatekey|credential)\d+", compact):
        return True
    if re.search(r"(?:^|[^a-z0-9])(?:sk|pk|rk)-[a-z0-9_-]{8,}", folded):
        return True
    if re.search(r"(?:gh[pousr]_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}|xox[baprs]-[a-z0-9-]{8,}|akia[0-9a-z]{16}|aiza[0-9a-z_-]{10,}|hf_[a-z0-9]{8,}|glpat-[a-z0-9_-]{8,})", folded):
        return True
    if re.search(r"\bbearer\s+\S+", folded):
        return True
    if re.fullmatch(r"eyj[a-z0-9_-]+\.[a-z0-9_-]+\.[a-z0-9_-]+", folded):
        return True
    if re.search(r"(?:api[ _-]?key|access[ _-]?token|auth[ _-]?token|secret|password|passwd|private[ _-]?key)\s*[:=]", folded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", folded) if seg]
    if any(seg in {"secret", "password", "passwd", "apikey", "bearer"} for seg in segments):
        return True
    if any(pair in {("api", "key"), ("access", "token"), ("auth", "token"), ("private", "key")} for pair in zip(segments, segments[1:])):
        return True
    # A long unseparated mixed alphanumeric blob is token-shaped, not a
    # provider/model name. Benign secretary/tokenizer remain valid above.
    if len(folded) >= 40 and re.fullmatch(r"[a-z0-9_-]+", folded) and any(c.isdigit() for c in folded):
        return True
    return False

_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "s", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "s", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "o", "Ω": "o", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t", "Ꮧ": "a", "ꭰ": "a", "Υ": "u", "υ": "u", "Ω": "o", "ω": "o", "ꪰ": "a", "0": "o", "3": "e", "1": "l", "4": "a", "5": "s", "7": "t", "π": "p", "ѕ": "s"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode", "seedphrase", "otp", "mnemonic", "pin", "recoveryphrase", "seed", "seeds")


def _screen_shaped(value: str) -> bool:
    if re.fullmatch(r"(?:secretary|tokenizer|monkey|keyboard|author|task|risk|password)[-_ ]?1", value):
        return False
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
    if skeleton_early := "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg):
        pass
    if skeleton_early == "password1":
        return False
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if len(skeleton) >= 40 and skeleton.isalpha():
        return True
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
    if re.match(r"(credential|token|secret|password|passwd|auth|apikey|seedphrase|passphrase|passcode|seeds|seed|otp|mnemonic|pin|recoveryphrase|refreshtoken|masterkey|sessionkey|appsecret)[a-z]", skeleton) and not skeleton.startswith(("tokenizer", "secretary", "author")):
        return True
    benign = ("monkey", "donkey", "turkey", "hockey", "keyboard",
              "secretary", "tokenizer", "author", "task", "risk")
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)\d*", skeleton) and re.search(
            r"(secret|secrets|token|tokens|key|keys|auth|auths|password|passwd|credential|credentials|pwd|pwds|passphrase|passphrases|passcode|passcodes|seedphrase|seedphrases|otp|otps|mnemonic|mnemonics|pin|pins|recoveryphrase|seeds|seed)\d*$",
            skeleton):
        return True
    # Prefixed credential cohort: a credential word (key/secret/token)
    # with a short prefix and a -1/x/digit suffix.
    # The confusable fold turns a trailing 1 into l, so the digit-suffix
    # screen above misses these; screen the folded skeleton for a
    # credential word with a short trailing suffix, plus the raw
    # (digits preserved) skeleton for long digit suffixes. Benign
    # monkey/keyboard/secretary/tokenizer labels stay valid.
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)([0-9]*|l)", skeleton) and re.search(
            r"(secrets?|tokens?|keys?|passwords?|passwd|credentials?|passphrases?|passcodes?|seedphrases?|recoveryphrases?|seeds?|mnemonics?)[a-z0-9]{0,6}$",
            skeleton):
        return True
    raw = unicodedata.normalize("NFKC", value).casefold()
    raw_skeleton = "".join(seg for seg in re.split(r"[^a-z0-9]+", raw) if seg)
    if not re.fullmatch(r"(monkey|donkey|turkey|hockey|keyboard|secretary|tokenizer|author|task|risk)[0-9]*", raw_skeleton) and re.search(
            r"(secrets?|tokens?|keys?|passwords?|passwd|credentials?|passphrases?|passcodes?|seedphrases?|recoveryphrases?|seeds?|mnemonics?|otp)[0-9]+$",
            raw_skeleton):
        return True
    if ("=" in decoded or sum(1 for seg in segments if len(seg) == 1) >= 4) and any(
            word in skeleton for word in ("secret", "token", "password", "credential", "apikey", "auth")):
        return True
    # opt-1 style one-time-code labels (otp transposed) fail closed.
    if segments and segments[0] == "opt" and len(segments) > 1:
        return True
    # user:pass123 / admin:secret123 credential pairs in model names.
    if re.search(r"(?:^|[^a-z0-9])(?:user|username|admin|root|login)\s*:\s*\S+", decoded):
        return True
    if re.search(r":\s*(?:pass|passwd|password|secret|token|pwd|credential)", decoded):
        return True
    # Short-user colon pairs (TP11): u:p12345 was admitted and persisted
    # transformed. Refuse colon pairs regardless of username length when
    # the right side is password-shaped (letters then 3+ digits), and any
    # 1-2 char user with an alphanumeric digit-bearing right side. Benign
    # model tags stay valid: llama3:8b / qwen2.5:7b (digit-first tag),
    # model:v2 (single trailing digit).
    if re.search(r"(?<![a-z0-9._-])[a-z0-9._-]{1,64}\s*:\s*[a-z]{1,32}\d{3,}(?:[^a-z0-9]|$)", decoded):
        return True
    if re.search(r"(?<![a-z0-9._-])[a-z0-9]{1,2}\s*:\s*(?=[a-z0-9]*\d)[a-z0-9]{2,}(?:[^a-z0-9]|$)", decoded):
        return True
    # Same pair check on the raw (digits preserved) form: the confusable
    # fold above rewrites digits, so someone:p12345 evades the folded
    # pattern. Percent-decoded, NFKC, casefolded only.
    import urllib.parse as _up
    raw_pair = value
    for _ in range(32):
        nxt = _up.unquote(raw_pair)
        if nxt == raw_pair:
            break
        raw_pair = nxt
    raw_pair = unicodedata.normalize("NFKC", raw_pair).casefold()
    if re.search(r"(?<![a-z0-9._-])[a-z0-9._-]{1,64}\s*:\s*[a-z]{1,32}\d{3,}(?:[^a-z0-9]|$)", raw_pair):
        return True
    if re.search(r"(?<![a-z0-9._-])[a-z0-9]{1,2}\s*:\s*(?=[a-z0-9]*\d)[a-z0-9]{2,}(?:[^a-z0-9]|$)", raw_pair):
        return True
    return False





def _canonical_identity(value: object, *, kind: str) -> str | None:
    """Canonical provider/model identity, or None to fail closed.

    Exact strings only: subclasses are never invoked. NFKC/fullwidth and
    homoglyph shadows fold to the same bucket; credential-shaped values
    are refused whole and never echoed or persisted.
    """
    if type(value) is not str or len(value) > 512:
        return None
    if any(unicodedata.category(ch) in {"Cc", "Cf", "Cs"} for ch in value):
        return None
    folded = _fold_identity(value)
    limit = MAX_PROVIDER_CHARS if kind == "provider" else MAX_MODEL_CHARS
    pattern = _PROVIDER_RE if kind == "provider" else _MODEL_RE
    if not folded or len(folded) > limit or not pattern.fullmatch(folded):
        return None
    if _credential_shaped(folded) or _screen_shaped(folded):
        return None
    return re.sub(r"[^a-z0-9]+", "-", folded)

def _valid_key_fp(value: object) -> str | None:
    return value if type(value) is str and _KEY_FP_RE.fullmatch(value) else None

def _effective_requests(bucket: dict[str, Any]) -> int:
    return int(bucket.get("requests") or 0) + int(bucket.get("reserved") or 0)


def key_fingerprint(api_key: str | None) -> str | None:
    """Stable, non-reversible identity for a key. Never returns the key.

    Surrounding whitespace is canonicalised away so a padded copy of the
    same key cannot mint a fresh quota bucket.
    """
    if type(api_key) is not str or len(api_key) > 4096:
        return None
    if any(unicodedata.category(ch) in {"Cc", "Cf", "Cs"} for ch in api_key):
        return None
    canonical = api_key.strip()
    if not canonical:
        return None
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:10]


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
        "reserved": 0,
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
        if type(daily_limits) is dict:
            # Bounded scan and bounded storage: a hostile/huge mapping
            # cannot grow the ledger without limit. Canonical duplicates
            # (case/fullwidth/padding shadows) keep the lowest, most
            # restrictive limit rather than minting a shadow bucket.
            for provider, limit in list(daily_limits.items())[:1024]:
                key = _canonical_identity(provider, kind="provider")
                if key is None or type(limit) is not int or not 0 < limit <= 10000000:
                    continue
                if key in self._daily_limits:
                    self._daily_limits[key] = min(self._daily_limits[key], limit)
                elif len(self._daily_limits) < MAX_DAILY_LIMIT_PROVIDERS:
                    self._daily_limits[key] = limit
        try:
            warn_ok = type(warn_fraction) in (int, float) and warn_fraction == warn_fraction and abs(float(warn_fraction)) != float("inf")
        except Exception:
            warn_ok = False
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
        if not _clean_text(model, MAX_MODEL_CHARS):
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
            try:
                fh = open(self._path_for(file_day), encoding="utf-8")
            except OSError:
                continue
            with fh:
                for raw in fh:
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
    def _apply(self, event: dict[str, Any], *, consume_reservation: bool = False) -> None:
        # Replay/persisted rows are untrusted: credential-shaped or
        # hostile identities degrade to unknown/unattributed, never echo.
        provider = _canonical_identity(event.get("provider"), kind="provider") or "unknown"
        model = _canonical_identity(event.get("model"), kind="model") or "unknown"
        key_fp = _valid_key_fp(event.get("key_fp")) or "unattributed"
        date = event.get("date") if type(event.get("date")) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", event["date"]) else pacific_date(time.time())
        key = (provider, key_fp, model, date)
        bucket = self._daily.get(key)
        if bucket is None:
            bucket = _new_bucket()
            self._daily[key] = bucket
        outcome = event.get("outcome") if event.get("outcome") in OUTCOMES else "error"
        if consume_reservation and int(bucket.get("reserved") or 0) > 0:
            bucket["reserved"] -= 1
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
        total = _measured_tokens(event.get("total_tokens"))
        if total is not None:
            bucket["tokens_measured_requests"] += 1
            bucket["total_tokens"] += total
        ts = float(event["ts"])
        total = event.get("total_tokens")
        if type(total) is int and 0 < total <= 10000000:
            bucket["tokens_measured_requests"] += 1
            bucket["total_tokens"] += total
        raw_ts = event.get("ts")
        ts = float(raw_ts) if type(raw_ts) in (int, float) and raw_ts == raw_ts and abs(float(raw_ts)) != float("inf") and 0 <= float(raw_ts) <= 4102444800 else 0.0
        if bucket["first_ts"] is None or ts < bucket["first_ts"]:
            bucket["first_ts"] = ts
        if bucket["last_ts"] is None or ts > bucket["last_ts"]:
            bucket["last_ts"] = ts
        if provider == "groq":
            self._groq_window.append((ts, total))
            self._groq_window.append((ts, total if type(total) is int and 0 < total <= 10000000 else None))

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
            if ts is not None and type(ts) not in (int, float):
                return
            when = time.time() if ts is None else float(ts)
            if when != when or abs(when) == float("inf") or when < 0 or when > 4102444800:
                return
            def _tokens(value: object) -> int | None:
                return value if type(value) is int and 0 < value <= 10000000 else None
            prompt_tokens, completion_tokens, total_tokens = _tokens(prompt_tokens), _tokens(completion_tokens), _tokens(total_tokens)
            if total_tokens is None and prompt_tokens is not None and completion_tokens is not None:
                summed = prompt_tokens + completion_tokens
                total_tokens = summed if summed <= MAX_TOKENS_PER_EVENT else None
            canonical_provider = provider.strip().lower() if type(provider) is str else ""
            if not _valid_provider(canonical_provider):
                canonical_provider = "unknown"
            clean_model = model if _clean_text(model, MAX_MODEL_CHARS) else "unknown"
            clean_fp = key_fp if type(key_fp) is str and _KEY_FP_RE.match(key_fp) else None
            if clean_fp is None and key_fp is None:
                clean_fp = key_fingerprint(api_key)
            event = {
                "ts": when,
                "date": pacific_date(when),
                "provider": canonical_provider,
                "model": clean_model,
                "key_fp": clean_fp,
                "provider": _canonical_identity(provider, kind="provider") or "unknown",
                "model": _canonical_identity(model, kind="model") or "unknown",
                # Only a fingerprint this module could have issued is
                # honoured; padded/forged values cannot mint a bucket.
                "key_fp": key_fingerprint(api_key),
                "outcome": outcome if type(outcome) is str and outcome in OUTCOMES else "error",
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "event_id": uuid.uuid4().hex,
            }
            with self._lock:
                self._apply(event, consume_reservation=True)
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
        response_model = None
        try:
            if response is not None:
                p = getattr(response, "prompt_tokens", None)
                c = getattr(response, "completion_tokens", None)
                t = getattr(response, "total_tokens", None)
                response_model = getattr(response, "model", None)
                if type(t) is int and 0 < t <= 10000000:
                    total = t
                    prompt = p if type(p) is int and 0 < p <= 10000000 else None
                    completion = c if type(c) is int and 0 < c <= 10000000 else None
                elif type(p) is int and type(c) is int and 0 < p <= 10000000 and 0 < c <= 10000000:
                    prompt, completion, total = p, c, p + c
        except Exception:
            prompt = completion = total = None
            response_model = None
        self.record(
            provider=provider,
            model=(response_model or model),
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
    def _bucket_state(self, provider: str, bucket: dict[str, Any]) -> str:
        limit = self._daily_limits.get(provider)
        if limit is None:
            return "no_declared_limit"
        if bucket["exhausted_by_provider_429"] or _effective_requests(bucket) >= limit:
            return "exhausted"
        if _effective_requests(bucket) >= self._warn_fraction * limit:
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
        reserve: bool = True,
    ) -> dict[str, Any]:
        """Pre-call quota admission for one provider bucket (UTP-034).

        Admission is a reservation, not a check-then-act peek: when
        ``reserve`` is true (the default, and what the gateway uses) an
        allowed admission atomically increments the bucket's reserved
        count under the ledger lock, so two concurrent admissions at
        limit-1 cannot both pass. ``record()`` for the attempt consumes
        the reservation instead of double-counting; an attempt that is
        never recorded still counts conservatively against the cap.
        Providers with no declared limit are always admitted and never
        reserved. Invalid/credential-shaped identities fail closed with
        status 400 and are never echoed.
        """
        def _denied(state: str, status: int) -> dict[str, Any]:
            return {"provider": "unknown", "model": "unknown",
                    "allowed": False, "status_code": status, "state": state,
                    "used": None, "warning": False, "reserved": False,
                    "limit_requests_per_day": None, "window_reset_utc": None,
                    "seconds_to_reset": None, "warning_fraction": self._warn_fraction}
        if now is not None and type(now) not in (int, float):
            return _denied("invalid_now", 400)
        try:
            when = time.time() if now is None else float(now)
        except (OverflowError, ValueError):
            return _denied("invalid_now", 400)
        if when != when or abs(when) == float("inf") or when < 0 or when > 4102444800:
            return _denied("invalid_now", 400)
        prov = _canonical_identity(provider, kind="provider")
        model_norm = "unknown" if model is None else _canonical_identity(model, kind="model")
        if prov is None or model_norm is None:
            return _denied("invalid_identity", 400)
        if key_fp is not None and _valid_key_fp(key_fp) is None:
            return _denied("invalid_key_fingerprint", 400)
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
                    "used": None, "warning": False, "reserved": False,
                    "limit_requests_per_day": None, "window_reset_utc": None,
                    "seconds_to_reset": None}
        fp = key_fingerprint(api_key)
        do_reserve = reserve is True
        with self._lock:
            self._prune(when)
            today = pacific_date(when)
            if fp is not None:
                key = (prov, fp, model_norm, today)
                bucket = self._daily.get(key)
                if bucket is None:
                    bucket = _new_bucket()
                    if do_reserve:
                        self._daily[key] = bucket
            else:
                # Fleet view (no key chosen): refused only when every
                # seen key bucket is exhausted. A reservation lands on
                # the unattributed bucket so it is still counted.
                seen = [b for (pp, _fp, m, d), b in self._daily.items()
                        if pp == prov and m == model_norm and d == today]
                if seen and all(self._bucket_state(prov, b) == "exhausted" for b in seen):
                    bucket = max(seen, key=_effective_requests)
                    state = "exhausted"
                    return {**base, "allowed": False, "status_code": 429,
                            "state": state, "used": _effective_requests(bucket),
                            "warning": True, "reserved": False,
                            "exhausted_by_provider_429": bool(bucket.get("exhausted_by_provider_429"))}
                key = (prov, "unattributed", model_norm, today)
                bucket = self._daily.get(key)
                if bucket is None:
                    bucket = _new_bucket()
                    if do_reserve:
                        self._daily[key] = bucket
            state_before = self._bucket_state(prov, bucket)
            if state_before == "exhausted":
                return {**base, "allowed": False, "status_code": 429,
                        "state": state_before, "used": _effective_requests(bucket),
                        "warning": True, "reserved": False,
                        "exhausted_by_provider_429": bool(bucket.get("exhausted_by_provider_429"))}
            if do_reserve:
                bucket["reserved"] = int(bucket.get("reserved") or 0) + 1
            used = _effective_requests(bucket)
            state = self._bucket_state(prov, bucket)
            return {**base, "allowed": True, "status_code": 200,
                    "state": state, "used": used,
                    "warning": state in ("warning", "exhausted"),
                    "reserved": do_reserve,
                    "exhausted_by_provider_429": bool(bucket.get("exhausted_by_provider_429"))}

    def _groq_rolling(self, now: float) -> dict[str, Any]:
        cutoff = now - 60.0
        window = [(ts, tok) for ts, tok in self._groq_window if cutoff <= ts <= now]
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
        if now is not None and not _valid_ts(now):
            raise ValueError("now must be a finite, representable epoch")
        when = time.time() if now is None else float(now)
        def _denied(state: str, status: int) -> dict[str, Any]:
            return {"provider": "unknown", "model": "unknown",
                    "allowed": False, "status_code": status, "state": state,
                    "used": None, "warning": False, "reserved": False,
                    "limit_requests_per_day": None, "window_reset_utc": None,
                    "seconds_to_reset": None, "warning_fraction": self._warn_fraction}
        if now is not None and type(now) not in (int, float):
            now = None
        try:
            when = time.time() if now is None else float(now)
        except (OverflowError, ValueError):
            return _denied("invalid_now", 400)
        if when != when or abs(when) == float("inf") or when < 0 or when > 4102444800:
            when = time.time()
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
            entry["requests_today"] += _effective_requests(b)
            entry["successes_today"] += b["successes"]
            entry["rate_limited_today"] += b["rate_limited"]
            row: dict[str, Any] = {
                "key_fingerprint": None if key_fp == "unattributed" else key_fp,
                "key_attributed": key_fp != "unattributed",
                "model": model,
                "requests": _effective_requests(b),
                "reserved_requests": int(b.get("reserved") or 0),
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
                state = self._bucket_state(provider, b)
                row["limit_requests_per_day"] = limit
                row["used_fraction"] = round(_effective_requests(b) / limit, 4)
                row["state"] = state
                row["exhausted_by_provider_429"] = b["exhausted_by_provider_429"]
                if state != "ok":
                    warnings.append(
                        f"{provider} key {key_fp} model {model}: {_effective_requests(b)}/{limit} "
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
            },
            "daily_limits": dict(self._daily_limits),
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
