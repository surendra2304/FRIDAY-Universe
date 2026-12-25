"""UTP-183: validate a delivered program's actual local response contract.

- A compatible artifact's typed output validates, including nested
  structures and genuine empty values (``""``, ``[]``, ``{}``, ``0``
  are present values, not missing ones).
- Malformed output fails explicitly, with a named reason per path.
- An incompatible decoder fails the real fixture even when a mocked
  decoder would report green: contract version and decoder identity
  must match, and the evidence source must be the actual local
  response, not a mock.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Mapping

_TYPES: dict[str, type | tuple[type, ...]] = {
    "str": str,
    "int": int,
    "float": (int, float),
    "bool": bool,
    "list": list,
    "dict": dict,
}


@dataclass(frozen=True)
class ResponseContractResult:
    valid: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    decoder_compatible: bool = False
    evidence_source: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "reasons": list(self.reasons),
            "decoder_compatible": self.decoder_compatible,
            "evidence_source": self.evidence_source,
        }


def _check(value: Any, spec: Any, path: str, reasons: list[str]) -> None:
    if isinstance(spec, Mapping):
        if not isinstance(value, Mapping):
            reasons.append(f"{path}: expected object, got {type(value).__name__}")
            return
        for key, subspec in spec.items():
            if key not in value:
                reasons.append(f"{path}.{key}: missing")
            else:
                _check(value[key], subspec, f"{path}.{key}", reasons)
        return
    if isinstance(spec, list):
        if not isinstance(value, list):
            reasons.append(f"{path}: expected list, got {type(value).__name__}")
            return
        if spec:
            for index, item in enumerate(value):
                _check(item, spec[0], f"{path}[{index}]", reasons)
        return
    expected = _TYPES.get(str(spec))
    if expected is None:
        reasons.append(f"{path}: unknown schema type {spec!r}")
        return
    # bool is an int subclass; True is not an int output, 1 is not bool.
    if spec == "int" and isinstance(value, bool):
        reasons.append(f"{path}: expected int, got bool")
        return
    if spec == "bool" and not isinstance(value, bool):
        reasons.append(f"{path}: expected bool, got {type(value).__name__}")
        return
    if spec == "float" and isinstance(value, bool):
        reasons.append(f"{path}: expected float, got bool")
        return
    if spec == "float" and isinstance(value, float) and not math.isfinite(value):
        reasons.append(f"{path}: expected finite float, got {value!r}")
        return
    if not isinstance(value, expected):
        reasons.append(
            f"{path}: expected {spec}, got {type(value).__name__}"
        )


def validate_response_contract(
    artifact: Mapping[str, Any],
    *,
    expected_contract_version: str,
    expected_decoder: str,
    schema: Mapping[str, Any],
) -> ResponseContractResult:
    """Validate an actual local response artifact against its contract."""
    reasons: list[str] = []
    if not isinstance(artifact, Mapping):
        return ResponseContractResult(
            valid=False, reasons=("artifact: expected object",)
        )

    evidence_source = artifact.get("evidence_source")
    evidence_source = (
        evidence_source if isinstance(evidence_source, str) else None
    )
    decoder_compatible = True
    if artifact.get("contract_version") != expected_contract_version:
        decoder_compatible = False
        reasons.append(
            f"contract_version {artifact.get('contract_version')!r} != "
            f"expected {expected_contract_version!r}; incompatible decoder"
        )
    if artifact.get("decoder") != expected_decoder:
        decoder_compatible = False
        reasons.append(
            f"decoder {artifact.get('decoder')!r} != expected "
            f"{expected_decoder!r}; incompatible decoder"
        )
    if evidence_source != "actual_local":
        decoder_compatible = False
        reasons.append(
            f"evidence_source {evidence_source!r} is not 'actual_local'; "
            "mocked green does not validate the real fixture"
        )

    if "output" not in artifact:
        reasons.append("output: missing")
    else:
        _check(artifact["output"], schema, "output", reasons)

    return ResponseContractResult(
        valid=not reasons,
        reasons=tuple(reasons),
        decoder_compatible=decoder_compatible,
        evidence_source=evidence_source,
    )
