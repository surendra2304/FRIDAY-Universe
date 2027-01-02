"""UTP-148: versioned procedural lesson within approved scope."""

from memora.procedural_lessons import ProceduralLessonRegistry

REGISTRY = ProceduralLessonRegistry([
    {"lesson_id": "lesson-deploy", "version": 3, "task": "deploy-check",
     "approved_scopes": ["forge"], "text": "Verify before deploying."},
    {"lesson_id": "lesson-other", "version": 1, "task": "other-task",
     "approved_scopes": ["forge"], "text": "Unrelated."},
])


def test_allowed_cites_versioned_lesson_no_action():
    result = REGISTRY.retrieve(task="deploy-check", scope="forge")
    assert result["status"] == "allowed"
    assert result["citation"] == "lesson-deploy v3"
    assert "lesson-deploy v3" in result["draft"]
    assert result["action"] is None


def test_unrelated_and_out_of_scope_do_not_leak():
    unrelated = REGISTRY.retrieve(task="no-such-task", scope="forge")
    assert unrelated["status"] == "not_found"
    assert unrelated["lesson"] is None
    denied = REGISTRY.retrieve(task="deploy-check", scope="external")
    assert denied["status"] == "denied"
    assert denied["lesson"] is None
    assert denied["citation"] is None
    assert denied["action"] is None


def test_m16_out_of_scope_never_leaks():
    result = REGISTRY.retrieve(task="deploy-check", scope="external")
    assert result["status"] == "denied" and result["lesson"] is None
