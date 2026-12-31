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
import hashlib
import hmac
import json
import re
import secrets
import unicodedata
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

# UTP-042 bounds: a manifest is a declared layout, not an unbounded
# work queue.  Overflow is reported as indeterminate (never silently
# truncated into a complete verdict) and dedupe is set-based/linear.
MAX_MANIFEST_ENTRIES = 1000
MAX_EXPECTED_MODULES = 1000
MAX_PROJECT_FILES = 10000
MAX_IMPORT_FILES = 1000
MAX_PATH_CHARS = 512
MAX_REASON_CHARS = 500
_MAX_MANIFEST_BYTES = 1_000_000
_MAX_GOAL_CHARS = 20_000
_MAX_REQUIREMENTS = 100
_MAX_REQUIREMENT_CHARS = 2_000
_MAX_IMPORT_FILE_CHARS = 200_000
_ZERO_WIDTH = set("\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\ufeff")
_CREDENTIAL_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_-]+|gh[pousr]_[A-Za-z0-9_-]+|"
    r"github_pat_[A-Za-z0-9_-]+|bearer\s+\S+|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+|"
    r"AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]+|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"\b(api[_-]?key|secret|token|password|passwd|credential|authorization)\b)",
    re.IGNORECASE,
)
_LONG_SECRET_RE = re.compile(r"[A-Za-z0-9+/=_-]{40,}")


def _contains_credential(text: str) -> bool:
    return bool(_CREDENTIAL_RE.search(text))


def _safe_reason(message: Any) -> str:
    """A repair rejection reason safe to store/echo, or a generic one.

    Exact ``str`` only: a hostile str subclass's ``strip()`` is never
    invoked.  Credential-shaped, control/surrogate-bearing, or
    over-long reasons are redacted whole, never echoed in part.
    """
    if type(message) is not str:
        return "repair route declined without a reason"
    msg = message.strip()
    if not msg:
        return "repair route declined without a reason"
    if len(msg) > MAX_REASON_CHARS:
        return "repair route declined (reason redacted)"
    if any(ord(c) < 32 or ord(c) == 127 or c in _ZERO_WIDTH for c in msg):
        return "repair route declined (reason redacted)"
    try:
        msg.encode("utf-8")
    except Exception:
        return "repair route declined (reason redacted)"
    if _contains_credential(msg) or _LONG_SECRET_RE.search(msg):
        return "repair route declined (reason redacted)"
    return msg


def _is_safe_reason(message: Any) -> bool:
    return type(message) is str and _safe_reason(message) == message



def _normalize(path: Any) -> str:
    """Canonical project-relative path, or "" when not one.

    Semantics (UTP-042, explicit): exact ``str`` only (hostile
    subclasses are never invoked); surrounding whitespace stripped;
    backslashes become slashes; ``.`` and empty segments canonicalize
    away (``pkg/./mod.py`` and ``pkg//mod.py`` are ``pkg/mod.py``);
    Unicode is NFC-normalized (NFD shadow paths are the same path);
    case is preserved and distinct (``Pkg/Mod.py`` != ``pkg/mod.py``).
    Absolute paths (``/x.py``, ``//x.py``, ``C:/x.py``) are rejected,
    never silently rebased into the project.  ``..`` segments, NUL /
    control / zero-width characters, padded segments, trailing
    slashes, surrogates, credential-shaped paths, and paths over
    512 chars are rejected.
    """
    if type(path) is not str or not path or len(path) > MAX_PATH_CHARS:
        return ""
    if any(ord(c) < 32 or ord(c) == 127 or c in _ZERO_WIDTH for c in path):
        return ""
    try:
        path.encode("utf-8")
    except Exception:
        return ""
    p = unicodedata.normalize("NFC", path.strip())
    if not p or p.endswith("/") or _contains_credential(p):
        return ""
    p = p.replace("\\", "/")
    if p.startswith("/") or re.match(r"^[A-Za-z]:($|/)", p):
        return ""
    parts: list[str] = []
    for segment in p.split("/"):
        if segment in ("", "."):
            continue
        if segment == ".." or segment.strip() != segment:
            return ""
        parts.append(segment)
    if not parts:
        return ""
    return "/".join(parts)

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


def _expected_modules(
    goal: Any,
    requirements: Any,
    manifest_files: Any,
    include_test_files: bool = False,
) -> tuple[list[str], bool]:
    """(expected, overflow): bounded, linear-dedupe expected set.

    Overflow (manifest/goal/requirements/expected over the caps) is
    reported, never silently truncated into a complete verdict.
    """
    from app.agents.roles import explicit_layout_from_goal

    overflow = False
    if type(include_test_files) is not bool:
        include_test_files = False
    if goal is None:
        goal = ""
    elif type(goal) is not str:
        goal = ""
        overflow = True
    elif len(goal) > _MAX_GOAL_CHARS:
        goal = goal[:_MAX_GOAL_CHARS]
        overflow = True
    reqs: list[str] = []
    if requirements is not None:
        if type(requirements) not in (list, tuple):
            overflow = True
        else:
            if len(requirements) > _MAX_REQUIREMENTS:
                overflow = True
            for item in requirements[:_MAX_REQUIREMENTS]:
                if type(item) is str and len(item) <= _MAX_REQUIREMENT_CHARS:
                    reqs.append(item)
                else:
                    overflow = True
    candidates: list[Any] = []
    if manifest_files is not None:
        if type(manifest_files) not in (list, tuple):
            overflow = True
        else:
            if len(manifest_files) > MAX_MANIFEST_ENTRIES:
                overflow = True
            candidates.extend(manifest_files[:MAX_MANIFEST_ENTRIES])
    try:
        stated = explicit_layout_from_goal(goal, reqs, min_paths=1)
    except Exception:
        stated = []
        overflow = True
    if type(stated) in (list, tuple):
        if len(stated) > MAX_MANIFEST_ENTRIES:
            overflow = True
        candidates.extend(stated[:MAX_MANIFEST_ENTRIES])
    elif stated:
        overflow = True
    ordered: list[str] = []
    seen: set[str] = set()
    for raw in candidates:
        path = _normalize(raw)
        if (
            path
            and path not in seen
            and _is_expected_module(path, include_test_files)
        ):
            if len(ordered) >= MAX_EXPECTED_MODULES:
                overflow = True
                break
            seen.add(path)
            ordered.append(path)
    return ordered, overflow


def expected_modules(
    goal: str,
    requirements: list[str] | None,
    manifest_files: list[str] | None,
    include_test_files: bool = False,
) -> list[str]:
    """Modules that must exist: manifest-declared union goal-named.

    The manifest is the architect's declared layout; the goal text is
    the caller's. TASK-FRG-004 made the architect honour the goal's explicit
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

    Bounded (UTP-042): at most MAX_MANIFEST_ENTRIES manifest entries
    and MAX_EXPECTED_MODULES expected modules are examined, deduped
    in linear time; the gate itself uses the overflow flag from
    ``_expected_modules`` so an over-cap manifest is indeterminate,
    never complete.
    """
    return _expected_modules(goal, requirements, manifest_files, include_test_files)[0]


def _read_manifest_files(fs, task_id: str) -> tuple[list[str], bool]:
    """(manifest entries capped, overflow) from docs/FILE_MANIFEST.json."""
    try:
        raw = fs.read_file(task_id, "docs/FILE_MANIFEST.json", role=_GATE_ROLE)
    except Exception:
        return [], False
    if type(raw) is not str:
        return [], True
    if len(raw) > _MAX_MANIFEST_BYTES:
        return [], True
    try:
        parsed = json.loads(raw)
    except Exception:
        return [], False
    entries: Any = None
    if type(parsed) is list:
        entries = parsed
    elif type(parsed) is dict and type(parsed.get("files")) is list:
        entries = parsed["files"]
    else:
        return [], False
    overflow = len(entries) > MAX_MANIFEST_ENTRIES
    files = [
        x
        for x in entries[:MAX_MANIFEST_ENTRIES]
        if type(x) is str and x.strip()
    ]
    return files, overflow


def read_manifest_files(fs, task_id: str) -> list[str]:
    """The architect's docs/FILE_MANIFEST.json, parsed like the roles do."""
    return _read_manifest_files(fs, task_id)[0]


def project_files(fs, task_id: str) -> set[str] | None:
    """Every file in the project, or None when the listing itself failed.

    None matters: a workspace that cannot be listed must not be reported
    as "everything is missing" -- the gate would fail a sound build on an
    infrastructure error. Callers treat None as indeterminate and let the
    build proceed ungated, exactly as it did before this gate existed.
    A listing over MAX_PROJECT_FILES is likewise indeterminate.
    """
    try:
        listing = fs.search_files(task_id, pattern="*", role=_GATE_ROLE)
        if type(listing) is str or type(listing) is bytes or type(listing) is dict:
            return None
        found: set[str] = set()
        count = 0
        for entry in listing:
            count += 1
            if count > MAX_PROJECT_FILES:
                return None
            path = _normalize(entry)
            if path:
                found.add(path)
        return found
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
    if type(files) is not dict or len(files) > MAX_IMPORT_FILES:
        return ["import check indeterminate: file set over bound"]
    clean: dict[str, str] = {}
    for raw_path, content in files.items():
        path = _normalize(raw_path)
        if (
            path
            and type(content) is str
            and len(content) <= _MAX_IMPORT_FILE_CHARS
        ):
            clean[path] = content
    files = clean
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
    return errors[:100]


_REPORT_KEY = secrets.token_bytes(32)


def _canonical_paths(value: Any) -> list[str] | None:
    if type(value) is not list or len(value) > MAX_EXPECTED_MODULES:
        return None
    out: list[str] = []
    seen: set[str] = set()
    for item in value:
        path = _normalize(item)
        if not path or path != item or path in seen:
            return None
        seen.add(path)
        out.append(path)
    return out


@dataclass
class CompletenessReport:
    """Gate-issued completeness evidence (UTP-042).

    A report is only ``complete`` when the gate issued it (HMAC token
    bound to every field, so ``dataclasses.replace``/mutation cannot
    flip it) AND its fields are mutually consistent: present/missing
    partition expected, healed is a subset of present, rejections
    name only missing paths with safe reasons.  A hand-forged or
    inconsistent report (2/2 present with 1 missing; 0 declared with
    5 present) is never complete and its fields are never echoed.
    """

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
    manifest_overflow: bool = False
    _token: str = field(default="", init=False, repr=False, compare=False)

    def _canonical(self) -> dict[str, Any] | None:
        expected = _canonical_paths(self.expected)
        healed = _canonical_paths(self.healed)
        missing = _canonical_paths(self.missing)
        present = _canonical_paths(self.present)
        if expected is None or healed is None or missing is None or present is None:
            return None
        if type(self.indeterminate) is not bool:
            return None
        if type(self.manifest_overflow) is not bool:
            return None
        if self.manifest_overflow and not self.indeterminate:
            return None
        if type(self.import_errors) is not list or len(self.import_errors) > 100:
            return None
        for error in self.import_errors:
            if not _is_safe_reason(error) and not (
                type(error) is str
                and len(error) <= MAX_REASON_CHARS
                and not _contains_credential(error)
                and all(ord(c) >= 32 and ord(c) != 127 for c in error)
            ):
                return None
        if type(self.repair_rejections) is not dict:
            return None
        if len(self.repair_rejections) > MAX_EXPECTED_MODULES:
            return None
        expected_set, present_set = set(expected), set(present)
        missing_set, healed_set = set(missing), set(healed)
        if not present_set <= expected_set or not missing_set <= expected_set:
            return None
        if present_set & missing_set or not healed_set <= present_set:
            return None
        # Present+missing partition expected, except a listing-failure
        # indeterminate report which knows neither.
        if present_set | missing_set != expected_set and not (
            self.indeterminate and not present and not missing and not healed
        ):
            return None
        for path, reason in self.repair_rejections.items():
            if path not in missing_set or not _is_safe_reason(reason):
                return None
        return {
            "expected": expected,
            "healed": healed,
            "missing": missing,
            "import_errors": list(self.import_errors),
            "indeterminate": self.indeterminate,
            "present": present,
            "repair_rejections": dict(sorted(self.repair_rejections.items())),
            "manifest_overflow": self.manifest_overflow,
        }

    def _expected_token(self) -> str:
        canonical = self._canonical()
        if canonical is None:
            return ""
        try:
            payload = json.dumps(
                canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            ).encode("utf-8")
        except (UnicodeEncodeError, ValueError, TypeError):
            return ""
        return hmac.new(_REPORT_KEY, payload, hashlib.sha256).hexdigest()

    @property
    def _issued_and_consistent(self) -> bool:
        expected = self._expected_token()
        return (
            bool(expected)
            and type(self._token) is str
            and self._token.isascii()
            and hmac.compare_digest(self._token, expected)
        )

    @property
    def declared_count(self) -> int:
        canonical = _canonical_paths(self.expected)
        return len(canonical) if canonical is not None else 0

    @property
    def present_count(self) -> int:
        expected = _canonical_paths(self.expected)
        present = _canonical_paths(self.present)
        if expected is None or present is None:
            return 0
        return len(set(present) & set(expected))

    @property
    def complete(self) -> bool:
        return (
            self._issued_and_consistent
            and not self.indeterminate
            and not self.manifest_overflow
            and not self.missing
            and not self.import_errors
        )

    def failure_message(self) -> str:
        if not self._issued_and_consistent:
            return (
                "Module completeness gate (UTP-042): completeness "
                "evidence is invalid or unissued; the build does not "
                "settle on it."
            )
        parts: list[str] = []
        if self.manifest_overflow:
            parts.append(
                "Module completeness gate (UTP-042): declared-file "
                f"manifest exceeds the {MAX_MANIFEST_ENTRIES}-entry "
                "bound; completeness is indeterminate and the build "
                "does not settle on a truncated manifest."
            )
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
        if self.indeterminate and not parts:
            parts.append(
                "Module completeness gate (UTP-042): completeness is "
                "indeterminate; the build does not settle on it."
            )
        return " ".join(parts)


def _issue_report(**kwargs: Any) -> CompletenessReport:
    report = CompletenessReport(**kwargs)
    report._token = report._expected_token()
    return report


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
        py_files = sorted(p for p in present if p.endswith(".py"))
        if len(py_files) > MAX_IMPORT_FILES:
            return ["import check indeterminate: file set over bound"]
        contents: dict[str, str] = {}
        for path in py_files:
            try:
                content = fs.read_file(task_id, path, role=_GATE_ROLE)
            except Exception:
                continue
            if type(content) is str and len(content) <= _MAX_IMPORT_FILE_CHARS:
                contents[path] = content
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
        if (
            type(task_id) is not str
            or not task_id
            or len(task_id) > 256
            or any(ord(c) < 32 or ord(c) == 127 for c in task_id)
            or _contains_credential(task_id)
        ):
            return _issue_report(indeterminate=True)
        fs = self.engine.fs
        manifest, manifest_overflow = _read_manifest_files(fs, task_id)
        expected, expected_overflow = _expected_modules(
            goal,
            requirements,
            manifest,
            include_test_files=include_test_files,
        )
        overflow = manifest_overflow or expected_overflow
        present = project_files(fs, task_id)
        # TASK-P22-03-FIX (F1): verify intra-project imports resolve even
        # when no module is expected -- the leg-2 goal named no .py paths,
        # so the existence gate stayed silent while the generated files
        # disagreed with each other. A listing failure leaves the check
        # unrun (indeterminate), never a false failure.
        import_errors = self._check_imports(fs, task_id, present) if present is not None else []
        if not expected and not overflow:
            report = _issue_report(import_errors=import_errors)
            await self._record(task_id, report)
            return report

        if present is None:
            logger.error(
                "[Task %s] Module completeness gate could not list the "
                "project files; proceeding ungated rather than failing a "
                "build on a listing error",
                task_id,
            )
            report = _issue_report(
                expected=expected,
                import_errors=import_errors,
                indeterminate=True,
                manifest_overflow=overflow,
            )
            await self._record(task_id, report)
            return report

        missing = [m for m in expected if m not in present]
        healed: list[str] = []
        repair_rejections: dict[str, str] = {}
        heal_attempted = False
        present_after: set[str] | None = None
        if missing:
            heal_attempted = True
            create = self._create_module or self._create_via_recovery
            claimed: list[str] = []
            for target in missing:
                try:
                    result = await create(task_id, target)
                except Exception:
                    # A broken route must not crash the build; its
                    # exception text is never echoed (UTP-042).
                    repair_rejections[target] = "repair route failed"
                    continue
                if type(result) not in (tuple, list) or len(result) != 2:
                    repair_rejections[target] = (
                        "repair route returned an invalid status"
                    )
                    continue
                ok, message = result
                # Exact bool only: ok=NaN / 1 / "yes" never counts as
                # healed (UTP-042).
                if type(ok) is not bool:
                    repair_rejections[target] = (
                        "repair route returned an invalid status"
                    )
                elif ok:
                    claimed.append(target)
                    logger.info(
                        "[Task %s] Module completeness gate created "
                        "missing module '%s' via the create route",
                        task_id,
                        target,
                    )
                else:
                    repair_rejections[target] = _safe_reason(message)
                    logger.warning(
                        "[Task %s] Module completeness gate could not "
                        "create '%s'",
                        task_id,
                        target,
                    )
            # Trust the disk, not the route's claim: a creation that
            # reported success but left no file has not healed anything.
            present_after = project_files(fs, task_id)
            if present_after is not None:
                missing = [m for m in expected if m not in present_after]
                healed = [h for h in claimed if h not in missing]
                for target in missing:
                    repair_rejections.setdefault(
                        target,
                        "create route reported success but no file exists on disk",
                    )
            else:
                # Re-list failed: cannot trust heal claims.
                healed = []
                for target in missing:
                    repair_rejections.setdefault(
                        target,
                        "post-heal re-list failed; presence indeterminate",
                    )

        # Re-check imports against the post-heal disk when healing ran:
        # a creation that left a real file may resolve an import the
        # pre-heal check flagged, and only the final disk is the truth.
        if heal_attempted:
            import_errors = (
                self._check_imports(fs, task_id, present_after)
                if present_after is not None
                else []
            )
        final_present_set = (
            present_after if heal_attempted and present_after is not None else present
        )
        report = _issue_report(
            indeterminate=bool(overflow or (heal_attempted and present_after is None)),
            manifest_overflow=overflow,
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
                    "indeterminate": report.indeterminate,
                    "manifest_overflow": report.manifest_overflow,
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
                        "manifest_overflow": report.manifest_overflow,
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
