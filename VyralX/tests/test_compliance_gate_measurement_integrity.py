"""Offline guard tests: unusable numbers are not proof of media quality."""
import unittest
from dataclasses import replace

from app.services.compliance_gate import GateInput, SyncMeasurements, evaluate_compliance_gate


def fixture(sync=None):
    return GateInput(
        provenance={"source_page_url":"https://fixture.invalid/source", "author":"fixture owner",
                    "license_name":"owned sample", "retrieved_at":"2026-12-10T00:00:00Z",
                    "media_url":"https://fixture.invalid/clip", "license_class":"owner", "allowed":True},
        lane="tech_explainer", format_name="fixture", script="A simple explanation of a small blue dot.",
        source_has_speech=False, attribution_included=True,
        sync=sync or SyncMeasurements([0.01, 0.02], 0.03, 1.0, 9.5, 10.0),
    )


class MediaMeasurementIntegrity(unittest.TestCase):
    def test_measured_candidate_still_passes(self):
        self.assertTrue(evaluate_compliance_gate(fixture()).passed)

    def test_invalid_audio_evidence_is_not_coverage(self):
        baseline = fixture().sync
        for values in ({"narration_seconds": float("nan")}, {"narration_seconds": float("inf")},
                       {"render_seconds": float("nan")}, {"render_seconds": -10},
                       {"render_seconds": "not a duration"}, {"narration_seconds": True}):
            with self.subTest(values=values):
                result = evaluate_compliance_gate(fixture(replace(baseline, **values)))
                self.assertIn("commentary_main_content", result.blocking_failures)

    def test_unusable_sync_evidence_is_not_measured(self):
        baseline = fixture().sync
        for values in ({"beat_deviations_seconds": [float("nan"), .01]},
                       {"beat_deviations_seconds": [-.1]}, {"caption_offset_max_abs_seconds": -.1},
                       {"caption_offset_max_abs_seconds": float("nan")}, {"caption_match_rate": float("nan")},
                       {"caption_match_rate": 1.2}):
            with self.subTest(values=values):
                result = evaluate_compliance_gate(fixture(replace(baseline, **values)))
                self.assertIn("sync_measurements", result.blocking_failures)

    def test_claimed_short_requires_real_positive_render_duration(self):
        candidate = fixture()
        for duration in (float("nan"), -1, 0, "unknown"):
            with self.subTest(duration=duration):
                result = evaluate_compliance_gate(replace(candidate, possibly_claimed=True,
                    sync=replace(candidate.sync, render_seconds=duration)))
                self.assertIn("claimed_short_duration", result.blocking_failures)
