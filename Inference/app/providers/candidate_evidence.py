"""UTP-098: comparable-evidence gate for candidate model admission.

A candidate model may only be *presented for approval* when its
measurement evidence is complete and comparable with the baseline:

- every result names the model id,
- every result names the fixture version, and it matches the baseline
  fixture version (a different fixture is not comparable evidence),
- every result names the number of graded examples, at or above the
  required minimum, and
- every result names the actual serve status, and the candidate itself
  actually served (``served``); a substituted, failed, or unknown
  outcome is not evidence about this candidate.

Anything incomplete stays *unqualified*: it is reported with explicit
reasons, it is never eligible for approval, and evaluating it never
mutates the catalogue.  Admission remains a separate, explicit
approval step; this gate only decides what may be presented for it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Sequence
import unicodedata

SERVED = "served"
_ISSUED = object()  # only evaluate_* can mint presentable evidence


@dataclass(frozen=True)
class CandidateEvidence:
    """Per-candidate verdict.  Every field is always named, even when
    the underlying measurement omitted it (then it is ``None`` and the
    omission is listed in ``reasons``)."""

    model_id: str | None
    fixture_version: str | None
    graded_examples: int | None
    serve_status: str | None
    qualified: bool
    eligible_for_approval: bool
    reasons: tuple[str, ...] = field(default_factory=tuple)
    catalogue_changed: bool = False
    _token: Any = field(default=None, repr=False, compare=False)

    def as_dict(self) -> dict[str, Any]:
        return {
            "model_id": self.model_id,
            "fixture_version": self.fixture_version,
            "graded_examples": self.graded_examples,
            "serve_status": self.serve_status,
            "qualified": self.qualified,
            "eligible_for_approval": self.eligible_for_approval,
            "reasons": list(self.reasons),
            "catalogue_changed": self.catalogue_changed,
        }


def _clean_str(value: Any) -> str | None:
    if type(value) is not str:
        return None
    if not value.strip() or value != value.strip() or len(value) > 512:
        return None
    if unicodedata.normalize("NFKC", value) != value:
        return None
    if any(unicodedata.category(ch)[0] == "C" for ch in value):
        return None
    return value


def _clean_count(value: Any) -> int | None:
    # bool is an int subclass; True is not a graded-example count.
    if isinstance(value, bool) or not isinstance(value, int) or value > 1000000:
        return None
    return value


def evaluate_candidate(
    measurement: Mapping[str, Any],
    *,
    baseline_fixture_version: str,
    minimum_graded_examples: int,
) -> CandidateEvidence:
    """Judge one measurement result against the comparable-evidence bar."""
    if not _clean_str(baseline_fixture_version):
        raise ValueError("baseline_fixture_version must be named")
    if (
        isinstance(minimum_graded_examples, bool)
        or not isinstance(minimum_graded_examples, int)
        or minimum_graded_examples <= 0
    ):
        raise ValueError("minimum_graded_examples must be a positive int")

    if not isinstance(measurement, Mapping):
        measurement = {}
    try:
        model_id = _clean_str(measurement.get("model_id"))
        fixture_version = _clean_str(measurement.get("fixture_version"))
        graded_examples = _clean_count(measurement.get("graded_examples"))
        serve_status = _clean_str(measurement.get("serve_status"))
    except Exception:
        model_id = fixture_version = serve_status = None
        graded_examples = None

    reasons: list[str] = []
    if model_id is None:
        reasons.append("model_id missing")
    if fixture_version is None:
        reasons.append("fixture_version missing")
    elif fixture_version != baseline_fixture_version.strip():
        reasons.append("fixture_version is not the baseline; "
                       "evidence is not comparable")
    if graded_examples is None:
        reasons.append("graded_examples missing or not an integer count")
    elif graded_examples < minimum_graded_examples:
        reasons.append(
            f"graded_examples {graded_examples} below required "
            f"minimum {minimum_graded_examples}"
        )
    if serve_status is None:
        reasons.append("serve_status missing")
    elif serve_status != SERVED:
        reasons.append("serve_status is not 'served'; the candidate "
                       "itself did not serve")

    qualified = not reasons
    return CandidateEvidence(
        model_id=model_id,
        fixture_version=fixture_version,
        graded_examples=graded_examples,
        serve_status=serve_status,
        qualified=qualified,
        eligible_for_approval=qualified,
        reasons=tuple(reasons),
        catalogue_changed=False,
        _token=_ISSUED,
    )


def evaluate_candidates(
    measurements: Iterable[Mapping[str, Any]],
    *,
    baseline_fixture_version: str,
    minimum_graded_examples: int,
    catalogue: Sequence[Any] | None = None,
) -> list[CandidateEvidence]:
    """Judge every result.  The catalogue is read-only here: incomplete
    or complete evidence alike never silently changes it.  Only a
    fully supported candidate comes back eligible for approval."""
    # Deliberately never mutated; accepted so callers can pass the live
    # catalogue and verify by identity/equality that it is untouched.
    _ = catalogue
    if measurements is None or isinstance(measurements, (str, bytes, Mapping)):
        return []
    try:
        items = list(measurements)
    except Exception:
        return []
    results = []
    seen_models = set()
    for measurement in items:
        result = evaluate_candidate(
            measurement,
            baseline_fixture_version=baseline_fixture_version,
            minimum_graded_examples=minimum_graded_examples,
        )
        if result.model_id and result.model_id.lower() in seen_models:
            result = CandidateEvidence(
                model_id=result.model_id,
                fixture_version=result.fixture_version,
                graded_examples=result.graded_examples,
                serve_status=result.serve_status,
                qualified=False, eligible_for_approval=False,
                reasons=result.reasons + ("duplicate model measurement",),
                catalogue_changed=False, _token=_ISSUED)
            # Conflicting duplicate revokes the earlier eligibility.
            results = [
                CandidateEvidence(
                    model_id=r.model_id,
                    fixture_version=r.fixture_version,
                    graded_examples=r.graded_examples,
                    serve_status=r.serve_status,
                    qualified=False, eligible_for_approval=False,
                    reasons=r.reasons + ("conflicting duplicate measurement",),
                    catalogue_changed=False, _token=_ISSUED)
                if r.model_id and result.model_id and r.model_id.lower() == result.model_id.lower() else r
                for r in results]
        seen_models.add(result.model_id.lower() if result.model_id else None)
        results.append(result)
    return results


def present_for_approval(
    results: Iterable[CandidateEvidence],
) -> list[CandidateEvidence]:
    """Only fully supported candidates may be presented for approval."""
    if results is None or isinstance(results, (str, bytes, Mapping)):
        return []
    try:
        items = list(results)
    except Exception:
        return []
    presented = []
    for r in items:
        if not isinstance(r, CandidateEvidence):
            continue
        if (r._token is _ISSUED
                and r.qualified is True and r.eligible_for_approval is True
                and _clean_str(r.model_id) and _clean_str(r.fixture_version)
                and (_clean_count(r.graded_examples) or 0) > 0
                and r.serve_status == SERVED and not r.reasons):
            presented.append(r)
    return presented
