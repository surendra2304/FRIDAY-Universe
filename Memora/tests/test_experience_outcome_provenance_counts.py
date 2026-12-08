from types import SimpleNamespace

from core.identity.service import IdentityService
from core.memory.experience_service import ExperienceLearnerService, TaskOutcome


def test_experience_provenance_counts_every_status_used_by_synthesis(test_db, monkeypatch):
    IdentityService.register_agent(test_db, "forge", role="worker")
    captured = {}

    def capture_pipeline(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(record=object())

    monkeypatch.setattr(
        "core.memory.experience_service.MemoryWriteService.execute_pipeline",
        capture_pipeline,
    )

    ExperienceLearnerService.learn_experience(
        db=test_db,
        actor_name="forge",
        outcomes=[
            TaskOutcome(task_name="a", status="failure"),
            TaskOutcome(task_name="b", status="ERROR"),
            TaskOutcome(task_name="c", status="crashed"),
            TaskOutcome(task_name="d", status="success"),
            TaskOutcome(task_name="e", status="passed"),
            TaskOutcome(task_name="f", status="completed"),
        ],
    )

    assert captured["provenance"]["failure_count"] == 3
    assert captured["provenance"]["success_count"] == 3
