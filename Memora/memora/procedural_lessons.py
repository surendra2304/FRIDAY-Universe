"""UTP-148: one versioned procedural lesson within approved scope.

Retrieval succeeds only when the task matches and the requester's
scope is approved for that lesson; the allowed result carries a
citation for a local draft. Unrelated or out-of-scope requests get
no lesson text (no leak, no fabrication), and retrieval never infers
an action.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping


class ProceduralLessonRegistry:
    def __init__(self, lessons: Iterable[Mapping[str, Any]]) -> None:
        self._lessons = [dict(lesson) for lesson in lessons]

    def retrieve(self, *, task: str, scope: str) -> dict[str, Any]:
        for lesson in self._lessons:
            if lesson.get("task") != task:
                continue
            scopes=lesson.get("approved_scopes")
            if not isinstance(scopes,(list,tuple,set)) or scope not in scopes:
                return {"status": "denied", "lesson": None,
                        "citation": None, "action": None}
            citation = (f"{lesson['lesson_id']} v{lesson['version']}")
            return {
                "status": "allowed",
                "lesson": {"lesson_id": lesson["lesson_id"],
                           "version": lesson["version"],
                           "text": lesson["text"]},
                "citation": citation,
                "draft": f"[{citation}] {lesson['text']}",
                "action": None,
            }
        return {"status": "not_found", "lesson": None,
                "citation": None, "action": None}
