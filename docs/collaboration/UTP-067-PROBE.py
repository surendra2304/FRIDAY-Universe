"""UTP-067 probe: eligible-only lesson promotion. Run from Memora/."""
import os, sys
sys.path.insert(0, ".")
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))
try:
    from memora_upgrade.lesson_promotion import LessonPromotionScheduler
except ImportError:
    LessonPromotionScheduler = None
check("lesson promotion scheduler API exists", LessonPromotionScheduler is not None)
if LessonPromotionScheduler:
    eligible = {"lesson_id": "lesson-1", "eligible": True, "supported": True,
                "source_ids": ["src-1", "src-2"], "intended_scope": "SHARED",
                "allowed_readers": ["agent-a", "agent-b"],
                "text": "Synthetic lesson text."}
    ineligible = {"lesson_id": "lesson-2", "eligible": False, "supported": False,
                  "source_ids": [], "intended_scope": "UNIVERSAL",
                  "allowed_readers": ["everyone"], "text": "Ambiguous sample."}
    sched = LessonPromotionScheduler()
    receipts = sched.sweep([eligible, ineligible])
    replay = sched.sweep([eligible])[0]
    print(sched.snapshot())
    check("exactly one eligible promotion",
          sum(r["status"] == "promoted" for r in receipts) == 1)
    check("lineage and intended scope preserved",
          receipts[0]["source_ids"] == ["src-1", "src-2"]
          and receipts[0]["intended_scope"] == "SHARED"
          and sched.allowed_readers("lesson-1") == ("agent-a", "agent-b"))
    check("ineligible neither promotes nor broadens visibility",
          receipts[1]["status"] == "not_promoted"
          and sched.allowed_readers("lesson-2") == ())
    check("replay retains single receipt, no fabricated text",
          replay["replayed"] is True
          and replay["text"] == "Synthetic lesson text."
          and sched.snapshot()["promotion_count"] == 1)
    seg = "a" * 31
    try:
        sched.sweep([dict(eligible, lesson_id=seg + "." + seg)])
        check("dot-split long token identity refused", False)
    except ValueError:
        check("dot-split long token identity refused", True)
    r = sched.sweep([dict(eligible, lesson_id="probe-broad",
                          intended_scope="public/sub")])[0]
    check("broadening scope never promotes",
          r["status"] == "not_promoted" and r["reason"] == "broadens_visibility")
    r = sched.sweep([dict(eligible, lesson_id="probe-inv",
                          eligible="yes", text="")])[0]
    check("invalid_fields names text and non-bool eligible",
          r["invalid_fields"] == ["text", "eligible"])
    snap = sched.snapshot()
    check("snapshot tamper-evident",
          sched.verify_snapshot(snap)
          and not sched.verify_snapshot(dict(snap, promotion_count=99)))
print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
sys.exit(0 if all(RESULTS) else 1)
