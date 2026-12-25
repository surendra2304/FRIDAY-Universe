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


@dataclass
class LessonPromotionScheduler:
    """Sweep candidate lessons; promote eligible, supported ones once."""

    _promotions: dict[str, dict] = field(default_factory=dict, init=False)
    _visibility: dict[str, tuple[str, ...]] = field(default_factory=dict, init=False)

    def sweep(self, candidates: list[dict]) -> list[dict]:
        """Run one automatic sweep; return one receipt per candidate."""
        return [self._consider(c) for c in candidates]

    @staticmethod
    def _clean(value):
        return value.strip() if isinstance(value, str) and value.strip() else None

    @classmethod
    def _clean_list(cls, values):
        if values is None or isinstance(values, (str, bytes)):
            return None
        try:
            items = list(values)
        except TypeError:
            return None
        result = []
        for item in items:
            cleaned = cls._clean(item)
            if cleaned is None:
                return None
            if cleaned not in result:
                result.append(cleaned)
        return result

    def _consider(self, candidate: dict) -> dict:
        if not isinstance(candidate, dict):
            raise ValueError("candidate must be a mapping")
        lesson_id = self._clean(candidate.get("lesson_id"))
        if lesson_id is None:
            raise ValueError("lesson_id must be non-empty")
        prior = self._promotions.get(lesson_id)
        if prior is not None:
            replay = dict(prior)
            replay["replayed"] = True
            return replay

        source_ids = self._clean_list(candidate.get("source_ids")) or []
        eligible = candidate.get("eligible") is True
        supported = bool(source_ids) and candidate.get("supported") is True
        scope = self._clean(candidate.get("intended_scope"))
        readers = tuple(self._clean_list(candidate.get("allowed_readers")) or ())
        text = self._clean(candidate.get("text"))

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
        return dict(receipt)

    def allowed_readers(self, lesson_id: str) -> tuple[str, ...]:
        """Readers for a promoted lesson; empty if never promoted."""
        cleaned = self._clean(lesson_id)
        return self._visibility.get(cleaned, ()) if cleaned else ()

    def snapshot(self) -> dict:
        return {
            "promotions": [dict(r) for r in self._promotions.values()],
            "promotion_count": len(self._promotions),
        }
