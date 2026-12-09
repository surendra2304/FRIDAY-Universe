"""Contracts for the Oracle Server 2 → IntelX-Server deploy relay."""

from __future__ import annotations

import base64
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "deploy_aws_specialists.py"
WORKFLOW = ROOT / ".github" / "workflows" / "deploy-monorepo.yml"
OWNER_WORKFLOWS = ROOT / ".github" / "workflows" / "owner-workflows.yml"

spec = importlib.util.spec_from_file_location("deploy_aws_specialists", SCRIPT)
deploy = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(deploy)


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _repo(tmp_path: Path, agent: str = "Futuris") -> tuple[Path, str]:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-b", "main")
    _git(root, "config", "user.email", "deploy-contract@example.test")
    _git(root, "config", "user.name", "Deploy Contract")
    files = {
        f"{agent}/requirements.lock": "dependency==1\n",
        f"{agent}/futuris/api/app.py": "app = True\n",
        f"{agent}/futuris/connectors/factory.py": "factory = True\n",
        f"{agent}/futuris/connectors/market_target.py": "connector = True\n",
        f"{agent}/futuris/connectors/synthetic_telemetry.py": "synthetic = True\n",
        f"{agent}/futuris/core/universe_domains.py": "domains = True\n",
        f"{agent}/futuris/core/engine.py": "engine = True\n",
        f"{agent}/futuris/infra/scheduler.py": "scheduler = True\n",
        f"{agent}/futuris/connectors/vyralx.py": "connector = True\n",
        f"{agent}/futuris/core/resolution.py": "resolution = True\n",
        f"{agent}/futuris/core/series_providers.py": "series = True\n",
        f"{agent}/futuris/core/intelx_categories.py": "categories = ()\n",
        f"{agent}/.env": "must-not-deploy=private\n",
        f"{agent}/data/state.json": '{"live": true}\n',
        f"{agent}/diary/2026-12-08.md": "private local notes\n",
        f"{agent}/notes/operations.md": "operator state\n",
        f"{agent}/futuris/.data/forecast_state.json": '{"forecast": 3}\n',
        f"{agent}/futuris/api/app.py": "app = True\n",
    }
    for relative, contents in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents, encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "fixture")
    return root, _git(root, "rev-parse", "HEAD")


def test_manifest_contains_only_reviewed_files_and_preserves_runtime_state(tmp_path):
    root, _ = _repo(tmp_path)

    manifest = deploy.collect_agent_files(root, "Futuris")

    assert {Path(path).relative_to("Futuris").as_posix() for path in manifest} == set(
        deploy.EXPECTED_PREIMAGES["Futuris"]
    )
    assert not any(
        part in path.split("/")
        for path in manifest
        for part in (".env", "data", ".data", "notes", "diary")
    )


def test_deploy_stages_reviewed_delta_then_runs_guarded_remote_transaction(
    tmp_path, monkeypatch
):
    root, revision = _repo(tmp_path)
    git_calls = []
    deploy_calls = []

    def fake_git(_root, *args):
        git_calls.append(args)
        return {
            ("branch", "--show-current"): "main",
            ("rev-parse", "HEAD"): revision,
        }.get(args, "")

    def fake_run(command, *, input_text=None):
        deploy_calls.append((command, input_text))
        return ""

    monkeypatch.setattr(deploy, "_git", fake_git)
    monkeypatch.setattr(deploy, "_run", fake_run)

    deploy.deploy_agent(root, "Futuris", revision)

    assert [call[0][0] for call in deploy_calls] == ["ssh", "rsync", "ssh", "ssh"]
    transfer = deploy_calls[1][0]
    assert "--delete" not in transfer
    assert f"ubuntu@{deploy.TARGETS['Futuris']['host']}:" in transfer[-1]
    remote_script = deploy_calls[2][1]
    assert remote_script == deploy.REMOTE_TRANSACTION
    assert "target preimage differs" in remote_script
    assert "target preimage should be absent" in remote_script
    assert 'hashlib.sha1(b"blob "' in remote_script
    assert "sha1sum" not in remote_script
    assert "set(files) != set(expected_preimages)" in remote_script
    assert "backup_root" in remote_script and "rollback()" in remote_script
    assert 'payload.get("evidence_class") == health_evidence_class' in remote_script
    assert 'unit={fields}' in remote_script
    assert json.loads(base64.b64decode(deploy_calls[2][0][-1], validate=True)) == (
        deploy.EXPECTED_PREIMAGES["Futuris"]
    )
    assert git_calls[0] == ("branch", "--show-current")


def test_remote_transaction_restores_only_managed_code_paths():
    script = deploy.REMOTE_TRANSACTION
    compile(script, "REMOTE_TRANSACTION", "exec")
    assert "shutil.copy2(saved, temp)" in script
    assert "for relative in added" in script
    assert "current.unlink()" in script
    assert ".env" not in script.split("def rollback():", 1)[1]
    assert "data/" not in script.split("def rollback():", 1)[1]


def test_vyralx_uses_live_server_and_process_liveness_health_contract():
    target = deploy.TARGETS["VyralX"]
    assert target["host"] == "13.211.162.71"
    assert target["unit"] == "VyralX.service"
    assert target["port"] == 8010
    assert target["service"] == "vyralx"
    assert target["health_evidence_class"] == "process_liveness"
    assert target["health_success_codes"] == [200]
    assert {
        "app/main.py", "app/models.py", "app/schemas.py", "app/worker.py",
        "app/services/autonomous_daemon.py",
        "app/services/autonomous_orchestrator.py",
        "app/services/project_pipeline.py", "app/services/remix_flow.py",
        "app/services/shorts_live_path.py", "app/services/task_dispatch.py",
        "app/services/viral_longform.py", "app/services/viral_remix.py",
        "app/services/viral_framing.py",
    } == set(deploy.EXPECTED_PREIMAGES["VyralX"])
    assert all(
        value is None or (len(value) == 40 and all(c in "0123456789abcdef" for c in value))
        for value in deploy.EXPECTED_PREIMAGES["VyralX"].values()
    )
    assert deploy.EXPECTED_PREIMAGES["VyralX"]["app/services/viral_framing.py"] == (
        "310bbe45f14b20af567598fa955795a7c0e61a32"
    )


def test_futuris_category_registry_is_deployable_from_confirmed_live_preimage():
    assert deploy.EXPECTED_PREIMAGES["Futuris"][
        "futuris/core/intelx_categories.py"
    ] == "890de56d1d93c88df5772cef3ef779cc1ae24b0d"


def test_futuris_scheduler_preimage_matches_confirmed_live_blob():
    assert deploy.EXPECTED_PREIMAGES["Futuris"][
        "futuris/infra/scheduler.py"
    ] == "c37feb6dbed86fc492daa23a2650b0f8d50fd701"


def test_remote_stage_is_cleaned_when_transaction_fails(tmp_path, monkeypatch):
    root, revision = _repo(tmp_path)
    commands = []

    def fake_git(_root, *args):
        return {
            ("branch", "--show-current"): "main",
            ("rev-parse", "HEAD"): revision,
        }.get(args, "")

    def fake_run(command, *, input_text=None):
        commands.append((command, input_text))
        if input_text == deploy.REMOTE_TRANSACTION:
            raise deploy.DeployError("simulated preflight refusal")
        return ""

    monkeypatch.setattr(deploy, "_git", fake_git)
    monkeypatch.setattr(deploy, "_run", fake_run)

    with pytest.raises(deploy.DeployError, match="simulated preflight refusal"):
        deploy.deploy_agent(root, "Futuris", revision)

    assert commands[-1][1] is None
    assert commands[-1][0][-1].startswith("rm -rf -- /var/tmp/friday-deploy-")


def test_one_agent_failure_does_not_skip_the_next_agent(tmp_path, monkeypatch):
    attempted = []

    def deploy_agent(_root, agent, _revision):
        attempted.append(agent)
        if agent == "Futuris":
            raise deploy.DeployError("simulated Futuris health failure")

    monkeypatch.setattr(deploy, "deploy_agent", deploy_agent)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "deploy_aws_specialists.py",
            "--revision", "a" * 40,
            "--agent", "Futuris",
            "--agent", "IntelX",
            "--repo-root", str(tmp_path),
        ],
    )

    assert deploy.main() == 1
    assert attempted == ["Futuris", "IntelX"]


def test_workflow_routes_live_server6_agents_through_oracle_server2():
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert "server6: ${{ steps.filter.outputs.server6 }}" in workflow
    assert "server6:\n              - 'IntelX/**'\n              - 'Futuris/**'" in workflow
    job_start = workflow.index("  deploy-server2:")
    job_end = workflow.index("\n  deploy-stratex:", job_start)
    job = workflow[job_start:job_end]
    assert "${{ secrets.SERVER2_HOST }}" in job
    assert "${{ secrets.ORACLE_SSH_KEY }}" in job
    assert "scripts/deploy_aws_specialists.py" in job
    assert "--agent Futuris" in job and "--agent IntelX" in job
    assert "--agent VyralX" in job
    assert 'grep -qw "VyralX"' in job
    assert "VyralX-Server (server 5)" in job
    assert 'grep -qx "scripts/deploy_aws_specialists.py"' not in job
    assert "STRATEX_SSH_KEY" not in job
    assert "${{ needs.detect-changes.outputs.server6 }}" in job
    assert workflow.count("script: |") == 3
    assert workflow.count("!scripts/deploy_aws_specialists.py") == 2
    assert workflow.count("!tests/test_fleet_cd_aws_specialists.py") == 2
    assert "predicate-quantifier: some-with-excludes" in workflow


def test_relay_contract_runs_in_workflow_contract_suite():
    workflow = OWNER_WORKFLOWS.read_text(encoding="utf-8")
    assert "tests/test_fleet_cd_aws_specialists.py" in workflow
