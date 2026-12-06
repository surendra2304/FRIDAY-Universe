"""
TASK-P9-11 (Forge self-upgrade slice 3): the unguarded writers now
enforce the REL-028 write boundary.

TASK-REL-028 recorded that Forge/app/agents/language_builders.py and
Forge/app/agents/autonomous_synthesizer.py write files with bare
Path.write_text, outside the FilesystemTool write boundary -- so the
escape-normalize / top-level-raise / sys.modules-impersonation rules
never applied to them. Slice 3 closes that residual:

- app.execution.filesystem gains module-level guard_python_content /
  guarded_write, delegating to the same guard FilesystemTool.create_file
  enforces (no task workspace needed; the task-scoped sibling-path
  repair does not run here).
- Both writers route every write through guarded_write.
- The goal is escaped per template context in language_builders.py:
  JSON string body in the Express package.json, JS-string escaping in
  the Next.js layout metadata, JSX-text escaping in the Next.js page.
"""

import asyncio
import ast
import json
from pathlib import Path

import pytest

from app.agents.autonomous_synthesizer import (
    AutonomousSynthesizer,
    SynthesisRequest,
)
from app.agents.language_builders import (
    FullStackBuilder,
    JavaScriptBuilder,
    PythonBuilder,
    TypeScriptBuilder,
)
from app.execution.filesystem import guard_python_content, guarded_write

# The REL-028 production shape, shrunk: literal backslash-n sequences
# where newlines belong (3 escapes, 0 real newlines -- the unescape
# gate needs >= 3 escapes outnumbering real newlines). Written with
# doubled backslashes so the value carries literal two-character "\n".
CORRUPTED = "def greet(name):\\n    msg = 'hi ' + name\\n    return msg\\n"
DECODED = "def greet(name):\n    msg = 'hi ' + name\n    return msg\n"


def test_guard_valid_python_byte_identical():
    content = "def greet(name):\n    return 'hi ' + name\n"
    assert guard_python_content("greet.py", content) == content


def test_guard_string_literal_escapes_untouched():
    # Escaped newlines *inside* a string literal are legitimate code and
    # must survive byte-identical -- only wholesale escape corruption is
    # normalized.
    content = "MSG = 'line one\\nline two'\n"
    assert guard_python_content("msg.py", content) == content


def test_guard_escape_corrupted_normalized():
    assert CORRUPTED.count("\\n") == 3
    with pytest.raises(SyntaxError):
        compile(CORRUPTED, "greet.py", "exec")
    result = guard_python_content("greet.py", CORRUPTED)
    assert result == DECODED
    compile(result, "greet.py", "exec")


def test_guard_unparseable_refused():
    with pytest.raises(ValueError):
        guard_python_content("broken.py", "def broken(:\n    pass\n")


def test_guard_top_level_raise_refused():
    # A module that unconditionally raises at import time can never be
    # imported (TASK-REL-028 run 5).
    with pytest.raises(ValueError):
        guard_python_content("boom.py", "raise ImportError('boom')\n")


def test_guard_sys_modules_impersonation_refused():
    # Registering a stand-in for another module instead of creating the
    # real file (TASK-FRG-003).
    content = "import sys\nsys.modules['other'] = __import__('os')\n"
    with pytest.raises(ValueError):
        guard_python_content("mymod.py", content)


def test_guarded_write_guards_python_only(tmp_path: Path):
    py_file = tmp_path / "sub" / "greet.py"
    guarded_write(py_file, CORRUPTED)
    assert py_file.read_text(encoding="utf-8") == DECODED

    txt_file = tmp_path / "notes.txt"
    guarded_write(txt_file, CORRUPTED)
    # Non-Python files pass through unchanged.
    assert txt_file.read_text(encoding="utf-8") == CORRUPTED


def test_python_builder_writes_go_through_guard(tmp_path: Path, monkeypatch):
    calls: list[str] = []
    import app.agents.language_builders as lb

    real_guarded_write = lb.guarded_write

    def recording(path, content):
        calls.append(Path(path).name)
        return real_guarded_write(path, content)

    monkeypatch.setattr(lb, "guarded_write", recording)
    files = PythonBuilder().scaffold_project("Build a user auth service", tmp_path)
    assert len(files) >= 5
    py_names = {Path(f).name for f in files if str(f).endswith(".py")}
    assert {"main.py", "models.py", "routes.py", "test_main.py"} <= py_names
    assert py_names <= set(calls)
    for path in files:
        if str(path).endswith(".py"):
            ast.parse(Path(path).read_text(encoding="utf-8"))


def test_javascript_builder_goal_with_quotes_produces_valid_json(tmp_path: Path):
    goal = 'Build a "quoted" API\nwith a newline and a backslash \\ inside'
    JavaScriptBuilder().scaffold_project(goal, tmp_path)
    pkg = json.loads((tmp_path / "package.json").read_text(encoding="utf-8"))
    assert pkg["description"] == goal


def test_typescript_builder_goal_escaped_per_context(tmp_path: Path):
    goal = "Build a Next.js app: it's \"quoted\" <b>{x}</b>\nsecond line"
    TypeScriptBuilder().scaffold_project(goal, tmp_path)
    layout = (tmp_path / "app" / "layout.tsx").read_text(encoding="utf-8")
    page = (tmp_path / "app" / "page.tsx").read_text(encoding="utf-8")
    assert "{{description}}" not in layout
    assert "{{description}}" not in page
    # Single-quoted TS string: the apostrophe and newline are escaped,
    # so the literal stays on one line and stays valid.
    assert "it\\'s" in layout
    assert "\\nsecond line" in layout
    # JSX text: markup and expression braces are escaped.
    assert "&lt;b&gt;" in page
    assert "&#123;x&#125;" in page
    assert "<b>" not in page


def test_autonomous_synthesizer_writes_go_through_guard(tmp_path: Path, monkeypatch):
    calls: list[str] = []
    import app.agents.autonomous_synthesizer as synth_mod

    real_guarded_write = synth_mod.guarded_write

    def recording(path, content):
        calls.append(Path(path).name)
        return real_guarded_write(path, content)

    monkeypatch.setattr(synth_mod, "guarded_write", recording)
    request = SynthesisRequest(
        description='Build a greeter with a "quoted" note\non two lines',
        language="python",
        output_path=str(tmp_path / "results"),
    )
    result = asyncio.run(AutonomousSynthesizer().synthesize(request))
    assert result.success is True
    assert result.errors == []
    assert "synthesized.py" in calls
    assert "test_synthesized.py" in calls
    out = Path(result.output_directory)
    assert (out / "synthesized.py").exists()
    ast.parse((out / "synthesized.py").read_text(encoding="utf-8"))
    assert (out / "test_synthesized.py").exists()
    ast.parse((out / "test_synthesized.py").read_text(encoding="utf-8"))


def test_fullstack_builder_scaffold_still_writes(tmp_path: Path):
    FullStackBuilder().scaffold_project("Fullstack React + FastAPI application", tmp_path)
    assert (tmp_path / "backend" / "app" / "main.py").exists()
    assert (tmp_path / "frontend" / "package.json").exists()
    assert (tmp_path / "contracts" / "api_contract.json").exists()
    ast.parse((tmp_path / "backend" / "app" / "main.py").read_text(encoding="utf-8"))
