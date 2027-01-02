"""Static guards for production Docker dependency and build-context boundaries."""
from pathlib import Path
import tomllib


ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_installs_only_declared_project_runtime_dependencies():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    runtime_names = {item.split("[")[0].split(">=")[0].split("==")[0].lower() for item in project["dependencies"]}

    assert "RUN pip install --no-cache-dir ." in dockerfile
    assert "-r requirements.txt" not in dockerfile
    assert not runtime_names.intersection({"pytest", "pytest-asyncio", "httpx2", "ruff"})


def test_docker_context_excludes_internal_reports_and_dev_files_but_keeps_readme():
    ignored = {
        line.strip()
        for line in (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    assert {
        "tests",
        "notes",
        "research",
        "diary",
        "requirements.txt",
        "AGENT_PROGRESS.md",
        "MEMORA_PHASE2_BUG_REPORT.md",
        "MEMORA_DIARY.md",
    } <= ignored
    assert "README.md" not in ignored  # pyproject.toml requires it during `pip install .`


def test_python_multipart_floor_matches_between_pyproject_and_requirements():
    """Dependabot bump regression: both declarations must move together."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    pyproject_multipart = [item for item in project["dependencies"]
                           if item.lower().startswith("python-multipart>=")]
    requirements = [
        line.strip()
        for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        if line.strip().lower().startswith("python-multipart>=")
    ]

    assert pyproject_multipart == ["python-multipart>=0.0.36"]
    assert requirements == pyproject_multipart


def test_utp017_evidence_discloses_partial_search_visibility():
    """UTP-017 regression: partial live evidence must not be overstated.

    The permission-boundary matrix passed, but hybrid-search visibility
    of the freshly promoted record failed 3 checks. The evidence doc
    must keep that disclosure explicit until search visibility is
    resolved or the coordinator accepts partial evidence.
    """
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    evidence = (root / "docs" / "collaboration" / "UTP-017-EVIDENCE.md").read_text(
        encoding="utf-8"
    )
    probe = (root / "docs" / "collaboration" / "UTP-017-PROBE.py").read_text(
        encoding="utf-8"
    )

    assert "34/37 checks PASS" in evidence
    assert "3 search-visibility checks FAIL" in evidence
    assert "search visibility of a freshly promoted" in evidence
    assert "not proven" in evidence
    assert "PRIVATE" in evidence and "SHARED" in evidence and "UNIVERSAL" in evidence
    assert "MEMORY_SCOPE_PROMOTED" in evidence
    assert "UTP-017" in probe
