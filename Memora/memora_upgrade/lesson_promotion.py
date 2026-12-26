"""Automatic lesson promotion, eligible and supported only (UTP-067).

Gap this closes: Memora has promotion paths, but no isolated
automatic sweep that promotes *only* lessons carrying disposable
eligibility evidence, preserves source-to-lesson lineage and intended
scope, and is replay-safe. A scheduling event or health signal alone
must never prove a valid promotion.

The scheduler here is deliberately isolated and synthetic-fixture
friendly: it never touches the owner's real memory. A lesson is
promoted exactly once, only when its eligibility evidence is
complete (supported source ids, eligible flag, intended scope and
allowed readers). Ambiguous or disallowed samples neither promote
nor broaden visibility. Replay with the same lesson id returns the
same single promotion receipt; lesson text is carried verbatim from
the source, never fabricated.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import copy, re, unicodedata

def _credential_shaped(v):
    if type(v) is not str: return False
    import urllib.parse
    skeleton = re.sub(r"[^a-z0-9]+", "", urllib.parse.unquote(unicodedata.normalize("NFKC", v)).casefold())
    if any(marker in skeleton for marker in ("sklive","sktest","ghp","gho","ghu","ghs","ghr","githubpat","apikey","password","passwd","accesstoken","authtoken","bearer","xoxb","xoxa","xoxp","xoxr","xoxs","eyj")): return True
    if skeleton in ("token","secret","key","auth","pwd"): return True
    return not any(unicodedata.category(ch).startswith(("L","N")) for ch in v)

def _encodable(v):
    if not isinstance(v,str): return False
    try:
        v.encode(); return True
    except UnicodeEncodeError:
        return False


@dataclass
class LessonPromotionScheduler:
    """Sweep candidate lessons; promote eligible, supported ones once."""

    _promotions: dict[str, dict] = field(default_factory=dict, init=False)
    _visibility: dict[str, tuple[str, ...]] = field(default_factory=dict, init=False)

    def sweep(self, candidates: list[dict]) -> list[dict]:
        """Run one automatic sweep; return one receipt per candidate."""
        if isinstance(candidates,(str,bytes,dict)) or candidates is None:
            return [{"lesson_id":None,"status":"not_promoted","reason":"invalid_candidate","source_ids":[],"intended_scope":None,"allowed_readers":[],"visibility_broadened":False,"replayed":False}]
        try:
            items=list(candidates)
        except TypeError:
            return [{"lesson_id":None,"status":"not_promoted","reason":"invalid_candidate","source_ids":[],"intended_scope":None,"allowed_readers":[],"visibility_broadened":False,"replayed":False}]
        out=[]
        for c in items:
            try: out.append(self._consider(c))
            except Exception: out.append({"lesson_id":None,"status":"not_promoted","reason":"invalid_candidate"})
        return out

    def _consider(self, candidate: dict) -> dict:
        if not isinstance(candidate, dict):
            return {
                "lesson_id": None,
                "status": "not_promoted",
                "reason": "invalid_candidate",
                "source_ids": [],
                "intended_scope": None,
                "allowed_readers": [],
                "visibility_broadened": False,
                "replayed": False,
            }
        lesson_id = candidate.get("lesson_id")
        if not isinstance(lesson_id, str) or not lesson_id.strip():
            return {"lesson_id": None, "status": "not_promoted", "reason": "invalid_candidate", "source_ids": [], "intended_scope": None, "allowed_readers": [], "visibility_broadened": False, "replayed": False}
        try:
            lesson_id.encode("utf-8")
        except UnicodeEncodeError:
            return {"lesson_id": None, "status": "not_promoted", "reason": "invalid_candidate", "source_ids": [], "intended_scope": None, "allowed_readers": [], "visibility_broadened": False, "replayed": False}
        lesson_id = lesson_id.strip()
        if _credential_shaped(lesson_id):
            return {"lesson_id": None, "status": "not_promoted", "reason": "invalid_candidate", "source_ids": [], "intended_scope": None, "allowed_readers": [], "visibility_broadened": False, "replayed": False}
        prior = self._promotions.get(lesson_id)
        if prior is not None:
            replay = copy.deepcopy(prior)
            replay["replayed"] = True
            return replay

        raw_source_ids = candidate.get("source_ids")
        raw_readers = candidate.get("allowed_readers")
        # Bare strings must not char-split into lineage/visibility.
        valid_lists = (
            isinstance(raw_source_ids, (list, tuple))
            and all(_encodable(x) and x.strip() for x in raw_source_ids)
            and isinstance(raw_readers, (list, tuple))
            and all(_encodable(x) and x.strip() for x in raw_readers)
        )
        source_ids = [x.strip() for x in raw_source_ids] if valid_lists else []
        eligible = candidate.get("eligible") is True
        supported = valid_lists and bool(source_ids) and candidate.get("supported") is True
        scope = candidate.get("intended_scope")
        scope = scope.strip() if _encodable(scope) and scope.strip() else None
        readers = tuple(x.strip() for x in raw_readers) if valid_lists else ()
        text = candidate.get("text")
        text = text.strip() if _encodable(text) and text.strip() and not _credential_shaped(text.strip()) else None

        if not (eligible and supported and scope and readers and text):
            receipt = {
                "lesson_id": lesson_id,
                "status": "not_promoted",
                "reason": "ineligible_or_unsupported",
                "source_ids": list(source_ids),
                "intended_scope": scope,
                "allowed_readers": list(readers),
                "visibility_broadened": False,
                "replayed": False,
            }
            return receipt

        receipt = {
            "lesson_id": lesson_id,
            "status": "promoted",
            "reason": "eligible_and_supported",
            "source_ids": list(source_ids),
            "intended_scope": scope,
            "allowed_readers": list(readers),
            "text": text,
            "visibility_broadened": False,
            "replayed": False,
        }
        self._promotions[lesson_id] = receipt
        self._visibility[lesson_id] = readers
        return copy.deepcopy(receipt)

    def allowed_readers(self, lesson_id: str) -> tuple[str, ...]:
        """Readers for a promoted lesson; empty if never promoted."""
        if not isinstance(lesson_id, str):
            return ()
        return self._visibility.get(lesson_id.strip(), ())

    def snapshot(self) -> dict:
        return {
            "promotions": [copy.deepcopy(r) for r in self._promotions.values()],
            "promotion_count": len(self._promotions),
        }
