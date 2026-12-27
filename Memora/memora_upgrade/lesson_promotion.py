"""Automatic lesson promotion, eligible and supported only (UTP-067).

Dispositions: lesson identity is case-insensitive (case-shadow ids are the
same lesson, replay/conflict rules apply). UNIVERSAL/public/all scope or an
everyone/*, team/*, all, public reader would broaden visibility and is never promoted.
Padded, combining-marks-only, fullwidth/NFKC-variant, or credential-shaped
identity/scope/reader/source/text values are refused, never echoed.
"""
from __future__ import annotations
import copy, re, unicodedata

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|pwd|auth|key|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{12,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.|-----BEGIN")

def _credential_shaped(value):
    from urllib.parse import unquote
    text = value
    for _ in range(16):
        decoded = unquote(text)
        if decoded == text:
            break
        text = decoded
    return bool(_SECRET.search(unicodedata.normalize("NFKC", text)))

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





class LessonPromotionScheduler:
    __slots__ = ("_LessonPromotionScheduler__promotions",
                 "_LessonPromotionScheduler__visibility")

    def __init__(self):
        self.__promotions: dict[str, dict] = {}
        self.__visibility: dict[str, tuple[str, ...]] = {}

    def sweep(self, candidates):
        if type(candidates) not in (list, tuple) or len(candidates) > 10000:
            raise ValueError("candidates invalid")
        for candidate in candidates:
            if type(candidate) is not dict or self._clean(candidate.get("lesson_id")) is None:
                raise ValueError("candidate invalid")
        return [self._consider(c) for c in candidates]

    @staticmethod
    def _clean(value):
        if type(value) is not str:
            return None
        if value != value.strip():
            return None
        if unicodedata.normalize("NFKC", value) != value:
            return None
        cleaned = value
        # Identity/scope/reader/source are ASCII-only: homoglyph and
        # combining-mark shadows are refused, never echoed. Long
        # token-like values are refused too.
        if not cleaned or len(cleaned) > 128 or not cleaned.isascii() or _credential_shaped(cleaned) or _screen_shaped(cleaned) or any(
                unicodedata.category(ch)[0] in "CM" for ch in cleaned):
            return None
        if re.search(r"[A-Za-z0-9_\-]{32,}", cleaned):
            return None
        if not any(unicodedata.category(ch)[0] in "LN" for ch in cleaned):
            return None
        try:
            cleaned.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return cleaned

    @classmethod
    def _clean_list(cls, values):
        if type(values) not in (list, tuple) or len(values) > 1000:
            return None
        result = []
        for item in values:
            cleaned = cls._clean(item)
            if cleaned is None:
                return None
            if re.sub(r"[-_.]+", "-", cleaned.casefold()) not in [re.sub(r"[-_.]+", "-", x.casefold()) for x in result]:
                result.append(cleaned)
        return result

    def _consider(self, candidate):
        if type(candidate) is not dict:
            raise ValueError("candidate must be a mapping")
        lesson_id = self._clean(candidate.get("lesson_id"))
        if lesson_id is None:
            raise ValueError("lesson_id must be non-empty")
        raw_sources = self._clean_list(candidate.get("source_ids"))
        source_ids = raw_sources or []
        eligible = candidate.get("eligible") is True
        supported = bool(source_ids) and candidate.get("supported") is True
        scope = self._clean(candidate.get("intended_scope"))
        raw_readers = self._clean_list(candidate.get("allowed_readers"))
        readers = tuple(raw_readers or ())
        raw_text = candidate.get("text")
        text = raw_text if type(raw_text) is str and raw_text.strip() and raw_text == raw_text.strip() and len(raw_text) <= 100000 else None
        if text is not None:
            try:
                text.encode("utf-8")
            except UnicodeEncodeError:
                text = None
            if text is not None and (unicodedata.normalize("NFKC", text) != text or _credential_shaped(text) or any(_screen_shaped(tok) for tok in re.split(r"[^A-Za-z0-9_.-]+", text) if tok) or any(
                    unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                    for ch in text)):
                text = None
        key = re.sub(r"[-_.]+", "-", lesson_id.casefold())
        prior = self.__promotions.get(key)
        if prior is not None:
            replay = copy.deepcopy(prior)
            replay["replayed"] = True
            replay["conflict"] = not (
                eligible and supported and scope == prior["intended_scope"]
                and readers == tuple(prior["allowed_readers"])
                and source_ids == prior["source_ids"] and text == prior["text"])
            return replay
        broad_scope = scope is not None and (
            scope.casefold() in ("universal", "public", "all", "everyone", "*")
            or scope.casefold().startswith("universal/"))
        broadens = broad_scope or any(
            r.casefold() in ("everyone", "*", "all", "public", "anyone")
            or r.casefold().startswith("everyone/")
            or r.casefold().endswith("/*") for r in readers)
        if not (eligible and supported and scope and readers and text) or broadens:
            invalid = []
            if raw_sources is None: invalid.append("source_ids")
            if raw_readers is None: invalid.append("allowed_readers")
            if scope is None: invalid.append("intended_scope")
            return {"lesson_id": lesson_id, "status": "not_promoted",
                    "reason": "invalid_fields" if invalid else "ineligible_or_unsupported",
                    "invalid_fields": invalid,
                    "source_ids": list(source_ids), "intended_scope": scope,
                    "allowed_readers": list(readers),
                    "visibility_broadened": False, "replayed": False}
        receipt = {"lesson_id": lesson_id, "status": "promoted",
                   "reason": "eligible_and_supported",
                   "source_ids": list(source_ids), "intended_scope": scope,
                   "allowed_readers": list(readers), "text": text,
                   "visibility_broadened": False, "replayed": False,
                   "conflict": False}
        self.__promotions[key] = copy.deepcopy(receipt)
        self.__visibility[key] = readers
        return copy.deepcopy(receipt)

    def allowed_readers(self, lesson_id):
        cleaned = self._clean(lesson_id)
        return self.__visibility.get(re.sub(r"[-_.]+", "-", cleaned.casefold()), ()) if cleaned else ()

    def snapshot(self):
        return {"promotions": copy.deepcopy(list(self.__promotions.values())),
                "promotion_count": len(self.__promotions)}
