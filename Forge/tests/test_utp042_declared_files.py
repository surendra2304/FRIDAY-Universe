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
    from app.execution import completeness

    assert completeness._normalize(123) == ""
    assert completeness._normalize("a/b.py") == "a/b.py"
    assert completeness.expected_modules("", [], "not-a-list") == []


def test_m16_traversal_declared_path_excluded():
    from app.execution.completeness import expected_modules
    assert expected_modules("build ../secret.py and app.py", [], []) == ["app.py"]


class _ManifestFS(_FakeFS):
    def __init__(self, files, manifest):
        super().__init__(files)
        self.manifest = manifest

    def read_file(self, task_id, relative_path, role="debugger"):
        if relative_path == "docs/FILE_MANIFEST.json":
            return json.dumps(self.manifest)
        raise FileNotFoundError(relative_path)


async def test_secret_shaped_decline_reason_is_redacted_everywhere():
    fs = _FakeFS(DECLARED[:5])
    store = _FakeStore()
    marker = "sk-" + "A" * 24

    async def create(task_id, target):
        return False, f"declined because {marker}"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), store=store, create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.complete is False
    assert marker not in report.failure_message()
    assert all(marker not in r for r in report.repair_rejections.values())
    assert marker not in json.dumps(store.events)


async def test_hostile_subclass_reason_and_nan_status_never_heal():
    class Hostile(str):
        def strip(self, *args, **kwargs):
            raise RuntimeError("hostile-marker")

    fs = _FakeFS(DECLARED[:5])
    calls = []

    async def create(task_id, target):
        calls.append(target)
        if len(calls) == 1:
            return False, Hostile("no")
        return float("nan"), "claimed"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    assert report.complete is False
    assert report.healed == []
    assert sorted(report.missing) == sorted(DECLARED[5:])
    assert "hostile-marker" not in report.failure_message()
    assert all(
        "invalid status" in reason or "without a reason" in reason
        for reason in report.repair_rejections.values()
    )


def test_absolute_and_shadow_path_semantics_are_explicit():
    from app.execution.completeness import _normalize, expected_modules

    assert _normalize("/pkg/mod.py") == ""
    assert _normalize("//pkg/mod.py") == ""
    assert _normalize("C:/pkg/mod.py") == ""
    assert _normalize("pkg//mod.py") == "pkg/mod.py"
    assert _normalize("pkg/./mod.py") == "pkg/mod.py"
    assert _normalize("./pkg/mod.py") == "pkg/mod.py"
    assert _normalize("pkg/mo\u200bd.py") == ""
    assert _normalize("pkg/mo\x00d.py") == ""
    # NFD canonicalizes to NFC; case stays distinct.
    assert _normalize("pkg/cafe\u0301.py") == "pkg/caf\u00e9.py"
    assert _normalize("Pkg/Mod.py") != _normalize("pkg/mod.py")
    assert expected_modules(
        "", [], ["/abs.py", "pkg//a.py", "pkg/./a.py", "pkg/a.py"]
    ) == ["pkg/a.py"]


async def test_unbounded_manifest_is_overflow_not_complete():
    manifest = [f"pkg/mod{i}.py" for i in range(20000)]
    fs = _ManifestFS(manifest[:1000], manifest)
    gate = ModuleCompletenessGate(engine=SimpleNamespace(fs=fs))
    report = await gate.ensure_complete("utp042", "goal", [])
    assert report.declared_count == 1000
    assert report.manifest_overflow is True
    assert report.indeterminate is True
    assert report.complete is False
    assert "exceeds" in report.failure_message()


def test_forged_or_mutated_report_is_never_complete():
    from app.execution.completeness import CompletenessReport

    inconsistent = CompletenessReport(
        expected=["a.py", "b.py"], present=["a.py", "b.py"], missing=["b.py"]
    )
    assert inconsistent.complete is False
    assert inconsistent.present_count == 2
    empty_declared = CompletenessReport(
        expected=[], present=[f"m{i}.py" for i in range(5)]
    )
    assert empty_declared.complete is False
    assert empty_declared.present_count == 0
    consistent_but_unissued = CompletenessReport(
        expected=["a.py"], present=["a.py"]
    )
    assert consistent_but_unissued.complete is False


async def test_gate_report_cannot_be_flipped_by_replace_or_mutation():
    import dataclasses

    fs = _FakeFS(DECLARED[:5])

    async def create(task_id, target):
        return False, "declined"

    gate = ModuleCompletenessGate(
        engine=SimpleNamespace(fs=fs), create_module=create
    )
    report = await gate.ensure_complete(
        "utp042", "goal", [], include_test_files=True
    )
    flipped = dataclasses.replace(report, missing=[], present=list(DECLARED))
    assert flipped.complete is False
    report.missing = []
    report.present = list(DECLARED)
    assert report.complete is False


def test_m16_non_ascii_token_not_complete_no_crash():
    from app.execution.completeness import CompletenessReport

    report = CompletenessReport(expected=["a.py"], present=["a.py"])
    report._token = "é" * 64
    assert report.complete is False


def test_m16_surrogate_report_not_complete_no_crash():
    from app.execution.completeness import CompletionReport

    report = CompletionReport(task_id="t", expected=[], present=[], missing=[], indeterminate=False, import_errors=["\ud800"])
    assert report.complete is False
