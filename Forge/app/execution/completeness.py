"""
Module Completeness Gate for Project FORGE (TASK-FRG-010).

The gate answers one question at the moment it matters -- after synthesis,
before the tester gate runs: does every module the goal or the architect's
manifest names exist as a real file in the project?

TASK-FRG-003's battery proved the hole this closes. The Developer role
iterates the manifest and tries hard per file (Inference channel, offline
synthesis, local fallback), but nothing ever compares the manifest with
the disk afterwards, and two of its success tests actively mask an
omission:

* the deterministic-synthesis "delivered" test accepts ANY produced .py
  file as satisfying the requested manifest entry, so a one-file
  synthesis silently "delivers" a four-module project (R3's store.py /
  pricing.py, R2's and R4's two-module goals collapsing to main.py);
* the fallback path records whatever the extractor happened to write,
  never whether the requested file is among it.

The build then reached the tester gate with modules missing. Before
TASK-FRG-003 that surfaced as fabricated sys.modules stand-ins and a
manifest claiming all_passed for code that did not exist; after it, as
honest test-collection errors -- better, but still a failed build that a
completeness check could have healed or failed fast, by name.

This gate runs in OrchestratorCore.step_task when the tester gate node
becomes ready, and once more in run_task before the verification battery
(the backstop for plans whose DAG carries no tester gate). For each
missing module it invokes the recovery ladder's create route
(RecoveryEngine.create_missing_module: same Inference channel, same 0.70
confidence bar, same compile gate, same guarded write). A module that
still cannot be produced ends the build in a FAILED state whose error
names the missing modules -- never a silent proceed to a battery that
would judge an incomplete file set.

TASK-P22-03-FIX (F1): the gate also verifies intra-project import
consistency. The leg-2 build shipped a generated main.py importing
``ForgeSettings`` / ``load_settings`` from a generated config.py that
defines only ``Settings`` / ``get_settings`` -- the file-existence gate
passed (both files exist) and the smoke check passed vacuously (no
recognised entry point), so the broken build reached the battery
unjudged. The import check below parses every generated .py file and
proves each import of a sibling project module resolves to a name that
module defines; an unresolvable import fails the build by name, the
same way a missing module does. Only module-level imports are checked
and only names the target module provably lacks are reported, so a
guarded, lazy or re-exported import never fails a sound build.

Only importable source modules are gated. Test files belong to the
Tester role, README/docs to the Release role and the architect; demanding
them before the tester gate would manufacture failures, not catch them.
(TASK-FRG-013: the run_task backstop -- which runs after the Tester
role has finished -- opts into declared test files via
``include_test_files``; the in-DAG gate keeps the default.)

The expected set is the manifest union the modules the goal and its
requirements state, read with ``min_paths=1`` (see expected_modules):
FRG-004's extraction returns nothing below three stated paths -- the
right rule for the architect's manifest-or-template choice, but as the
gate's only goal-side source it left one- and two-module goals with an
empty expected set whenever the plan produced no manifest, and the gate
never engaged. The 2026-11-16 production acceptance battery's
two-module case completed over an empty project directory, judged
vacuously by the verification battery; it is pinned in
tests/test_frg010_completeness_gate.py.
"""

from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable

from app.core.logging import get_logger

logger = get_logger("execution.completeness")

# The recovery subsystem's role: it holds the FS read/write permissions the
# create route and its guarded writes already run under.
_GATE_ROLE = "debugger"

_CODE_SUFFIXES = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".go",
    ".rs",
    ".java",
    ".c",
    ".h",
    ".cpp",
    ".hpp",
    ".cc",
    ".sh",
    ".rb",
    ".php",
    ".swift",
    ".kt",
}

_EXCLUDED_NAMES = {
    "readme.md",
    "file_manifest.json",
    "architecture_spec.md",
    "conftest.py",
}

CreateModuleFn = Callable[[str, str], Awaitable[tuple[bool, str]]]


def _normalize(path: Any) -> str:
    if type(path) is not str or len(path) > 512:
        return ""
    try:
        path.encode("utf-8")
    except Exception:
        return ""
    p = path.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    p = p.lstrip("/")
    if ".." in p.split("/"):
        return ""
    return p


def _is_expected_module(path: str, include_test_files: bool = False) -> bool:
    """True for an importable source module the gate is responsible for.

    Test files are excluded by default: mid-build they belong to the
    Tester role, and demanding them before the tester gate would
    manufacture failures. TASK-FRG-013: the run_task backstop passes
    ``include_test_files=True`` -- by then the Tester role has run, so
    a goal/manifest-declared test file that still does not exist is a
    layout miss like any other (G5 shipped without tests/test_api.py).
    """
    if not path or path.endswith("/"):
        return False
    if path.startswith("docs/"):
        return False
    parts = path.split("/")
    name = parts[-1]
    lower = name.lower()
    if lower in _EXCLUDED_NAMES:
        return False
    is_test_file = (
        "tests" in parts[:-1]
        or lower.startswith("test_")
        or lower.endswith("_test.py")
        or lower.endswith((".test.js", ".test.ts", ".spec.js", ".spec.ts"))
    )
    if is_test_file and not include_test_files:
        return False
    if "." not in name:
        return False
    suffix = "." + lower.rsplit(".", 1)[-1]
    return suffix in _CODE_SUFFIXES


def expected_modules(
    goal: str,
    requirements: list[str] | None,
    manifest_files: list[str] | None,
    include_test_files: bool = False,
) -> list[str]:
    """Modules that must exist: manifest-declared union goal-named.

    The manifest is the architect's declared layout; the goal text is the
    caller's. TASK-FRG-004 made the architect honour the goal's explicit
    layout when no model manifest exists, but a model-produced manifest
    can still drop a goal-named module, so the gate checks the union --
    in manifest order, goal-stated extras appended in stated order.

    The goal is read with ``min_paths=1``, not the architect-side
    default of three: that threshold decides whether a stated layout
    replaces the architect's keyword templates, while the gate's
    question is which modules the build owes. A goal stating two
    modules owes both, however few they are; with the default, such a
    goal (and no manifest) computed an empty expected set here and the
    gate never engaged -- the 2026-11-16 production acceptance battery
    watched a two-module build complete over an empty directory. Only
    paths the goal or requirements state verbatim are returned, and
    ``_is_expected_module`` still restricts the set to importable source
    modules, so nothing is invented: when nothing is stated and no
    manifest exists, the expected set is empty and the gate stays
    silent, exactly as before.
    """
    from app.agents.roles import explicit_layout_from_goal

    ordered: list[str] = []
    candidates = [x for x in (manifest_files or []) if isinstance(x, str)] if isinstance(manifest_files, (list, tuple)) else []
    candidates += explicit_layout_from_goal(
        goal or "", list(requirements or []), min_paths=1
    )
    for raw in candidates:
        path = _normalize(raw)
        if path and _is_expected_module(path, include_test_files) and path not in ordered:
            ordered.append(path)
    return ordered


def read_manifest_files(fs, task_id: str) -> list[str]:
    """The architect's docs/FILE_MANIFEST.json, parsed like the roles do."""
    try:
        raw = fs.read_file(task_id, "docs/FILE_MANIFEST.json", role=_GATE_ROLE)
    except Exception:
        return []
    try:
        parsed = json.loads(raw)
    except Exception:
        return []
    if isinstance(parsed, list):
        return [x for x in parsed if isinstance(x, str) and x.strip()]
    if isinstance(parsed, dict) and isinstance(parsed.get("files"), list):
        return [x for x in parsed["files"] if isinstance(x, str) and x.strip()]
    return []


def project_files(fs, task_id: str) -> set[str] | None:
    """Every file in the project, or None when the listing itself failed.

    None matters: a workspace that cannot be listed must not be reported
    as "everything is missing" -- the gate would fail a sound build on an
    infrastructure error. Callers treat None as indeterminate and let the
    build proceed ungated, exactly as it did before this gate existed.
    """
    try:
        return {q for q in (_normalize(p) for p in fs.search_files(task_id, pattern="*", role=_GATE_ROLE)) if q}
    except Exception:
        return None


def _defined_names(tree: ast.Module) -> set[str]:
    """Top-level names a module defines (classes, functions, assignments, imports).

    Names bound by a top-level import count as defined: a module that does
    ``from other import X`` re-exports X, so importing X from it resolves.
    """
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                for sub in ast.walk(target):
                    if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                        names.add(sub.id)
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name):
                names.add(node.target.id)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                names.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    names.add(alias.asname or alias.name)
    return names


def _resolve_project_module(
    files: set[str], importer: str, level: int, module: str | None
) -> str | None:
    """Resolve an import to a project file path, or None when not intra-project.

    ``importer`` is the importing file's project-relative path, ``level`` the
    leading-dot count (0 = absolute import), ``module`` the dotted module
    part after the dots (None for ``from . import x``). Returns the
    project-relative .py path, or None when the import names a stdlib /
    third-party module or a project path that does not exist (the latter is
    the existence gate's problem, not this check's).
    """
    parts = importer.replace("\\", "/").split("/")[:-1]  # importer's package dir
    if level > 0:
        if level - 1 > len(parts):
            return None
        base = parts[: len(parts) - (level - 1)] if level > 1 else parts
        mod_parts = base + (module.split(".") if module else [])
    else:
        if not module:
            return None
        mod_parts = module.split(".")
    for cand in ("/".join(mod_parts) + ".py", "/".join(mod_parts) + "/__init__.py"):
        if cand in files:
            return cand
    return None


def _is_submodule(files: set[str], target: str, name: str) -> bool:
    """True when ``name`` is a submodule of the target package's directory.

    Only packages (``__init__.py``) have submodules: ``from models import
    store`` does not resolve when models.py is a plain file, even when a
    sibling store.py exists.
    """
    if not target.endswith("/__init__.py"):
        return False
    base = target[: -len("/__init__.py")]
    prefix = f"{base}/{name}" if base else name
    return f"{prefix}.py" in files or f"{prefix}/__init__.py" in files


def find_broken_imports(files: dict[str, str]) -> list[str]:
    """Intra-project import errors, as ``path:line: ...`` strings.

    Pure function over ``{project-relative path: file content}`` so it is
    testable without the workspace FS. Only module-level ``from X import
    name`` / ``import X`` statements are checked, and only imports that
    resolve to a file inside the project; stdlib / third-party imports are
    skipped, star imports are skipped, and files that fail to parse are
    skipped (the syntax-repair path owns those). A name is reported only
    when the target file provably lacks it (not defined, not re-exported,
    not a submodule of the target package).
    """
    errors: list[str] = []
    py_files = {p for p in files if p.endswith(".py")}
    parsed: dict[str, ast.Module | None] = {}

    def _parse(path: str) -> ast.Module | None:
        if path not in parsed:
            try:
                parsed[path] = ast.parse(files[path])
            except SyntaxError:
                parsed[path] = None
        return parsed[path]

    for path in sorted(py_files):
        tree = _parse(path)
        if tree is None:
            continue
        for node in tree.body:
            if isinstance(node, ast.ImportFrom):
                if any(a.name == "*" for a in node.names):
                    continue
                target = _resolve_project_module(py_files, path, node.level, node.module)
                if target is None:
                    continue
                target_tree = _parse(target)
                if target_tree is None:
                    continue
                defined = _defined_names(target_tree)
                for alias in node.names:
                    if alias.name in defined:
                        continue
                    if _is_submodule(py_files, target, alias.name):
                        continue
                    errors.append(
                        f"{path}:{node.lineno}: cannot import name "
                        f"'{alias.name}' from "
                        f"'{node.module or ''}' "
                        f"({target} defines no such name)"
                    )
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if not any(
                        f == f"{top}.py" or f.startswith(f"{top}/") for f in py_files
                    ):
                        continue  # stdlib / third-party
                    if _resolve_project_module(py_files, path, 0, alias.name) is None:
                        errors.append(
                            f"{path}:{node.lineno}: cannot import module "
                            f"'{alias.name}' (no such file in the project)"
                        )
    return errors


@dataclass
class CompletenessReport:
    expected: list[str] = field(default_factory=list)
    healed: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    import_errors: list[str] = field(default_factory=list)
    indeterminate: bool = False
    # UTP-042: completeness evidence. ``present`` is the declared set
    # actually on disk at finalization (manifest entries never
    # substitute for files); ``repair_rejections`` carries, per missing
    # path, why the repair/create route could not supply it, so the
    # final status can show the reason instead of only a log line.
    present: list[str] = field(default_factory=list)
    repair_rejections: dict[str, str] = field(default_factory=dict)

    @property
    def declared_count(self) -> int:
        return len(self.expected)

    @property
    def present_count(self) -> int:
        return len(self.present)

    @property
    def complete(self) -> bool:
        return not self.indeterminate and not self.missing and not self.import_errors

    def failure_message(self) -> str:
        parts: list[str] = []
        if self.missing:
            names = ", ".join(self.missing)
            rejections = "; ".join(
                f"{path}: {self.repair_rejections[path]}"
                for path in self.missing
                if self.repair_rejections.get(path)
            )
            parts.append(
                "Module completeness gate (TASK-FRG-010/UTP-042): "
                f"{self.present_count} of {self.declared_count} declared "
                f"file(s) present; {len(self.missing)} module(s) named by "
                f"the goal/manifest are missing and could not be created: "
                f"{names}."
                + (f" Repair rejection reason(s): {rejections}." if rejections else "")
                + " The build fails here instead of proceeding to the tester "
                "gate, which would otherwise judge an incomplete file set."
            )
        if self.import_errors:
            joined = "; ".join(self.import_errors)
            parts.append(
                "Module completeness gate (TASK-P22-03-FIX F1): "
                f"{len(self.import_errors)} generated import(s) do not resolve "
                f"against the interface existing code imports: {joined}. The "
                "build fails here instead of proceeding to the tester gate, "
                "which would otherwise judge broken code."
            )
        return " ".join(parts)


class ModuleCompletenessGate:
    """Compare goal/manifest modules with the disk; heal or report."""

    def __init__(
        self,
        engine,
        store=None,
        create_module: CreateModuleFn | None = None,
    ):
        self.engine = engine
        self.store = store
        self._create_module = create_module

    def _check_imports(self, fs, task_id: str, present: set[str]) -> list[str]:
        """Intra-project import consistency (TASK-P22-03-FIX F1).

        Reads every project .py file and proves its imports of sibling
        project modules resolve. A file that cannot be read is skipped,
        never reported: the gate fails a build only on a proven broken
        import.
        """
        py_files = {p for p in present if p.endswith(".py")}
        contents: dict[str, str] = {}
        for path in sorted(py_files):
            try:
                contents[path] = fs.read_file(task_id, path, role=_GATE_ROLE)
            except Exception:
                continue
        return find_broken_imports(contents)

    async def _create_via_recovery(self, task_id: str, target_file: str) -> tuple[bool, str]:
        from app.recovery.engine import RecoveryEngine

        recovery = RecoveryEngine(exec_engine=self.engine, store=self.store)
        return await recovery.create_missing_module(task_id, target_file)

    async def ensure_complete(
        self,
        task_id: str,
        goal: str,
        requirements: list[str] | None = None,
        include_test_files: bool = False,
    ) -> CompletenessReport:
        fs = self.engine.fs
        expected = expected_modules(
            goal,
            requirements,
            read_manifest_files(fs, task_id),
            include_test_files=include_test_files,
        )
        present = project_files(fs, task_id)
        # TASK-P22-03-FIX (F1): verify intra-project imports resolve even
        # when no module is expected -- the leg-2 goal named no .py paths,
        # so the existence gate stayed silent while the generated files
        # disagreed with each other. A listing failure leaves the check
        # unrun (indeterminate), never a false failure.
        import_errors = self._check_imports(fs, task_id, present) if present is not None else []
        if not expected:
            return CompletenessReport(import_errors=import_errors)

        if present is None:
            logger.error(
                f"[Task {task_id}] Module completeness gate could not list the "
                "project files; proceeding ungated rather than failing a "
                "build on a listing error"
            )
            return CompletenessReport(expected=expected, indeterminate=True)

        missing = [m for m in expected if m not in present]
        healed: list[str] = []
        repair_rejections: dict[str, str] = {}
        heal_attempted = False
        if missing:
            heal_attempted = True
            create = self._create_module or self._create_via_recovery
            for target in missing:
                try:
                    ok, message = await create(task_id, target)
                except Exception as exc:  # a broken route must not crash the build
                    ok, message = False, f"{type(exc).__name__}: repair route failed"
                if ok:
                    healed.append(target)
                    logger.info(
                        f"[Task {task_id}] Module completeness gate created "
                        f"missing module '{target}' via the create route"
                    )
                else:
                    msg = message.strip()[:500] if isinstance(message, str) and message.strip() else "repair route declined without a reason"
                    try:
                        msg.encode("utf-8")
                    except Exception:
                        msg = "repair route declined (unencodable reason)"
                    repair_rejections[target] = msg
                    logger.warning(
                        f"[Task {task_id}] Module completeness gate could not "
                        f"create '{target}'"
                    )
            # Trust the disk, not the route's claim: a creation that
            # reported success but left no file has not healed anything.
            present_after = project_files(fs, task_id)
            if present_after is not None:
                missing = [m for m in expected if m not in present_after]
                healed = [h for h in healed if h not in missing]
                for target in missing:
                    repair_rejections.setdefault(
                        target,
                        "create route reported success but no file exists on disk",
                    )
            else:
                # Re-list failed: cannot trust heal claims.
                healed = []
                for target in missing:
                    repair_rejections.setdefault(target, "post-heal re-list failed; presence indeterminate")

        # Re-check imports against the post-heal disk when healing ran:
        # a creation that left a real file may resolve an import the
        # pre-heal check flagged, and only the final disk is the truth.
        # present_after is defined exactly when healing ran; a failed
        # re-list leaves the check indeterminate ([]) rather than failing
        # the build on stale pre-heal data -- the gate's own rule for an
        # unlistable workspace.
        if heal_attempted:
            import_errors = (
                self._check_imports(fs, task_id, present_after)
                if present_after is not None
                else []
            )
        final_present_set = present_after if heal_attempted and present_after is not None else present
        report = CompletenessReport(
            indeterminate=bool(heal_attempted and present_after is None),
            expected=expected,
            healed=healed,
            missing=missing,
            import_errors=import_errors,
            present=[m for m in expected if m in final_present_set],
            repair_rejections={
                path: repair_rejections[path]
                for path in missing
                if path in repair_rejections
            },
        )
        await self._record(task_id, report)
        return report

    async def _record(self, task_id: str, report: CompletenessReport) -> None:
        if not self.store:
            return
        try:
            await self.store.record_event(
                task_id=task_id,
                event_type="module_completeness.evidence",
                payload={
                    "declared_count": report.declared_count,
                    "present_count": report.present_count,
                    "expected": list(report.expected),
                    "present": list(report.present),
                    "healed": list(report.healed),
                    "missing": list(report.missing),
                    "repair_rejections": dict(report.repair_rejections),
                    "complete": report.complete,
                },
            )
            if report.healed:
                await self.store.record_event(
                    task_id=task_id,
                    event_type="module_completeness.healed",
                    payload={"healed": list(report.healed), "expected": report.expected},
                )
            if report.missing:
                await self.store.record_event(
                    task_id=task_id,
                    event_type="module_completeness.failed",
                    payload={
                        "missing": list(report.missing),
                        "expected": list(report.expected),
                        "declared_count": report.declared_count,
                        "present_count": report.present_count,
                        "repair_rejections": dict(report.repair_rejections),
                    },
                )
            if report.import_errors:
                await self.store.record_event(
                    task_id=task_id,
                    event_type="module_completeness.import_errors",
                    payload={
                        "import_errors": report.import_errors,
                        "expected": list(report.expected),
                    },
                )
        except Exception:
            pass
