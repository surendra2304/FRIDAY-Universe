"""Automatic lesson promotion, eligible and supported only (UTP-067)."""
from __future__ import annotations
import copy, re, unicodedata
from dataclasses import dataclass, field

_CREDENTIAL_TOKENS=frozenset("secret token password passwd pwd credential credentials mnemonic passphrase passcode seed seedphrase recoveryphrase privatekey masterkey passkey accesskey authkey signingkey apikey otp pin auth session cookie private recovery signing master keypair refreshtoken key bearer jwt".split())
_LEET=str.maketrans({"0":"o","1":"i","3":"e","4":"a","5":"s","7":"t","@":"a","$":"s"})
def _credential_shaped(value):
    lowered=value.lower()
    if "sk_live_" in lowered or "eyj" in lowered or ("://" in lowered and "@" in lowered):
        return True
    if re.search(r"[^\s/:@]+:[^\s/@]+@", value):
        return True
    tokens=re.findall(r"[a-z0-9@$]+", lowered)
    decoded=[t.translate(_LEET) for t in tokens]
    roots=_CREDENTIAL_TOKENS
    for raw,d in zip(tokens,decoded):
        core=d.rstrip("0123456789")
        if raw.rstrip("0123456789") in roots:
            return True
        if d in roots or core in roots or (core.endswith("s") and core[:-1] in roots):
            return True
        if any(core==pre+root for pre in ("my","your","the") for root in roots):
            return True
        if any(core.startswith(root) and core[len(root):] in ("value","values","key","keys","code","phrase","token","secret","password") for root in roots):
            return True
    pairs={"".join(decoded[i:i+2]) for i in range(len(decoded)-1)}
    return bool(pairs & {"apikey","privatekey","masterkey","accesskey","authkey","signingkey","seedphrase","recoveryphrase","refreshtoken"})

@dataclass
class LessonPromotionScheduler:
    _promotions: dict[str, dict] = field(default_factory=dict, init=False)
    _visibility: dict[str, tuple[str, ...]] = field(default_factory=dict, init=False)

    def sweep(self, candidates):
        if type(candidates) not in (list, tuple) or len(candidates) > 100:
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
        if not cleaned or len(cleaned) > 128 or _credential_shaped(cleaned) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", cleaned) or any(
                unicodedata.category(ch).startswith("C") for ch in cleaned):
            return None
        try:
            cleaned.encode("utf-8")
        except UnicodeEncodeError:
            return None
        return cleaned

    @classmethod
    def _clean_list(cls, values):
        if type(values) not in (list, tuple) or len(values) > 100:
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
        text = raw_text if type(raw_text) is str and raw_text.strip() and raw_text == raw_text.strip() and len(raw_text) <= 10000 else None
        if text is not None:
            try:
                text.encode("utf-8")
            except UnicodeEncodeError:
                text = None
            if text is not None and (unicodedata.normalize("NFKC", text) != text or _credential_shaped(text) or any(
                    unicodedata.category(ch).startswith("C") and ch not in "\n\t"
                    for ch in text)):
                text = None
        if any(existing != lesson_id and existing.casefold() == lesson_id.casefold() for existing in self._promotions):
            return {"lesson_id": lesson_id, "status": "not_promoted",
                    "reason": "case_shadow_lesson_id",
                    "source_ids": [], "intended_scope": None,
                    "allowed_readers": [], "visibility_broadened": False,
                    "replayed": False}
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
