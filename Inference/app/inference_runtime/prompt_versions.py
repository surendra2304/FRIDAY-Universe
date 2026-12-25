"""UTP-077: compare versioned prompts before admitting a change.

A prompt change is admitted only as an *evidence candidate*: baseline and
candidate versions run against the same predetermined examples, every result
row ties to the prompt version (and its digest), the fixture id/version and
the grader version/result, and a breached required condition blocks
promotion.  A passing comparison never changes the live default by itself --
that stays an explicit, separate operator action.  No provider is called
here; the caller supplies the runner, so comparisons can use deterministic
local stubs and spend nothing.
"""

from __future__ import annotations

import copy
import hashlib
import json
import unicodedata
import threading
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

MIN_EXAMPLES = 3
_ISSUED = object()
GRADER_VERSION = "required-fields-v1"


class PromptVersionError(ValueError):
    """Typed failure for registry/comparison misuse."""


def _clean(value, label):
    if type(value) is not str:
        raise PromptVersionError(f"{label} must be text")
    cleaned = unicodedata.normalize("NFKC", value).strip().casefold()
    if not cleaned or len(cleaned) > 512 or any(
            unicodedata.category(ch).startswith("C") for ch in cleaned):
        raise PromptVersionError(f"{label} is invalid")
    return cleaned


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)


@dataclass(frozen=True)
class PromptVersion:
    name: str
    version: str
    template: str
    required_fields: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _clean(self.name, "prompt name"))
        object.__setattr__(self, "version", _clean(self.version, "prompt version"))
        if type(self.template) is not str or not self.template.strip() or len(self.template) > 100000:
            raise PromptVersionError("prompt template invalid")
        if type(self.required_fields) not in (tuple, list) or len(self.required_fields) > 1000:
            raise PromptVersionError("required_fields must be a sequence")
        fields = tuple(_clean(f, "required field") for f in self.required_fields)
        if len(set(fields)) != len(fields):
            raise PromptVersionError("required_fields must be unique")
        object.__setattr__(self, "required_fields", fields)

    @property
    def digest(self) -> str:
        return _digest(_canonical([self.name, self.version, self.template, list(self.required_fields)]))


@dataclass(frozen=True)
class PromptExample:
    """One predetermined safe example. ``expected`` maps each required
    output field to its exact expected value."""

    fixture_id: str
    fixture_version: str
    kind: str
    payload: Mapping[str, Any]
    expected: Mapping[str, Any]

    def __post_init__(self) -> None:
        object.__setattr__(self, "fixture_id", _clean(self.fixture_id, "fixture id"))
        object.__setattr__(self, "fixture_version", _clean(self.fixture_version, "fixture version"))
        object.__setattr__(self, "kind", _clean(self.kind, "fixture kind"))
        try:
            payload = copy.deepcopy(dict(self.payload.items()))
            expected = copy.deepcopy(dict(self.expected.items()))
        except Exception:
            raise PromptVersionError("example payload/expected malformed") from None
        if not expected:
            raise PromptVersionError("example must declare at least one required field")
        cleaned_expected = {}
        for k, v in expected.items():
            cleaned_key = _clean(k, "expected field")
            if cleaned_key in cleaned_expected:
                raise PromptVersionError("expected fields must be unique")
            cleaned_expected[cleaned_key] = v
        expected = cleaned_expected
        def _validate_keys(value):
            if isinstance(value, dict):
                for k, v in value.items():
                    _clean(k, "payload key")
                    _validate_keys(v)
            elif isinstance(value, (list, tuple)):
                for v in value:
                    _validate_keys(v)
        _validate_keys(payload)
        object.__setattr__(self, "payload", payload)
        object.__setattr__(self, "expected", expected)


@dataclass(frozen=True)
class GradeResult:
    passed: bool
    breached_required: tuple[str, ...]
    grader_version: str = GRADER_VERSION


def grade_required_fields(output: Any, example: PromptExample) -> GradeResult:
    """Deterministic grader: every required field present with exact value."""
    try:
        output = dict(output.items())
    except Exception:
        return GradeResult(False, tuple(sorted(example.expected)))
    breached = tuple(
        sorted(
            name
            for name, want in example.expected.items()
            if name not in output or type(output[name]) is not type(want)
            or output[name] != want
        )
    )
    return GradeResult(not breached, breached)


@dataclass(frozen=True)
class ComparisonRow:
    prompt_name: str
    prompt_version: str
    prompt_digest: str
    fixture_id: str
    fixture_version: str
    kind: str
    grader_version: str
    passed: bool
    breached_required: tuple[str, ...]
    input_digest: str
    output_digest: str
    error: str = ""

    def to_record(self) -> dict[str, Any]:
        """Redacted record: digests and field names only, never raw input/output."""
        return {
            "prompt_name": self.prompt_name,
            "prompt_version": self.prompt_version,
            "prompt_digest": self.prompt_digest,
            "fixture_id": self.fixture_id,
            "fixture_version": self.fixture_version,
            "kind": self.kind,
            "grader_version": self.grader_version,
            "passed": self.passed,
            "breached_required": list(self.breached_required),
            "input_digest": self.input_digest,
            "output_digest": self.output_digest,
            "error": self.error,
        }


@dataclass(frozen=True)
class ComparisonResult:
    decision: str  # evidence_candidate | blocked | insufficient_data | invalid_input
    reason: str
    baseline_version: str
    candidate_version: str
    rows: tuple[ComparisonRow, ...] = ()
    live_default_before: str = ""
    live_default_after: str = ""
    _token: object = field(default=None, repr=False, compare=False)

    @property
    def promotable(self) -> bool:
        return self._token is _ISSUED and self.decision == "evidence_candidate"

    def to_record(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "reason": self.reason,
            "baseline_version": self.baseline_version,
            "candidate_version": self.candidate_version,
            "live_default_before": self.live_default_before,
            "live_default_after": self.live_default_after,
            "rows": [row.to_record() for row in self.rows],
        }


Runner = Callable[[PromptVersion, PromptExample], Mapping[str, Any]]


class PromptRegistry:
    """Immutable versioned prompts with an explicit live default."""

    def __init__(self) -> None:
        self._versions: dict[tuple[str, str], PromptVersion] = {}
        self._live_default: dict[str, str] = {}
        self._lock = threading.RLock()

    def register(self, prompt: PromptVersion) -> PromptVersion:
        with self._lock:
            key = (prompt.name, prompt.version)
            existing = self._versions.get(key)
            if existing is not None:
                if existing.digest != prompt.digest:
                    raise PromptVersionError(
                        f"prompt {prompt.name}@{prompt.version} is immutable; "
                        "register a new version instead"
                    )
                return existing
            self._versions[key] = prompt
            return prompt

    def get(self, name: str, version: str) -> PromptVersion:
        key = (_clean(name, "prompt name"), _clean(version, "prompt version"))
        with self._lock:
            try:
                return self._versions[key]
            except KeyError:
                raise PromptVersionError("unknown prompt version") from None

    def versions(self, name: str) -> tuple[str, ...]:
        with self._lock:
            return tuple(sorted(v for (n, v) in self._versions if n == name))

    def set_live_default(self, name: str, version: str) -> None:
        """Explicit operator action; comparisons never call this."""
        self.get(name, version)
        with self._lock:
            self._live_default[name.strip()] = version.strip()

    def live_default(self, name: str) -> str:
        with self._lock:
            return self._live_default.get(name.strip() if isinstance(name,str) else name, "")

    def compare(
        self,
        name: str,
        baseline_version: str,
        candidate_version: str,
        examples: Sequence[PromptExample],
        runner: Runner,
        *,
        min_examples: int = MIN_EXAMPLES,
    ) -> ComparisonResult:
        before = self.live_default(name)
        versions_before = dict(self._versions)
        baseline = self.get(name, baseline_version)
        candidate = self.get(name, candidate_version)

        def finish(decision: str, reason: str, rows: tuple[ComparisonRow, ...] = ()) -> ComparisonResult:
            return ComparisonResult(
                decision=decision,
                reason=reason,
                baseline_version=baseline_version,
                candidate_version=candidate_version,
                rows=rows,
                live_default_before=before,
                live_default_after=self.live_default(name),
                _token=_ISSUED,
            )

        if baseline_version == candidate_version:
            return finish("invalid_input", "baseline and candidate versions are identical")
        if type(min_examples) is not int or min_examples < MIN_EXAMPLES:
            return finish("invalid_input", "min_examples below floor")
        try:
            examples = list(examples)
        except Exception:
            return finish("invalid_input", "examples malformed")
        if any(type(e) is not PromptExample for e in examples):
            return finish("invalid_input", "examples malformed")
        if not set(baseline.required_fields) <= set(candidate.required_fields):
            return finish("blocked", "candidate drops required fields")
        if len(examples) < min_examples:
            return finish(
                "insufficient_data",
                f"{len(examples)} example(s) below minimum {min_examples}; "
                "no winner is chosen on an incomparable sample",
            )
        seen: dict[str, str] = {}
        for example in examples:
            prior = seen.setdefault(example.fixture_id, example.fixture_version)
            if prior != example.fixture_version:
                return finish(
                    "invalid_input",
                    f"fixture {example.fixture_id} appears with multiple versions "
                    f"({prior} vs {example.fixture_version}); runs are incomparable",
                )
        if len(seen) != len(examples):
            return finish("invalid_input", "duplicate fixture ids; runs are incomparable")

        rows: list[ComparisonRow] = []
        for prompt in (baseline, candidate):
            for example in examples:
                error = ""
                output: Any = None
                try:
                    isolated = PromptExample(
                        example.fixture_id, example.fixture_version,
                        example.kind, copy.deepcopy(dict(example.payload)),
                        copy.deepcopy(dict(example.expected)))
                    output = runner(prompt, isolated)
                except Exception as exc:  # runner failure is a breached row, not a pass
                    label = type(exc).__name__
                    error = label if type(exc).__module__ == "builtins" else "runner_failed"
                grade = (
                    GradeResult(False, tuple(sorted(example.expected)))
                    if error
                    else grade_required_fields(output, example)
                )
                rows.append(
                    ComparisonRow(
                        prompt_name=prompt.name,
                        prompt_version=prompt.version,
                        prompt_digest=prompt.digest,
                        fixture_id=example.fixture_id,
                        fixture_version=example.fixture_version,
                        kind=example.kind,
                        grader_version=grade.grader_version,
                        passed=grade.passed,
                        breached_required=grade.breached_required,
                        input_digest=_digest(_canonical(dict(example.payload))),
                        output_digest=_digest(_canonical(output)) if output is not None else "",
                        error=error,
                    )
                )

        if self._versions != versions_before:
            with self._lock:
                self._versions = versions_before
            return finish("blocked", "runner mutated registry; restored", tuple(rows))
        if self.live_default(name) != before:
            with self._lock:
                if before:
                    self._live_default[name.strip()] = before
                else:
                    self._live_default.pop(name.strip(), None)
            return finish("blocked", "runner changed live default; restored", tuple(rows))
        candidate_rows = [r for r in rows if r.prompt_version == candidate_version]
        baseline_rows = [r for r in rows if r.prompt_version == baseline_version]
        breached = [r for r in candidate_rows if not r.passed]
        if breached:
            detail = "; ".join(
                f"{r.fixture_id} breached {','.join(r.breached_required) or 'runner'}"
                for r in breached
            )
            return finish("blocked", f"candidate breached required condition(s): {detail}", tuple(rows))
        candidate_passes = sum(r.passed for r in candidate_rows)
        baseline_passes = sum(r.passed for r in baseline_rows)
        if candidate_passes < baseline_passes:
            return finish(
                "blocked",
                f"candidate passed {candidate_passes}/{len(candidate_rows)} vs "
                f"baseline {baseline_passes}/{len(baseline_rows)}",
                tuple(rows),
            )
        return finish(
            "evidence_candidate",
            f"candidate passed {candidate_passes}/{len(candidate_rows)} required-field "
            f"checks vs baseline {baseline_passes}/{len(baseline_rows)} on identical "
            "fixtures; live default unchanged pending explicit promotion",
            tuple(rows),
        )
