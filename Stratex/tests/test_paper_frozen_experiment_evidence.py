"""Frozen paper experiment classification/recovery contracts, fixture-only files."""
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from atomic_io import StateFileError
from paper_engine.experiment_config import FrozenExperimentConfig


@pytest.mark.parametrize(
    "planned,minimum,elapsed,count,wanted",
    [
        (30, 30, 30, 30, "ALLOWED"),
        (45, 40, 30, 30, "BLOCKED_BOTH"),
        (30, 30, 1, 0, "BLOCKED_BOTH"),
        (30, 30, 30, 29, "BLOCKED_TRADES"),
        (30, 30, 29.9, 30, "BLOCKED_DURATION"),
        (False, False, 1, 0, "BLOCKED_EVIDENCE"),
        (0, 0, 1, 0, "BLOCKED_EVIDENCE"),
        (-1, -1, 1, 0, "BLOCKED_EVIDENCE"),
        (1, 1, 1, 1, "BLOCKED_EVIDENCE"),
        (30, 0, 30, 0, "BLOCKED_EVIDENCE"),
        (1, 30, 1, 30, "BLOCKED_EVIDENCE"),
        ("30", 30, 30, 30, "BLOCKED_EVIDENCE"),
        (30.5, 30, 31, 30, "BLOCKED_EVIDENCE"),
        (30.0, 30, 30, 30, "BLOCKED_EVIDENCE"),
        (None, 30, 30, 30, "BLOCKED_EVIDENCE"),
        ("MISSING", "MISSING", 30, 30, "BLOCKED_EVIDENCE"),
    ],
)
def test_frozen_classification_minimums(
    tmp_path, monkeypatch, planned, minimum, elapsed, count, wanted
):
    from paper_forward_runner import evaluate_paper_classification_gate

    ledger = tmp_path / "closed.jsonl"
    receipt = tmp_path / "reconciliation.jsonl"
    monkeypatch.setenv("FORWARD_RECONCILIATION_FILE", str(receipt))
    started = 1_700_000_000.0
    rows = [
        {"trade_id": f"t{i}", "signal_id": f"s{i}", "status": "CLOSED",
         "entry_time": started + 100 + i, "exit_time": started + 200 + i}
        for i in range(count)
    ]
    original = "".join(json.dumps(row) + "\n" for row in rows)
    ledger.write_text(original)
    positions = {
        row["trade_id"]: {
            "status": "CLOSED", "signal_id": row["signal_id"],
            "open_time": row["entry_time"], "close_time": row["exit_time"],
        }
        for row in rows
    }
    cfg = (
        SimpleNamespace(started_at=started) if planned == "MISSING" else
        FrozenExperimentConfig(started_at=started, status="RUNNING",
                               planned_duration_days=planned, min_required_trades=minimum)
    )
    health = Mock()
    result = evaluate_paper_classification_gate(
        SimpleNamespace(ledger_file=str(ledger), positions=positions), health, cfg,
        observed_at=started + elapsed * 86400,
    )
    assert result["verdict"] == wanted
    assert result["allowed"] is (wanted == "ALLOWED")
    if wanted == "BLOCKED_EVIDENCE":
        assert result["n_closed_trades"] is None
    else:
        assert result["n_closed_trades"] == count
    health.set.assert_called_once_with("reconciliation", "OK")
    assert ledger.read_text() == original
    assert len(receipt.read_text().splitlines()) == 1


@pytest.mark.parametrize(
    "identity,stored_sha,current_sha,status,wanted",
    [
        ("exp-1", "a" * 40, "a" * 40, "RUNNING", "resumed"),
        ("exp-2", "a" * 40, "a" * 40, "RUNNING", "blocked"),
        (None, "a" * 40, "a" * 40, "RUNNING", "blocked"),
        ("exp-1", "UNKNOWN", "UNKNOWN", "RUNNING", "blocked"),
        ("exp-1", "a" * 40, "UNKNOWN", "RUNNING", "blocked"),
        ("exp-1", "UNKNOWN", "a" * 40, "RUNNING", "blocked"),
        ("exp-1", "", "", "RUNNING", "blocked"),
        ("exp-1", "a" * 40, "b" * 40, "RUNNING", "created"),
        ("exp-1", "a" * 40, "a" * 40, "COMPLETED", "created"),
        ("exp-1", "a" * 40, "a" * 40, "ABORTED", "created"),
        ("exp-2", "a" * 40, "a" * 40, "COMPLETED", "blocked"),
    ],
)
def test_frozen_recovery_requires_exact_identity_and_revision(
    tmp_path, monkeypatch, identity, stored_sha, current_sha, status, wanted
):
    import paper_forward_runner as runner

    pointer = tmp_path / "current_experiment"
    pointer.write_text("exp-1")
    frozen_path = tmp_path / "exp-1.json"
    state = {"status": status, "git_sha": stored_sha, "started_at": 1_700_000_000.0}
    if identity is not None:
        state["experiment_id"] = identity
    frozen_path.write_text(json.dumps(state))
    original = frozen_path.read_bytes()

    monkeypatch.setattr(runner, "EXPERIMENT_DIR", str(tmp_path))
    monkeypatch.setattr(runner, "EXPERIMENT_ID_FILE", str(pointer))
    monkeypatch.setattr(runner, "_get_git_sha", lambda: current_sha)
    register = Mock()
    registry_status = Mock()
    monkeypatch.setattr(runner, "register_experiment", register)
    monkeypatch.setattr(runner, "_update_experiment_registry_status", registry_status)

    if wanted == "blocked":
        with pytest.raises(StateFileError):
            runner.load_or_create_experiment()
        assert pointer.read_text() == "exp-1"
        assert frozen_path.read_bytes() == original
        assert {path.name for path in tmp_path.glob("*.json")} == {"exp-1.json"}
        register.assert_not_called()
        registry_status.assert_not_called()
        return

    cfg = runner.load_or_create_experiment()
    if wanted == "resumed":
        assert cfg.experiment_id == "exp-1"
        assert cfg.git_sha == current_sha
        assert frozen_path.read_bytes() == original
        assert pointer.read_text() == "exp-1"
        register.assert_not_called()
        registry_status.assert_not_called()
        return

    assert cfg.experiment_id != "exp-1"
    assert cfg.git_sha == current_sha and cfg.status == "RUNNING"
    assert pointer.read_text() == cfg.experiment_id
    assert (tmp_path / f"{cfg.experiment_id}.json").is_file()
    register.assert_called_once()
    if status == "RUNNING":
        old = json.loads(frozen_path.read_text())
        assert old["experiment_id"] == "exp-1" and old["status"] == "ABORTED"
        registry_status.assert_called_once_with("exp-1", "ABORTED")
    else:
        assert frozen_path.read_bytes() == original
        registry_status.assert_not_called()
