"""UTP-042: do not settle a build while declared files are missing.

Ten declared package/test files, five present. A repair adapter that
writes the requested relative paths reaches 10/10 before completion;
an adapter that declines a missing test file leaves exact missing
paths AND the repair rejection reason in the report/failure message
(previously the reason existed only in a log line), with declared /
present counts recorded as completeness evidence.
"""

from __future__ import annotations

import json
from types import SimpleNamespace

from app.execution.completeness import ModuleCompletenessGate

DECLARED = [f"pkg/mod{i}.py" for i in range(8)] + [
    "tests/test_a.py",
    "tests/test_b.py",
]


class _FakeFS:
    def __init__(self, files):
        self.files = set(files)

    def read_file(self, task_id, relative_path, role="debugger"):
        if relative_path == "docs/FILE_MANIFEST.json":
            return json.dumps(DECLARED)
        raise FileNotFoundError(relative_path)

    def search_files(self, task_id, pattern="*", role="debugger"):
        return sorted(self.files)


class _FakeStore:
    def __init__(self):
        self.events = []

    async def record_event(self, task_id, event_type, payload):
        self.events.append((event_type, payload))


async def test_repair_reaches_ten_of_ten_before_completion():
    fs = _FakeFS(DECLARED[:5])
    store = _FakeStore()

    async def create(task_id, target):
        fs.files.add(target)
        return True, "written"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), store=store, create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.declared_count == 10
    assert report.present_count == 10
    assert report.missing == []
    assert report.complete is True
    assert sorted(fs.files) == sorted(DECLARED)
    evidence = [p for kind, p in store.events if kind == "module_completeness.evidence"]
    assert evidence and evidence[0]["present_count"] == 10
    assert evidence[0]["declared_count"] == 10


async def test_declined_repair_names_missing_paths_and_rejection_reason():
    fs = _FakeFS(DECLARED[:5])
    store = _FakeStore()

    async def create(task_id, target):
        if target.startswith("tests/"):
            return False, "repair adapter declines test files"
        fs.files.add(target)
        return True, "written"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), store=store, create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.complete is False
    assert report.present_count == 8
    assert report.declared_count == 10
    assert report.missing == ["tests/test_a.py", "tests/test_b.py"]
    assert report.repair_rejections == {
        "tests/test_a.py": "repair adapter declines test files",
        "tests/test_b.py": "repair adapter declines test files",
    }
    message = report.failure_message()
    assert "8 of 10" in message
    assert "tests/test_a.py" in message
    assert "repair adapter declines test files" in message
    evidence = [p for kind, p in store.events if kind == "module_completeness.evidence"]
    assert evidence and evidence[0]["missing"] == report.missing
    assert evidence[0]["repair_rejections"] == report.repair_rejections


async def test_virtual_manifest_entry_never_substitutes_for_a_file():
    fs = _FakeFS(DECLARED[:5])

    async def lying_create(task_id, target):
        return True, "claimed written"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), create_module=lying_create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.present_count == 5
    assert sorted(report.missing) == sorted(DECLARED[5:])
    assert all(
        "no file exists on disk" in reason
        for reason in report.repair_rejections.values()
    )


def test_m16_indeterminate_and_manifest_types():
    import inspect
    from app.execution import completeness
    src = inspect.getsource(completeness)
    assert "not self.indeterminate" in src
    assert 'isinstance(parsed.get("files"), list)' in src
    assert completeness._normalize(123) == ""
    assert completeness._normalize("a/b.py") == "a/b.py"


def test_m16_traversal_declared_path_excluded():
    from app.execution.completeness import expected_modules
    assert expected_modules("build ../secret.py and app.py", [], []) == ["app.py"]


async def test_m16_incomplete_never_complete():
    fs = _FakeFS(DECLARED[:9])
    store = _FakeStore()

    async def create(task_id, target):
        return False, "no repair"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), store=store, create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.complete is False
    assert report.present_count == 9
    assert report.missing == ["tests/test_b.py"]
