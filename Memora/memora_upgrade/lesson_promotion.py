"""Automatic lesson promotion, eligible and supported only (UTP-067).

Dispositions: lesson identity is case-insensitive (case-shadow ids are the
same lesson, replay/conflict rules apply). A scope or reader naming a
broad audience in any path segment (universal/public/all/everyone/anyone),
or containing a ``*`` wildcard anywhere, would broaden visibility and is
never promoted. Padded, combining-mark, fullwidth/NFKC-variant,
homoglyph-credential, long token-like (including dot/slash-split), or
credential-shaped identity/scope/reader/source/text values are refused,
never echoed. In-process state is sealed with a per-instance HMAC:
assigning the name-mangled promotion/visibility slots, or altering a
snapshot, is detected (tamper-evident, not a defence against code that
rewrites every slot including the key -- same-process code is trusted).
"""
from __future__ import annotations
import copy, hashlib, hmac, json, re, secrets, unicodedata

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|pwd|auth|key|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{12,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.|-----BEGIN")

_LOOKALIKES = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
    "\u043c": "m", "\u043d": "h", "\u0442": "t", "\u0432": "b",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X",
    "\u03b1": "a", "\u03bf": "o", "\u03b5": "e", "\u03c1": "p",
    "\u03c4": "t", "\u03bd": "v", "\u03ba": "k", "\u03b9": "i",
    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0397": "H",
    "\u0399": "I", "\u039a": "K", "\u039c": "M", "\u039d": "N",
    "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a7": "X",
    "\u0396": "Z", "\u2010": "-", "\u2011": "-", "\u2212": "-",
})

_BROAD_SEGMENTS = {"universal", "public", "all", "everyone", "anyone", "*"}
_TOKEN_CHARS = re.compile(r"[A-Za-z0-9_./:+\-]+$")


def _fold(value):
    decomposed = unicodedata.normalize("NFKD", value.translate(_LOOKALIKES))
    return "".join(ch for ch in decomposed
                   if not unicodedata.category(ch).startswith("M"))


def _credential_shaped(value):
    from urllib.parse import unquote
    text = value
    for _ in range(3):
        decoded = unquote(text)
        if decoded == text:
            break
        text = decoded
    if _SECRET.search(unicodedata.normalize("NFKC", text)) \
            or _SECRET.search(_fold(text)):
        return True
    # Separator-obfuscated credential words: s.e.c.r.e.t-1,
    # s_e_c_r_e_t-1, s/e/c/r/e/t-1 and text s.e.c.r.e.t=<value>.
    # Compact alphanumerics (keeping "=" / ":") so the marker is
    # visible; benign secretary/tokenizer do not match because the
    # marker must be the whole compact identity (plus digits) or an
    # assignment marker.
    compact = re.sub(r"[^A-Za-z0-9:=]", "", _fold(text).casefold())
    if re.fullmatch(
            r"(?:secret|token|password|passwd|pwd|auth|key|apikey|"
            r"bearer|credential|credentials|privatekey|accesstoken|"
            r"authtoken|clientsecret)\d*", compact):
        return True
    _skel = compact.replace("secretary", "x").replace("tokenizer", "x")
    if re.match(r"(?:akia|aiza|sk|xox[baprs])[a-z0-9]", _skel):
        return True
    if any(m in _skel for m in ("secret", "token", "password", "credential",
            "authkey", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey")):
        return True
    return bool(re.search(
        r"(?:secret|token|password|passwd|pwd|auth|key|apikey|"
        r"bearer|credential|credentials|privatekey|accesstoken|"
        r"authtoken|clientsecret)[:=]\S", compact))


def _token_like(value):
    """Long token-like value, including segments split by '.'/'/' etc."""
    if not _TOKEN_CHARS.fullmatch(value):
        return False
    return len(re.sub(r"[^A-Za-z0-9]", "", value)) >= 32


def _broadens(value):
    folded = value.casefold()
    if "*" in folded:
        return True
    # Any punctuation is a segment boundary: public?, everyone;,
    # all, and (public) all name a broad audience.  Segment
    # lookalikes (publications, allie) still promote.
    segments = [s for s in re.split(r"[^a-z0-9]+", folded) if s]
    return any(s in _BROAD_SEGMENTS for s in segments)


class LessonPromotionScheduler:
    __slots__ = ("_LessonPromotionScheduler__promotions",
                 "_LessonPromotionScheduler__visibility",
                 "_LessonPromotionScheduler__key",
                 "_LessonPromotionScheduler__digest")

    def __init__(self):
        self.__promotions: dict[str, dict] = {}
        self.__visibility: dict[str, tuple[str, ...]] = {}
        self.__key = secrets.token_bytes(32)
        self.__digest = self._seal()

    def _canonical(self, promotions, visibility):
        return json.dumps(
            {"promotions": promotions,
             "visibility": {k: list(v) for k, v in visibility.items()}},
            sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")

    def _seal(self):
        return hmac.new(
            self.__key,
            self._canonical(list(self.__promotions.values()),
                            self.__visibility),
            hashlib.sha256).hexdigest()

    def _verify(self):
        try:
            current = self._seal()
        except Exception:
            raise RuntimeError("lesson promotion state tampered") from None
        if not hmac.compare_digest(current, self.__digest):
            raise RuntimeError("lesson promotion state tampered")

    def verify_snapshot(self, snap):
        """True only if snap is an unaltered snapshot from this scheduler."""
        if type(snap) is not dict:
            return False
        promotions = snap.get("promotions")
        visibility = snap.get("visibility")
        if type(promotions) is not list or type(visibility) is not dict:
            return False
        if snap.get("promotion_count") != len(promotions):
            return False
        try:
            digest = hmac.new(
                self.__key, self._canonical(promotions, visibility),
                hashlib.sha256).hexdigest()
        except Exception:
            return False
        return hmac.compare_digest(digest, str(snap.get("state_digest", "")))

    def sweep(self, candidates):
        self._verify()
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
        if not cleaned or len(cleaned) > 128 or not cleaned.isascii() or _credential_shaped(cleaned) or any(
                unicodedata.category(ch)[0] in "CM" for ch in cleaned):
            return None
        if _token_like(cleaned):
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
            if cleaned not in result:
                result.append(cleaned)
        return result

    @staticmethod
    def _clean_text(raw_text):
        if type(raw_text) is not str or not raw_text.strip() \
                or raw_text != raw_text.strip() or len(raw_text) > 100000:
            return None
        try:
            raw_text.encode("utf-8")
        except UnicodeEncodeError:
            return None
        if unicodedata.normalize("NFKC", raw_text) != raw_text \
                or _credential_shaped(raw_text) \
                or any(unicodedata.category(ch)[0] in "CM"
                       and ch not in "\n\t" for ch in raw_text):
            return None
        for word in raw_text.split():
            if _token_like(word.strip(".,;:!?()[]{}\"'")):
                return None
        if not any(unicodedata.category(ch)[0] in "LN" for ch in raw_text):
            return None
        return raw_text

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
        text = self._clean_text(candidate.get("text"))
        key = lesson_id.casefold()
        prior = self.__promotions.get(key)
        if prior is not None:
            replay = copy.deepcopy(prior)
            replay["replayed"] = True
            replay["conflict"] = not (
                eligible and supported and scope == prior["intended_scope"]
                and readers == tuple(prior["allowed_readers"])
                and source_ids == prior["source_ids"] and text == prior["text"])
            return replay
        broadens = (scope is not None and _broadens(scope)) or any(
            _broadens(r) for r in readers)
        if not (eligible and supported and scope and readers and text) or broadens:
            invalid = []
            if raw_sources is None: invalid.append("source_ids")
            if scope is None: invalid.append("intended_scope")
            if raw_readers is None: invalid.append("allowed_readers")
            if text is None: invalid.append("text")
            if type(candidate.get("eligible")) is not bool:
                invalid.append("eligible")
            if type(candidate.get("supported")) is not bool:
                invalid.append("supported")
            reason = ("invalid_fields" if invalid else
                      "broadens_visibility" if broadens else
                      "ineligible_or_unsupported")
            return {"lesson_id": lesson_id, "status": "not_promoted",
                    "reason": reason,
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
        self.__digest = self._seal()
        return copy.deepcopy(receipt)

    def allowed_readers(self, lesson_id):
        self._verify()
        cleaned = self._clean(lesson_id)
        return self.__visibility.get(cleaned.casefold(), ()) if cleaned else ()

    def snapshot(self):
        self._verify()
        return {"promotions": copy.deepcopy(list(self.__promotions.values())),
                "visibility": {k: list(v)
                               for k, v in self.__visibility.items()},
                "promotion_count": len(self.__promotions),
                "state_digest": self.__digest,
                "tamper_evident": True}
