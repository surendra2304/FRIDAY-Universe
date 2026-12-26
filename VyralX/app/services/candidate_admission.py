"""Versioned pre-render admission for supervised subtitle-Short candidates.

This module only evaluates supplied observations and hands eligible metadata to a
caller-owned queue. It performs no discovery, download, render, upload, or account
operation.
"""
from __future__ import annotations

import math
from typing import Any, Callable

from app.config import get_settings
from app.services.held_render_qa import TRUE_PEAK_MAX_DBFS

POLICY_REVISION = "subtitle-short-candidate-v1"
_REQUIRED_OBSERVATIONS = {
    "caption_track_count",
    "bgm_present",
    "watermark_verified",
    "integrated_loudness_lufs",
    "true_peak_dbfs",
}


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def evaluate_candidate(candidate: dict[str, Any], *, settings=None) -> dict[str, Any]:
    """Return one fail-closed gate receipt for a discovered candidate."""
    settings = settings or get_settings()
    candidate = candidate if isinstance(candidate, dict) else {}
    candidate_id = str(candidate.get("candidate_id") or candidate.get("video_id") or "").strip()
    candidate_class = str(candidate.get("candidate_class") or "subtitle_short").strip()
    observations = candidate.get("gate_observations")
    observations = dict(observations) if isinstance(observations, dict) else {}
    permission = candidate.get("permission")
    permission = dict(permission) if isinstance(permission, dict) else {}
    format_metadata = candidate.get("format_metadata")
    format_metadata = dict(format_metadata) if isinstance(format_metadata, dict) else {}

    missing = sorted(_REQUIRED_OBSERVATIONS - observations.keys())
    caption_count = _number(observations.get("caption_track_count"))
    loudness = _number(observations.get("integrated_loudness_lufs"))
    true_peak = _number(observations.get("true_peak_dbfs"))
    loudness_min = float(settings.render_audio_loudness_min_lufs)
    loudness_max = float(settings.render_audio_loudness_max_lufs)

    gates: dict[str, dict[str, Any]] = {
        "candidate_id": {
            "passed": bool(candidate_id),
            "observed": candidate_id or None,
            "reason": "candidate_id_present" if candidate_id else "candidate_id_missing",
        },
        "permission": {
            "passed": permission.get("verified") is True
            and bool(str(permission.get("reference") or "").strip()),
            "observed": permission,
            "reason": "permission_verified" if permission.get("verified") is True
            and bool(str(permission.get("reference") or "").strip())
            else "permission_missing_or_unverified",
        },
        "measurements": {
            "passed": not missing,
            "observed": {"missing": missing},
            "reason": "all_gate_observations_present" if not missing else "gate_observations_missing",
        },
        "captions": {
            "passed": caption_count == (0.0 if candidate_class == "authored_audio" else 1.0),
            "observed": caption_count,
            "reason": (
                "no_burned_in_caption_overlay"
                if candidate_class == "authored_audio" and caption_count == 0.0
                else "one_caption_track"
                if candidate_class != "authored_audio" and caption_count == 1.0
                else "caption_track_rule_failed"
            ),
        },
        "bgm": {
            "passed": (
                observations.get("bgm_present") is True
                if candidate_class != "authored_audio"
                else observations.get("existing_audio") is True
            ),
            "observed": {
                "bgm_present": observations.get("bgm_present"),
                "existing_audio": observations.get("existing_audio"),
            },
            "reason": (
                "original_authored_audio_present"
                if candidate_class == "authored_audio" and observations.get("existing_audio") is True
                else "bgm_present"
                if candidate_class != "authored_audio" and observations.get("bgm_present") is True
                else "required_audio_missing"
            ),
        },
        "watermark": {
            "passed": observations.get("watermark_verified") is True,
            "observed": observations.get("watermark_verified"),
            "reason": "watermark_verified"
            if observations.get("watermark_verified") is True
            else "watermark_missing_or_unverified",
        },
        "loudness": {
            "passed": loudness is not None
            and loudness_min <= loudness <= loudness_max
            and true_peak is not None
            and true_peak <= TRUE_PEAK_MAX_DBFS,
            "observed": {
                "integrated_loudness_lufs": loudness,
                "true_peak_dbfs": true_peak,
                "configured_min_lufs": loudness_min,
                "configured_max_lufs": loudness_max,
                "configured_true_peak_max_dbfs": TRUE_PEAK_MAX_DBFS,
            },
            "reason": "loudness_in_configured_range"
            if loudness is not None
            and loudness_min <= loudness <= loudness_max
            and true_peak is not None
            and true_peak <= TRUE_PEAK_MAX_DBFS
            else "loudness_missing_or_out_of_range",
        },
    }

    if candidate_class == "authored_audio":
        authored_ok = (
            observations.get("existing_audio") is True
            and observations.get("narration_added") is False
            and observations.get("burned_in_subtitle_overlay") is False
            and bool(str(format_metadata.get("audio_codec") or "").strip())
            and bool(str(format_metadata.get("container") or "").strip())
            and bool(str(permission.get("original_audio_reference") or "").strip())
        )
        gates["authored_audio"] = {
            "passed": authored_ok,
            "observed": {
                "existing_audio": observations.get("existing_audio"),
                "narration_added": observations.get("narration_added"),
                "burned_in_subtitle_overlay": observations.get("burned_in_subtitle_overlay"),
                "format_metadata": format_metadata,
                "original_audio_reference": permission.get("original_audio_reference"),
            },
            "reason": "authored_audio_metadata_preserved"
            if authored_ok else "authored_audio_rule_failed",
        }

    eligible = all(gate["passed"] is True for gate in gates.values())
    failed = [name for name, gate in gates.items() if gate["passed"] is not True]
    return {
        "candidate_id": candidate_id,
        "policy_revision": POLICY_REVISION,
        "candidate_class": candidate_class,
        "observations": observations,
        "permission": permission,
        "format_metadata": format_metadata,
        "gates": gates,
        "eligible": eligible,
        "rationale": "eligible" if eligible else "blocked:" + ",".join(failed),
    }


def supervise_candidate_feed(
    candidates: list[dict[str, Any]],
    enqueue: Callable[[dict[str, Any]], Any],
    *,
    settings=None,
) -> list[dict[str, Any]]:
    """Evaluate every ranked item and admit each eligible ID at most once."""
    receipts: list[dict[str, Any]] = []
    admitted: set[str] = set()
    for candidate in candidates:
        receipt = evaluate_candidate(candidate, settings=settings)
        candidate_id = receipt["candidate_id"]
        if candidate_id in admitted:
            receipt["gates"]["duplicate"] = {
                "passed": False,
                "observed": candidate_id,
                "reason": "candidate_already_admitted",
            }
            receipt["eligible"] = False
            receipt["rationale"] = "blocked:duplicate"
        if receipt["eligible"]:
            enqueue({
                "candidate_id": candidate_id,
                "policy_revision": receipt["policy_revision"],
                "permission": receipt["permission"],
                "format_metadata": receipt["format_metadata"],
                "gate_receipt": receipt,
            })
            admitted.add(candidate_id)
        receipts.append(receipt)
    return receipts
