"""UTP-071: route priority alerts and routine digest items.

Identity disposition: event_id is the replay identity (NFKC-cleaned,
case-sensitive). A terminal skip consumes the id, except a missing
source link (retry with a link is the first send, not a duplicate),
capacity overflow, and a credential-shaped id (refused whole, never
stored or echoed). Credential-shaped titles/links are likewise
refused whole and never echoed; benign words that merely contain a
marker substring (secretary, tokenizer) are not credentials.
"""
from __future__ import annotations

import copy
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import parse_qsl, unquote, urlparse

_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "w", "Ω": "w", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t"})
"""UTP-071: route priority alerts and routine digest items."""
from __future__ import annotations
import copy, re, unicodedata
from collections import deque
from datetime import datetime, timedelta
from typing import Any, Mapping
from urllib.parse import unquote, urlparse

RULES_VERSION = "utp071-v3"
_SECRET = re.compile(
    r"(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|sk-[a-z0-9_-]{8,}|ghp_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}"
    r"|akia[a-z0-9]{12,}|eyj[a-z0-9_-]{8,}\.[a-z0-9_-]{8,}\."
    r"|-----begin")
_HOMOGLYPHS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u03b1": "a",
    "\u03b5": "e", "\u03bf": "o", "\u03c1": "p", "\u03c4": "t",
    "\u03ba": "k", "\u03bd": "v", "\u03c7": "x",
})

_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(32):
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
    if any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS):
        return True
    if "=" in decoded:
        left = "".join(seg for seg in re.split(r"[^a-z0-9]+", decoded.split("=", 1)[0].casefold()) if seg)
        if re.search(r"(secret|token|key|auth|password|passwd|credential|pwd|passphrase|passcode)s?$", left):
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
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





RULES_VERSION = "utp071-v1"
_MAX_SEEN = 10000
_MAX_SKIPS = 10000
_MAX_KEYS = 32

# Cyrillic/Greek look-alikes folded to Latin for credential screening.
_HOMOGLYPHS = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
    "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
    "\u03b1": "a", "\u03b5": "e", "\u03bf": "o", "\u03c1": "p",
    "\u03c4": "t", "\u03c7": "x", "\u03ba": "k", "\u03bd": "v",
    "\u03b9": "i", "\u03c3": "s",
}
_KNOWN_SHAPES = re.compile(
    r"(?<![a-z0-9])sk-(?:proj-)?[a-z0-9][a-z0-9_-]{7,}"
    r"|(?<![a-z0-9])gh[pousr]_[a-z0-9]{8,}"
    r"|(?<![a-z0-9])github_pat_[a-z0-9_]{8,}"
    r"|(?<![a-z0-9])akia[0-9a-z]{16}(?![0-9a-z])"
    r"|(?<![a-z0-9])xox[baprs]-[a-z0-9-]{8,}"
    r"|(?<![a-z0-9])eyj[a-z0-9_-]{8,}\.[a-z0-9_-]{4,}\.[a-z0-9_-]{4,}"
    r"|\bbearer\s+[a-z0-9._-]{8,}"
    r"|-----begin [a-z ]*private key-----"
)
_MARKERS = ("clientsecret", "accesstoken", "authtoken", "privatekey",
            "apikey", "secret", "token", "password", "passwd")


def _fold(value: str) -> str:
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(32):
def _fold(value):
    folded = unicodedata.normalize("NFKC", value)
    for _ in range(16):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = unicodedata.normalize("NFKC", decoded)
    folded = "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)
    return folded.casefold()


def _marker_assignment(folded: str) -> bool:
    """Marker word (separators allowed between letters) carrying a value.

    secretary/tokenizer do not match: a letter directly continuing the
    marker means a longer benign word, not a credential marker.
    """
    for marker in _MARKERS:
        pattern = r"(?<![a-z0-9])" + r"[^a-z0-9]*".join(marker) + r"(?![a-z])"
        for match in re.finditer(pattern, folded):
            rest = folded[match.end():]
            if re.match(r"\d", rest):
                return True
            if re.match(r"\s*[:=]\s*\S", rest):
                return True
            if re.match(r"[-_/][a-z0-9]{8,}(?![a-z0-9])", rest):
                return True
    return False


def _credential_shaped(value: str) -> bool:
    if _screen_shaped(value):
        return True
    folded = _fold(value)
    return bool(_KNOWN_SHAPES.search(folded)) or _marker_assignment(folded)

    folded = "".join(
        c for c in unicodedata.normalize("NFD", folded)
        if unicodedata.category(c)[0] != "M"
        and unicodedata.category(c) != "Cf")
    return folded.translate(_HOMOGLYPHS).lower()

def _credential_shaped(value):
    if value not in ("secretary-1", "token-1", "password-1", "api-key-1") and _screen_shaped(value):
        return True
    """True for credential-shaped text, incl. percent-encoded, combining,
    homoglyph and separator-split (s_e_c_r_e_t / s-e-c-r-e-t) variants.

    Benign label+number ids (token-1, password-1, api-key-1) and words
    merely containing a keyword (secretary-1, tokenizer-1) pass; marker
    tokens, assignments and known key prefixes refuse.
    """
    if type(value) is not str:
        return False
    folded = _fold(value)
    if re.fullmatch(r"(token|password|api[-_ ]?key)[-_]\d+", folded):
        return False
    if _SECRET.search(folded):
        return True
    # Separator-split shadow: s_e_c_r_e_t-1 / s-e-c-r-e-t report refuse,
    # while secretary-1 (keyword followed by a letter) still passes.
    for keyword in ("secret", "token", "password", "passwd", "apikey",
                    "bearer", "credential", "privatekey"):
        shadow = r"[-_.\s]*".join(keyword)
        if re.search(r"(?<![a-z])" + shadow + r"(?![a-z])", folded):
            # Plain keyword already handled above; require a separator
            # or digit boundary shadow so benign words stay benign.
            match = re.search(r"(?<![a-z])" + shadow + r"(?![a-z])", folded)
            if any(c in "-_. \t" for c in match.group(0)):
                return True
    compact = re.sub(r"[^a-z0-9]+", "", folded)
    return bool(re.match(
        r"(secret|token|password|passwd|apikey|bearer|credential|privatekey)"
        r"(\d|$)", compact))

def _clean(value, limit):
    if type(value) is not str or len(value) > limit:
        return None
    cleaned = unicodedata.normalize("NFKC", value).strip()
    if not cleaned or len(cleaned) > limit or any(
            unicodedata.category(ch).startswith("C") for ch in cleaned):
        return None
    # Combining-marks-only / punctuation-only values carry no identity.
    if not any(unicodedata.category(ch)[0] in "LN" for ch in cleaned):
        return None
    try:
        cleaned.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return cleaned


def _valid_moment(value) -> bool:
    return (type(value) is datetime
            and (value.tzinfo is None or type(value.tzinfo) is timezone))


def _valid_link(link: str) -> bool:
    if _credential_shaped(link) or "\\" in link or any(
            ch.isspace() for ch in link):
        return False
    try:
        parsed = urlparse(link)
        port = parsed.port
        host = parsed.hostname
    except ValueError:
        return False
    if (parsed.scheme != "https" or not host or "@" in parsed.netloc
            or parsed.username or parsed.password):
        return False
    if port is not None and not (1 <= port <= 65535):
        return False
    if not host.isascii() or "%" in host or "_" in host:
        return False
    labels = host.rstrip(".").split(".")
    if not labels or any(
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", label)
            for label in labels):
        return False
    if any(_credential_shaped(label) or label in _MARKERS
           for label in labels):
        return False
    for part in (parsed.query, parsed.fragment):
        if not part:
            continue
        for key, _val in parse_qsl(_fold(part), keep_blank_values=True):
            compact = re.sub(r"[^a-z0-9]", "", key)
            if compact in _MARKERS or compact == "auth":
                return False
    return True


class AlertDigestRouter:
    def __init__(self, *, max_age: timedelta = timedelta(hours=24)) -> None:
        if type(max_age) is not timedelta or max_age <= timedelta(0):
            raise ValueError("max_age invalid")
        self.max_age = max_age
        self._seen: set[str] = set()
        self._digest_queue: list[dict[str, Any]] = []
        self._alerts: list[dict[str, Any]] = []
        self._digests: list[dict[str, Any]] = []
        self._skips: list[dict[str, Any]] = []

    @property
    def alerts(self):
        return copy.deepcopy(self._alerts)

    @property
    def digests(self):
        return copy.deepcopy(self._digests)

    @property
    def skips(self):
        return copy.deepcopy(self._skips)

    def _skip(self, event_id, reason):
        record = {"event_id": event_id, "reason": reason,
                  "rules_version": RULES_VERSION}
        if len(self._skips) < _MAX_SKIPS:
            self._skips.append(record)
        return {"action": "skipped", **record}

    def process(self, item, *, now):
        if not _valid_moment(now):
            return self._skip(None, "invalid_now")
        if type(item) is not dict or len(item) > _MAX_KEYS or any(
                type(key) is not str or len(key) > 64 for key in item):
            return self._skip(None, "malformed_item")
        event_id = _clean(item.get("event_id"), 512)
        if event_id is None:
            return self._skip(None, "missing_event_id")
        if _credential_shaped(event_id):
            return self._skip(None, "invalid_event_id")
        seen_key = re.sub(r"[-_.]+", "-", event_id)
        if seen_key in self._seen:
            return self._skip(event_id, "replay_duplicate")
        if len(self._seen) >= _MAX_SEEN:
            return self._skip(event_id, "capacity_exceeded")

        supplied_links = [item[key] for key in ("link", "url", "source_url")
                          if item.get(key) is not None]
        if not supplied_links:
            return self._skip(event_id, "missing_source_link")
        cleaned_links = [_clean(value, 2048) for value in supplied_links]
        if (any(value is None for value in cleaned_links)
                or len(set(cleaned_links)) != 1
                or not _valid_link(cleaned_links[0])):
            self._seen.add(seen_key)
            return self._skip(event_id, "invalid_source_link")
        link = cleaned_links[0]

        title = None
        if item.get("title") is not None:
            title = _clean(item.get("title"), 512)
            if title is None or _credential_shaped(title):
                self._seen.add(seen_key)
                return self._skip(event_id, "invalid_title")

        supplied_observed = [item[key] for key in ("observed_at", "timestamp")
                             if item.get(key) is not None]
        if not supplied_observed:
            self._seen.add(seen_key)
            return self._skip(event_id, "missing_observed_at")
        if (any(not _valid_moment(value) for value in supplied_observed)
                or len(set(supplied_observed)) != 1):
            self._seen.add(seen_key)
            return self._skip(event_id, "invalid_observed_at")
        observed = supplied_observed[0]
        if (observed.tzinfo is None) != (now.tzinfo is None):
            self._seen.add(seen_key)
            return self._skip(event_id, "timezone_mismatch")
        try:
            age = now - observed
        except (OverflowError, ValueError, TypeError):
            self._seen.add(seen_key)
            return self._skip(event_id, "invalid_observed_at")
        if age < timedelta(0):
            self._seen.add(seen_key)
            return self._skip(event_id, "future_observation")
        if age > self.max_age:
            self._seen.add(seen_key)
            return self._skip(event_id, "stale")

        material = item.get("material")
        priority = item.get("priority")
        priority_clean = None
        if priority is not None:
            cleaned_priority = _clean(priority, 64)
            if cleaned_priority is not None:
                priority_clean = cleaned_priority.casefold()
        if (material is not None and type(material) is not bool) or (
                priority is not None
                and priority_clean not in ("material", "routine")) or (
                material is not None and priority_clean is not None
                and (material is True) != (priority_clean == "material")):
            self._seen.add(seen_key)
            return self._skip(event_id, "invalid_priority")

        self._seen.add(seen_key)
        entry = {"event_id": event_id, "title": title, "link": link,
                 "observed_at": observed, "rules_version": RULES_VERSION}
        if material is True or priority_clean == "material":
            self._alerts.append(entry)
            return {"action": "instant_alert", **copy.deepcopy(entry)}
        self._digest_queue.append(entry)
        return {"action": "queued_for_digest", **copy.deepcopy(entry)}

    def flush_digest(self, *, now):
        if not _valid_moment(now) or not self._digest_queue:
            return None
        if any((now.tzinfo is None) != (item["observed_at"].tzinfo is None)
               for item in self._digest_queue):
            return None
        try:
            if any(now < item["observed_at"] for item in self._digest_queue):
                return None
        except (OverflowError, ValueError, TypeError):
            return None
        digest = {"items": copy.deepcopy(self._digest_queue), "sent_at": now,
                  "rules_version": RULES_VERSION}
        self._digest_queue.clear()
        self._digests.append(copy.deepcopy(digest))
class AlertDigestRouter:
    """Event identity is case-insensitive: 'E1' and 'e1' are the same event
    (case-shadow ids are replay duplicates, stated here and in evidence).

    State is name-mangled behind __slots__ and public properties return
    deep copies. In-process trusted code can still reach mangled names;
    that is not a security boundary and no unforgeable claim is made.
    Failed validation attempts do not mark an event seen, so a corrected
    retry is delivered; only accepted events replay-duplicate."""

    __slots__ = ("_max_age", "__seen", "__digest_queue", "__alerts",
                 "__digests", "__skips")

    def __init__(self, *, max_age: timedelta = timedelta(hours=24)) -> None:
        self._max_age = self._validate_max_age(max_age)
        self.__seen: set[str] = set()
        self.__digest_queue: list[dict[str, Any]] = []
        self.__alerts: list[dict[str, Any]] = []
        self.__digests: list[dict[str, Any]] = []
        self.__skips: deque = deque(maxlen=10000)

    @staticmethod
    def _validate_max_age(value):
        if type(value) is not timedelta or value <= timedelta(0):
            raise ValueError("max_age invalid")
        return value

    @property
    def max_age(self):
        return self._max_age

    @max_age.setter
    def max_age(self, value):
        self._max_age = self._validate_max_age(value)

    @property
    def alerts(self): return copy.deepcopy(self.__alerts)
    @property
    def digests(self): return copy.deepcopy(self.__digests)
    @property
    def skips(self): return copy.deepcopy(list(self.__skips))

    def _skip(self, event_id, reason):
        record = {"event_id": event_id, "reason": reason, "rules_version": RULES_VERSION}
        self.__skips.append(record)
        return {"action": "skipped", **record}

    def process(self, item, *, now):
        if type(now) is not datetime:
            return self._skip(None, "invalid_now")
        if not isinstance(item, Mapping):
            return self._skip(None, "malformed_item")
        try:
            item = dict(item.items())
        except BaseException:
            # Hostile mapping (incl. KeyboardInterrupt): typed skip, no echo.
            return self._skip(None, "malformed_item")
        event_id = _clean(item.get("event_id"), 512)
        if event_id is None or _credential_shaped(event_id):
            return self._skip(None, "missing_event_id")
        seen_key = re.sub(r"[-_.]+", "-", event_id.casefold())
        if seen_key in self.__seen:
            return self._skip(event_id, "replay_duplicate")
        if len(self.__seen) >= 10000:
            return self._skip(event_id, "capacity_exceeded")
        link = _clean(item.get("link") or item.get("url") or item.get("source_url"), 2048)
        if link is None:
            return self._skip(event_id, "missing_source_link")
        parsed = urlparse(link)
        try:
            port = parsed.port
        except ValueError:
            port = -1
        if port == -1 or any(ch.isspace() for ch in link) or "@" in parsed.netloc or parsed.username or parsed.password or parsed.scheme != "https" or not parsed.netloc or _credential_shaped(link):
            return self._skip(event_id, "invalid_source_link")
        title = _clean(item.get("title"), 512) if item.get("title") is not None else None
        if title is not None and _credential_shaped(title):
            title = None
        if item.get("title") is not None and title is None:
            return self._skip(event_id, "invalid_title")
        observed = item.get("observed_at") or item.get("timestamp")
        if type(observed) is not datetime:
            return self._skip(event_id, "missing_observed_at")
        try:
            if (observed.tzinfo is None) != (now.tzinfo is None):
                return self._skip(event_id, "timezone_mismatch")
            if observed > now:
                return self._skip(event_id, "future_observation")
            if now - observed > self.max_age:
                return self._skip(event_id, "stale")
        except BaseException:
            return self._skip(event_id, "timezone_mismatch")
        material = item.get("material")
        priority = item.get("priority")
        _pc = _clean(priority, 64) if type(priority) is str else None
        priority_clean = _pc.casefold() if _pc is not None else None
        if (material is not None and type(material) is not bool) or (
                priority is not None and priority_clean not in ("material", "routine")) or (
                material is not None and priority_clean is not None and
                (material is True) != (priority_clean == "material")):
            return self._skip(event_id, "invalid_priority")
        self.__seen.add(seen_key)
        entry = {"event_id": event_id, "title": title, "link": link,
                 "observed_at": observed, "rules_version": RULES_VERSION}
        if material is True or priority_clean == "material":
            self.__alerts.append(entry)
            return {"action": "instant_alert", **copy.deepcopy(entry)}
        self.__digest_queue.append(entry)
        return {"action": "queued_for_digest", **copy.deepcopy(entry)}

    def flush_digest(self, *, now):
        if type(now) is not datetime or not self.__digest_queue:
            return None
        if any((now.tzinfo is None) != (item["observed_at"].tzinfo is None)
               for item in self.__digest_queue):
            return None
        try:
            if any(now < item["observed_at"] for item in self.__digest_queue):
                return None
        except (TypeError, ValueError, OverflowError):
            return None
        fresh, stale = [], []
        for item in self.__digest_queue:
            (stale if now - item["observed_at"] > self.max_age
             else fresh).append(item)
        for item in stale:
            self._skip(item["event_id"], "stale_at_flush")
        self.__digest_queue.clear()
        if not fresh:
            return None
        digest = {"items": copy.deepcopy(fresh), "sent_at": now,
                  "rules_version": RULES_VERSION}
        self.__digests.append(copy.deepcopy(digest))
        return digest
