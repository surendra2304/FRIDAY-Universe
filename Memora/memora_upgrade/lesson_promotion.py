"""Automatic lesson promotion, eligible and supported only (UTP-067)."""
from __future__ import annotations
import copy, re, unicodedata
from dataclasses import dataclass, field

_SECRET = re.compile(r"(secret|token|password|api[_-]?key)", re.I)

@dataclass
class LessonPromotionScheduler:
    _promotions: dict[str, dict] = field(default_factory=dict, init=False)
    _visibility: dict[str, tuple[str, ...]] = field(default_factory=dict, init=False)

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
        if not cleaned or len(cleaned) > 512 or _SECRET.search(cleaned) or any(marker in cleaned.lower() for marker in ("sk_live_", "eyj")) or any(
                unicodedata.category(ch).startswith("C") for ch in cleaned):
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
            if text is not None and (unicodedata.normalize("NFKC", text) != text or _SECRET.search(text) or any(marker in text.lower() for marker in ("sk_live_", "eyj")) or any(
                    unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                    for ch in text)):
                text = None
        prior = self._promotions.get(lesson_id)
        if prior is not None:
            replay = copy.deepcopy(prior)
            replay["replayed"] = True
            replay["conflict"] = not (
                eligible and supported and scope == prior["intended_scope"]
                and readers == tuple(prior["allowed_readers"])
                and source_ids == prior["source_ids"] and text == prior["text"])
            return replay
        if not (eligible and supported and scope and readers and text):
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
        self._promotions[lesson_id] = copy.deepcopy(receipt)
        self._visibility[lesson_id] = readers
        return copy.deepcopy(receipt)

    def allowed_readers(self, lesson_id):
        cleaned = self._clean(lesson_id)
        return self._visibility.get(cleaned, ()) if cleaned else ()

    def snapshot(self):
        return {"promotions": copy.deepcopy(list(self._promotions.values())),
                "promotion_count": len(self._promotions)}
