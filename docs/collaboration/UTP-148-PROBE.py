"""UTP-148 probe: versioned procedural lesson scope. Run from Memora/."""
import sys

sys.path.insert(0, ".")
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name
          + (f" :: {detail}" if detail else ""))


try:
    from memora.procedural_lessons import ProceduralLessonRegistry
except ImportError:
    ProceduralLessonRegistry = None
check("procedural lesson API exists", ProceduralLessonRegistry is not None)


def lesson(**overrides):
    record = {"lesson_id": "lesson-deploy", "version": 3,
              "task": "deploy-check", "approved_scopes": ["forge"],
              "text": "Verify before deploying."}
    record.update(overrides)
    return record


if ProceduralLessonRegistry:
    registry = ProceduralLessonRegistry([
        lesson(),
        lesson(lesson_id="lesson-other", version=1, task="other-task",
               text="Unrelated."),
    ])
    allowed = registry.retrieve(task="deploy-check", scope="forge")
    print(allowed)
    check("approved scope allowed with citation, no action",
          allowed["status"] == "allowed"
          and allowed["citation"] == "lesson-deploy v3"
          and "lesson-deploy v3" in allowed["draft"]
          and allowed["action"] is None)
    denied = registry.retrieve(task="deploy-check", scope="external")
    check("out-of-scope denied, no leak",
          denied["status"] == "denied" and denied["lesson"] is None
          and denied["citation"] is None)
    unrelated = registry.retrieve(task="no-such-task", scope="forge")
    check("unrelated task not_found, no fabrication",
          unrelated["status"] == "not_found"
          and unrelated["lesson"] is None)

    # Blank identity/version/scope refused, never cited as " v".
    for record in (lesson(lesson_id="", version="",
                          approved_scopes=[""]),
                   lesson(task="", approved_scopes=[""]),
                   lesson(version=True), lesson(version=-1),
                   lesson(version=float("nan"))):
        try:
            ProceduralLessonRegistry([record])
            refused = False
        except ValueError:
            refused = True
        check("invalid lesson refused typed", refused)

    # Scan-on: denied first lesson does not block approved later one;
    # highest approved version wins.
    scanned = ProceduralLessonRegistry([
        lesson(lesson_id="blocked", version=99,
               approved_scopes=["external"], text="Blocked."),
        lesson(lesson_id="old", version=1, text="Old."),
        lesson(lesson_id="new", version=99, text="New."),
    ]).retrieve(task="deploy-check", scope="forge")
    check("scan-on, highest approved version wins",
          scanned["citation"] == "new v99")

    # Malformed lessons: typed ValueError, no raw KeyError/TypeError.
    missing = lesson()
    del missing["text"]
    for lessons in ([missing], ["x"], [None]):
        try:
            ProceduralLessonRegistry(lessons)
            refused = False
        except ValueError:
            refused = True
        check("malformed lesson typed refusal", refused)

    # Caller-owned scopes list is copied, not aliased.
    scopes = ["external"]
    aliased = ProceduralLessonRegistry([lesson(approved_scopes=scopes)])
    scopes.append("forge")
    check("appending scope after construction grants nothing",
          aliased.retrieve(task="deploy-check",
                           scope="forge")["status"] == "denied")

    # Surrogate citation refused at construction.
    try:
        ProceduralLessonRegistry([lesson(lesson_id="bad\ud800")])
        refused = False
    except ValueError:
        refused = True
    check("lone-surrogate lesson id refused", refused)
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
