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
import hmac
import json
import math
import re
import secrets
import threading
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





MIN_EXAMPLES = 3
MAX_EXAMPLES = 1000
GRADER_VERSION = "required-fields-v1"
_RESULT_SECRET = secrets.token_bytes(32)
_SECRET_SHAPED = re.compile(
    r"(sk[-_]|sk_live_|ghp_|gho_|github_pat_|bearer[-_ ]|eyj|akia|xox[baprs]-|"
    r"-----begin|secret|token|password|api[-_ ]?key)",
    re.IGNORECASE,
)


class PromptVersionError(ValueError):
    """Typed failure for registry/comparison misuse."""


def _clean(value, label):
    if type(value) is not str or len(value) > 512:
        raise PromptVersionError(f"{label} must be text")
    cleaned = unicodedata.normalize("NFKC", value).strip().casefold()
    if (
        not cleaned
        or len(cleaned) > 512
        or any(unicodedata.category(ch).startswith("C") for ch in cleaned)
        or _screen_shaped(cleaned)
    ):
        raise PromptVersionError(f"{label} is invalid")
    return re.sub(r"[-_.]+", "-", cleaned)


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _safe_value(value: Any, depth: int = 0, budget: list[int] | None = None) -> Any:
    """Return a JSON-safe exact-type copy, or raise ValueError.

    Bounds depth/items/text/integer magnitude and rejects hostile
    subclasses, non-finite floats and surrogates, so canonicalisation can
    never raise a raw conversion error or echo caller text.
    """
    if budget is None:
        budget = [1000]
    budget[0] -= 1
    if budget[0] < 0 or depth > 10:
        raise ValueError("value too large")
    if value is None or type(value) is bool:
        return value
    if type(value) is int:
        if value.bit_length() > 4096:
            raise ValueError("integer too large")
        return value
    if type(value) is float:
        if not math.isfinite(value):
            raise ValueError("float not finite")
        return value
    if type(value) is str:
        if len(value) > 100000 or "\x00" in value or any(
            0xD800 <= ord(ch) <= 0xDFFF for ch in value
        ):
            raise ValueError("text invalid")
        return value
    if type(value) is dict:
        if len(value) > 1000:
            raise ValueError("mapping too large")
        out = {}
        for key, item in value.items():
            if type(key) is not str or not key or len(key) > 512 or "\x00" in key or any(
                0xD800 <= ord(ch) <= 0xDFFF for ch in key
            ):
                raise ValueError("key invalid")
            out[key] = _safe_value(item, depth + 1, budget)
        return out
    if type(value) in (list, tuple):
        if len(value) > 1000:
            raise ValueError("sequence too large")
        return [_safe_value(item, depth + 1, budget) for item in value]
    raise ValueError("value type unsupported")


def _canonical(value: Any) -> str:
    return json.dumps(
        _safe_value(value), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    )


@dataclass(frozen=True)
class PromptVersion:
    name: str
    version: str
    template: str
    required_fields: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", _clean(self.name, "prompt name"))
        object.__setattr__(self, "version", _clean(self.version, "prompt version"))
        if (
            type(self.template) is not str
            or not self.template.strip()
            or len(self.template) > 100000
            or "\x00" in self.template
            or any(0xD800 <= ord(ch) <= 0xDFFF for ch in self.template)
        ):
            raise PromptVersionError("prompt template invalid")
        if type(self.required_fields) not in (tuple, list) or len(self.required_fields) > 100:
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
        if type(self.payload) is not dict or type(self.expected) is not dict:
            raise PromptVersionError("example payload/expected malformed")
        try:
            payload = _safe_value(copy.deepcopy(self.payload))
            expected_raw = _safe_value(copy.deepcopy(self.expected))
        except Exception:
            raise PromptVersionError("example payload/expected malformed") from None
        if not expected_raw:
            raise PromptVersionError("example must declare at least one required field")
        expected = {}
        for key, value in expected_raw.items():
            cleaned_key = _clean(key, "expected field")
            if cleaned_key in expected:
                raise PromptVersionError("expected fields must be unique")
            expected[cleaned_key] = value
        object.__setattr__(self, "payload", payload)
        object.__setattr__(self, "expected", expected)


@dataclass(frozen=True)
class GradeResult:
    passed: bool
    breached_required: tuple[str, ...]
    grader_version: str = GRADER_VERSION


def grade_required_fields(output: Any, example: PromptExample) -> GradeResult:
    """Deterministic grader: every required field present with exact value."""
    breached_all = tuple(sorted(example.expected))
    if type(output) is not dict:
        return GradeResult(False, breached_all)
    try:
        safe_output = _safe_value(output)
    except Exception:
        return GradeResult(False, breached_all)
    breached = tuple(
        sorted(
            name
            for name, want in example.expected.items()
            if name not in safe_output
            or type(safe_output[name]) is not type(want)
            or safe_output[name] != want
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


def _row_binding(row: Any) -> list[Any] | None:
    if type(row) is not ComparisonRow:
        return None
    strings = (
        row.prompt_name, row.prompt_version, row.prompt_digest, row.fixture_id,
        row.fixture_version, row.kind, row.grader_version, row.input_digest,
        row.output_digest, row.error,
    )
    if any(type(v) is not str or len(v) > 512 for v in strings):
        return None
    if type(row.passed) is not bool or type(row.breached_required) is not tuple:
        return None
    if len(row.breached_required) > 100 or any(
        type(v) is not str or len(v) > 512 for v in row.breached_required
    ):
        return None
    return [*strings, row.passed, list(row.breached_required)]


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

    def _binding(self) -> str | None:
        strings = (
            self.decision, self.reason, self.baseline_version,
            self.candidate_version, self.live_default_before, self.live_default_after,
        )
        if any(type(v) is not str or len(v) > 4096 for v in strings):
            return None
        if type(self.rows) is not tuple or len(self.rows) > 2 * MAX_EXAMPLES:
            return None
        rows = [_row_binding(row) for row in self.rows]
        if any(row is None for row in rows):
            return None
        try:
            payload = _canonical([*strings, rows])
        except Exception:
            return None
        return hmac.new(_RESULT_SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    @property
    def promotable(self) -> bool:
        try:
            binding = self._binding()
            return (
                self.decision == "evidence_candidate"
                and type(self._token) is str
                and binding is not None
                and hmac.compare_digest(self._token, binding)
            )
        except Exception:
            return False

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
        if type(prompt) is not PromptVersion:
            raise PromptVersionError("prompt malformed")
        # Reconstruct so a forged/mutated instance cannot enter the registry.
        prompt = PromptVersion(prompt.name, prompt.version, prompt.template, prompt.required_fields)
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
        canonical = _clean(name, "prompt name")
        with self._lock:
            return tuple(sorted(v for (n, v) in self._versions if n == canonical))

    def set_live_default(self, name: str, version: str) -> None:
        """Explicit operator action; comparisons never call this."""
        canonical_name = _clean(name, "prompt name")
        canonical_version = _clean(version, "prompt version")
        self.get(canonical_name, canonical_version)
        with self._lock:
            self._live_default[canonical_name] = canonical_version

    def live_default(self, name: str) -> str:
        try:
            canonical = _clean(name, "prompt name")
        except PromptVersionError:
            return ""
        with self._lock:
            return self._live_default.get(canonical, "")

    def _snapshot(self):
        with self._lock:
            versions = {
                key: (p.name, p.version, p.template, tuple(p.required_fields))
                for key, p in self._versions.items()
            }
            return versions, dict(self._live_default)

    def _restore_if_mutated(self, snapshot) -> bool:
        versions_before, defaults_before = snapshot
        with self._lock:
            try:
                current = {
                    key: (p.name, p.version, p.template, tuple(p.required_fields))
                    for key, p in self._versions.items()
                }
            except Exception:
                current = None
            mutated = current != versions_before or self._live_default != defaults_before
            if mutated:
                self._versions = {
                    key: PromptVersion(*fields) for key, fields in versions_before.items()
                }
                self._live_default = dict(defaults_before)
            return mutated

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
        def issued(decision, reason, base="", cand="", rows=(), before="", after=""):
            result = ComparisonResult(decision, reason, base, cand, rows, before, after)
            object.__setattr__(result, "_token", result._binding())
            return result

        try:
            canonical_name = _clean(name, "prompt name")
            canonical_baseline = _clean(baseline_version, "prompt version")
            canonical_candidate = _clean(candidate_version, "prompt version")
        except PromptVersionError:
            return issued("invalid_input", "prompt identity invalid")
        before = self.live_default(canonical_name)

        def finish(decision: str, reason: str, rows: tuple[ComparisonRow, ...] = ()) -> ComparisonResult:
            return issued(
                decision, reason, canonical_baseline, canonical_candidate, rows,
                before, self.live_default(canonical_name),
            )

        try:
            baseline = self.get(canonical_name, canonical_baseline)
            candidate = self.get(canonical_name, canonical_candidate)
        except PromptVersionError:
            return finish("invalid_input", "unknown prompt version")
        if canonical_baseline == canonical_candidate:
            return finish("invalid_input", "baseline and candidate versions are identical")
        if type(min_examples) is not int or not MIN_EXAMPLES <= min_examples <= MAX_EXAMPLES:
            return finish("invalid_input", "min_examples out of bounds")
        if not callable(runner):
            return finish("invalid_input", "runner malformed")
        if type(examples) in (str, bytes, dict):
            return finish("invalid_input", "examples malformed")
        bounded: list[PromptExample] = []
        try:
            iterator = iter(examples)
            for _ in range(MAX_EXAMPLES + 1):
                try:
                    item = next(iterator)
                except StopIteration:
                    break
                bounded.append(item)
        except BaseException:
            return finish("invalid_input", "examples malformed")
        if len(bounded) > MAX_EXAMPLES:
            return finish("invalid_input", f"examples exceed maximum {MAX_EXAMPLES}")
        canonical_examples: list[PromptExample] = []
        for example in bounded:
            if type(example) is not PromptExample:
                return finish("invalid_input", "examples malformed")
            try:
                canonical_examples.append(PromptExample(
                    example.fixture_id, example.fixture_version, example.kind,
                    copy.deepcopy(example.payload), copy.deepcopy(example.expected),
                ))
            except Exception:
                return finish("invalid_input", "examples malformed")
        examples = canonical_examples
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

        snapshot = self._snapshot()
        rows: list[ComparisonRow] = []
        mutated = False
        try:
            for prompt in (baseline, candidate):
                for example in examples:
                    error = ""
                    output: Any = None
                    isolated_prompt = PromptVersion(
                        prompt.name, prompt.version, prompt.template, prompt.required_fields)
                    try:
                        isolated = PromptExample(
                            example.fixture_id, example.fixture_version,
                            example.kind, copy.deepcopy(example.payload),
                            copy.deepcopy(example.expected))
                        output = runner(isolated_prompt, isolated)
                    except BaseException as exc:  # runner failure is a breached row, not a pass
                        label = type(exc).__name__
                        error = label if type(exc).__module__ == "builtins" else "runner_failed"
                    prompt_mutated = (
                        (isolated_prompt.name, isolated_prompt.version,
                         isolated_prompt.template, tuple(isolated_prompt.required_fields))
                        != (prompt.name, prompt.version, prompt.template, prompt.required_fields)
                    )
                    if prompt_mutated or self._restore_if_mutated(snapshot):
                        mutated = True
                    if error:
                        grade = GradeResult(False, tuple(sorted(example.expected)))
                        output_digest = ""
                    else:
                        grade = grade_required_fields(output, example)
                        try:
                            output_digest = _digest(_canonical(output))
                        except Exception:
                            grade = GradeResult(False, tuple(sorted(example.expected)))
                            error = "invalid_output"
                            output_digest = ""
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
                            input_digest=_digest(_canonical(example.payload)),
                            output_digest=output_digest,
                            error=error,
                        )
                    )
                    if mutated:
                        break
                if mutated:
                    break
        finally:
            if self._restore_if_mutated(snapshot):
                mutated = True
        if mutated:
            return finish("blocked", "runner mutated prompt or registry; restored", tuple(rows))
        candidate_rows = [r for r in rows if r.prompt_version == canonical_candidate]
        baseline_rows = [r for r in rows if r.prompt_version == canonical_baseline]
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
