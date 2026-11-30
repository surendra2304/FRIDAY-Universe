"""TASK-P11-04 — Fleet CD Stratex-Server deploy target tests.

`.github/workflows/deploy-monorepo.yml` deploys only to Oracle Server 1
and Server 2. Stratex lives on Stratex-Server (AWS) since the 2026-11-24
fleet move, so every Stratex change since then has needed a manual deploy
leg by hand (P10-01: PR #2505 merged, deploy leg went by hand via the
bridge in PR #2530). The fix adds a third deploy target:

(a) `detect-changes` gains a `stratex` output (Stratex/** + the shared
    mesh/deploy/scripts/tests/.github paths);
(b) a `deploy-stratex` job SSHes to Stratex-Server (new secrets
    STRATEX_HOST / STRATEX_SSH_KEY — the Oracle key does not reach AWS)
    and runs the same SAFE CHECKOUT guards as S1/S2, then restarts
    Stratex.service + Stratex-Daemon.service and health-gates :8003;
(c) `workflow_dispatch` gains a `dry_run` boolean input: a no-op run
    resolves the target and runs a read-only probe (branch guard,
    rev reachability, change set, service states, /health) with NO
    checkout change and NO restart. The S1/S2 jobs skip on dry-run so
    a no-op dispatch deploys nothing anywhere;
(d) until the two secrets are populated (owner step — values live in
    Server 2 /opt/friday_universe/CREDENTIALS.md, never in the repo),
    the deploy step is skipped and a runner-local step warns loudly
    instead of failing the run: the merge's CD run stays green while
    the target is unconfigured.

These tests extract the exact blocks from the workflow file and EXECUTE
the dry-run block under bash in scratch git repos (real git against a
local bare remote) with fake systemctl/curl, so what is tested is what
deploys:

- dry-run on main: exit 0, checkout HEAD unchanged, no merge, no
  systemctl restart, /health probed on :8003, restart plan printed;
- dry-run on a parked branch: exit 1 naming the branch (OBS-005 guard);
- dry-run with Stratex.service masked: probe skipped, still exit 0;
- dry-run with /health failing: warns loudly, still exit 0 (the probe
  reports target health; the real deploy's health gate is what fails
  a deploy).

Plus structural pins: one stratex filter + output, one deploy-stratex
job with the right secrets and no dry-run skip, S1/S2 skip on dry-run,
exactly one dry-run block confined to the stratex job, the shared
guard blocks byte-identical across all three jobs, the stratex script
parses under `bash -n`, and the new test is wired into the
owner-workflows.yml contracts step so it runs in PR CI.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "deploy-monorepo.yml"
OWNER_WORKFLOWS = ROOT / ".github" / "workflows" / "owner-workflows.yml"

DRY_BEGIN = "# BEGIN DRY-RUN NO-OP (TASK-P11-04)"
DRY_END = "# END DRY-RUN NO-OP (TASK-P11-04)"
BRANCH_BEGIN = "# BEGIN MAIN-BRANCH GUARD (TASK-OBS-005)"
BRANCH_END = "# END MAIN-BRANCH GUARD (TASK-OBS-005)"
LOCK_BEGIN = "# BEGIN STALE-LOCK RECOVERY (TASK-REL-118)"
LOCK_END = "# END STALE-LOCK RECOVERY (TASK-REL-118)"
DIRTY_BEGIN = "# BEGIN DIRTY-TREE GUARD (TASK-REL-102)"
DIRTY_END = "# END DIRTY-TREE GUARD (TASK-REL-102)"
REL098_BEGIN = "# BEGIN REL-098 RECOVERY GUARD (TASK-REL-098)"
REL098_END = "# END REL-098 RECOVERY GUARD (TASK-REL-098)"
STRATEX_JOB = "deploy-stratex:"
PARKED = "muse4/parked-task-branch"

FAKE_SYSTEMCTL = """#!/usr/bin/env bash
# Fake systemctl: logs every invocation; units in $SYSTEMCTL_MASKED
# report LoadState=masked, everything else loaded + active.
printf '%s\\n' "systemctl $*" >> "${SYSTEMCTL_LOG:-/dev/null}"
if [ "$1" = "show" ]; then
  unit="$2"
  agent="${unit%.service}"
  if [ "$3" = "--property=LoadState" ]; then
    case " ${SYSTEMCTL_MASKED:-} " in *" $agent "*) echo "masked";; *) echo "loaded";; esac
    exit 0
  fi
  if [ "$3" = "--property=ActiveState" ]; then echo "active"; exit 0; fi
  if [ "$3" = "--property=MainPID" ]; then echo "12345"; exit 0; fi
  echo "loaded"; exit 0
fi
if [ "$1" = "is-active" ]; then echo "active"; exit 0; fi
exit 0
"""

FAKE_CURL = """#!/usr/bin/env bash
# Fake curl: logs the URL; ports in $CURL_FAIL_PORTS answer like
# `curl -f` on a 503 (exit 22), everything else answers 200 (exit 0).
url="${@: -1}"
printf '%s\\n' "$url" >> "${CURL_LOG:-/dev/null}"
port="$(printf '%s' "$url" | sed -E 's/.*:([0-9]+)\\/health.*/\\1/')"
case " ${CURL_FAIL_PORTS:-} " in *" $port "*) echo "HTTP:503"; exit 22;; *) echo "HTTP:200"; exit 0;; esac
"""

FAKE_SLEEP = """#!/usr/bin/env bash
exit 0
"""


def _job_chunk(job: str) -> str:
    """Workflow text from `job:` to the next top-level job (or EOF)."""
    text = WORKFLOW.read_text(encoding="utf-8")
    start = text.index(job)
    rest = text[start + len(job):]
    nxt = re.search(r"\n  [a-z0-9-]+:", rest)
    return job + (rest[:nxt.start()] if nxt else rest)


def _job_if(job: str) -> str:
    chunk = _job_chunk(job)
    m = re.search(r"\n    if: (.+)", chunk)
    assert m, f"no job-level if: found for {job}"
    return m.group(1).strip()


def _marked_blocks(begin: str, end: str) -> list[str]:
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    blocks: list[str] = []
    current: list[str] | None = None
    indent = ""
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(begin):
            indent = line[: len(line) - len(line.lstrip())]
            current = [line]
            continue
        if current is not None:
            current.append(line)
            if stripped.startswith(end):
                blocks.append(
                    "\n".join(
                        ln[len(indent):] if ln.startswith(indent) else ln
                        for ln in current
                    )
                )
                current = None
    return blocks


def _job_scripts() -> list[str]:
    """Each deploy job's inline `script: |` block, dedented, in order."""
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    scripts: list[str] = []
    i = 0
    while i < len(lines):
        if lines[i].rstrip().endswith("script: |"):
            indent = len(lines[i]) - len(lines[i].lstrip())
            body: list[str] = []
            i += 1
            while i < len(lines):
                if lines[i].strip() and (
                    len(lines[i]) - len(lines[i].lstrip())
                ) <= indent:
                    break
                body.append(lines[i])
                i += 1
            nonblank = [b for b in body if b.strip()]
            dedent = min(len(b) - len(b.lstrip()) for b in nonblank)
            scripts.append(
                "\n".join(b[dedent:] if b.strip() else "" for b in body)
            )
            continue
        i += 1
    return scripts


def _fake_bin(tmp_path: Path, *, fail_ports: str = "",
              masked: str = "") -> tuple[Path, dict[str, str]]:
    bindir = tmp_path / "bin"
    bindir.mkdir(exist_ok=True)
    (bindir / "systemctl").write_text(FAKE_SYSTEMCTL)
    (bindir / "curl").write_text(FAKE_CURL)
    (bindir / "sleep").write_text(FAKE_SLEEP)
    for name in ("systemctl", "curl", "sleep"):
        (bindir / name).chmod(0o755)
    env = {
        "CURL_FAIL_PORTS": fail_ports,
        "SYSTEMCTL_MASKED": masked,
        "CURL_LOG": str(tmp_path / "curl.log"),
        "SYSTEMCTL_LOG": str(tmp_path / "systemctl.log"),
    }
    return bindir, env


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args], check=True, capture_output=True,
        text=True,
    ).stdout.strip()


def _checkout_with_remote(tmp_path: Path) -> tuple[Path, str, str]:
    """Scratch checkout on main at commit1, with a local bare origin
    holding commit2 (a Stratex/** change) as DEPLOY_REV."""
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", str(remote)], check=True,
                   capture_output=True)
    repo = tmp_path / "checkout"
    repo.mkdir()
    subprocess.run(["git", "init", str(repo)], check=True, capture_output=True)
    _git(repo, "config", "user.email", "dryrun@test")
    _git(repo, "config", "user.name", "Dry Run Test")
    _git(repo, "remote", "add", "origin", str(remote))
    (repo / "a.txt").write_text("one\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "one")
    _git(repo, "branch", "-M", "main")
    _git(repo, "push", "origin", "main")
    commit1 = _git(repo, "rev-parse", "HEAD")
    (repo / "Stratex").mkdir(exist_ok=True)
    (repo / "Stratex" / "x.txt").write_text("two\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "two")
    _git(repo, "push", "origin", "main")
    commit2 = _git(repo, "rev-parse", "HEAD")
    _git(repo, "reset", "--hard", commit1)
    return repo, commit1, commit2


def _dry_run_script(deploy_rev: str) -> str:
    blocks = _marked_blocks(DRY_BEGIN, DRY_END)
    assert len(blocks) == 1, f"expected 1 dry-run block, found {len(blocks)}"
    script = blocks[0].replace("${{ github.sha }}", deploy_rev)
    return 'DRY_RUN="true"\n' + script + '\necho "RESULT:rc=$?"\n'


def _run_dry_run(tmp_path: Path, repo: Path, deploy_rev: str,
                 bindir: Path, env: dict[str, str]) -> subprocess.CompletedProcess:
    import os

    full_env = dict(os.environ)
    full_env["PATH"] = f"{bindir}:{full_env['PATH']}"
    full_env.update(env)
    return subprocess.run(
        ["bash", "-c", _dry_run_script(deploy_rev)],
        capture_output=True, text=True, timeout=120, env=full_env,
        cwd=repo,
    )


def _calls(tmp_path: Path, name: str) -> list[str]:
    log = tmp_path / name
    if not log.exists():
        return []
    return [line for line in log.read_text().splitlines() if line.strip()]


# -- structural pins -------------------------------------------------------


def test_stratex_filter_and_output_exist() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "stratex: ${{ steps.filter.outputs.stratex }}" in text
    chunk = text[text.index("detect-changes:"):text.index("deploy-server1:")]
    assert re.search(r"(?m)^\s+stratex:\s*$", chunk), "no stratex filter"
    filt = chunk[chunk.index("stratex:"):]
    for path in ("Stratex/**", "mesh/**", "deploy/**", "scripts/**",
                 "tests/**", ".github/workflows/**"):
        assert f"'{path}'" in filt, f"stratex filter misses {path}"


def test_deploy_stratex_job_exists_and_runs_on_dispatch() -> None:
    chunk = _job_chunk(STRATEX_JOB)
    assert "needs: detect-changes" in chunk
    cond = _job_if(STRATEX_JOB)
    assert "needs.detect-changes.outputs.stratex == 'true'" in cond
    assert "github.event_name == 'workflow_dispatch'" in cond
    assert "inputs.dry_run" not in cond, (
        "the stratex job must still run in dry-run mode (its script "
        "branches internally); only S1/S2 skip"
    )


def test_dry_run_input_exists() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "workflow_dispatch:" in text
    disp = text[text.index("workflow_dispatch:"):]
    assert "dry_run:" in disp
    assert "type: boolean" in disp
    assert "default: false" in disp


def test_stratex_job_uses_stratex_secrets_not_oracle_ones() -> None:
    chunk = _job_chunk(STRATEX_JOB)
    assert "secrets.STRATEX_HOST" in chunk
    assert "secrets.STRATEX_SSH_KEY" in chunk
    assert "secrets.SERVER1_HOST" not in chunk
    assert "secrets.SERVER2_HOST" not in chunk
    assert "secrets.ORACLE_SSH_KEY" not in chunk, (
        "the Oracle key does not reach the AWS box"
    )


def test_server1_server2_skip_on_dry_run() -> None:
    for job in ("deploy-server1:", "deploy-server2:"):
        cond = _job_if(job)
        assert "inputs.dry_run != true" in cond, (
            f"{job} must skip on a dry-run dispatch, or a no-op run "
            "would really deploy S1/S2"
        )


def test_exactly_one_dry_run_block_confined_to_stratex() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert text.count(DRY_BEGIN) == 1
    assert text.count(DRY_END) == 1
    strat_at = text.index(STRATEX_JOB)
    assert text.index(DRY_BEGIN) > strat_at
    assert DRY_BEGIN not in text[:strat_at]


def test_stratex_carries_the_shared_guards_identical() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    strat = _job_chunk(STRATEX_JOB)
    for begin, end, name in (
        (BRANCH_BEGIN, BRANCH_END, "branch guard"),
        (LOCK_BEGIN, LOCK_END, "stale-lock recovery"),
        (DIRTY_BEGIN, DIRTY_END, "dirty-tree guard"),
        (REL098_BEGIN, REL098_END, "REL-098 recovery guard"),
    ):
        assert strat.count(begin) == 1, f"stratex job lacks {name}"
        blocks = _marked_blocks(begin, end)
        assert len(blocks) == 3, f"expected 3 {name} blocks, found {len(blocks)}"
        assert blocks[0] == blocks[1] == blocks[2], (
            f"the three jobs' {name} blocks must stay identical"
        )
    assert "merge --ff-only" in strat


def test_stratex_restarts_both_units_and_gates_8003() -> None:
    strat = _job_chunk(STRATEX_JOB)
    assert 'STRATEX_AGENTS=("Stratex")' in strat
    assert "Stratex.service" in strat
    assert "Stratex-Daemon.service" in strat
    assert "Stratex) PORT=8003" in strat
    assert "second-chance sweep after 60s settle (TASK-OBS-005)" in strat


def test_missing_secrets_warns_instead_of_failing() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    strat = _job_chunk(STRATEX_JOB)
    # The `secrets` context is NOT available in an `if:` conditional:
    # a dispatch with secrets in a step `if:` fails workflow parsing
    # (422, first dry-run dispatch of this PR). Presence is therefore
    # published as job-level env booleans and the step gates read those.
    assert "secrets.STRATEX_HOST" in strat
    assert "secrets.STRATEX_SSH_KEY" in strat
    assert "STRATEX_HOST_SET: ${{ secrets.STRATEX_HOST != '' }}" in strat
    assert "STRATEX_SSH_KEY_SET: ${{ secrets.STRATEX_SSH_KEY != '' }}" in strat
    assert "env.STRATEX_HOST_SET == 'true'" in strat
    assert "env.STRATEX_SSH_KEY_SET == 'true'" in strat
    assert "env.STRATEX_HOST_SET != 'true'" in strat
    assert "env.STRATEX_SSH_KEY_SET != 'true'" in strat
    # No `if:` anywhere in the workflow may reference `secrets` —
    # GitHub rejects the whole workflow parse when one does.
    for m in re.finditer(r"(?m)^\s+if: (.+)$", text):
        assert "secrets." not in m.group(1), (
            f"`secrets` in an if: conditional is rejected by GitHub: {m.group(1)}"
        )


def test_three_deploy_scripts_all_valid_bash() -> None:
    scripts = _job_scripts()
    assert len(scripts) == 3, f"expected 3 deploy scripts, found {len(scripts)}"
    strat_script = scripts[2]
    assert DRY_BEGIN in strat_script
    assert BRANCH_BEGIN in strat_script
    for script in scripts:
        neutralised = re.sub(r"\$\{\{[^}]*\}\}", "0" * 40, script)
        result = subprocess.run(
            ["bash", "-n"], input=neutralised, capture_output=True,
            text=True, timeout=60,
        )
        assert result.returncode == 0, result.stderr


def test_new_test_wired_into_owner_workflows_contracts() -> None:
    text = OWNER_WORKFLOWS.read_text(encoding="utf-8")
    assert "tests/test_fleet_cd_p11_04_stratex_target.py" in text


# -- behavioural proof: the dry-run block ----------------------------------


def test_dry_run_exits_zero_and_changes_nothing(tmp_path: Path) -> None:
    repo, commit1, commit2 = _checkout_with_remote(tmp_path)
    bindir, env = _fake_bin(tmp_path)
    result = _run_dry_run(tmp_path, repo, commit2, bindir, env)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "DRY RUN" in output
    assert "would restart Stratex.service" in output
    assert "would restart Stratex-Daemon.service" in output
    assert "Stratex: healthy" in output
    assert _git(repo, "rev-parse", "HEAD") == commit1, (
        "dry-run must not move the checkout"
    )
    calls = _calls(tmp_path, "systemctl.log")
    assert not [c for c in calls if c.startswith("restart ")], (
        f"dry-run restarted a unit: {calls}"
    )
    assert not [c for c in calls if c.startswith("start ")], (
        f"dry-run started a unit: {calls}"
    )
    curls = _calls(tmp_path, "curl.log")
    assert any(":8003/health" in u for u in curls), f"no :8003 probe: {curls}"
    assert "Changed folders detected:" in output
    assert "Stratex" in output


def test_dry_run_on_parked_branch_fails_naming_the_branch(tmp_path: Path) -> None:
    repo, commit1, commit2 = _checkout_with_remote(tmp_path)
    _git(repo, "checkout", "-b", PARKED)
    bindir, env = _fake_bin(tmp_path)
    result = _run_dry_run(tmp_path, repo, commit2, bindir, env)
    output = result.stdout + result.stderr
    assert result.returncode == 1, output
    assert PARKED in output, "the failure must name the parked branch"
    assert "TASK-OBS-005" in output
    assert _git(repo, "rev-parse", "HEAD") == commit1


def test_dry_run_with_stratex_masked_skips_probe(tmp_path: Path) -> None:
    repo, commit1, commit2 = _checkout_with_remote(tmp_path)
    bindir, env = _fake_bin(tmp_path, masked="Stratex")
    result = _run_dry_run(tmp_path, repo, commit2, bindir, env)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "skipped" in output
    assert not _calls(tmp_path, "curl.log"), (
        "a masked unit must not be probed"
    )


def test_dry_run_with_health_down_warns_but_passes(tmp_path: Path) -> None:
    repo, commit1, commit2 = _checkout_with_remote(tmp_path)
    bindir, env = _fake_bin(tmp_path, fail_ports="8003")
    result = _run_dry_run(tmp_path, repo, commit2, bindir, env)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "::warning::" in output
    assert "Stratex" in output
    assert _git(repo, "rev-parse", "HEAD") == commit1
