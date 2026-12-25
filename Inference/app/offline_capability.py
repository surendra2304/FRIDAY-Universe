"""UTP-216: offline capability with limited memory (Inference).

Supported local operations run entirely in-process, inside a hard byte
budget for both the input and the result cache. Unsupported operations
return a typed, explanatory result. No remote call is ever made in
offline mode; a mock handler is used only when explicitly permitted.
"""

from __future__ import annotations

import copy
import hashlib
import math
import re
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

SUPPORTED_OPERATIONS = (
    "normalize_text",
    "estimate_tokens",
    "extract_keywords",
    "extractive_summary",
    "classify_sentiment",
    "content_hash",
)

UNSUPPORTED_OPERATIONS = (
    "provider_completion",
    "generate_text",
    "translate",
    "remote_embedding",
    "web_search",
    "image_generation",
)

_POSITIVE = {"good", "great", "excellent", "happy", "love", "best", "win", "success"}
_NEGATIVE = {"bad", "terrible", "awful", "sad", "hate", "worst", "fail", "error"}
_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "for",
    "on", "with", "as", "at", "by", "this", "that", "be", "are", "was",
}
_WORD_RE = re.compile(r"[a-z0-9']+")
_SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?")
_ENTRY_OVERHEAD_BYTES = 64


@dataclass
class OfflineResult:
    status: str
    operation: str
    output: Any = None
    explanation: str = ""
    remote_call_made: bool = False
    mock_used: bool = False
    cache_hit: bool = False
    memory_bytes_used: int = 0

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "operation": self.operation,
            "output": self.output,
            "explanation": self.explanation,
            "remote_call_made": self.remote_call_made,
            "mock_used": self.mock_used,
            "cache_hit": self.cache_hit,
            "memory_bytes_used": self.memory_bytes_used,
        }


def _is_valid_text(value: Any) -> bool:
    return isinstance(value, str)


def _is_valid_limit(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, int):
        return False
    return 0 < value <= 1000


class OfflineCapabilityEngine:
    """Deterministic local operations under a hard memory budget.

    ``remote_call`` may be injected by a caller that also runs online;
    in offline mode it is never invoked. ``mock_handler`` is invoked
    for unsupported operations only when ``allow_mock`` is True.
    """

    def __init__(
        self,
        memory_budget_bytes: int = 65536,
        allow_mock: bool = False,
        mock_handler: Optional[Callable[[str, Any], Any]] = None,
        remote_call: Optional[Callable[[str, Any], Any]] = None,
    ) -> None:
        if (
            isinstance(memory_budget_bytes, bool)
            or not isinstance(memory_budget_bytes, int)
            or memory_budget_bytes <= 0
        ):
            raise ValueError("memory_budget_bytes must be a positive int")
        if not isinstance(allow_mock, bool):
            raise ValueError("allow_mock must be a bool; only True permits a mock")
        self.memory_budget_bytes = memory_budget_bytes
        self.allow_mock = allow_mock
        self._mock_handler = mock_handler
        self._remote_call = remote_call  # never called while offline
        self._cache: "OrderedDict[str, tuple[Any, int]]" = OrderedDict()
        self._cache_bytes = 0

    @property
    def cache_bytes_used(self) -> int:
        return self._cache_bytes

    def supported_operations(self) -> tuple:
        return SUPPORTED_OPERATIONS

    def run(self, operation: Any, payload: Any = None) -> OfflineResult:
        if isinstance(operation, str):
            operation = operation.strip()
        if not isinstance(operation, str) or not operation:
            return OfflineResult(
                status="invalid_input",
                operation=str(operation),
                explanation="operation must be a non-empty string",
            )
        if operation in UNSUPPORTED_OPERATIONS or operation not in SUPPORTED_OPERATIONS:
            return self._unsupported(operation, payload)
        text, limit, error = self._parse_payload(payload)
        if error:
            return OfflineResult(
                status="invalid_input", operation=operation, explanation=error
            )
        input_bytes = len(text.encode("utf-8")) + _ENTRY_OVERHEAD_BYTES
        if input_bytes > self.memory_budget_bytes:
            return OfflineResult(
                status="memory_limit_exceeded",
                operation=operation,
                explanation=(
                    f"input needs {input_bytes} bytes, over the offline "
                    f"memory budget of {self.memory_budget_bytes} bytes; "
                    "no remote call was made"
                ),
                memory_bytes_used=self._cache_bytes,
            )
        key = hashlib.sha256(
            f"{operation}\0{limit}\0{text}".encode("utf-8")
        ).hexdigest()
        if key in self._cache:
            output, _size = self._cache[key]
            self._cache.move_to_end(key)
            return OfflineResult(
                status="ok",
                operation=operation,
                output=copy.deepcopy(output),
                cache_hit=True,
                memory_bytes_used=self._cache_bytes,
            )
        output = self._execute(operation, text, limit)
        self._store(key, output)
        return OfflineResult(
            status="ok",
            operation=operation,
            output=copy.deepcopy(output),
            memory_bytes_used=self._cache_bytes,
        )

    def _unsupported(self, operation: str, payload: Any) -> OfflineResult:
        if self.allow_mock and self._mock_handler is not None:
            try:
                output = self._mock_handler(operation, payload)
            except Exception as exc:  # mock failure stays typed, never remote
                return OfflineResult(
                    status="mock_error",
                    operation=operation,
                    explanation=f"explicitly permitted mock failed: {type(exc).__name__}",
                    mock_used=True,
                    memory_bytes_used=self._cache_bytes,
                )
            return OfflineResult(
                status="ok",
                operation=operation,
                output=output,
                explanation="served by explicitly permitted mock, not a remote call",
                mock_used=True,
                memory_bytes_used=self._cache_bytes,
            )
        reason = (
            "mock use was not explicitly permitted"
            if not self.allow_mock
            else "no mock handler was provided"
        )
        return OfflineResult(
            status="unsupported_offline",
            operation=operation,
            explanation=(
                f"'{operation}' needs a remote provider and cannot run "
                f"offline; {reason}, so no remote call was made. Supported "
                f"offline operations: {', '.join(SUPPORTED_OPERATIONS)}"
            ),
            memory_bytes_used=self._cache_bytes,
        )

    @staticmethod
    def _parse_payload(payload: Any) -> tuple:
        if isinstance(payload, str):
            return payload, 5, ""
        if isinstance(payload, dict):
            text = payload.get("text")
            limit = payload.get("limit", 5)
            if not _is_valid_text(text):
                return "", 5, "payload.text must be a string"
            if not _is_valid_limit(limit):
                return "", 5, "payload.limit must be an int between 1 and 1000"
            return text, limit, ""
        if isinstance(payload, float) and (math.isnan(payload) or math.isinf(payload)):
            return "", 5, "payload must be text or an object with a text field"
        return "", 5, "payload must be text or an object with a text field"

    def _store(self, key: str, output: Any) -> None:
        size = len(repr(output).encode("utf-8")) + _ENTRY_OVERHEAD_BYTES
        if size > self.memory_budget_bytes:
            return  # result too large to cache within budget; still returned
        while self._cache and self._cache_bytes + size > self.memory_budget_bytes:
            _old_key, (_old_output, old_size) = self._cache.popitem(last=False)
            self._cache_bytes -= old_size
        self._cache[key] = (copy.deepcopy(output), size)
        self._cache_bytes += size

    @staticmethod
    def _execute(operation: str, text: str, limit: int) -> Any:
        words = _WORD_RE.findall(text.lower())
        if operation == "normalize_text":
            return " ".join(text.split()).strip()
        if operation == "estimate_tokens":
            return {"estimated_tokens": max(1, math.ceil(len(text) / 4)) if text else 0,
                    "characters": len(text), "words": len(words)}
        if operation == "extract_keywords":
            counts: dict = {}
            for word in words:
                if word not in _STOPWORDS and len(word) > 2:
                    counts[word] = counts.get(word, 0) + 1
            ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            return [word for word, _count in ranked[:limit]]
        if operation == "extractive_summary":
            sentences = [s.strip() for s in _SENTENCE_RE.findall(text) if s.strip()]
            return " ".join(sentences[:limit])
        if operation == "classify_sentiment":
            positive = sum(1 for w in words if w in _POSITIVE)
            negative = sum(1 for w in words if w in _NEGATIVE)
            label = "positive" if positive > negative else (
                "negative" if negative > positive else "neutral")
            return {"label": label, "positive_hits": positive,
                    "negative_hits": negative}
        if operation == "content_hash":
            return hashlib.sha256(text.encode("utf-8")).hexdigest()
        raise AssertionError(f"unhandled supported operation {operation}")
