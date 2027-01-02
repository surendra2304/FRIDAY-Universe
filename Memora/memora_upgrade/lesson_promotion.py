"""Automatic lesson promotion, eligible and supported only (UTP-067).

Isolated synthetic-fixture scheduler: it never touches the owner's
real memory. A lesson is promoted exactly once, only when its
eligibility evidence is complete (supported source ids, eligible
flag, intended scope, allowed readers, verbatim text). Ambiguous,
malformed or disallowed samples neither promote nor broaden
visibility, and always return a full-shape typed receipt instead of
raising. Replay with the same lesson id returns the same single
promotion receipt, flagging conflicting replays; lesson text is
carried verbatim from the source, never fabricated.
"""
from __future__ import annotations

import copy
import re
import unicodedata
from dataclasses import dataclass, field

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Ѕ": "s", "І": "i", "Ј": "j", "Ѐ": "e", "Ѝ": "i", "ѕ": "s", "ꜱ": "s", "ᴇ": "e", "ᴄ": "c", "ʀ": "r", "ᴛ": "t", "ᴀ": "a", "ᴏ": "o", "ᴋ": "k", "ᴘ": "p", "ʏ": "y", "ᴜ": "u", "ʜ": "h", "ᴠ": "v", "ᴡ": "w", "Ꮪ": "s", "Ꭼ": "e", "Ꮯ": "c", "Ꭱ": "r", "Ꭲ": "t", "Ꭺ": "a", "Ꭴ": "u", "Ꮒ": "h", "υ": "u", "ω": "w", "ս": "u", "օ": "o", "ա": "a", "ե": "e", "ո": "n", "հ": "h", "տ": "t"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive", "passphrase", "passcode")


def _credential_shaped(value: str, identity: bool = False) -> bool:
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
    if identity:
        # Userinfo / bare colon credential identities (admin:hunter2,
        # https://user:pass@host/x, spaced/percent/fullwidth variants
        # already decoded/NFKC-folded above) must never promote/echo.
        probe = decoded.strip()
        if re.search(r"[^\s/@:]+:[^\s/@]+@", probe):
            return True
        if re.fullmatch(r"[^\s:/@]+\s*:\s*[^\s:/@]+", probe):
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



_MAX_CANDIDATES = 10000
_MAX_ID_CHARS = 512
_MAX_LIST_ITEMS = 1000
_MAX_TEXT_CHARS = 100000


def _receipt(lesson_id, status, reason, source_ids=(), scope=None,
             readers=(), text=None, replayed=False, conflict=False):
    receipt = {"lesson_id": lesson_id, "status": status, "reason": reason,
               "source_ids": list(source_ids), "intended_scope": scope,
               "allowed_readers": list(readers),
               "visibility_broadened": False, "replayed": replayed,
               "conflict": conflict}
    if text is not None:
        receipt["text"] = text
    return receipt


@dataclass(slots=True)
class LessonPromotionScheduler:
    """Sweep candidate lessons; promote eligible, supported ones once."""

    __promotions: dict[str, dict] = field(default_factory=dict, init=False)
    __visibility: dict[str, tuple[str, ...]] = field(default_factory=dict, init=False)

    def sweep(self, candidates) -> list[dict]:
        """Run one automatic sweep; return one receipt per candidate.

        Only an exact list/tuple is a sweep; anything else (bare
        string, mapping, generator, hostile iterable) is one
        malformed candidate, never iterated or char-split.
        """
        if type(candidates) not in (list, tuple) or len(candidates) > _MAX_CANDIDATES:
            return [_receipt(None, "not_promoted", "malformed_candidates")]
        return [self._consider(c) for c in candidates]

    @staticmethod
    def _clean(value, canonical=True):
        """Clean an identity/scope string, or None if unusable.

        Exact str only (hostile subclasses rejected), NFKC-normalised
        and stripped, bounded, no secret/control/surrogate content.
        """
        if type(value) is not str or len(value) > _MAX_ID_CHARS * 4:
            return None
        cleaned = unicodedata.normalize("NFKC", value).strip()
        if not cleaned or len(cleaned) > _MAX_ID_CHARS or _credential_shaped(cleaned, identity=True) or not any(unicodedata.category(ch).startswith(("L", "N")) for ch in cleaned) or any(
                unicodedata.category(ch).startswith("C") for ch in cleaned):
            return None
        try:
            cleaned.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return re.sub(r"[-_.]+", "-", cleaned.casefold()) if canonical else cleaned

    @classmethod
    def _clean_list(cls, values):
        """Clean a lineage/reader list, or None if malformed.

        Bare strings/dicts are rejected (never char-split or read by
        keys); padded duplicates collapse to one entry.
        """
        if type(values) not in (list, tuple) or len(values) > _MAX_LIST_ITEMS:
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
    def _clean_text(value):
        if type(value) is not str or not value.strip() or len(value) > _MAX_TEXT_CHARS:
            return None
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return None
        if _credential_shaped(value) or any(
                unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                for ch in value):
            return None
        return value

    def _consider(self, candidate) -> dict:
        if type(candidate) is not dict:
            return _receipt(None, "not_promoted", "malformed_candidate")
        try:
            candidate = dict(candidate.items())
        except Exception:
            return _receipt(None, "not_promoted", "malformed_candidate")
        lesson_id = self._clean(candidate.get("lesson_id"))
        if lesson_id is None:
            return _receipt(None, "not_promoted", "invalid_lesson_id")
        source_ids = self._clean_list(candidate.get("source_ids")) or []
        eligible = candidate.get("eligible") is True
        supported = bool(source_ids) and candidate.get("supported") is True
        scope = self._clean(candidate.get("intended_scope"), canonical=False)
        readers = tuple(self._clean_list(candidate.get("allowed_readers")) or ())
        text = self._clean_text(candidate.get("text"))
        prior = self.__promotions.get(lesson_id)
        if prior is not None:
            replay = copy.deepcopy(prior)
            replay["replayed"] = True
            replay["conflict"] = not (
                eligible and supported and scope == prior["intended_scope"]
                and readers == tuple(prior["allowed_readers"])
                and source_ids == prior["source_ids"] and text == prior["text"])
            return replay
        if not (eligible and supported and scope and readers and text):
            return _receipt(lesson_id, "not_promoted",
                            "ineligible_or_unsupported", source_ids, scope, readers)
        receipt = _receipt(lesson_id, "promoted", "eligible_and_supported",
                           source_ids, scope, readers, text=text)
        self.__promotions[lesson_id] = copy.deepcopy(receipt)
        self.__visibility[lesson_id] = readers
        return copy.deepcopy(receipt)

    def allowed_readers(self, lesson_id) -> tuple[str, ...]:
        """Readers for a promoted lesson; empty if never promoted.

        The lookup id is cleaned the same way as at promotion, so a
        padded id finds its readers instead of silently missing.
        """
        cleaned = self._clean(lesson_id)
        return self.__visibility.get(cleaned, ()) if cleaned else ()

    def snapshot(self) -> dict:
        return {"promotions": copy.deepcopy(list(self.__promotions.values())),
                "promotion_count": len(self.__promotions)}
