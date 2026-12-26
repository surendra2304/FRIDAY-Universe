"""UTP-148: versioned procedural lesson within approved scope."""

import pytest

from memora.procedural_lessons import ProceduralLessonRegistry


def lesson(**overrides):
    record = {"lesson_id": "lesson-deploy", "version": 3,
              "task": "deploy-check", "approved_scopes": ["forge"],
              "text": "Verify before deploying."}
    record.update(overrides)
    return record


REGISTRY = ProceduralLessonRegistry([
    lesson(),
    lesson(lesson_id="lesson-other", version=1, task="other-task",
           text="Unrelated."),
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


def test_identity_version_and_scope_are_validated():
    bad_lessons = [
        lesson(lesson_id=""), lesson(lesson_id="  "),
        lesson(task=""), lesson(approved_scopes=[""]),
        lesson(approved_scopes=[]), lesson(task=None),
        lesson(task=1), lesson(approved_scopes=[1]),
        lesson(version=True), lesson(version=1.0),
        lesson(version="3"), lesson(version=None),
        lesson(version=0), lesson(version=-1),
        lesson(version=10 ** 400), lesson(version=float("nan")),
        lesson(text=""), lesson(text=None), lesson(text=["x"]),
    ]
    for record in bad_lessons:
        with pytest.raises(ValueError):
            ProceduralLessonRegistry([record])
    # bool task/scope must not match int 1, blank request refused.
    for kwargs in ({"task": True, "scope": "forge"},
                   {"task": "deploy-check", "scope": True},
                   {"task": "", "scope": "forge"},
                   {"task": "deploy-check", "scope": ""},
                   {"task": None, "scope": "forge"},
                   {"task": "deploy-check", "scope": ["forge"]}):
        with pytest.raises(ValueError):
            REGISTRY.retrieve(**kwargs)


def test_scan_on_and_highest_version_wins():
    registry = ProceduralLessonRegistry([
        lesson(lesson_id="blocked", version=99,
               approved_scopes=["external"], text="Blocked."),
        lesson(lesson_id="old", version=1, text="Old."),
        lesson(lesson_id="new", version=99, text="New."),
        lesson(lesson_id="tie", version=99, text="Tie."),
    ])
    result = registry.retrieve(task="deploy-check", scope="forge")
    assert result["status"] == "allowed"
    assert result["citation"] == "new v99"
    assert result["lesson"]["text"] == "New."


def test_duplicate_version_is_refused():
    with pytest.raises(ValueError):
        ProceduralLessonRegistry([lesson(text="First."),
                                  lesson(text="Second.")])


def test_malformed_lessons_raise_typed_value_error():
    missing = lesson()
    del missing["lesson_id"]
    for lessons in ([missing], ["x"], [1], [None], "x", None, 1):
        with pytest.raises(ValueError):
            ProceduralLessonRegistry(lessons)
    # Bare-string / dict scopes never grant by substring or key.
    for scopes in ("forge", {"forge": False}):
        with pytest.raises(ValueError):
            ProceduralLessonRegistry([lesson(approved_scopes=scopes)])


def test_caller_containers_are_copied_not_aliased():
    scopes = ["external"]
    record = lesson(approved_scopes=scopes)
    registry = ProceduralLessonRegistry([record])
    scopes.append("forge")
    record["text"] = "Mutated."
    result = registry.retrieve(task="deploy-check", scope="forge")
    assert result["status"] == "denied"
    assert result["lesson"] is None


def test_surrogate_huge_and_credential_text_refused():
    for record in (lesson(lesson_id="bad\ud800"),
                   lesson(text="x\ud800"),
                   lesson(lesson_id="x" * 1000000),
                   lesson(text="x" * 100000),
                   lesson(lesson_id="api-key-1234567890abcdef"),
                   lesson(text="token=abcdefghijklmnop")):
        with pytest.raises(ValueError) as excinfo:
            ProceduralLessonRegistry([record])
        assert "1234567890abcdef" not in str(excinfo.value)
        assert "abcdefghijklmnop" not in str(excinfo.value)
    # Benign look-alikes still work.
    registry = ProceduralLessonRegistry([
        lesson(lesson_id="token-1", task="secretary-1",
               approved_scopes=["tokenizer-1"])])
    result = registry.retrieve(task="secretary-1", scope="tokenizer-1")
    assert result["citation"] == "token-1 v3"
    result["citation"].encode("utf-8")


def test_hostile_subclasses_refused_without_echo():
    class EvilStr(str):
        def strip(self, *args):
            raise RuntimeError("evil-secret")

    class EvilDict(dict):
        pass

    with pytest.raises(ValueError) as excinfo:
        ProceduralLessonRegistry([lesson(task=EvilStr("deploy-check"))])
    assert "evil-secret" not in str(excinfo.value)
    with pytest.raises(ValueError):
        ProceduralLessonRegistry([EvilDict(lesson())])
    with pytest.raises(ValueError):
        REGISTRY.retrieve(task=EvilStr("deploy-check"), scope="forge")


def test_padded_identities_canonicalised_case_sensitive():
    registry = ProceduralLessonRegistry([
        lesson(task=" deploy-check ", approved_scopes=[" forge "])])
    result = registry.retrieve(task="deploy-check", scope="forge")
    assert result["status"] == "allowed"
    denied = registry.retrieve(task="Deploy-Check", scope="forge")
    assert denied["status"] == "not_found"


def test_x12_credential_short_suffix_encoded_variants_refused():
    for bad in ("secret-abc", "auth-abcdefgh", "key-abcdefgh",
                "s.e.c.r.e.t-abcdefgh", "%73ecret-abcdefgh",
                "%2573ecret-abcdefgh"):
        with pytest.raises(ValueError) as excinfo:
            ProceduralLessonRegistry([lesson(lesson_id=bad)])
        assert bad not in str(excinfo.value)
        with pytest.raises(ValueError):
            ProceduralLessonRegistry([lesson(task=bad)])
    with pytest.raises(ValueError) as excinfo:
        ProceduralLessonRegistry([lesson(text="Use secret=abc here.")])
    assert "secret=abc" not in str(excinfo.value)
    registry = ProceduralLessonRegistry([
        lesson(lesson_id="token-1", task="secretary-1",
               approved_scopes=["tokenizer-1"])])
    result = registry.retrieve(task="secretary-1", scope="tokenizer-1")
    assert result["status"] == "allowed"
    assert result["citation"] == "token-1 v3"
