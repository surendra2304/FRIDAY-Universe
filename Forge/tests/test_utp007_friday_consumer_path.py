"""UTP-007: Forge artifact reaches the real FRIDAY consumer with provenance."""
from __future__ import annotations

import copy
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "FRIDAY" / "src"))

from app.delivery.source_receipt_tool import (  # noqa: E402
    SourceToolPackagingError,
    package_source_lookup_tool,
)
from friday.tools.builtin import forge_code_task  # noqa: E402


SOURCE_URL = "https://fixtures.example.test/research/source-17"
OBSERVED_AT = "2026-12-12T04:30:00+00:00"
CONSUMED_AT = "2026-12-12T04:31:00+00:00"


def _worktree(tmp_path: Path) -> Path:
    tree = tmp_path / "worktree"
    tree.mkdir()
    (tree / "source_lookup.py").write_text(
        "def lookup(receipt):\n    return receipt['url'], receipt['observed_at']\n",
        encoding="utf-8",
    )
    (tree / "README.md").write_text("Offline fixture tool.\n", encoding="utf-8")
    return tree


def _artifact(tmp_path: Path):
    return package_source_lookup_tool(
        _worktree(tmp_path),
        source_receipt={
            "url": SOURCE_URL,
            "observed_at": OBSERVED_AT,
            "permission": "permitted",
        },
        test_result={
            "passed": True,
            "exit_code": 0,
            "command": "python -m unittest source_lookup_test.py",
            "completed_at": "2026-12-12T04:30:30+00:00",
        },
    )


def test_disposable_worktree_artifact_reaches_friday_consumer(tmp_path):
    artifact = _artifact(tmp_path)
    receipt = forge_code_task._consume_source_tool_artifact(
        artifact, consumed_at=CONSUMED_AT
    )

    assert receipt["status"] == "consumed"
    assert receipt["source"] == {"url": SOURCE_URL, "observed_at": OBSERVED_AT}
    assert receipt["artifact_revision"] == artifact["artifact_revision"]
    assert receipt["test_result"]["passed"] is True
    assert receipt["test_result"]["exit_code"] == 0
    assert receipt["consumer_receipt"] == {
        "receipt_id": "friday-36ef19657d75d87e3c63306d",
        "consumed_at": CONSUMED_AT,
    }


def test_owner_render_carries_source_revision_test_and_consumer_receipt(tmp_path):
    artifact = _artifact(tmp_path)
    receipt = forge_code_task._consume_source_tool_artifact(
        artifact, consumed_at=CONSUMED_AT
    )
    rendered = forge_code_task._format_build(artifact, artifact["summary"], receipt)

    assert SOURCE_URL in rendered
    assert OBSERVED_AT in rendered
    assert artifact["artifact_revision"] in rendered
    assert receipt["consumer_receipt"]["receipt_id"] in rendered
    assert "Test exit code: 0" in rendered
    assert "python -m unittest source_lookup_test.py" in rendered


def test_missing_source_input_is_explicit_not_invented(tmp_path):
    artifact = _artifact(tmp_path)
    artifact.pop("source_receipt")
    receipt = forge_code_task._consume_source_tool_artifact(artifact)

    assert receipt == {
        "artifact_revision": artifact["artifact_revision"],
        "source": None,
        "status": "input_missing",
        "error": "source receipt is required",
    }
    assert SOURCE_URL not in forge_code_task._format_build(artifact, "")


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("url", "not-a-url", "source receipt URL is invalid"),
        ("observed_at", "yesterday", "source receipt timestamp is invalid"),
        ("permission", "unknown", "source receipt is not permitted"),
    ],
)
def test_malformed_source_receipt_fails_clearly(tmp_path, field, value, error):
    artifact = _artifact(tmp_path)
    artifact["source_receipt"][field] = value
    receipt = forge_code_task._consume_source_tool_artifact(artifact)

    assert receipt["status"] == "rejected"
    assert receipt["source"] is None
    assert receipt["error"] == error


def test_tampered_artifact_revision_is_rejected(tmp_path):
    artifact = _artifact(tmp_path)
    artifact["artifact_manifest"][0]["sha256"] = "0" * 64
    receipt = forge_code_task._consume_source_tool_artifact(artifact)

    assert receipt["status"] == "rejected"
    assert receipt["error"] == "artifact revision does not match manifest"
    assert receipt["source"] is None


@pytest.mark.parametrize(
    "change",
    [
        {"passed": False},
        {"exit_code": 1},
    ],
)
def test_forge_refuses_to_package_failing_test_evidence(tmp_path, change):
    test_result = {
        "passed": True,
        "exit_code": 0,
        "command": "python -m unittest source_lookup_test.py",
        "completed_at": "2026-12-12T04:30:30+00:00",
    }
    test_result.update(change)
    with pytest.raises(SourceToolPackagingError, match="tests did not pass|boolean pass"):
        package_source_lookup_tool(
            _worktree(tmp_path),
            source_receipt={
                "url": SOURCE_URL,
                "observed_at": OBSERVED_AT,
                "permission": "permitted",
            },
            test_result=test_result,
        )


def test_forge_requires_explicit_source_permission(tmp_path):
    with pytest.raises(SourceToolPackagingError, match="not explicitly permitted"):
        package_source_lookup_tool(
            _worktree(tmp_path),
            source_receipt={
                "url": SOURCE_URL,
                "observed_at": OBSERVED_AT,
                "permission": "unknown",
            },
            test_result={
                "passed": True,
                "exit_code": 0,
                "command": "python -m unittest source_lookup_test.py",
                "completed_at": "2026-12-12T04:30:30+00:00",
            },
        )


def test_forge_code_tool_preserves_consumer_receipt_in_metadata(tmp_path, monkeypatch):
    artifact = _artifact(tmp_path)

    class FixtureClient:
        async def dispatch_task(self, envelope):
            return SimpleNamespace(
                status="SUCCESS",
                task_id="fixture-task",
                summary=artifact["summary"],
                result=copy.deepcopy(artifact),
                execution_time_ms=3,
            )

    monkeypatch.setattr(
        forge_code_task, "record_specialist_dispatch", lambda *args, **kwargs: None
    )
    result = forge_code_task.ForgeCodeTool(fleet_client=FixtureClient()).execute(
        goal="build the fixture source lookup"
    )

    assert result.is_error is False
    receipt = result.metadata["consumer_source_receipt"]
    assert receipt["status"] == "consumed"
    assert receipt["source"]["url"] == SOURCE_URL
    assert receipt["source"]["observed_at"] == OBSERVED_AT
    assert receipt["artifact_revision"] == artifact["artifact_revision"]


@pytest.mark.parametrize("source_state", ["valid", "missing", "unpermitted"])
def test_source_handoff_and_dispatch_history_agree(tmp_path, monkeypatch, source_state):
    artifact = _artifact(tmp_path)
    if source_state == "missing":
        artifact.pop("source_receipt")
    elif source_state == "unpermitted":
        artifact["source_receipt"]["permission"] = "unknown"

    class FixtureClient:
        async def dispatch_task(self, envelope):
            return SimpleNamespace(
                status="COMPLETED",
                task_id="source-fixture",
                summary=artifact["summary"],
                result=copy.deepcopy(artifact),
            )

    recorded = []
    monkeypatch.setattr(
        forge_code_task,
        "record_specialist_dispatch",
        lambda task_id, agent, goal, status, **kwargs: recorded.append((task_id, status)),
    )
    result = forge_code_task.ForgeCodeTool(fleet_client=FixtureClient()).execute(
        goal="package the fixture source lookup"
    )
    if source_state == "valid":
        assert result.is_error is False
        assert recorded == [("source-fixture", "success")]
        assert result.metadata["consumer_source_receipt"]["status"] == "consumed"
    else:
        assert result.is_error is True
        assert recorded == [("source-fixture", "failed")]
        assert result.metadata["forge"]["status"] == "COMPLETED"
        assert result.metadata["completion_verified"] is False
        assert result.content.startswith("FRIDAY did not accept Forge's source handoff")
