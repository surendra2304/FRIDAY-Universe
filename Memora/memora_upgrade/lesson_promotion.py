"""Automatic lesson promotion, eligible and supported only (UTP-067).

Dispositions: lesson identity is case-insensitive (case-shadow ids are the
same lesson, replay/conflict rules apply). UNIVERSAL scope or an
everyone/* reader would broaden visibility and is never promoted.
Padded, combining-marks-only, fullwidth/NFKC-variant, or credential-shaped
identity/scope/reader/source/text values are refused, never echoed.
"""
from __future__ import annotations
import copy, re, unicodedata

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{12,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.|-----BEGIN")

def _credential_shaped(value):
    from urllib.parse import unquote
    text = value
    for _ in range(3):
        decoded = unquote(text)
        if decoded == text:
            break
        text = decoded
    return bool(_SECRET.search(unicodedata.normalize("NFKC", text)))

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
        if not cleaned or len(cleaned) > 512 or _credential_shaped(cleaned) or any(
                unicodedata.category(ch).startswith("C") for ch in cleaned):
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

    def _consider(self, candidate):
        if type(candidate) is not dict:
            raise ValueError("candidate must be a mapping")
        lesson_id = self._clean(candidate.get("lesson_id"))
        if lesson_id is None:
            raise ValueError("lesson_id must be non-empty")
        source_ids = self._clean_list(candidate.get("source_ids")) or []
        eligible = candidate.get("eligible") is True
        supported = bool(source_ids) and candidate.get("supported") is True
        scope = self._clean(candidate.get("intended_scope"))
        readers = tuple(self._clean_list(candidate.get("allowed_readers")) or ())
        raw_text = candidate.get("text")
        text = raw_text if type(raw_text) is str and raw_text.strip() and raw_text == raw_text.strip() and len(raw_text) <= 100000 else None
        if text is not None:
            try:
                text.encode("utf-8")
            except UnicodeEncodeError:
                text = None
            if text is not None and (unicodedata.normalize("NFKC", text) != text or _credential_shaped(text) or any(
                    unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                    for ch in text)):
                text = None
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
        broadens = (scope is not None and scope.casefold() == "universal") or any(
            r.casefold() in ("everyone", "*")
            or r.casefold().startswith("everyone/") for r in readers)
        if not (eligible and supported and scope and readers and text) or broadens:
            return {"lesson_id": lesson_id, "status": "not_promoted",
                    "reason": "ineligible_or_unsupported",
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
        return self.__visibility.get(cleaned.casefold(), ()) if cleaned else ()

    def snapshot(self):
        return {"promotions": copy.deepcopy(list(self.__promotions.values())),
                "promotion_count": len(self.__promotions)}
